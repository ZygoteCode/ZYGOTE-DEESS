#pragma once

#include "DSP/Analysis/SpectralFeatures.h"
#include "DSP/Core/DelayLine.h"
#include "DSP/Core/MathUtils.h"
#include "DSP/Core/OnePole.h"
#include "DSP/Filtering/Svf.h"
#include "Engine/ZTPE/EventTracker.h"

#include <algorithm>
#include <array>
#include <cmath>

namespace zygote::dsp
{
/** ZSLE - Sibilance Level Engine ("S Leveler", docs/architecture/sibilance_leveler.md).

    Instead of a threshold the user says how loud the sibilants should be against the voice; every
    sibilant is brought there with ONE gain, as an engineer does by hand with clip gain:

        gain = level - wanted,   wanted = target + (1 - evenness) (level - typical)

    clipped to [-lift, max reduction]. `level` is the mean high-band level of the whole sibilant
    against the voice, which is only known when the sound is over, so it is predicted while the
    sound grows, from what has been measured so far and from what this voice usually does:

        level(age) = w m + (1 - w) typical + b,    w(age) = 1 - 0.55 e^(-age / 21 ms)
        b(age) = -3.2 + 6.4 e^(-age / 27 ms),      m = highest 4 ms level so far

    (w and b fitted on 1096 sibilants of 14 real voices; error 3.0 dB after 10 ms, 1.9 dB after
    30 ms). `typical` is the median of the last 20 sibilants.

    The voice reference is this class's own: the mean POWER of the voiced frames over about one
    second. The dB average used by the threshold stage wanders by 5 dB (rms) around the level of
    the vowels next to a sibilant, the power average by 2.6 dB.

    Runs at the control rate on the features of one analysis channel; no allocation. */
class SibilanceLeveler
{
public:
    struct Config
    {
        double targetDb = -12.0;        // "S Level": wanted level of the sibilants re the voice
        double evenness = 1.0;          // 1: every sibilant on the target; 0: only the typical one
        double liftDb = 3.0;            // most a soft sibilant may be raised
        double maxReductionDb = 18.0;
    };

    static constexpr double kTypicalPriorDb = -8.5; // median of real read speech, until three sibilants are heard
    static constexpr int kHistory = 20;

    void prepare (double controlRateHz) noexcept
    {
        dtMs = 1000.0 / controlRateHz;
        aVoice = onePoleCoefficient (1.0, controlRateHz);
        aShort = onePoleCoefficient (0.004, controlRateHz);
        reset();
    }

    void reset() noexcept
    {
        voicePower = shortPower = 0.0;
        voiceValid = inEvent = false;
        historyCount = historyWrite = 0;
        ageMs = top = latch = energy = energyMs = 0.0;
        referenceDb = plateau = kFloorDb;
        typical = kTypicalPriorDb;
        gain = excess = gateValue = level = 0.0;
        finished = 0;
        lastLevel = lastGain = 0.0;
    }

    /** Follows the voice level; call once per control step, before update(). */
    void trackVoice (const SibilanceFeatures& f) noexcept
    {
        const double hf = dbToPower (f.hfDb);
        shortPower = hf + aShort * (shortPower - hf);
        if (f.periodicity > 0.6 && f.levelDb > f.hfFloorDb + 10.0)
        {
            const double p = dbToPower (f.levelDb);
            voicePower = voiceValid ? p + aVoice * (voicePower - p) : p;
            voiceValid = true;
        }
    }

    [[nodiscard]] bool hasVoice() const noexcept { return voiceValid; }
    [[nodiscard]] double voicePowerMean() const noexcept { return voicePower; }

    /** One control step. voiceMeanPower: this channel's voicePowerMean(), or one shared by linked
        channels; plosive: probability that the frame is a stop burst. Before any voice has been
        heard there is nothing to compare with: no gain. */
    void update (const SibilanceFeatures& f, const EventTracker& t, double voiceMeanPower, const Config& c, double plosive = 0.0) noexcept
    {
        if (! t.isActive() || ! voiceValid)
        {
            if (inEvent)
                finish();
            gateValue = 0.0; // the gain stays, the gate closes
            return;
        }
        if (! inEvent)
        {
            inEvent = true;
            ageMs = top = latch = energy = energyMs = 0.0;
            referenceDb = powerToDb (voiceMeanPower);
            typical = typicalLevel();
        }
        ageMs += dtMs;
        top = std::max (top, shortPower);
        plateau = powerToDb (top);
        latch = std::max (latch, std::min (1.0, t.confidence() / 0.75));
        const double p = t.smoothedProbability();
        if (p > 0.4)
        {
            energy += dbToPower (f.hfDb) * dtMs;
            energyMs += dtMs;
        }

        const double w = 1.0 - 0.55 * std::exp (-ageMs / 21.0);
        level = w * (plateau - referenceDb) + (1.0 - w) * typical - 3.2 + 6.4 * std::exp (-ageMs / 27.0);
        const double wanted = c.targetDb + (1.0 - clamp01 (c.evenness)) * (level - typical);
        excess = level - wanted;
        gain = limited (excess, c);
        // full for the whole sound, closed as soon as it ends, or while a stop burst sounds (/st/, /ts/)
        gateValue = latch * smoothstep (p, 0.15, 0.4) * (1.0 - smoothstep (plosive, 0.15, 0.35));
    }

    /** Gain for the current sibilant (dB): > 0 reduces, < 0 raises. Holds after the event. */
    [[nodiscard]] double gainDb() const noexcept { return gain; }
    /** The same before the limits: how far the sibilant is from the wanted level. */
    [[nodiscard]] double excessDb() const noexcept { return excess; }
    [[nodiscard]] static double limited (double excessDb, const Config& c) noexcept
    {
        return std::clamp (excessDb, -std::max (0.0, c.liftDb), std::max (0.0, c.maxReductionDb));
    }
    /** 0..1: how much of it applies now. */
    [[nodiscard]] double gate() const noexcept { return gateValue; }
    /** High-band level reached by the current sibilant (dB, absolute). */
    [[nodiscard]] double plateauDb() const noexcept { return plateau; }
    /** Predicted level of the current (or last) sibilant re the voice. */
    [[nodiscard]] double levelDb() const noexcept { return level; }
    /** Median level of this voice's sibilants re the voice. */
    [[nodiscard]] double typicalLevel() const noexcept
    {
        if (historyCount < 3)
            return kTypicalPriorDb;
        std::array<double, kHistory> sorted = history;
        const auto end = sorted.begin() + historyCount;
        const auto middle = sorted.begin() + historyCount / 2;
        std::nth_element (sorted.begin(), middle, end);
        return *middle;
    }

    /** Finished sibilants so far, and the last one: its level re the voice and the gain it got. */
    [[nodiscard]] int finishedEvents() const noexcept { return finished; }
    [[nodiscard]] double lastLevelDb() const noexcept { return lastLevel; }
    [[nodiscard]] double lastGainDb() const noexcept { return lastGain; }

private:
    static double dbToPower (double db) noexcept { return std::pow (10.0, 0.1 * db); }

    void finish() noexcept
    {
        inEvent = false;
        if (energyMs < 15.0)
            return; // too short to be a sibilant: not part of this voice's statistics
        lastLevel = powerToDb (energy / energyMs) - referenceDb;
        lastGain = gain;
        history[(std::size_t) historyWrite] = lastLevel;
        historyWrite = (historyWrite + 1) % kHistory;
        historyCount = std::min (historyCount + 1, kHistory);
        ++finished;
    }

    double dtMs = 0.25, aVoice = 0.0, aShort = 0.0;
    double voicePower = 0.0, shortPower = 0.0;
    bool voiceValid = false, inEvent = false;
    std::array<double, kHistory> history {};
    int historyCount = 0, historyWrite = 0;
    double ageMs = 0.0, top = 0.0, latch = 0.0, energy = 0.0, energyMs = 0.0;
    double referenceDb = kFloorDb, plateau = kFloorDb, typical = kTypicalPriorDb;
    double gain = 0.0, excess = 0.0, gateValue = 0.0, level = 0.0;
    int finished = 0;
    double lastLevel = 0.0, lastGain = 0.0;
};

/** Timing of the leveler gain for one lane (signed, dB). With lookahead L the gate known up to
    L - A samples later opens for the audio that is leaving the delay now, together with the most
    recent (best) level estimate of that sibilant. `presence` says whether that audio is at the
    level of the sibilant (its high band within 8 - 18 dB of the plateau), so that the vowel before
    and after it is left alone. One-pole attack and release; exact 0 when idle. */
class LevelShaper
{
public:
    void prepare (double sampleRate, int maxLookaheadSamples)
    {
        fs = sampleRate;
        gateMax.prepare (std::max (1, maxLookaheadSamples));
        reset();
    }

    void reset() noexcept
    {
        gateMax.reset();
        state = 0.0;
    }

    void configure (int lookaheadSamples, int rampSamples, double attackSeconds, double releaseSeconds) noexcept
    {
        lookahead = std::max (0, lookaheadSamples);
        gateMax.setWindow (std::max (0, lookahead - rampSamples));
        aAttack = onePoleCoefficient (std::clamp (lookahead > 0 ? 0.5 * rampSamples / fs : attackSeconds, 0.0003, 0.02), fs);
        aRelease = onePoleCoefficient (std::clamp (releaseSeconds, 0.002, 0.2), fs);
    }

    double process (double gainDb, double gate, double presence) noexcept
    {
        const double open = lookahead > 0 ? gateMax.process (clamp01 (gate)) : clamp01 (gate);
        const double v = gainDb * open * presence;
        const bool growing = v * state < 0.0 || std::abs (v) >= std::abs (state);
        state = v + (growing ? aAttack : aRelease) * (state - v);
        if (v == 0.0 && std::abs (state) < 1.0e-4)
            state = 0.0;
        return state;
    }

    [[nodiscard]] bool idle() const noexcept { return state == 0.0; }

private:
    double fs = 48000.0;
    SlidingMax gateMax;
    int lookahead = 0;
    double aAttack = 0.0, aRelease = 0.0, state = 0.0;
};

/** The leveler's filter: a high shelf below the sibilant, so that all of it moves by the same amount
    and its colour stays, while the body of a voiced /z/ is not touched. Unlike DynamicSplit it can
    also raise. At 0 dB the output equals the input exactly. */
class LevelShelf
{
public:
    void prepare (double sampleRate) noexcept
    {
        fs = sampleRate;
        cutoff = 2500.0;
        currentDb = 0.0;
        shelf.setParameters (cutoff, 0.70710678, 0.0, fs);
        shelf.reset();
    }

    void reset() noexcept { shelf.reset(); }

    void setFrequency (double hz) noexcept
    {
        const double f = std::clamp (hz, 500.0, 0.45 * fs);
        if (std::abs (f - cutoff) > 0.002 * cutoff)
        {
            cutoff = f;
            shelf.setParameters (cutoff, 0.70710678, currentDb, fs);
        }
    }

    /** reductionDb > 0 attenuates above the corner, < 0 raises. */
    double process (double x, double reductionDb) noexcept
    {
        const double db = -reductionDb;
        if (std::abs (db - currentDb) > 0.01 || (db == 0.0 && currentDb != 0.0))
        {
            currentDb = db;
            shelf.setParameters (cutoff, 0.70710678, currentDb, fs);
        }
        return shelf.process (x);
    }

    [[nodiscard]] double frequency() const noexcept { return cutoff; }

private:
    double fs = 48000.0, cutoff = 2500.0, currentDb = 0.0;
    HighShelf shelf;
};

} // namespace zygote::dsp
