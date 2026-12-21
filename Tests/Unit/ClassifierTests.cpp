// ZSCE classifier: parity with the offline fit, and the errors that the training on real voices fixed.
#include "Engine/ZSCE/SibilanceClassifier.h"
#include "Unit/ClassifierGolden.h"

#include <catch2/catch_test_macros.hpp>
#include <catch2/matchers/catch_matchers_floating_point.hpp>

#include <cmath>
#include <random>

using namespace zygote::dsp;
using Catch::Matchers::WithinAbs;

namespace
{
/** Descriptors in the order of ClassifierGolden.h; the averages are given already transformed. */
SibilanceFeatures features (const double (&r)[28])
{
    SibilanceFeatures f;
    f.hfRatioDb = r[0];
    f.centroidHz = r[1];
    f.spreadHz = r[2];
    f.skewness = r[3];
    f.kurtosis = r[4];
    f.flatness = r[5];
    f.peakHz = r[6];
    f.contrastDb = r[7];
    f.sRatioDb = r[8];
    f.zcrHz = r[9];
    f.periodicity = r[10];
    f.onsetDb = r[11];
    f.relHfDb = r[12];
    f.snrHfDb = r[13];
    f.runMs = r[14];
    f.preRunDb = r[15];
    for (std::size_t i = 0; i < 6; ++i)
    {
        f.average8ms[i] = r[16 + i];
        f.average30ms[i] = r[22 + i];
    }
    return f;
}

/** The same descriptors held for a while: averages equal to the instantaneous values. */
SibilanceFeatures steady (SibilanceFeatures f)
{
    f.average8ms = { f.hfRatioDb, f.contrastDb, f.periodicity, f.relHfDb, f.flatness, std::log10 (1.0 + f.zcrHz) };
    f.average30ms = f.average8ms;
    return f;
}
} // namespace

TEST_CASE ("Classifier: the engine computes the probabilities of the offline fit", "[classifier]")
{
    for (const auto& g : zygote::test::kClassifierGolden)
    {
        const auto p = SibilanceClassifier::learned (features (g.raw));
        double sum = 0.0;
        for (std::size_t c = 0; c < p.size(); ++c)
        {
            REQUIRE_THAT (p[c], WithinAbs (g.probability[c], 1.0e-4));
            sum += p[c];
        }
        REQUIRE_THAT (sum, WithinAbs (1.0, 1.0e-12));
    }
}

TEST_CASE ("Classifier: a loud sung vowel with a strong 3 kHz resonance is not a sibilant", "[classifier]")
{
    // The typical false alarm of v0.1.0 on real singing (belted and loud vowels): bright, compact,
    // as loud as an /s/ in the high band, but periodic and harmonic. v0.1.0 gave P(sibilant) = 0.81.
    SibilanceFeatures f;
    f.hfRatioDb = -3.0;
    f.centroidHz = 2700.0;
    f.spreadHz = 900.0;
    f.skewness = 1.0;
    f.kurtosis = 5.0;
    f.flatness = 0.03;
    f.peakHz = 3000.0;
    f.contrastDb = 20.0;
    f.sRatioDb = -16.0;
    f.zcrHz = 3300.0;
    f.periodicity = 0.99;
    f.onsetDb = 0.4;
    f.relHfDb = -3.0;
    f.snrHfDb = 47.0;
    f.runMs = 60.0;
    f.preRunDb = 0.0;
    const auto p = SibilanceClassifier::learned (steady (f));
    REQUIRE (p[kClassSibilant] < 0.1);
    REQUIRE (p[kClassVoiced] > 0.8);
}

TEST_CASE ("Features: the 8 ms and 30 ms averages remember the recent past", "[analysis]")
{
    constexpr double fs = 48000.0;
    FeatureExtractor fe;
    fe.prepare (fs);
    std::mt19937 rng (5);
    std::normal_distribution<double> noise (0.0, 0.1);
    const auto low = [] (int i) { return 0.3 * std::sin (2.0 * kPi * 200.0 * i / fs); };

    int i = 0;
    for (; i < (int) (0.5 * fs); ++i)
        fe.process (low (i) + 1.0e-4 * noise (rng));
    const auto before = fe.current();
    REQUIRE_THAT (before.average30ms[0], WithinAbs (std::clamp (before.hfRatioDb, -60.0, 40.0), 1.0)); // steady: all agree
    REQUIRE_THAT (before.average8ms[0], WithinAbs (before.average30ms[0], 1.0));

    // From a low tone to white noise: the high-band ratio jumps, the averages follow at their own pace.
    for (const int end = i + (int) (0.012 * fs); i < end; ++i)
        fe.process (noise (rng));
    const auto after = fe.current();
    REQUIRE (after.hfRatioDb > before.hfRatioDb + 20.0);
    REQUIRE (after.average8ms[0] < after.hfRatioDb);
    REQUIRE (after.average30ms[0] < after.average8ms[0]);
    REQUIRE (after.average30ms[0] > before.average30ms[0]);

    for (const int end = i + (int) (0.3 * fs); i < end; ++i)
        fe.process (noise (rng));
    REQUIRE_THAT (fe.current().average30ms[0], WithinAbs (fe.current().hfRatioDb, 4.0));
}
