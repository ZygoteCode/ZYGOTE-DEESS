// Analysis filterbank and acoustic descriptors (ZSCE inputs) against signals with known answers.
#include "DSP/Analysis/SpectralFeatures.h"
#include "DSP/Filtering/AnalysisFilterbank.h"

#include <catch2/catch_test_macros.hpp>
#include <catch2/generators/catch_generators.hpp>

#include <cmath>
#include <random>
#include <vector>

using namespace zygote::dsp;

namespace
{
SibilanceFeatures run (const std::vector<double>& x, double fs)
{
    FeatureExtractor fe;
    fe.prepare (fs);
    for (const double v : x)
        fe.process (v);
    return fe.current();
}

std::vector<double> sine (double fs, double hz, double seconds, double amp = 0.3)
{
    std::vector<double> x ((std::size_t) (seconds * fs));
    for (std::size_t i = 0; i < x.size(); ++i)
        x[i] = amp * std::sin (2.0 * kPi * hz * (double) i / fs);
    return x;
}

std::vector<double> white (double fs, double seconds, double amp, unsigned seed)
{
    std::mt19937 rng (seed);
    std::normal_distribution<double> n (0.0, amp);
    std::vector<double> x ((std::size_t) (seconds * fs));
    for (auto& v : x)
        v = n (rng);
    return x;
}
} // namespace

TEST_CASE ("Filterbank: third-octave bands, a sine lands in its own band", "[analysis]")
{
    const double fs = GENERATE (44100.0, 48000.0, 96000.0, 192000.0);
    AnalysisFilterbank bank;
    bank.prepare (fs);
    REQUIRE (bank.size() == 22);
    for (int b = 1; b < bank.size(); ++b)
        REQUIRE (bank.centreHz (b) > bank.centreHz (b - 1));

    for (const double f : { 250.0, 1000.0, 4000.0, 8000.0 })
    {
        AnalysisFilterbank fb;
        fb.prepare (fs);
        const auto x = sine (fs, f, 0.2);
        for (const double v : x)
            fb.process (v);
        int best = 0;
        for (int b = 1; b < fb.size(); ++b)
            if (fb.bandPower (b) > fb.bandPower (best))
                best = b;
        INFO ("fs " << fs << " f " << f);
        REQUIRE (std::abs (fb.centreHz (best) - f) < 1.0);
        // Unity gain at the centre: power of a sine of amplitude a is a^2 / 2.
        REQUIRE (std::abs (powerToDb (fb.bandPower (best)) - powerToDb (0.3 * 0.3 / 2.0)) < 0.6);
    }
}

TEST_CASE ("Features: a 6.3 kHz sine is a compact high-band peak, white noise is flat", "[analysis]")
{
    const double fs = 48000.0;
    const auto tone = run (sine (fs, 6300.0, 0.5), fs);
    REQUIRE (std::abs (tone.peakHz - 6300.0) < 400.0);
    REQUIRE (tone.flatness < 0.2);
    REQUIRE (tone.contrastDb > 30.0);
    REQUIRE (tone.hfRatioDb > 30.0);

    const auto noise = run (white (fs, 0.5, 0.1, 3), fs);
    REQUIRE (noise.flatness > 0.85);
    REQUIRE (noise.contrastDb < 8.0);
    // Flat PSD: band power grows with f, so the band-power centroid sits high (about 9 kHz in
    // theory; the warped high bands near fs/3 pull the measured value down to about 7 kHz).
    REQUIRE (noise.centroidHz > 6000.0);
    REQUIRE (noise.centroidHz < 11000.0);
}

TEST_CASE ("Features: zero-crossing rate and voicing", "[analysis]")
{
    const double fs = 48000.0;
    const auto tone = run (sine (fs, 1000.0, 0.3), fs);
    REQUIRE (std::abs (tone.zcrHz - 2000.0) < 100.0);

    // Harmonic 150 Hz tone (vowel-like): periodic; white noise: not.
    std::vector<double> vowel ((std::size_t) (0.4 * fs));
    for (std::size_t i = 0; i < vowel.size(); ++i)
    {
        double v = 0.0;
        for (int k = 1; k * 150.0 < 4000.0; ++k)
            v += std::sin (2.0 * kPi * 150.0 * k * (double) i / fs) / k;
        vowel[i] = 0.2 * v;
    }
    const auto voiced = run (vowel, fs);
    REQUIRE (voiced.periodicity > 0.85);
    REQUIRE (std::abs (voiced.f0Hz - 150.0) < 3.0);
    REQUIRE (voiced.hfRatioDb < -10.0);

    const auto noise = run (white (fs, 0.4, 0.1, 9), fs);
    REQUIRE (noise.periodicity < 0.5);
}

TEST_CASE ("Features are level independent where they should be", "[analysis]")
{
    const double fs = 48000.0;
    auto a = white (fs, 0.4, 0.1, 5);
    auto b = a;
    for (auto& v : b)
        v *= 0.01; // -40 dB
    const auto fa = run (a, fs), fb = run (b, fs);
    REQUIRE (std::abs (fa.centroidHz - fb.centroidHz) < 50.0);
    REQUIRE (std::abs (fa.flatness - fb.flatness) < 0.01);
    REQUIRE (std::abs (fa.hfRatioDb - fb.hfRatioDb) < 0.2);
    REQUIRE (std::abs ((fa.levelDb - fb.levelDb) - 40.0) < 0.2);
}
