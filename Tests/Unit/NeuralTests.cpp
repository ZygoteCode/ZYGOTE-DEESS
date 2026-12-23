// ZNSE: the networks compute in the plug-in what they computed in training, and the mathematics around them holds.
#include "Engine/ZDCE/DynamicControl.h"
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
    CHECK (net.delay() == 158);
    CHECK (largestError (w, golden::kStudioLag, golden::kStudio) < 2.0e-3);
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
