// zygote_perf: CPU cost of the ZYDA engine per performance mode, sample rate and block size.
// Prints a Markdown table (median / 99th percentile time per block and real-time load).
//
//   zygote_perf [--optional]      --optional: with S Leveler and De-Whistle on
#include "DSP/Core/DspInfo.h"
#include "Engine/ZSCI/ParameterSpecs.h"
#include "Engine/ZSCI/ZydaProcessor.h"

#include <algorithm>
#include <chrono>
#include <cmath>
#include <cstdio>
#include <random>
#include <string_view>
#include <vector>

using namespace zygote;

int main (int argc, char** argv)
{
    const bool optional = argc > 1 && std::string_view (argv[1]) == "--optional";
    std::printf ("# zygote_perf (DSP %s%s)\n\n", dsp::DspInfo::versionString(), optional ? ", S Leveler and De-Whistle on" : "");
    std::printf ("| performance | fs (Hz) | block | latency (samples) | median per block (us) | p99 per block (us) | load at the median (%%) | mean load (%%) |\n");
    std::printf ("|---|---|---|---|---|---|---|---|\n");
    const char* names[] = { "Zero Latency", "Low Latency", "Balanced", "High Quality", "Ultra" };
    for (int perf = 0; perf < 5; ++perf)
        for (const double fs : { 44100.0, 48000.0, 96000.0, 192000.0 })
            for (const int block : { 64, 512 })
            {
                dsp::ZydaParameters p;
                p.performance = (dsp::PerformanceMode) perf;
                p.mode = dsp::DeessMode::IntelligentHybrid;
                p.lookahead = dsp::LookaheadChoice::Ms10;
                p.stage2 = true;
                p.leveler = p.whistle = optional;
                p.stereo = dsp::StereoMode::AdaptiveLink;
                dsp::ZydaProcessor proc;
                proc.setParameters (p);
                proc.prepare (fs, block, 2);
                // Vowel-like tone bursts alternating with sibilant-like noise (worst case: events).
                const int total = (int) (fs * 4.0);
                std::vector<float> l ((std::size_t) total), r ((std::size_t) total);
                std::mt19937 rng (7);
                std::normal_distribution<float> noise (0.0f, 1.0f);
                for (int i = 0; i < total; ++i)
                {
                    const double t = i / fs;
                    const bool sib = std::fmod (t, 0.3) > 0.2;
                    const float v = sib ? 0.08f * noise (rng) : (float) (0.2 * std::sin (2.0 * 3.14159265 * 150.0 * t) + 0.05 * std::sin (2.0 * 3.14159265 * 2400.0 * t));
                    l[(std::size_t) i] = v;
                    r[(std::size_t) i] = 0.9f * v;
                }
                std::vector<double> times;
                for (int start = 0; start + block <= total; start += block)
                {
                    float* ptr[2] { l.data() + start, r.data() + start };
                    const auto t0 = std::chrono::steady_clock::now();
                    proc.process (ptr, 2, block);
                    const auto t1 = std::chrono::steady_clock::now();
                    if (start > total / 4)
                        times.push_back (std::chrono::duration<double, std::micro> (t1 - t0).count());
                }
                std::sort (times.begin(), times.end());
                const double median = times[times.size() / 2];
                const double p99 = times[(std::size_t) (0.99 * (double) (times.size() - 1))];
                double sum = 0.0;
                for (const double v : times)
                    sum += v;
                const double budget = 1.0e6 * block / fs;
                const double load = 100.0 * (sum / (double) times.size()) / budget;
                std::printf ("| %s | %.0f | %d | %d | %.1f | %.1f | %.2f | %.2f |\n", names[perf], fs, block, proc.latencySamples(), median, p99,
                             100.0 * median / budget, load);
            }
    std::printf ("\nWorst case: Intelligent Hybrid, Stage 2 on, Adaptive Link stereo, lookahead 10 ms (clamped per mode), "
                 "alternating vowel-like and sibilant-like material; one core of the development machine. The machine was shared "
                 "with other builds: the load at the median is the robust figure, the mean and p99 include interference.\n");
    return 0;
}
