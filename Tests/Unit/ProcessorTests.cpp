// Complete ZYDA engine: latency per performance mode and sample rate (measured, not assumed),
// transparency, real-time safety, block-size invariance, robustness, de-essing behaviour.
#include "Engine/ZSCI/ParameterSpecs.h"
#include "Engine/ZSCI/ZydaProcessor.h"
#include "Support/AllocationCounter.h"

#include <catch2/catch_test_macros.hpp>
#include <catch2/generators/catch_generators.hpp>

#include <cmath>
#include <random>
#include <vector>

using namespace zygote::dsp;

namespace
{
using Buffer = std::vector<std::vector<float>>;

Buffer render (ZydaProcessor& proc, const Buffer& in, int block)
{
    Buffer out = in;
    const int n = (int) in[0].size();
    for (int start = 0; start < n; start += block)
    {
        const int len = std::min (block, n - start);
        float* ptr[2] { out[0].data() + start, out.size() > 1 ? out[1].data() + start : nullptr };
        proc.process (ptr, (int) out.size(), len);
    }
    return out;
}

/** Speech-like test material: harmonic "vowels" (150 Hz) separated by /s/-like bursts (noise
    with a 6.5 kHz peak, 150 ms), /f/-like bursts (flat weak noise) and pauses. */
Buffer speechLike (double fs, double seconds, int channels, unsigned seed, double sDb = -6.0, double fDb = -18.0)
{
    std::mt19937 rng (seed);
    std::normal_distribution<double> g (0.0, 1.0);
    const int n = (int) (seconds * fs);
    std::vector<float> x ((std::size_t) n, 0.0f);
    // /s/: compact noise peak at 6.5 kHz with little energy below ~3.5 kHz (two band-passes and a
    // 4th-order high-pass), like real sibilants; /f/: flat high-passed noise.
    Svf peak, peak2, sHp1, sHp2, hp;
    peak.setParameters (6500.0, 1.5, fs);
    peak2.setParameters (6500.0, 1.5, fs);
    sHp1.setParameters (3800.0, 0.54, fs);
    sHp2.setParameters (3800.0, 1.31, fs);
    hp.setParameters (2000.0, 0.7, fs);
    double phase = 0.0;
    for (int i = 0; i < n; ++i)
    {
        const double t = i / fs;
        const double cycle = std::fmod (t, 0.6);
        double v = 0.0;
        if (cycle < 0.3) // vowel
        {
            phase += 2.0 * kPi * 150.0 / fs;
            for (int k = 1; k * 150.0 < 4000.0; ++k)
                v += std::sin (k * phase) / k;
            v *= 0.15;
        }
        else if (cycle < 0.45) // /s/
        {
            const double env = std::sin (kPi * (cycle - 0.3) / 0.15);
            const double band = peak2.process (peak.process (g (rng)).bpNormalised).bpNormalised;
            v = std::pow (10.0, sDb / 20.0) * 0.15 * env * 4.0 * sHp2.process (sHp1.process (band).hp).hp;
        }
        else if (cycle < 0.55 && std::fmod (t, 1.2) > 0.6) // /f/ every other cycle
        {
            const double env = std::sin (kPi * (cycle - 0.45) / 0.1);
            v = std::pow (10.0, fDb / 20.0) * 0.15 * env * hp.process (g (rng)).hp;
        }
        x[(std::size_t) i] = (float) v;
    }
    Buffer b ((std::size_t) channels, x);
    return b;
}
} // namespace

TEST_CASE ("Latency: reported value equals the measured alignment in every performance mode", "[processor][latency]")
{
    const double fs = GENERATE (44100.0, 48000.0, 88200.0, 96000.0, 176400.0, 192000.0);
    const int perf = GENERATE (0, 1, 2, 3, 4);
    ZydaParameters p;
    p.engine = (DetectorEngine) GENERATE (0, 1, 2);
    p.performance = (PerformanceMode) perf;
    p.lookahead = LookaheadChoice::Ms10;
    p.rangeDb = 0.0; // processing path active, no reduction
    p.processing = Processing::Hybrid;
    ZydaProcessor proc;
    proc.setParameters (p);
    proc.prepare (fs, 256, 1);
    const int reported = proc.latencySamples();
    REQUIRE (reported == ZydaProcessor::latencyFor (p, fs));
    if (perf == 0)
        REQUIRE (reported == 0); // ZERO LATENCY really is zero
    if (perf == 1)
        REQUIRE (reported == (int) std::lround (0.005 * fs)); // lookahead clamped to 5 ms
    if (perf == 2 && p.engine != DetectorEngine::Studio)
        REQUIRE (reported == (int) std::lround (0.010 * fs));
    if (perf >= 2 && p.engine == DetectorEngine::Studio) // the studio network hears every sibilant to its end
    {
        REQUIRE (reported > 0.150 * fs);
        REQUIRE (reported < 0.230 * fs);
        ZydaParameters q = p; // whatever the lookahead and the attack: a knob must not realign the tracks
        q.lookahead = LookaheadChoice::Off;
        q.attackMs = 7.0;
        REQUIRE (ZydaProcessor::latencyFor (q, fs) == reported);
    }

    // Impulse after silence: the output impulse sits exactly `reported` samples later.
    const int n = reported + 4096;
    Buffer in (1, std::vector<float> ((std::size_t) n, 0.0f));
    in[0][1000] = 0.5f;
    const auto out = render (proc, in, 256);
    int argmax = 0;
    for (int i = 0; i < n; ++i)
        if (std::abs (out[0][(std::size_t) i]) > std::abs (out[0][(std::size_t) argmax]))
            argmax = i;
    INFO ("fs " << fs << " perf " << perf << " reported " << reported);
    REQUIRE (argmax == 1000 + reported);
    REQUIRE (std::abs (out[0][(std::size_t) argmax] - 0.5f) < 1.0e-3f);
}

TEST_CASE ("Transparency: with Range 0 the IIR modes are bit-exact delays of the input", "[processor]")
{
    const int perf = GENERATE (0, 1, 2);
    const int proc_ = GENERATE (1, 2, 3, 5); // wide, split, multiband, hybrid
    ZydaParameters p;
    p.engine = (DetectorEngine) GENERATE (0, 1, 2);
    p.performance = (PerformanceMode) perf;
    p.processing = (Processing) proc_;
    p.rangeDb = 0.0;
    p.stage2 = false;
    ZydaProcessor proc;
    proc.setParameters (p);
    proc.prepare (48000.0, 128, 2);
    const auto in = speechLike (48000.0, 2.0, 2, 1);
    const auto out = render (proc, in, 128);
    const int lat = proc.latencySamples();
    for (int ch = 0; ch < 2; ++ch)
        for (std::size_t i = (std::size_t) lat; i < in[0].size(); ++i)
            REQUIRE (out[(std::size_t) ch][i] == in[(std::size_t) ch][i - (std::size_t) lat]);
}

TEST_CASE ("Real-time safety: no allocation in process(), any mode", "[processor][rt]")
{
    const int perf = GENERATE (0, 2, 3, 4);
    ZydaParameters p;
    p.engine = (DetectorEngine) GENERATE (0, 1, 2);
    p.performance = (PerformanceMode) perf;
    p.mode = DeessMode::IntelligentHybrid;
    p.stage2 = true;
    p.stereo = StereoMode::AdaptiveLink;
    p.listen = ListenMode::Preserved;
    ZydaProcessor proc;
    proc.setParameters (p);
    proc.prepare (48000.0, 512, 2);
    auto in = speechLike (48000.0, 1.0, 2, 2);
    // warm up (first setParameters is applied in prepare)
    render (proc, in, 512);
    zygote::test::ScopedAllocationCounter counter;
    float* ptr[2] { in[0].data(), in[1].data() };
    for (int k = 0; k < 40; ++k)
    {
        p.thresholdDb = -20.0 + k; // parameter changes during processing are allowed too
        proc.setParameters (p);
        proc.process (ptr, 2, 512);
    }
    REQUIRE (counter.allocations() == 0);
}

TEST_CASE ("Block-size invariance: the result does not depend on the host block size", "[processor]")
{
    ZydaParameters p;
    p.engine = (DetectorEngine) GENERATE (0, 1, 2);
    p.mode = DeessMode::Broadcast;
    p.performance = PerformanceMode::Balanced;
    const auto in = speechLike (48000.0, 2.0, 1, 3);
    Buffer reference;
    for (const int block : { 1, 64, 480, 2048 })
    {
        ZydaProcessor proc;
        proc.setParameters (p);
        proc.prepare (48000.0, block, 1);
        const auto out = render (proc, in, block);
        if (reference.empty())
            reference = out;
        else
            for (std::size_t i = 0; i < out[0].size(); ++i)
                REQUIRE (out[0][i] == reference[0][i]);
    }
}

TEST_CASE ("Robustness: NaN, infinity, silence and full-scale input stay finite", "[processor]")
{
    ZydaParameters p;
    p.engine = (DetectorEngine) GENERATE (0, 1, 2);
    p.performance = PerformanceMode::HighQuality;
    ZydaProcessor proc;
    proc.setParameters (p);
    proc.prepare (48000.0, 256, 2);
    Buffer in (2, std::vector<float> (48000, 0.0f));
    for (int i = 0; i < 48000; ++i)
    {
        const float v = (i % 5000 == 10) ? std::numeric_limits<float>::quiet_NaN()
                        : (i % 7000 == 20) ? std::numeric_limits<float>::infinity()
                        : (i > 30000 ? ((i / 40) % 2 ? 1.0f : -1.0f) : 0.0f);
        in[0][(std::size_t) i] = in[1][(std::size_t) i] = v;
    }
    const auto out = render (proc, in, 256);
    for (const auto& ch : out)
        for (const float v : ch)
            REQUIRE (std::isfinite (v));
}

TEST_CASE ("De-essing: sibilant bursts are reduced, vowels and weak /f/ much less", "[processor][behaviour]")
{
    const double fs = GENERATE (44100.0, 48000.0, 96000.0);
    ZydaParameters p;
    p.engine = (DetectorEngine) GENERATE (0, 1, 2);
    p.mode = DeessMode::Broadcast;
    p.performance = PerformanceMode::Balanced;
    p.thresholdDb = -20.0;
    p.rangeDb = 10.0;
    ZydaProcessor proc;
    proc.setParameters (p);
    proc.prepare (fs, 256, 1);
    const auto in = speechLike (fs, 6.0, 1, 4);
    const auto out = render (proc, in, 256);
    const int lat = proc.latencySamples();
    auto segmentGainDb = [&] (double c0, double c1, double from)
    {
        double ein = 0.0, eout = 0.0;
        for (int i = (int) (from * fs); i + lat < (int) in[0].size(); ++i)
        {
            const double cyc = std::fmod (i / fs, 0.6);
            if (cyc < c0 || cyc >= c1)
                continue;
            ein += in[0][(std::size_t) i] * in[0][(std::size_t) i];
            eout += out[0][(std::size_t) (i + lat)] * out[0][(std::size_t) (i + lat)];
        }
        return 10.0 * std::log10 ((eout + 1e-20) / (ein + 1e-20));
    };
    const double sib = segmentGainDb (0.33, 0.42, 2.0);
    const double vowel = segmentGainDb (0.02, 0.28, 2.0);
    const double fric = segmentGainDb (0.47, 0.53, 2.0); // /f/ bursts (every other cycle) and pauses
    INFO ("engine " << (int) p.engine << ", " << fs << " Hz: sibilant " << sib << " dB, vowel " << vowel << " dB, /f/ " << fric << " dB");
    REQUIRE (sib < -2.0);
    REQUIRE (vowel > -0.5);
    REQUIRE (fric > -0.5);
}

TEST_CASE ("Harmonic protection spares a voiced sound, not the whistle of an unvoiced sibilant", "[processor][stft]")
{
    // Real /s/ often carry a stable resonance (a whistle), the most annoying part of all. The STFT
    // engine sees it as a persistent peak, like a harmonic: it must still be reduced.
    const double fs = 48000.0;
    auto in = speechLike (fs, 5.0, 1, 9);
    for (std::size_t i = 0; i < in[0].size(); ++i)
    {
        const double cycle = std::fmod ((double) i / fs, 0.6);
        if (cycle >= 0.32 && cycle < 0.43)
            in[0][i] += 0.06f * (float) std::sin (2.0 * kPi * 5200.0 * (double) i / fs);
    }
    const auto reduction = [&] (double harmonicPreservation)
    {
        ZydaParameters p;
        p.mode = DeessMode::IntelligentHybrid;
        p.performance = PerformanceMode::HighQuality;
        p.thresholdDb = -24.0;
        p.harmonicPreservation = harmonicPreservation;
        p.intelligibilityGuard = 0.0; // its harmonic weight uses the same control: keep it out of the way
        ZydaProcessor proc;
        proc.setParameters (p);
        proc.prepare (fs, 256, 1);
        const auto out = render (proc, in, 256);
        const int lat = proc.latencySamples();
        double ein = 0.0, eout = 0.0;
        for (int i = (int) (2.0 * fs); i + lat < (int) in[0].size(); ++i)
        {
            const double cycle = std::fmod (i / fs, 0.6);
            if (cycle < 0.35 || cycle >= 0.42)
                continue;
            ein += in[0][(std::size_t) i] * in[0][(std::size_t) i];
            eout += out[0][(std::size_t) (i + lat)] * out[0][(std::size_t) (i + lat)];
        }
        return -10.0 * std::log10 ((eout + 1.0e-20) / (ein + 1.0e-20));
    };
    const double without = reduction (0.0), with = reduction (100.0);
    INFO ("reduction without protection " << without << " dB, with full protection " << with << " dB");
    REQUIRE (without > 3.0);
    REQUIRE (with > without - 0.7);
}
