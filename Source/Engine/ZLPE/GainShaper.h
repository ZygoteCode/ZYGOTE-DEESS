#pragma once

#include "DSP/Core/DelayLine.h"
#include "DSP/Core/MathUtils.h"
#include "DSP/Core/OnePole.h"

namespace zygote::dsp
{
/** ZLPE - temporal shaping of one reduction demand (dB) so that it is aligned with the audio
    delayed by the lookahead L (docs/architecture/lookahead_engine.md).

        hold      running maximum over the hold time
        L > 0     ramp of A samples (running max + moving average, ZYGOTE COMP's HoldAverage),
                  then a delay of L - A samples: a demand that appears in the sidechain at n0 is
                  reached in full exactly at n0 + L, when the event reaches the output, after a
                  linear ramp that starts A samples earlier. A = min(L, attack) - or, in Auto
                  mode, an adaptive length (the reported latency stays L).
        L = 0     one-pole attack (causal; the onset of an event is partly missed, by design)
        release   one-pole on falling demands, time scaled per sample (adaptive release)

    Only information already in the buffer is used: lookahead is a delay, not a prediction.
    O(1) per sample, no allocation after prepare(). */
class GainShaper
{
public:
    void prepare (double sampleRate, int maxLookaheadSamples, int maxHoldSamples)
    {
        fs = sampleRate;
        hold.prepare (std::max (1, maxHoldSamples));
        ramp.prepare (std::max (1, maxLookaheadSamples));
        delay.prepare (std::max (1, maxLookaheadSamples));
        reset();
    }

    void reset() noexcept
    {
        hold.reset();
        ramp.reset();
        delay.reset();
        state = 0.0;
    }

    /** lookahead L and ramp A in samples (A <= L), hold in samples, times in seconds. */
    void configure (int lookaheadSamples, int rampSamples, int holdSamples, double attackSeconds, double releaseSeconds) noexcept
    {
        lookahead = std::clamp (lookaheadSamples, 0, delay.capacity());
        rampLength = std::clamp (rampSamples, 0, lookahead);
        hold.setWindow (std::max (0, holdSamples));
        ramp.setWindow (rampLength);
        baseAttack = std::max (attackSeconds, 0.0);
        aAttack = onePoleCoefficient (baseAttack, fs);
        baseRelease = std::max (releaseSeconds, 0.0005);
    }

    /** Adaptive attack (no-lookahead path only): scales the attack time; call at control rate. */
    void setAttackScale (double scale) noexcept
    {
        aAttack = onePoleCoefficient (baseAttack * std::clamp (scale, 0.05, 4.0), fs);
    }

    [[nodiscard]] int lookaheadSamples() const noexcept { return lookahead; }

    /** demandDb: request at the current sidechain sample. releaseScale multiplies the release
        time (adaptive release). Returns the reduction for the output sample (dB). */
    double process (double demandDb, double releaseScale = 1.0) noexcept
    {
        double v = hold.process (std::max (0.0, demandDb));
        if (lookahead > 0)
        {
            v = ramp.process (v);
            delay.push (v);
            v = delay.read (lookahead - rampLength);
            if (v > state)
                state = v; // the ramp already is the attack
        }
        else if (v > state)
        {
            state = v + aAttack * (state - v);
        }
        if (v < state)
        {
            const double a = std::exp (-1.0 / (baseRelease * std::max (releaseScale, 0.05) * fs));
            state = v + a * (state - v);
        }
        return state;
    }

    [[nodiscard]] double value() const noexcept { return state; }

private:
    double fs = 48000.0;
    SlidingMax hold;
    HoldAverage ramp;
    DelayLine delay;
    int lookahead = 0, rampLength = 0;
    double aAttack = 0.0, baseAttack = 0.001, baseRelease = 0.04;
    double state = 0.0;
};

} // namespace zygote::dsp
