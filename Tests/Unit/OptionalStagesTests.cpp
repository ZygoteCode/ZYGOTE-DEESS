// S Leveler (ZSLE) and De-Whistle (ZWSE): what they promise, and that switching them costs nothing
// when they are off. (Bit-exactness against v0.2.0 is checked by Research/Python/regression_check.py.)
#include "Engine/ZSCI/ParameterSpecs.h"
#include "Engine/ZSCI/ZydaProcessor.h"
#include "Support/AllocationCounter.h"

#include <catch2/catch_test_macros.hpp>
#include <catch2/generators/catch_generators.hpp>

#include <algorithm>
#include <array>
#include <cmath>
#include <functional>
#include <random>
#include <vector>

using namespace zygote::dsp;

namespace
{
constexpr double kRate = 48000.0;
constexpr double kCycle = 0.6, kVowelEnd = 0.30, kSFrom = 0.32, kSTo = 0.45;
using Signal = std::vector<float>;

/** Vowels (150 Hz harmonics) and one /s/ per cycle whose level re the vowels is levels[k % size]
    (dB). whistle(t) adds a sine of that frequency inside each /s/, `whistleDb` above its noise. */
Signal phrase (double seconds, const std::vector<double>& levels, std::function<double (double)> whistle = {}, double whistleDb = 6.0)
{
    std::mt19937 rng (77);
    std::normal_distribution<double> g (0.0, 1.0);
    const int n = (int) (seconds * kRate);
    std::vector<double> x ((std::size_t) n, 0.0), noise ((std::size_t) n, 0.0);
    Svf bp1, bp2, hp1, hp2;
    bp1.setParameters (6500.0, 1.2, kRate);
    bp2.setParameters (6500.0, 1.2, kRate);
    hp1.setParameters (3800.0, 0.54, kRate);
    hp2.setParameters (3800.0, 1.31, kRate);
    double vowelPower = 0.0, noisePower = 0.0, phase = 0.0;
    int vowelCount = 0;
    for (int i = 0; i < n; ++i)
    {
        const double cycle = std::fmod (i / kRate, kCycle);
        noise[(std::size_t) i] = hp2.process (hp1.process (bp2.process (bp1.process (g (rng)).bpNormalised).bpNormalised).hp).hp;
        noisePower += noise[(std::size_t) i] * noise[(std::size_t) i] / n;
        if (cycle < kVowelEnd)
        {
            phase += 2.0 * kPi * 150.0 / kRate;
            double v = 0.0;
            for (int k = 1; k * 150.0 < 4000.0; ++k)
                v += std::sin (k * phase) / k;
            const double fade = std::min (1.0, std::min (cycle, kVowelEnd - cycle) / 0.01);
            x[(std::size_t) i] = 0.12 * v * fade;
            vowelPower += x[(std::size_t) i] * x[(std::size_t) i];
            ++vowelCount;
        }
    }
    vowelPower /= vowelCount;
    double sine = 0.0;
    for (int i = 0; i < n; ++i)
    {
        const double t = i / kRate, cycle = std::fmod (t, kCycle);
        if (cycle < kSFrom || cycle >= kSTo)
            continue;
        const double level = levels[(std::size_t) ((int) (t / kCycle)) % levels.size()];
        const double amp = std::sqrt (vowelPower * std::pow (10.0, 0.1 * level));
        const double fade = std::min (1.0, std::min (cycle - kSFrom, kSTo - cycle) / 0.015);
        double s = noise[(std::size_t) i] / std::sqrt (noisePower);
        if (whistle)
        {
            sine += 2.0 * kPi * whistle ((cycle - kSFrom) / (kSTo - kSFrom)) / kRate;
            s += std::sqrt (2.0) * dbToAmplitude (whistleDb) * std::sin (sine);
        }
        x[(std::size_t) i] += amp * fade * s;
    }
    Signal out;
    out.reserve (x.size());
    for (const double v : x)
        out.push_back ((float) v);
    return out;
}

ZydaParameters base (int performance = 2)
{
    ZydaParameters p;
    p.performance = (PerformanceMode) performance;
    p.mode = DeessMode::NaturalVocal;
    return p;
}

/** Runs the processor on one channel; `change` may modify the parameters before each block. */
Signal run (const Signal& in, const ZydaParameters& p, int& latency, int block = 256,
            const std::function<bool (int, ZydaParameters&)>& change = {}, std::vector<float>* telemetry = nullptr)
{
    ZydaProcessor proc;
    proc.setParameters (p);
    proc.prepare (kRate, block, 1);
    if (telemetry != nullptr)
    {
        telemetry->assign (in.size() / 48 * kTelNumColumns + kTelNumColumns, 0.0f);
        proc.setTelemetry (telemetry->data(), (int) (in.size() / 48), 48);
    }
    Signal out = in;
    ZydaParameters now = p;
    for (int i = 0; i < (int) out.size(); i += block)
    {
        if (change && change (i, now))
            proc.setParameters (now);
        float* io[] = { out.data() + i };
        proc.process (io, 1, std::min (block, (int) out.size() - i));
    }
    latency = proc.latencySamples();
    return out;
}

double bandPower (const Signal& x, int from, int to, double lowHz, double highHz)
{
    std::array<Svf, 4> hp, lp; // 48 dB/octave: a loud whistle must not leak into the band next to it
    for (auto& f : hp)
        f.setParameters (lowHz, 0.7071, kRate);
    for (auto& f : lp)
        f.setParameters (highHz, 0.7071, kRate);
    double e = 0.0;
    for (int i = std::max (0, from - 480); i < to; ++i)
    {
        double y = x[(std::size_t) i];
        for (auto& f : hp)
            y = f.process (y).hp;
        for (auto& f : lp)
            y = f.process (y).lp;
        if (i >= from)
            e += y * y / (to - from);
    }
    return e;
}

/** Level above 2 kHz of every /s/ after `skip` seconds, dB re the mean power of the vowels of `voice`. */
std::vector<double> sibilantLevels (const Signal& y, const Signal& voice, int latency, double skip)
{
    double vowel = 0.0;
    int count = 0;
    for (int i = 0; i < (int) voice.size(); ++i)
        if (std::fmod (i / kRate, kCycle) < kVowelEnd)
        {
            vowel += (double) voice[(std::size_t) i] * voice[(std::size_t) i];
            ++count;
        }
    std::vector<double> out;
    for (int k = 0; (k + 1) * kCycle * kRate + latency < (double) y.size(); ++k)
        if (k * kCycle >= skip)
            out.push_back (powerToDb (bandPower (y, (int) ((k * kCycle + kSFrom + 0.005) * kRate) + latency,
                                                 (int) ((k * kCycle + kSTo - 0.005) * kRate) + latency, 2000.0, 20000.0))
                           - powerToDb (vowel / count));
    return out;
}

double range (std::vector<double> v) { return *std::max_element (v.begin(), v.end()) - *std::min_element (v.begin(), v.end()); }
double mean (const std::vector<double>& v)
{
    double s = 0.0;
    for (const double x : v)
        s += x / (double) v.size();
    return s;
}
const std::vector<double> kUneven { -4.0, -13.0, -7.0, -15.0, -5.0, -11.0, -9.0, -3.0 };
} // namespace

TEST_CASE ("S Leveler: loud and soft sibilants end up at the level asked for", "[zsle]")
{
    const int performance = GENERATE (0, 2, 3); // no lookahead, IIR, STFT
    const auto in = phrase (14.0, kUneven);
    int latency = 0;
    auto p = base (performance);
    p.mode = performance == 3 ? DeessMode::IntelligentHybrid : DeessMode::NaturalVocal;
    p.leveler = true;
    p.levelerLiftDb = 6.0;
    for (const double target : { -8.0, -14.0 })
    {
        p.levelerTargetDb = target;
        const auto out = run (in, p, latency);
        const auto before = sibilantLevels (in, in, 0, 4.0), after = sibilantLevels (out, in, latency, 4.0);
        INFO ("performance " << performance << ", target " << target << ": spread " << range (before) << " -> " << range (after) << " dB, mean " << mean (after));
        REQUIRE (range (before) > 11.0);
        // Without lookahead the first milliseconds of each /s/ get a gain predicted from a few
        // milliseconds of sound (and since 0.4 they are treated sooner): a little more spread on these
        // square bursts, less on real voices (Research/Python/quality_gate.py).
        REQUIRE (range (after) < (performance == 0 ? 4.5 : 4.0));
        REQUIRE (std::abs (mean (after) - target) < 2.0);
    }
}

TEST_CASE ("Listen Ahead: every sibilant heard to its end gets one exact gain, its first milliseconds included", "[zsle][long]")
{
    const int performance = GENERATE (0, 2, 3); // the lanes without lookahead, IIR, STFT
    const auto in = phrase (14.0, kUneven);
    int latency = 0;
    auto p = base (performance);
    p.mode = performance == 3 ? DeessMode::IntelligentHybrid : DeessMode::NaturalVocal;
    p.leveler = true;
    p.levelerLiftDb = 6.0;
    p.levelerLookahead = LevelerLookahead::Ms300;
    REQUIRE (ZydaProcessor::latencyFor (p, kRate) == 14400); // the latency is the value chosen
    for (const double target : { -8.0, -14.0 })
    {
        p.levelerTargetDb = target;
        std::vector<float> tel;
        const auto out = run (in, p, latency, 256, {}, &tel);
        REQUIRE (latency == 14400);
        const auto before = sibilantLevels (in, in, 0, 4.0), after = sibilantLevels (out, in, latency, 4.0);
        if (performance != 3) // the vowels pass untouched, to the last bit (the STFT of the lanes rounds)
            for (int i = (int) (4.0 * kRate); i + latency < (int) out.size(); ++i)
                if (const double cycle = std::fmod (i / kRate, kCycle); cycle > 0.02 && cycle < kVowelEnd - 0.01)
                    if (out[(std::size_t) (i + latency)] != in[(std::size_t) i])
                        FAIL ("vowel changed at " << i / kRate << " s: " << in[(std::size_t) i] << " -> " << out[(std::size_t) (i + latency)]);
        double worst = 0.0;
        for (int k = 7; (k + 1) * 600 + latency / 48 < (int) (tel.size() / kTelNumColumns); ++k)
        {
            const auto gain = [&] (int ms) { return (double) tel[(std::size_t) (k * 600 + ms + latency / 48) * kTelNumColumns + kTelLevelerGain]; };
            double lo = 1.0e9, hi = -1.0e9;
            for (int ms = 324; ms < 446; ++ms) // the whole /s/, from its first milliseconds
            {
                lo = std::min (lo, gain (ms));
                hi = std::max (hi, gain (ms));
            }
            worst = std::max (worst, hi - lo);
            REQUIRE (std::abs (gain (200)) < 0.01); // vowel: nothing
        }
        INFO ("performance " << performance << ", target " << target << ": spread " << range (before) << " -> " << range (after)
                             << " dB, mean " << mean (after) << ", largest movement inside a sibilant " << worst << " dB");
        REQUIRE (range (after) < 3.0);
        REQUIRE (std::abs (mean (after) - target) < 2.0);
        REQUIRE (worst < 0.5);
    }
}

TEST_CASE ("S Leveler: Evenness 0 moves the typical sibilant and keeps the differences", "[zsle]")
{
    const auto in = phrase (14.0, kUneven);
    int latency = 0;
    auto p = base();
    p.leveler = true;
    p.levelerTargetDb = -16.0; // every one has to come down: neither limit is reached
    p.levelerEvenness = 0.0;
    const auto after = sibilantLevels (run (in, p, latency), in, latency, 6.0), before = sibilantLevels (in, in, 0, 6.0);
    INFO ("spread " << range (before) << " -> " << range (after) << " dB, mean " << mean (before) << " -> " << mean (after));
    REQUIRE (std::abs (range (after) - range (before)) < 2.0);
    REQUIRE (mean (after) < mean (before) - 5.0);
}

TEST_CASE ("S Leveler: one gain per sibilant, and Lift limits the raise", "[zsle]")
{
    const auto in = phrase (12.0, kUneven);
    int latency = 0;
    auto p = base();
    p.leveler = true;
    p.lookahead = LookaheadChoice::Ms15;
    p.levelerTargetDb = -9.0;
    p.levelerLiftDb = 2.0;
    std::vector<float> tel;
    run (in, p, latency, 256, {}, &tel);
    double worst = 0.0, highestLift = 0.0;
    int reduced = 0, raised = 0;
    for (int k = 7; (k + 1) * 600 < (int) (tel.size() / kTelNumColumns); ++k)
    {
        const auto gain = [&] (int ms) { return (double) tel[(std::size_t) (k * 600 + ms + latency / 48) * kTelNumColumns + kTelLevelerGain]; };
        double lo = 1.0e9, hi = -1.0e9;
        for (int ms = 350; ms < 440; ++ms) // 30 ms into the sound, up to 10 ms before its end
        {
            lo = std::min (lo, gain (ms));
            hi = std::max (hi, gain (ms));
        }
        worst = std::max (worst, hi - lo);
        highestLift = std::max (highestLift, -lo);
        reduced += lo > 0.5 ? 1 : 0;
        raised += hi < -0.5 ? 1 : 0;
        REQUIRE (std::abs (gain (200)) < 0.01); // vowel: nothing
    }
    INFO ("largest movement inside a sibilant " << worst << " dB, highest lift " << highestLift << " dB, reduced " << reduced << ", raised " << raised);
    REQUIRE (worst < 2.0);
    REQUIRE (highestLift <= 2.0 + 1.0e-6);
    REQUIRE (reduced >= 4);
    REQUIRE (raised >= 3);
}

TEST_CASE ("S Leveler: without a voice to compare with, nothing happens", "[zsle]")
{
    auto in = phrase (4.0, { -6.0 });
    for (int i = 0; i < (int) in.size(); ++i)
        if (std::fmod (i / kRate, kCycle) < kSFrom)
            in[(std::size_t) i] = 0.0f; // sibilants only
    int latency = 0;
    auto p = base();
    p.leveler = true;
    const auto out = run (in, p, latency);
    for (std::size_t i = (std::size_t) latency; i < in.size(); ++i)
        REQUIRE (out[i] == in[i - (std::size_t) latency]);
}

TEST_CASE ("De-Whistle: the whistle goes, the sibilant stays", "[zwse]")
{
    const int performance = GENERATE (2, 3);
    const auto sliding = [] (double u) { return 5000.0 + 700.0 * u; }; // whistles move while the mouth does
    const auto in = phrase (8.0, { -7.0 }, sliding);
    int latency = 0;
    auto p = base (performance);
    p.mode = performance == 3 ? DeessMode::IntelligentHybrid : DeessMode::NaturalVocal;
    p.lookahead = LookaheadChoice::Ms10;
    p.rangeDb = 0.0; // the de-esser itself does nothing: only the new stage is measured
    const auto plain = run (in, p, latency);
    p.whistle = true;
    const auto out = run (in, p, latency);
    double whistle = 0.0, above = 0.0;
    int count = 0;
    for (int k = 3; k < 12; ++k, ++count)
    {
        const int a = (int) ((k * kCycle + kSFrom + 0.03) * kRate) + latency, b = (int) ((k * kCycle + kSTo - 0.02) * kRate) + latency;
        whistle += powerToDb (bandPower (plain, a, b, 4900.0, 5800.0)) - powerToDb (bandPower (out, a, b, 4900.0, 5800.0));
        above += powerToDb (bandPower (plain, a, b, 8000.0, 12000.0)) - powerToDb (bandPower (out, a, b, 8000.0, 12000.0));
    }
    INFO ("performance " << performance << ": whistle band " << whistle / count << " dB lower, 8-12 kHz " << above / count << " dB lower");
    REQUIRE (whistle / count > 6.0);
    REQUIRE (above / count < 0.7);
}

TEST_CASE ("Both stages: a whistling sibilant without its whistle is still at the level asked for", "[zsle][zwse]")
{
    // The whistle holds two thirds of the energy: reducing by the level measured with it would leave
    // the sibilant 4 dB too soft.
    const auto in = phrase (14.0, kUneven, [] (double u) { return 5200.0 + 300.0 * u; }, 3.0);
    int latency = 0;
    auto p = base (GENERATE (2, 3));
    p.lookahead = LookaheadChoice::Ms10;
    p.leveler = p.whistle = true;
    p.levelerLiftDb = 6.0;
    p.levelerTargetDb = -12.0;
    const auto after = sibilantLevels (run (in, p, latency), in, latency, 4.0);
    INFO ("spread " << range (after) << " dB, mean " << mean (after));
    REQUIRE (range (after) < 4.0);
    REQUIRE (std::abs (mean (after) + 12.0) < 1.5);
}

TEST_CASE ("De-Whistle: a clean sibilant and a vowel are left alone", "[zwse]")
{
    const auto in = phrase (8.0, { -7.0 });
    int latency = 0;
    auto p = base();
    p.rangeDb = 0.0;
    p.whistle = true;
    const auto out = run (in, p, latency);
    double total = 0.0;
    int count = 0;
    for (int k = 3; k < 12; ++k, ++count)
    {
        const int a = (int) ((k * kCycle + kSFrom) * kRate), b = (int) ((k * kCycle + kSTo) * kRate);
        total += powerToDb (bandPower (in, a, b, 2000.0, 20000.0)) - powerToDb (bandPower (out, a + latency, b + latency, 2000.0, 20000.0));
        for (int i = (int) ((k * kCycle + 0.06) * kRate); i < (int) ((k * kCycle + 0.29) * kRate); ++i)
            REQUIRE (out[(std::size_t) (i + latency)] == in[(std::size_t) i]); // inside the vowel: the same bits
    }
    INFO ("clean sibilant: " << total / count << " dB lower");
    REQUIRE (total / count < 0.5);
}

TEST_CASE ("Optional stages: switching them never changes the latency", "[processor][latency]")
{
    for (int performance = 0; performance < 5; ++performance)
        for (int mode = 0; mode < 10; ++mode)
            for (const double fs : { 44100.0, 48000.0, 96000.0 })
            {
                auto p = base (performance);
                p.mode = (DeessMode) mode;
                const int before = ZydaProcessor::latencyFor (p, fs);
                p.leveler = p.whistle = true;
                REQUIRE (ZydaProcessor::latencyFor (p, fs) == before);
            }
}

TEST_CASE ("S Leveler: the controls the editor dims really change nothing while it is on", "[zsle]")
{
    const auto in = phrase (4.0, kUneven);
    int latency = 0;
    auto p = base (GENERATE (2, 3));
    p.mode = DeessMode::IntelligentHybrid;
    p.leveler = true;
    const auto reference = run (in, p, latency);
    int replaced = 0;
    for (const bool high : { false, true })
    {
        auto q = p;
        replaced = 0;
        for (const auto& s : parameterSpecs())
            if (replacedByLeveler (s.id))
            {
                setParameter (q, s.id, high ? s.max : s.min);
                ++replaced;
            }
        REQUIRE ((run (in, q, latency) == reference));
        q.leveler = false; // ...and without it they do
        REQUIRE_FALSE ((run (in, q, latency) == reference));
    }
    REQUIRE (replaced == 19); // every name in the list is a real parameter
}

TEST_CASE ("Optional stages: switching them on and off is silent, and off means off", "[processor]")
{
    // On a voice without sibilants switching during playback must not change a single bit (Range 0:
    // the threshold stage, which the leveler replaces, stays out of the comparison)...
    auto vowels = phrase (4.0, { -200.0 });
    int latency = 0;
    auto p = base (GENERATE (0, 2));
    p.rangeDb = 0.0;
    const auto still = run (vowels, p, latency);
    const auto toggling = [] (int sample, ZydaParameters& q)
    {
        const bool on = (sample / 9600) % 2 == 1;
        const bool changed = on != q.leveler;
        q.leveler = q.whistle = on;
        return changed;
    };
    REQUIRE ((run (vowels, p, latency, 240, toggling) == still));

    // ...and after switching off in the middle of a sibilant the output returns to the plain delay.
    const auto in = phrase (6.0, { -4.0 }, [] (double) { return 5200.0; });
    p.rangeDb = 0.0;
    p.leveler = p.whistle = true;
    p.levelerTargetDb = -14.0;
    const int off = (int) ((3 * kCycle + 0.38) * kRate); // inside the fourth /s/
    const auto out = run (in, p, latency, 240, [off] (int sample, ZydaParameters& q)
    {
        const bool now = sample >= off && q.leveler;
        if (now)
            q.leveler = q.whistle = false;
        return now;
    });
    double biggest = 0.0;
    for (std::size_t i = (std::size_t) off; i < (std::size_t) (off + 9600); ++i) // no click while the gain fades
        biggest = std::max (biggest, (double) std::abs (out[i] - out[i - 1]));
    double natural = 0.0;
    for (std::size_t i = 1; i < in.size(); ++i)
        natural = std::max (natural, (double) std::abs (in[i] - in[i - 1]));
    REQUIRE (biggest <= 1.02 * natural);
    for (std::size_t i = (std::size_t) (off + 24000); i < in.size(); ++i)
        REQUIRE (std::abs (out[i] - in[i - (std::size_t) latency]) < 1.0e-6f);
}

TEST_CASE ("Twin channels: one analysis for two equal inputs, the same output to the last bit, also after they part", "[processor][rt]")
{
    const int which = GENERATE (0, 1, 2, 3, 4, 5, 6, 7);
    ZydaParameters p = base (which == 3 ? 3 : which == 4 ? 0 : 2);
    p.engine = (DetectorEngine) GENERATE (0, 1, 2);
    if (which == 1 || which == 6)
        p.leveler = p.whistle = true;
    if (which == 2 || which == 7)
    {
        p.leveler = p.whistle = true;
        p.levelerLookahead = LevelerLookahead::Ms300;
    }
    if (which == 3 || which == 5)
        p.stage2 = p.autoGain = true;
    if (which == 3)
        p.mode = DeessMode::IntelligentHybrid;
    p.stereo = which >= 5 ? StereoMode::AdaptiveLink : which == 4 ? StereoMode::DualMono : StereoMode::Linked;
    p.stereoLink = which == 6 ? 63.0 : 100.0;
    auto left = phrase (4.0, kUneven, [] (double) { return 6100.0; }), right = left;
    left[0] = right[0] = 0.0f;
    for (std::size_t i = 100001; i < right.size(); ++i) // the same for two seconds, then another take
        right[i] = 0.7f * left[i - 700];

    const auto play = [&] (float firstOfRight)
    {
        std::pair<Signal, Signal> out { left, right };
        out.second[0] = firstOfRight;
        ZydaProcessor proc;
        proc.setParameters (p);
        proc.prepare (kRate, 512, 2);
        zygote::test::ScopedAllocationCounter counter;
        for (int i = 0; i < (int) left.size(); i += 512)
        {
            float* io[] = { out.first.data() + i, out.second.data() + i };
            proc.process (io, 2, std::min (512, (int) left.size() - i));
        }
        REQUIRE (counter.allocations() == 0);
        return out;
    };
    // -0 is another number bit by bit and the same one to the ear: it makes the engine work twice from the start.
    const auto once = play (0.0f), twice = play (-0.0f);
    double worst = 0.0;
    for (std::size_t i = 0; i < left.size(); ++i)
        worst = std::max ({ worst, (double) std::abs (once.first[i] - twice.first[i]), (double) std::abs (once.second[i] - twice.second[i]) });
    INFO ("case " << which << ": largest difference " << worst);
    REQUIRE (worst == 0.0);
}

TEST_CASE ("prepare() and restart() leave nothing of what came before: a used engine sounds exactly like a new one", "[processor][rt]")
{
    // Hosts activate a plug-in with its default settings, change them, and activate it again before they render.
    struct Case { const char* name; std::function<void (ZydaParameters&)> set; };
    const auto which = GENERATE (0, 1, 2, 3, 4, 5);
    const std::array<Case, 6> cases { {
        { "default", [] (ZydaParameters&) {} },
        { "S Leveler and De-Whistle", [] (ZydaParameters& p) { p.leveler = p.whistle = true; } },
        { "Listen Ahead", [] (ZydaParameters& p) { p.leveler = true; p.levelerLookahead = LevelerLookahead::Ms300; } },
        { "High Quality", [] (ZydaParameters& p) { p.performance = PerformanceMode::HighQuality; p.mode = DeessMode::IntelligentHybrid; } },
        { "Auto lookahead", [] (ZydaParameters& p) { p.lookahead = LookaheadChoice::Auto; } },
        { "everything", [] (ZydaParameters& p) { p.leveler = p.whistle = p.stage2 = p.autoGain = true; p.stereo = StereoMode::AdaptiveLink;
                                                 p.levelerLookahead = LevelerLookahead::Ms300; p.performance = PerformanceMode::Ultra; } } } };
    const auto& c = cases[(std::size_t) which];
    const auto in = phrase (4.0, kUneven, [] (double) { return 6100.0; });
    const auto other = phrase (2.0, { -3.0, -12.0 });
    const auto play = [] (ZydaProcessor& proc, const Signal& x)
    {
        Signal left = x, right = x;
        for (auto& v : right)
            v *= 0.8f;
        for (int i = 0; i < (int) left.size(); i += 512)
        {
            float* io[] = { left.data() + i, right.data() + i };
            proc.process (io, 2, std::min (512, (int) left.size() - i));
        }
        return left;
    };
    // Stops in the middle of a sibilant, the worst moment: the event, its confidence and its gains are all alive.
    const auto playIntoSibilant = [&] (ZydaProcessor& proc)
    {
        play (proc, other);
        for (int i = 0; i + 64 <= (int) other.size(); i += 64)
        {
            Signal left (other.begin() + i, other.begin() + i + 64), right = left;
            float* io[] = { left.data(), right.data() };
            proc.process (io, 2, 64);
            if (proc.meters().eventActive && proc.meters().confidence > 0.9f)
                return true;
        }
        return false;
    };
    ZydaParameters target, before;
    c.set (target);
    target.engine = (DetectorEngine) GENERATE (0, 1, 2);

    ZydaProcessor fresh;
    fresh.setParameters (target);
    fresh.prepare (kRate, 512, 2);
    const auto expected = play (fresh, in);

    for (const int history : { 0, 1, 2, 3 })
    {
        ZydaProcessor used;
        used.setParameters (before);
        used.prepare (kRate, 512, 2);
        if (history == 1)
            REQUIRE (playIntoSibilant (used));
        used.setParameters (target);
        if (history == 3) // 3: used with these very settings, then restarted without being prepared again
        {
            REQUIRE (playIntoSibilant (used));
            zygote::test::ScopedAllocationCounter counter;
            used.restart();
            REQUIRE (counter.allocations() == 0);
        }
        else if (history != 2) // 2: a session restored after the activation, before the first block
            used.prepare (kRate, 512, 2);
        const auto got = play (used, in);
        double worst = 0.0;
        for (std::size_t i = 0; i < got.size(); ++i)
            worst = std::max (worst, (double) std::abs (got[i] - expected[i]));
        INFO (c.name << (history == 0 ? ", prepared with other settings first" : history == 1 ? ", after two seconds of another voice"
                         : history == 2 ? ", set after prepare()" : ", restarted after two seconds of another voice") << ": largest difference " << worst);
        CHECK (worst == 0.0);
    }
}

TEST_CASE ("Optional stages: real-time safe, independent of the block size, robust to bad input", "[processor][rt]")
{
    const int performance = GENERATE (0, 2, 3, 4);
    const auto ahead = GENERATE (LevelerLookahead::Off, LevelerLookahead::Ms300);
    auto p = base (performance);
    p.engine = (DetectorEngine) GENERATE (0, 1, 2);
    p.mode = DeessMode::IntelligentHybrid;
    p.leveler = p.whistle = true;
    p.levelerLookahead = ahead;
    p.stereo = StereoMode::AdaptiveLink;
    const auto in = phrase (3.0, kUneven, [] (double) { return 6100.0; });

    int latency = 0;
    const auto reference = run (in, p, latency, 512);
    for (const int block : { 1, 77, 2048 })
        REQUIRE ((run (in, p, latency, block) == reference));

    ZydaProcessor proc;
    proc.setParameters (p);
    proc.prepare (kRate, 512, 2);
    Signal left = in, right = in;
    left[30000] = std::numeric_limits<float>::quiet_NaN();
    right[40000] = std::numeric_limits<float>::infinity();
    zygote::test::ScopedAllocationCounter counter;
    for (int i = 0; i + 512 <= (int) left.size(); i += 512)
    {
        p.levelerTargetDb = -6.0 - (i / 512) % 8; // parameters move during playback
        p.whistleAmount = (double) ((i / 512) % 100);
        p.leveler = (i / 20480) % 3 != 1;
        p.whistle = (i / 20480) % 4 != 2;
        proc.setParameters (p);
        float* io[] = { left.data() + i, right.data() + i };
        proc.process (io, 2, 512);
    }
    REQUIRE (counter.allocations() == 0);
    for (const float v : left)
        REQUIRE (std::isfinite (v));
    for (const float v : right)
        REQUIRE (std::isfinite (v));
}

TEST_CASE ("Optional stages: every parameter at random while playing, both stages coming and going", "[processor][rt]")
{
    const double fs = GENERATE (44100.0, 96000.0);
    const auto left = phrase (20.0, kUneven, [] (double u) { return 4800.0 + 900.0 * u; });
    std::mt19937 rng (11);
    std::uniform_real_distribution<double> uniform (0.0, 1.0);
    ZydaParameters p;
    p.leveler = p.whistle = true;
    ZydaProcessor proc;
    proc.setParameters (p);
    proc.prepare (fs, 256, 2);
    const auto specs = parameterSpecs();
    double highest = 0.0;
    int changes = 0;
    std::array<std::array<float, 256>, 2> buffer {};
    zygote::test::ScopedAllocationCounter counter;
    for (std::size_t start = 0; start + 256 <= left.size(); start += 256)
    {
        for (int k = 0; k < 256; ++k)
        {
            buffer[0][(std::size_t) k] = left[start + (std::size_t) k];
            buffer[1][(std::size_t) k] = 0.6f * left[(start + (std::size_t) k + 37) % left.size()];
        }
        while (uniform (rng) < 0.5) // about one change per block, any parameter
        {
            const auto& s = specs[(std::size_t) (uniform (rng) * 0.9999 * (double) specs.size())];
            const double v = s.min + uniform (rng) * (s.max - s.min);
            setParameter (p, s.id, s.kind == ParamSpec::Kind::Float ? v : std::round (v));
            ++changes;
        }
        if (uniform (rng) < 0.2) // the switches would be off half of the time: give them more of it
            p.leveler = p.whistle = true;
        proc.setParameters (p);
        float* io[] = { buffer[0].data(), buffer[1].data() };
        proc.process (io, 2, 256);
        for (const auto& channel : buffer)
            for (const float v : channel)
                highest = std::isfinite (v) ? std::max (highest, (double) std::abs (v)) : 1.0e9;
    }
    const auto allocations = counter.allocations(); // before INFO, which allocates its text
    INFO (changes << " changes, highest sample " << highest);
    REQUIRE (allocations == 0);
    REQUIRE (changes > 2000);
    REQUIRE (highest < 60.0); // full scale, +24 dB of Output, +6 dB of Lift
}

TEST_CASE ("Meters: an event is shown while its sound leaves, whatever the latency", "[processor][meters]")
{
    constexpr double fs = 48000.0;
    constexpr int start = 72000, length = 7200, block = 64;
    // A voice-like tone, 150 ms of bright noise, the tone again.
    std::vector<float> in (start * 2 + length, 0.0f);
    std::mt19937 rng (5);
    std::normal_distribution<double> gauss;
    double hp = 0.0, last = 0.0;
    for (int i = 0; i < (int) in.size(); ++i)
    {
        double v = 0.0;
        for (int k = 1; k <= 12; ++k)
            v += 0.08 / k * std::sin (2.0 * 3.14159265358979 * 160.0 * k * i / fs);
        const double n = gauss (rng);
        hp = 0.7 * (hp + n - last);
        last = n;
        in[(std::size_t) i] = (float) (i >= start && i < start + length ? 0.06 * hp : v);
    }
    ZydaParameters p;
    const bool ahead = GENERATE (false, true);
    p.leveler = ahead;
    p.levelerLookahead = ahead ? LevelerLookahead::Ms300 : LevelerLookahead::Off;
    ZydaProcessor proc;
    proc.setParameters (p);
    proc.prepare (fs, block, 1);
    int shown = -1;
    for (int i = 0; i + block <= (int) in.size(); i += block)
    {
        std::vector<float> x (in.begin() + i, in.begin() + i + block);
        float* io[] = { x.data() };
        proc.process (io, 1, block);
        if (shown < 0 && proc.meters().eventActive)
            shown = i + block;
    }
    INFO ("latency " << proc.latencySamples() << ", shown at " << shown);
    REQUIRE (shown > 0);
    const double lateMs = (shown - (start + proc.latencySamples())) / 48.0;
    CHECK (lateMs > -3.0);
    CHECK (lateMs < 20.0);
}
