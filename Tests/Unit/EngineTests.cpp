// ZYDA components with analytic answers: guard, static curve, lookahead shaping, STFT
// reconstruction, dynamic filters.
#include "Engine/ZDCE/DynamicControl.h"
#include "Engine/ZIG/IntelligibilityGuard.h"
#include "Engine/ZLPE/GainShaper.h"
#include "Engine/ZSSE/DynamicFilters.h"
#include "Engine/ZSSE/SpectralEngine.h"

#include <catch2/catch_test_macros.hpp>
#include <catch2/generators/catch_generators.hpp>

#include <cmath>
#include <random>
#include <vector>

using namespace zygote::dsp;

TEST_CASE ("ZIG: closed form equals a brute-force minimisation of the cost", "[zig]")
{
    std::mt19937 rng (11);
    std::uniform_real_distribution<double> u (0.0, 1.0);
    for (int trial = 0; trial < 300; ++trial)
    {
        const double e = 20.0 * u (rng), eNat = 15.0 * u (rng) - 3.0;
        ConsonantVector c { u (rng), u (rng), u (rng), u (rng), 1.0 };
        IntelligibilityGuard::Weights w { 8.0 * u (rng), 4.0 * u (rng), 4.0 * u (rng), 4.0 * u (rng) };
        const auto r = IntelligibilityGuard::solve (e, eNat, c, w);
        // Brute force over a fine grid of G in [0, e].
        double best = 1.0e300, bestG = 0.0;
        for (int k = 0; k <= 20000; ++k)
        {
            const double g = e * k / 20000.0;
            const double over = std::max (0.0, g - std::max (0.0, eNat));
            const double j = (e - g) * (e - g) + w.natural * over * over
                             + (w.fricative * c.fric + w.transient * c.trans + w.harmonic * c.harm) * g * g;
            if (j < best)
            {
                best = j;
                bestG = g;
            }
        }
        INFO ("trial " << trial);
        REQUIRE (std::abs (r.reductionDb - bestG) < 2.0e-3 * std::max (1.0, e));
        REQUIRE (r.reductionDb <= e + 1.0e-12);
    }
}

TEST_CASE ("ZIG: no weights means no guard; the natural level saturates the reduction", "[zig]")
{
    const ConsonantVector none {};
    const auto free = IntelligibilityGuard::solve (12.0, 0.0, none, { 0.0, 0.0, 0.0, 0.0 });
    REQUIRE (std::abs (free.reductionDb - 12.0) < 1.0e-12);

    // Natural headroom 4 dB: asking 4, 12 or 24 dB gives at most a few dB beyond it with l_s = 8.
    const IntelligibilityGuard::Weights w { 8.0, 0.0, 0.0, 0.0 };
    REQUIRE (std::abs (IntelligibilityGuard::solve (4.0, 4.0, none, w).reductionDb - 4.0) < 1.0e-12);
    const double g12 = IntelligibilityGuard::solve (12.0, 4.0, none, w).reductionDb;
    const double g24 = IntelligibilityGuard::solve (24.0, 4.0, none, w).reductionDb;
    REQUIRE (g12 < 5.0);
    REQUIRE (g24 < 6.3);
    REQUIRE (g24 > g12);

    // A fricative-looking frame yields: Lambda = 1 halves the request below the natural level.
    const ConsonantVector fric { 0.0, 1.0, 0.0, 0.0, 1.0 };
    REQUIRE (std::abs (IntelligibilityGuard::solve (6.0, 20.0, fric, { 0.0, 1.0, 0.0, 0.0 }).reductionDb - 3.0) < 1.0e-12);
}

TEST_CASE ("Soft-knee static curve is continuous and has the right slopes", "[zdce]")
{
    REQUIRE (softKneeReduction (-10.0, 4.0, 6.0) == 0.0);
    REQUIRE (std::abs (softKneeReduction (10.0, 4.0, 6.0) - 7.5) < 1.0e-12);
    double prev = 0.0;
    for (double o = -6.0; o <= 6.0; o += 0.01)
    {
        const double g = softKneeReduction (o, 4.0, 6.0);
        REQUIRE (g >= prev - 1.0e-12);
        REQUIRE (std::abs (g - prev) < 0.02);
        prev = g;
    }
    REQUIRE (softKneeReduction (5.0, 1.0, 6.0) == 0.0); // ratio 1: no reduction
}

TEST_CASE ("ZLPE: a lookahead demand is reached exactly when the event reaches the output", "[zlpe]")
{
    const double fs = 48000.0;
    const int lookahead = GENERATE (0, 48, 240, 960);
    const int ramp = lookahead / 2;
    GainShaper shaper;
    shaper.prepare (fs, 2000, 100);
    shaper.configure (lookahead, ramp, 0, 0.0, 0.05);
    const int onset = 1000;
    std::vector<double> out (3000);
    for (int n = 0; n < 3000; ++n)
        out[(std::size_t) n] = shaper.process (n >= onset ? 10.0 : 0.0, 1.0);
    INFO ("lookahead " << lookahead);
    // Full value exactly at onset + lookahead, nothing before onset + lookahead - ramp.
    REQUIRE (std::abs (out[(std::size_t) (onset + lookahead)] - 10.0) < 1.0e-9);
    REQUIRE (out[(std::size_t) (onset + lookahead - ramp - 1)] < 1.0e-9);
    if (ramp > 1)
        REQUIRE (out[(std::size_t) (onset + lookahead - ramp / 2)] > 3.0);
}

TEST_CASE ("ZLPE: confidence reached later in the event counts from its first sample (event anticipation)", "[zlpe]")
{
    const double fs = 48000.0;
    const int lookahead = 480, ramp = 48, onset = 2000;
    GainShaper shaper;
    shaper.prepare (fs, 2000, 100);
    shaper.configure (lookahead, ramp, 0, 0.001, 0.05);
    std::vector<double> out (4000);
    for (int n = 0; n < 4000; ++n)
    {
        const double level = n >= onset ? 10.0 : 0.0;
        // Confidence of a sibilant: low at the onset, full after 300 samples (6 ms) of evidence.
        const double conf = n < onset ? 0.0 : (n < onset + 300 ? 0.35 : 1.0);
        out[(std::size_t) n] = shaper.process (level, conf);
    }
    // The onset sample reaches the output at onset + lookahead with the full reduction.
    REQUIRE (std::abs (out[(std::size_t) (onset + lookahead)] - 10.0) < 1.0e-9);
    // Without lookahead the same event starts at 35 % of the reduction.
    GainShaper causal;
    causal.prepare (fs, 2000, 100);
    causal.configure (0, 0, 0, 0.0, 0.05);
    double atOnset = 0.0;
    for (int n = 0; n <= onset; ++n)
        atOnset = causal.process (n >= onset ? 10.0 : 0.0, n < onset ? 0.0 : 0.35);
    REQUIRE (std::abs (atOnset - 3.5) < 1.0e-9);
}

TEST_CASE ("ZSSE: STFT path reconstructs the input delayed by exactly N samples", "[zsse][stft]")
{
    const double fs = 48000.0;
    const int n = GENERATE (512, 1024, 2048);
    SpectralEngine engine;
    engine.prepare (fs, n);
    REQUIRE (engine.latencySamples() == n);
    SpectralEngine::Mask mask; // no bands: every bin gain 1
    std::mt19937 rng (3);
    std::normal_distribution<double> g (0.0, 0.3);
    std::vector<double> x (20000), y (20000);
    for (std::size_t i = 0; i < x.size(); ++i)
    {
        x[i] = g (rng);
        y[i] = engine.process (x[i], mask);
    }
    double err = 0.0, ref = 0.0;
    for (std::size_t i = (std::size_t) (2 * n); i < x.size(); ++i)
    {
        const double d = y[i] - x[i - (std::size_t) n];
        err += d * d;
        ref += x[i - (std::size_t) n] * x[i - (std::size_t) n];
    }
    REQUIRE (10.0 * std::log10 (err / ref) < -200.0);
}

TEST_CASE ("ZSSE: STFT band mask attenuates its band and leaves the rest", "[zsse][stft]")
{
    const double fs = 48000.0;
    SpectralEngine engine;
    engine.prepare (fs, 512);
    SpectralEngine::Mask mask;
    mask.bands[0] = { 0.25, 8000.0, 1.0 }; // -12 dB at 8 kHz, 1 octave wide
    mask.numBands = 1;
    mask.harmonicProtection = 0.0;
    mask.floorGain = 0.0;
    auto gainAt = [&] (double hz)
    {
        engine.reset();
        double in = 0.0, out = 0.0;
        for (int i = 0; i < 24000; ++i)
        {
            const double x = 0.3 * std::sin (2.0 * kPi * hz * i / fs);
            const double y = engine.process (x, mask);
            if (i > 4000)
            {
                in += x * x;
                out += y * y;
            }
        }
        return 10.0 * std::log10 (out / in);
    };
    REQUIRE (std::abs (gainAt (8000.0) + 12.0) < 1.0);
    REQUIRE (std::abs (gainAt (1000.0)) < 0.1);
    REQUIRE (std::abs (gainAt (20000.0)) < 0.1);
}

TEST_CASE ("ZSSE: the dynamic split is a monotonic shelf: no boost anywhere", "[zsse]")
{
    const double fs = 48000.0;
    for (const double gain : { 0.5, 0.1 })
    {
        double maxDb = -100.0, hiDb = 0.0;
        for (const double hz : { 500.0, 1500.0, 2500.0, 3250.0, 3650.0, 4500.0, 8000.0, 16000.0 })
        {
            DynamicSplit split;
            split.prepare (fs);
            split.setFrequency (3250.0);
            double in = 0.0, out = 0.0;
            for (int i = 0; i < 48000; ++i)
            {
                const double x = 0.3 * std::sin (2.0 * kPi * hz * i / fs);
                const double y = split.process (x, gain);
                if (i > 9600)
                {
                    in += x * x;
                    out += y * y;
                }
            }
            const double db = 10.0 * std::log10 (out / in);
            maxDb = std::max (maxDb, db);
            if (hz == 16000.0)
                hiDb = db;
        }
        INFO ("gain " << gain);
        REQUIRE (maxDb < 0.05);                                          // never boosts
        REQUIRE (std::abs (hiDb - 20.0 * std::log10 (gain)) < 0.5);       // full depth up high
    }
}

TEST_CASE ("ZSSE: dynamic cut and split are bit-exact at unity gain and exact at the centre", "[zsse]")
{
    const double fs = 48000.0;
    DynamicBandCut cut;
    cut.prepare (fs);
    cut.setBand (6000.0, 1.5);
    DynamicSplit split;
    split.prepare (fs);
    split.setFrequency (4000.0);
    std::mt19937 rng (5);
    std::normal_distribution<double> g (0.0, 0.3);
    for (int i = 0; i < 5000; ++i)
    {
        const double x = g (rng);
        REQUIRE (cut.process (x, 1.0) == x);
        REQUIRE (split.process (x, 1.0) == x);
    }
    // Depth at the centre: gain 0.5 -> -6.02 dB.
    cut.reset();
    double in = 0.0, out = 0.0;
    for (int i = 0; i < 48000; ++i)
    {
        const double x = 0.3 * std::sin (2.0 * kPi * 6000.0 * i / fs);
        const double y = cut.process (x, 0.5);
        if (i > 4800)
        {
            in += x * x;
            out += y * y;
        }
    }
    REQUIRE (std::abs (10.0 * std::log10 (out / in) - 20.0 * std::log10 (0.5)) < 0.05);
}
