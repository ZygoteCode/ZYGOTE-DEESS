#pragma once

#include "DSP/Core/MathUtils.h"
#include "DSP/Filtering/AnalysisFilterbank.h"
#include "Engine/ZNSE/NeuralFrontEnd.h"
#include "Engine/ZNSE/TemporalNet.h"

#include <array>
#include <cmath>

namespace zygote::dsp
{
/** What a ZNSE network says about one instant (docs/mathematics/neural_formulation.md, section 3). Levels are absolute (dB). */
struct SibilanceEstimate
{
    static constexpr int kBands = NeuralFrontEnd::kHigh; // third octaves from 2 to 16 kHz
    static constexpr int kKinds = 5;                     // soft fricative, voice, stop burst, breath, silence

    double logit = -8.0;                     // of the probability that a sibilant sounds
    double levelDb = kFloorDb;               // level above 2 kHz of the whole sibilant the instant belongs to: a logistic
    double scaleDb = 2.0;                    //   distribution with this centre and this scale
    std::array<double, kBands> bandDb {};    // its mean spectrum
    std::array<double, kKinds> kind {};      // what sounds if it is not a sibilant (probabilities, sum 1)
    std::array<double, kBands> share {};     // how much of the power of each band is the sibilant's

    [[nodiscard]] double probability (double shift = 0.0) const noexcept { return 1.0 / (1.0 + std::exp (-(logit + shift))); }

    /** Share of the full reduction to apply when a sibilant is only probable. If an error of e dB costs |e|^q, the best
        answer to "g dB with probability p, else 0" is g / (1 + ((1 - p) / p)^(1 / (q - 1))): the logit divided by q - 1.
        q = 1.5 (an error twice as large counts 2.8 times) is better than the mean square on every measure: less taken from
        what is not a sibilant, more from its first milliseconds. shift: the logarithm of the cost ratio (Sensitivity). */
    static constexpr double kCostExponent = 1.5;
    [[nodiscard]] double presence (double shift = 0.0) const noexcept { return 1.0 / (1.0 + std::exp (-(logit + shift) / (kCostExponent - 1.0))); }
};

/** E[max(0, L - T)] for a level L with a logistic distribution (centre, scale): the reduction that a threshold T asks for
    when the level is known only so well,

        s ln (1 + exp ((centre - T) / s)).

    A soft knee is the same thing: the quadratic knee of width K is E[max(0, L + U - T)] with U uniform over K dB, whose
    variance K^2 / 12 a logistic distribution has at the scale K / (2 pi). Independent uncertainties add their variances, so
    the knee of the user and the doubt of the network become one scale. */
[[nodiscard]] inline double expectedExcess (double overDb, double scaleDb, double kneeDb) noexcept
{
    const double k = kneeDb / (2.0 * kPi);
    const double s = std::sqrt (scaleDb * scaleDb + k * k);
    if (s < 1.0e-6)
        return std::max (0.0, overDb);
    const double z = overDb / s;
    return z > 30.0 ? overDb : s * std::log1p (std::exp (z));
}

/** Reads the head `lag` of a network; voiceDb: the level of the voice its input was compared with at that instant. */
inline void interpret (TemporalNet& net, int lag, double voiceDb, SibilanceEstimate& e) noexcept
{
    std::array<float, 32> o {};
    net.read (lag, o.data());
    e.logit = std::clamp ((double) o[0], -16.0, 16.0);
    e.levelDb = 10.0 * o[1] - 10.0 + voiceDb;
    e.scaleDb = 0.35 + 3.0 * std::log1p (std::exp (std::min ((double) o[2], 30.0)));
    double total = 0.0;
    for (int b = 0; b < SibilanceEstimate::kBands; ++b)
    {
        e.bandDb[(std::size_t) b] = 20.0 * o[(std::size_t) (3 + b)] - 25.0 + voiceDb;
        total += dbToPower (e.bandDb[(std::size_t) b]);
        e.share[(std::size_t) b] = 1.0 / (1.0 + std::exp (-(double) o[(std::size_t) (18 + b)]));
    }
    // One level, one spectrum: the bands are moved so that together they have the level.
    const double shift = e.levelDb - powerToDb (total);
    for (auto& v : e.bandDb)
        v += shift;
    double top = -1.0e30, sum = 0.0;
    for (int k = 0; k < SibilanceEstimate::kKinds; ++k)
        top = std::max (top, (double) o[(std::size_t) (13 + k)]);
    for (int k = 0; k < SibilanceEstimate::kKinds; ++k)
        sum += e.kind[(std::size_t) k] = std::exp (o[(std::size_t) (13 + k)] - top);
    for (auto& v : e.kind)
        v /= sum;
}

/** ZNSE - Zygote Neural Sibilance Estimator: front end + network of one detector channel. Every millisecond it hears the
    band energies of the filterbank the engine already runs, and answers for two instants: `now` (events, display) and
    `aligned`, the instant whose audio is about to leave the plug-in. Real-time safe after prepare(). */
class NeuralEstimator
{
public:
    void prepare (double sampleRate, const AnalysisFilterbank& bank, const TemporalWeights& weights)
    {
        front.prepare (sampleRate, bank);
        net.prepare (weights);
        nowLag = findLag (0);
        alignedLag = nowLag;
        reset();
    }

    void reset() noexcept
    {
        front.reset();
        net.reset();
        current = {};
        ahead = {};
    }

    /** Index of the lag k (milliseconds) or the nearest smaller one the network has. */
    [[nodiscard]] int findLag (int k) const noexcept
    {
        int best = 0;
        const auto& lags = net.model().lags;
        for (int i = 0; i < (int) lags.size(); ++i)
            if (lags[(std::size_t) i] <= k)
                best = i;
        return best;
    }
    [[nodiscard]] int lagMilliseconds (int index) const noexcept { return net.model().lags[(std::size_t) index]; }
    void setAlignedLag (int index) noexcept { alignedLag = index; }

    /** After every AnalysisFilterbank::process(); true when the estimates are new. */
    bool process (const AnalysisFilterbank& bank) noexcept
    {
        if (! front.process (bank))
            return false;
        net.advance (front.inputVector().data());
        interpret (net, nowLag, front.voiceDb(), current);
        if (alignedLag == nowLag)
            ahead = current;
        else
            interpret (net, alignedLag, front.voiceDb(), ahead);
        return true;
    }

    [[nodiscard]] const SibilanceEstimate& now() const noexcept { return current; }
    [[nodiscard]] const SibilanceEstimate& aligned() const noexcept { return ahead; }
    [[nodiscard]] const NeuralFrontEnd& frontEnd() const noexcept { return front; }
    [[nodiscard]] int frameSamples() const noexcept { return front.frameSamples(); }

private:
    NeuralFrontEnd front;
    TemporalNet net;
    int nowLag = 0, alignedLag = 0;
    SibilanceEstimate current, ahead;
};

/** The studio network: the same input as the live one, heard delay() milliseconds on both sides of the instant it speaks
    about. For Listen Ahead, whose audio waits long enough. */
class StudioEstimator
{
public:
    void prepare (const TemporalWeights& weights)
    {
        net.prepare (weights);
        voice.assign ((std::size_t) net.delay() + 1, kFloorDb);
        reset();
    }

    void reset() noexcept
    {
        net.reset();
        std::fill (voice.begin(), voice.end(), kFloorDb);
        at = heard = 0;
        current = {};
    }

    /** One millisecond, after NeuralEstimator::process() returned true. */
    void process (const NeuralFrontEnd& front) noexcept
    {
        net.advance (front.inputVector().data());
        voice[at] = front.voiceDb();
        at = at + 1 == voice.size() ? 0 : at + 1; // now the oldest: delay() milliseconds ago
        interpret (net, 0, voice[at], current);
        if (heard <= voice.size())
            ++heard;
        if (heard < voice.size())
            current.logit = -16.0; // about a time before the start
    }

    [[nodiscard]] const SibilanceEstimate& estimate() const noexcept { return current; }
    [[nodiscard]] int delay() const noexcept { return net.delay(); }

private:
    TemporalNet net;
    std::vector<double> voice;
    std::size_t at = 0, heard = 0;
    SibilanceEstimate current;
};

} // namespace zygote::dsp
