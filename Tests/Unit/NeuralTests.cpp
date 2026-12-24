// ZNSE: the networks compute in the plug-in what they computed in training, and the mathematics around them holds.
#include "Engine/ZDCE/DynamicControl.h"
#include "Engine/ZLPE/GainShaper.h"
#include "Engine/ZNSE/Models/NeuralModels.h"
#include "Engine/ZNSE/NeuralEstimator.h"
#include "Support/AllocationCounter.h"
#include "Unit/NeuralGolden.h"

#include <catch2/catch_approx.hpp>
#include <catch2/catch_test_macros.hpp>

#include <random>
#include <vector>

using namespace zygote::dsp;

namespace
{
/** The input of zn/export.py: a 32-bit linear congruential generator behind slow averages. */
struct PseudoInput
{
    std::uint32_t v = 1;
    std::array<double, NeuralFrontEnd::kInputs> state {};
    std::array<float, NeuralFrontEnd::kInputs> next() noexcept
    {
        std::array<float, NeuralFrontEnd::kInputs> out {};
        for (std::size_t i = 0; i < state.size(); ++i)
        {
            v = 1664525u * v + 1013904223u;
            state[i] += 0.2 * ((double) (v >> 8) / 8388608.0 - 1.0 - state[i]);
            out[i] = (float) (2.0 * state[i]);
        }
        return out;
    }
};

double largestError (const TemporalWeights& w, int lag, const double (&expected)[3][28])
{
    TemporalNet net;
    net.prepare (w);
    PseudoInput input;
    double worst = 0.0;
    int row = 0;
    for (int t = 0; t < golden::kFrames; ++t)
    {
        const auto x = input.next();
        net.advance (x.data());
        if (t == 300 || t == 511 || t == 639)
        {
            std::array<float, 32> o {};
            net.read (lag, o.data());
            for (int i = 0; i < 28; ++i)
                worst = std::max (worst, std::abs (o[(std::size_t) i] - expected[row][i]));
            ++row;
        }
    }
    return worst;
}
} // namespace

TEST_CASE ("ZNSE: the live network gives the numbers it gave in training", "[neural]")
{
    const auto& w = models::liveWeights();
    REQUIRE (w.valid);
    REQUIRE (w.inputs == NeuralFrontEnd::kInputs);
    REQUIRE (w.outputs == 28);
    CHECK (largestError (w, golden::kLiveLag, golden::kLive) < 2.0e-3);
}

TEST_CASE ("ZNSE: the studio network gives the numbers it gave in training", "[neural]")
{
    const auto& w = models::studioWeights();
    REQUIRE (w.valid);
    REQUIRE (w.inputs == NeuralFrontEnd::kInputs);
    TemporalNet net;
    net.prepare (w);
    CHECK (net.delay() == w.delay());
    CHECK (largestError (w, golden::kStudioLag, golden::kStudio) < 2.0e-3);
}

TEST_CASE ("ZNSE: a second stack at a lower rate, causal and centred, computes as in training", "[neural]")
{
    TemporalWeights causal, centred;
    REQUIRE (causal.read (golden::kCausalNet, std::size (golden::kCausalNet)));
    REQUIRE (centred.read (golden::kCentredNet, std::size (golden::kCentredNet)));
    CHECK (causal.slowRate == 4);
    TemporalNet net;
    net.prepare (causal);
    CHECK (net.delay() == golden::kCausalDelay);
    net.prepare (centred);
    CHECK (net.delay() == golden::kCentredDelay);
    CHECK (largestError (causal, golden::kCausalLag, golden::kCausal) < 2.0e-5);
    CHECK (largestError (centred, golden::kCentredLag, golden::kCentred) < 2.0e-5);
}

TEST_CASE ("ZNSE: damaged weights are refused", "[neural]")
{
    TemporalWeights w;
    std::vector<std::uint32_t> data (models::kLiveNet, models::kLiveNet + models::kLiveNetWords);
    REQUIRE (w.read (data.data(), data.size()));
    CHECK_FALSE (w.read (data.data(), data.size() - 1));
    CHECK_FALSE (w.read (data.data(), 5));
    data[2] = 0x7fffffff;
    CHECK_FALSE (w.read (data.data(), data.size()));
    data[0] = 0;
    CHECK_FALSE (w.read (data.data(), data.size()));
    CHECK_FALSE (w.read (nullptr, 0));
}

TEST_CASE ("ZNSE: expected excess of a logistic level equals its integral, and a knee is an uncertainty", "[neural]")
{
    // E[max(0, L - T)] = integral over u > T of P(L > u).
    for (const double s : { 0.4, 1.5, 4.0 })
        for (const double over : { -12.0, -3.0, 0.0, 2.0, 9.0 })
        {
            double sum = 0.0;
            constexpr double du = 0.001;
            for (double u = 0.5 * du; u < 120.0; u += du)
                sum += du / (1.0 + std::exp ((u - over) / s));
            CHECK (expectedExcess (over, s, 0.0) == Catch::Approx (sum).margin (1.0e-4));
        }
    CHECK (expectedExcess (5.0, 0.0, 0.0) == 5.0);
    CHECK (expectedExcess (-5.0, 0.0, 0.0) == 0.0);
    // The quadratic knee of width K against the logistic one of the same variance: never more than 4 % of K apart.
    for (double o = -10.0; o <= 10.0; o += 0.25)
    {
        const double k = 6.0, t = o + 0.5 * k;
        const double quadratic = std::abs (2.0 * o) <= k ? t * t / (2.0 * k) : std::max (0.0, o);
        CHECK (std::abs (expectedExcess (o, 0.0, k) - quadratic) < 0.04 * k);
    }
    // More doubt never asks for less, a higher level never either.
    CHECK (expectedExcess (0.0, 3.0, 0.0) > expectedExcess (0.0, 1.0, 0.0));
    CHECK (expectedExcess (2.0, 1.0, 6.0) > expectedExcess (1.0, 1.0, 6.0));
}

TEST_CASE ("ZNSE: the share of the reduction is the cheapest answer to a doubtful sibilant", "[neural]")
{
    for (const double p : { 0.03, 0.2, 0.5, 0.8, 0.97 })
        for (const double ratio : { 0.4, 1.0, 3.0 }) // cost of leaving a sibilant against the cost of dulling something else
        {
            SibilanceEstimate e;
            e.logit = std::log (p / (1.0 - p));
            const double g = 6.0;
            double best = 1.0e30, at = 0.0;
            for (double x = 0.0; x <= g; x += 0.001)
            {
                const double cost = p * ratio * std::pow (g - x, SibilanceEstimate::kCostExponent) + (1.0 - p) * std::pow (x, SibilanceEstimate::kCostExponent);
                if (cost < best)
                {
                    best = cost;
                    at = x;
                }
            }
            CHECK (g * e.presence (std::log (ratio)) == Catch::Approx (at).margin (0.003));
        }
}

TEST_CASE ("ZNSE: a sibilant over other sounds takes with it only its own share", "[neural]")
{
    CHECK (sharedReduction (6.0, 1.0) == 6.0);
    CHECK (sharedReduction (6.0, 0.0) == Catch::Approx (0.0).margin (1.0e-9));
    CHECK (sharedReduction (0.0, 0.5) == 0.0);
    // Half the power is the sibilant's and has to lose 6 dB: the sum must end at 0.5 * 0.2512 + 0.5.
    CHECK (std::pow (10.0, -0.1 * sharedReduction (6.0, 0.5)) == Catch::Approx (0.5 * std::pow (10.0, -0.6) + 0.5));
    for (double share = 0.0; share < 0.95; share += 0.1)
        CHECK (sharedReduction (8.0, share + 0.05) > sharedReduction (8.0, share));
}

TEST_CASE ("ZNSE: the front end does not hear the input gain, and nothing allocates while it runs", "[neural]")
{
    constexpr double fs = 48000.0;
    std::mt19937 rng (3);
    std::normal_distribution<double> noise (0.0, 1.0);
    std::vector<double> x (96000);
    for (std::size_t i = 0; i < x.size(); ++i)
    {
        const double t = (double) i / fs;
        const bool hiss = std::fmod (t, 0.5) > 0.35;
        x[i] = hiss ? 0.03 * noise (rng) : 0.1 * std::sin (2.0 * kPi * 160.0 * t) + 0.05 * std::sin (2.0 * kPi * 480.0 * t) + 0.001 * noise (rng);
    }
    const auto run = [&] (double gain, bool count)
    {
        AnalysisFilterbank bank;
        bank.prepare (fs);
        NeuralEstimator e;
        e.prepare (fs, bank, models::liveWeights());
        std::vector<double> out;
        out.reserve (4000);
        std::size_t allocations = 0;
        {
            zygote::test::ScopedAllocationCounter counter;
            for (const double v : x)
            {
                bank.process (gain * v);
                if (e.process (bank))
                    out.push_back (e.now().logit);
            }
            allocations = counter.allocations();
        }
        if (count)
            CHECK (allocations == 0);
        return out;
    };
    const auto a = run (1.0, true), b = run (0.05, false);
    REQUIRE (a.size() == 2000);
    double worst = 0.0;
    for (std::size_t i = 1000; i < a.size(); ++i)
        worst = std::max (worst, std::abs (a[i] - b[i]));
    CHECK (worst < 0.6);
}

TEST_CASE ("ZNSE: an abrupt attack out of quiet raises a doubt that fades, a sibilant after a vowel does not", "[neural]")
{
    const auto play = [] (double beforeDb, double riseMs, int lag, double floorDb = -60.0)
    {
        AttackDetector d;
        d.reset();
        std::vector<double> doubt;
        for (int t = 0; t < 300; ++t)
        {
            const double noise = t < 100 ? floorDb : -8.0 - 30.0 * std::max (0.0, 1.0 - (t - 100 + 1) / riseMs);
            const double body = t < 100 ? beforeDb : -60.0;
            const double high = dbToPower (noise);
            d.process (high + dbToPower (body), high, 1.0);
            doubt.push_back (d.doubt (lag));
        }
        return doubt;
    };
    const auto burst = play (-50.0, 1.0, 0);
    CHECK (burst[99] == 0.0);
    CHECK (burst[100] > 0.95);
    CHECK (burst[130] == Catch::Approx (burst[100] * std::exp (-1.0)).epsilon (0.02));
    CHECK (burst[195] == 0.0);
    // Nothing is held against the sound before the attack, which is still on its way out with a long lookahead.
    const auto late = play (-50.0, 1.0, 13);
    CHECK (late[105] == 0.0);
    CHECK (late[112] > 0.5);
    for (const double v : play (-3.0, 1.0, 0)) // straight after a vowel
        CHECK (v < 0.05);
    for (const double v : play (-50.0, 40.0, 0)) // out of quiet, but growing the way a sibilant grows
        CHECK (v < 0.35);
    for (const double v : play (-120.0, 1.0, 0, -120.0)) // out of nothing at all: the sound was cut there
        CHECK (v == 0.0);
}

TEST_CASE ("ZNSE: an aligned reduction is complete on its sample and ends with the sibilant", "[neural][zlpe]")
{
    constexpr double fs = 48000.0;
    GainShaper s;
    s.prepare (fs, 2000, 2000);
    s.configure (240, 48, 0, 0.001, 0.040);
    std::vector<double> g;
    for (int i = 0; i < 4000; ++i)
        g.push_back (s.processAligned (i >= 1000 && i < 2000 ? 6.0 : 0.0, i >= 2000 || i < 1000));
    CHECK (g[999] == 0.0);
    CHECK (g[1048] == Catch::Approx (6.0));            // the ramp: 48 samples, then all of it
    CHECK (g[1024] == Catch::Approx (3.0).margin (0.2));
    CHECK (g[2047] == Catch::Approx (6.0).margin (0.15)); // to its last sample
    CHECK (g[2096 + 96] < 0.1);                         // and gone 2 ms after the ramp
    // Inside a sibilant a falling request follows the user's release.
    s.reset();
    double v = 0.0;
    for (int i = 0; i < 4000; ++i)
        v = s.processAligned (i < 2000 ? 6.0 : 3.0, false);
    CHECK (v > 3.5);
}

TEST_CASE ("ZNSE: the voice is measured as mean power", "[neural]")
{
    constexpr double fs = 48000.0;
    AnalysisFilterbank bank;
    bank.prepare (fs);
    NeuralFrontEnd front;
    front.prepare (fs, bank);
    // A voice that alternates between two levels 10 dB apart: the mean power lies near the louder one.
    double phase = 0.0;
    for (int i = 0; i < 48000 * 6; ++i)
    {
        phase += 2.0 * kPi * 500.0 / fs;
        const double a = (i / 9600) % 2 == 0 ? 0.1 : 0.1 * std::pow (10.0, -0.5);
        bank.process (a * std::sin (phase));
        front.process (bank);
    }
    const double mean = 10.0 * std::log10 (0.5 * 0.01 * 0.55);
    CHECK (front.voicePowerDb() == Catch::Approx (mean + 0.9).margin (0.4)); // + 0.9: the skirts of the bands beside the tone
}

TEST_CASE ("ZNSE: the networks hear the same noise at every sample rate as at the one they learned at", "[neural]")
{
    // Noise of one spectral density: its variance grows with the rate, what a band of the ear gets of it does not.
    const auto levels = [] (double fs)
    {
        std::mt19937 rng (11);
        std::normal_distribution<double> noise (0.0, 0.01 * std::sqrt (fs / 48000.0));
        AnalysisFilterbank bank;
        bank.prepare (fs);
        NeuralFrontEnd front;
        front.prepare (fs, bank);
        std::array<double, NeuralFrontEnd::kHigh> power {};
        int frames = 0;
        for (int i = 0; i < (int) (3.0 * fs); ++i)
        {
            bank.process (noise (rng));
            if (! front.process (bank))
                continue;
            ++frames;
            for (int k = 0; k < NeuralFrontEnd::kHigh; ++k)
                power[(std::size_t) k] += dbToPower (front.bandDb (NeuralFrontEnd::kFirstHigh + k));
        }
        for (double& v : power)
            v = powerToDb (v / frames);
        return power;
    };
    const auto learned = levels (48000.0);
    for (const double fs : { 44100.0, 88200.0, 96000.0, 176400.0, 192000.0 })
    {
        const auto heard = levels (fs);
        for (std::size_t k = 0; k < heard.size(); ++k)
        {
            INFO ("rate " << fs << ", band " << k << " of the high ones");
            CHECK (heard[k] == Catch::Approx (learned[k]).margin (0.35));
        }
    }
}

TEST_CASE ("ZNSE: a long pause does not move the level of the voice", "[neural]")
{
    constexpr double fs = 48000.0;
    AnalysisFilterbank bank;
    bank.prepare (fs);
    NeuralFrontEnd front;
    front.prepare (fs, bank);
    double phase = 0.0, before = 0.0;
    const auto play = [&] (double seconds, double amplitude)
    {
        for (int i = 0; i < (int) (seconds * fs); ++i)
        {
            phase += 2.0 * kPi * 500.0 / fs;
            const double a = (i / 9600) % 2 == 0 ? amplitude : amplitude * std::pow (10.0, -0.5);
            bank.process (a * std::sin (phase));
            front.process (bank);
        }
    };
    play (4.0, 0.1);
    before = front.voicePowerDb();
    play (30.0, 0.0);
    CHECK (front.voicePowerDb() == Catch::Approx (before).margin (0.3));
    // And another voice is learnt soon after it.
    play (1.0, 0.04);
    CHECK (front.voicePowerDb() == Catch::Approx (before - 8.0).margin (1.5));
}

TEST_CASE ("ZNSE: the noise of the room is not taken for the voice", "[neural]")
{
    constexpr double fs = 48000.0;
    AnalysisFilterbank bank;
    bank.prepare (fs);
    NeuralFrontEnd front;
    front.prepare (fs, bank);
    std::mt19937 rng (11);
    std::normal_distribution<double> gauss (0.0, 1.0);
    double phase = 0.0, low = 0.0;
    // A voice: a tone whose syllables are 10 dB apart. The room: noise that falls with the frequency.
    const auto play = [&] (double seconds, double voice, double room)
    {
        for (int i = 0; i < (int) (seconds * fs); ++i)
        {
            phase += 2.0 * kPi * 500.0 / fs;
            const double a = (i / 9600) % 2 == 0 ? voice : voice * std::pow (10.0, -0.5);
            low += 0.05 * (gauss (rng) - low); // about 700 Hz, -16 dB
            bank.process (a * std::sin (phase) + room * 6.3 * low);
            front.process (bank);
        }
    };
    const double prior = front.voiceDb();
    play (3.0, 0.0, 0.001); // -60 dBFS before anybody speaks
    CHECK (front.voiceDb() == Catch::Approx (prior).margin (2.0));
    play (4.0, 0.1, 0.001);
    const double mean = front.voiceDb(), power = front.voicePowerDb();
    CHECK (power == Catch::Approx (-24.0).margin (3.0));
    play (30.0, 0.0, 0.002); // a break of half a minute, and the room 6 dB louder than before
    CHECK (front.voiceDb() == Catch::Approx (mean).margin (1.0));
    CHECK (front.voicePowerDb() == Catch::Approx (power).margin (1.0));
    // The same voice 12 dB softer is learnt within some seconds.
    play (6.0, 0.025, 0.001);
    CHECK (front.voicePowerDb() == Catch::Approx (power - 12.0).margin (1.5));
    // And one recorded 46 dB too soft, when no other was heard before.
    front.reset();
    bank.reset();
    play (6.0, 0.0005, 0.0);
    CHECK (front.voicePowerDb() == Catch::Approx (power - 46.0).margin (3.0));
}
