#pragma once

#include "DSP/Core/MathUtils.h"
#include "DSP/Filtering/AnalysisFilterbank.h"

#include <array>
#include <cmath>

namespace zygote::dsp
{
/** Running mean with a prior and a limited memory, in dB. The first observations correct the prior quickly, later ones
    count as in an exponential average:

        c += w dt,   m += w dt / (min(c, memory) + prior weight) (x - m)

    With w dt the time an observation counts for, m is the posterior mean of a Gaussian level whose prior is worth
    `priorMs` of observations, and which forgets what is older than about `memoryMs` of them. */
struct BayesianMean
{
    double value = 0.0, seenMs = 0.0;

    void reset (double prior) noexcept
    {
        value = prior;
        seenMs = 0.0;
    }

    [[nodiscard]] static double step (double& seen, double weightMs, double priorMs, double memoryMs) noexcept
    {
        seen = std::min (seen + weightMs, 1.0e6);
        return weightMs / (std::min (seen, memoryMs) + priorMs);
    }

    void add (double x, double weightMs, double priorMs, double memoryMs) noexcept
    {
        value += step (seenMs, weightMs, priorMs, memoryMs) * (x - value);
    }
};

/** What the ZNSE networks hear (docs/mathematics/neural_formulation.md, section 2). Every millisecond:

      22 band levels    mean power of each band of the analysis filterbank over the millisecond, not smoothed, in dB
                        against the level of this voice
      10 memory levels  the same bands from 2 kHz up, averaged over the sibilant-like sounds heard so far: how the
                        sibilants of this voice usually look and how loud they are
      1  trust          how much of that memory is observation and how much is prior

    The level of the voice is an average of its own, from the bands alone (no pitch tracker): sounds dominated by the
    low band and close to the loudest level heard. Everything is in dB differences, so the input gain cancels out.
    Runs on the band signals the filterbank has already computed. No allocation, no latency beyond the millisecond. */
class NeuralFrontEnd
{
public:
    static constexpr int kBands = 22;
    static constexpr int kHigh = 10;                       // bands from 2 kHz
    static constexpr int kFirstHigh = kBands - kHigh;
    static constexpr int kLowEnd = 11;                     // low band: 125 Hz .. 1.25 kHz
    static constexpr int kInputs = kBands + kHigh + 1;
    static constexpr double kFrameSeconds = 0.001;
    static constexpr double kOffsetDb = 25.0, kScaleDb = 20.0; // input = (dB re voice + offset) / scale

    static constexpr double kVoicePriorDb = -25.0, kVoicePriorMs = 30.0, kVoiceMemoryMs = 1000.0;
    static constexpr double kSibilantPriorMs = 60.0, kSibilantMemoryMs = 250.0;
    /** Mean spectrum of the sibilants of the training voices, dB re the voice (extract_neural.py --prior). */
    static constexpr std::array<double, kHigh> kSibilantPrior { -33.0, -30.0, -27.0, -24.0, -22.0, -22.0, -23.0, -26.0, -31.0, -40.0 };

    void prepare (double sampleRate, const AnalysisFilterbank& bank) noexcept
    {
        hop = std::max (1, (int) std::lround (sampleRate * kFrameSeconds));
        available = std::min (kBands, bank.size());
        reset();
    }

    void reset() noexcept
    {
        sum.fill (0.0);
        count = 0;
        levels.fill (kFloorDb);
        loudest = kFloorDb;
        voice.reset (kVoicePriorDb);
        memory = kSibilantPrior;
        memoryMs = 0.0;
        inputs.fill (0.0f);
        highDb = kFloorDb;
    }

    /** After every AnalysisFilterbank::process(). True when a millisecond is complete and inputs() is new. */
    bool process (const AnalysisFilterbank& bank) noexcept
    {
        for (int b = 0; b < available; ++b)
        {
            const double y = bank.bandSignal (b);
            sum[(std::size_t) b] += y * y;
        }
        if (++count < hop)
            return false;
        finishFrame();
        return true;
    }

    [[nodiscard]] const std::array<float, kInputs>& inputVector() const noexcept { return inputs; }
    [[nodiscard]] double voiceDb() const noexcept { return voice.value; }
    /** Level of the last millisecond in band b, dB (absolute). */
    [[nodiscard]] double bandDb (int b) const noexcept { return levels[(std::size_t) b]; }
    /** Level of the last millisecond above 2 kHz, dB (absolute). */
    [[nodiscard]] double highBandDb() const noexcept { return highDb; }
    /** Usual level of the sibilants of this voice in high band k, dB re the voice. */
    [[nodiscard]] double memoryDb (int k) const noexcept { return memory[(std::size_t) k]; }
    [[nodiscard]] double trust() const noexcept { return memoryMs / (memoryMs + kSibilantPriorMs); }
    [[nodiscard]] int frameSamples() const noexcept { return hop; }

private:
    static double logistic (double x) noexcept { return 1.0 / (1.0 + std::exp (-x)); }

    void finishFrame() noexcept
    {
        double low = 0.0, high = 0.0, total = 0.0;
        for (int b = 0; b < available; ++b)
        {
            const double e = sum[(std::size_t) b] / count;
            total += e;
            if (b < kLowEnd)
                low += e;
            if (b >= kFirstHigh)
                high += e;
            levels[(std::size_t) b] = powerToDb (e);
        }
        for (int b = available; b < kBands; ++b) // rates below 38 kHz: bands that do not exist follow the last one, softer and softer
            levels[(std::size_t) b] = std::max (kFloorDb, levels[(std::size_t) (b - 1)] - 8.0);
        sum.fill (0.0);
        count = 0;

        const double lowDb = powerToDb (low), totalDb = powerToDb (total);
        highDb = powerToDb (high);
        loudest = std::max (totalDb, loudest - 0.004);
        if (totalDb > -80.0)
            voice.add (totalDb, logistic (0.5 * (lowDb - highDb - 3.0)) * logistic (0.5 * (totalDb - loudest + 12.0)), kVoicePriorMs, kVoiceMemoryMs);

        const double weight = totalDb > -80.0 ? logistic (0.5 * (highDb - lowDb - 3.0)) * logistic (0.5 * (highDb - voice.value + 22.0)) : 0.0;
        const double a = BayesianMean::step (memoryMs, weight, kSibilantPriorMs, kSibilantMemoryMs);
        for (int k = 0; k < kHigh; ++k)
        {
            double& m = memory[(std::size_t) k];
            m += a * (levels[(std::size_t) (kFirstHigh + k)] - voice.value - m);
        }

        for (int b = 0; b < kBands; ++b)
            inputs[(std::size_t) b] = scaled (levels[(std::size_t) b] - voice.value);
        for (int k = 0; k < kHigh; ++k)
            inputs[(std::size_t) (kBands + k)] = scaled (memory[(std::size_t) k]);
        inputs[kInputs - 1] = (float) trust();
    }

    static float scaled (double db) noexcept { return (float) std::clamp ((db + kOffsetDb) / kScaleDb, -3.0, 3.0); }

    int hop = 48, available = kBands, count = 0;
    std::array<double, kBands> sum {}, levels {};
    double loudest = kFloorDb, highDb = kFloorDb;
    BayesianMean voice;
    std::array<double, kHigh> memory = kSibilantPrior;
    double memoryMs = 0.0;
    std::array<float, kInputs> inputs {};
};

} // namespace zygote::dsp
