#pragma once

#include "DSP/Analysis/SpectralFeatures.h"
#include "DSP/Core/MathUtils.h"
#include "Engine/ZCFM/ConsonantFidelityMatrix.h"
#include "Engine/ZIG/IntelligibilityGuard.h"
#include "Engine/ZSCE/SibilanceClassifier.h"

namespace zygote::dsp
{
/** Soft-knee static curve in the form of Giannoulis, Massberg & Reiss (JAES 2012):
        GR(o) = 0                                   2o < -K
                (1 - 1/R) (o + K/2)^2 / (2K)        |2o| <= K
                (1 - 1/R) o                         2o > K
    with o = level - threshold (dB). Returns gain reduction in dB (>= 0). */
[[nodiscard]] inline double softKneeReduction (double overDb, double ratio, double kneeDb) noexcept
{
    const double slope = 1.0 - 1.0 / std::max (ratio, 1.0);
    if (kneeDb > 1.0e-9 && std::abs (2.0 * overDb) <= kneeDb)
    {
        const double t = overDb + 0.5 * kneeDb;
        return slope * t * t / (2.0 * kneeDb);
    }
    return 2.0 * overDb > kneeDb ? slope * overDb : 0.0;
}

/** Reduction demands of one analysis channel (dB, >= 0), before temporal shaping. */
struct RegionDemands
{
    double s = 0.0;           // high sibilant region (/s z/)
    double sh = 0.0;          // low sibilant region (/sh zh/)
    double stage2 = 0.0;      // residual refinement around the event peak
    double broadband = 0.0;   // for full-band processing
    double sRelDb = kFloorDb; // region levels re the voice (dB)
    double shRelDb = kFloorDb;
    double severity = 0.0;    // 0 = typical sibilant of this voice, 1 = 6 dB above typical
    IntelligibilityGuard::Result guardS, guardSh;
    double requestS = 0.0, requestSh = 0.0; // demands before the guard (for the "Preserved" monitor)
};

/** ZDCE - Dynamic Control Engine: how much, in which region, with which confidence
    (docs/mathematics/dsp_formulation.md, section 6). Runs at the control rate on the features of
    one analysis channel. Temporal shaping (attack, release, hold, lookahead) is done by ZLPE. */
class DynamicControl
{
public:
    struct Config
    {
        double thresholdDb = -12.0;   // relative: dB re voice level; absolute: dBFS
        bool relative = true;
        double ratio = 4.0;
        double kneeDb = 6.0;
        double rangeDb = 8.0;         // primary-stage limit
        double maxReductionDb = 18.0; // total limit (stage 1 + stage 2)
        double adaptiveReduction = 0.5;
        double focus = 0.0;           // -1 = /sh/ region, +1 = /s/ region
        double naturalDb = -14.0;     // natural sibilance level re voice
        double brightness = 0.5;      // vowel high-band protection
        IntelligibilityGuard::Weights weights {};
        bool stage2 = false;
        double stage2OffsetDb = 3.0;  // residual threshold above the main threshold
        double stage2RangeDb = 6.0;
        double splitHz = 4500.0;      // /sh/ | /s/ boundary
        double lowHz = 2000.0, highHz = 16000.0; // detection frequency range
    };

    void prepare (const AnalysisFilterbank& bank) noexcept { configureBands (bank, 2000.0, 4500.0, 16000.0); }

    void configureBands (const AnalysisFilterbank& bank, double lowHz, double splitHz, double highHz) noexcept
    {
        shFrom = bank.firstBandAtOrAbove (lowHz * 0.89);
        sFrom = std::max (shFrom + 1, bank.firstBandAtOrAbove (splitHz * 0.95));
        sTo = std::max (sFrom + 1, std::min (bank.size(), bank.firstBandAtOrAbove (highHz * 1.12)));
    }

    /** voiceDb: the voice level the relative threshold and the natural level refer to (the
        channel's own, or a level shared by linked channels). */
    RegionDemands compute (const SibilanceFeatures& f, const ClassProbabilities& p, double eventConfidence,
                           double eventPeakHz, const ConsonantVector& c, const AnalysisFilterbank& bank,
                           double typicalRelDb, double voiceDb, const Config& cfg) const noexcept
    {
        RegionDemands d;
        double s = 0.0, sh = 0.0;
        for (int b = shFrom; b < sFrom; ++b)
            sh += bank.bandPower (b);
        for (int b = sFrom; b < sTo; ++b)
            s += bank.bandPower (b);

        const double voice = voiceDb > kFloorDb + 1.0 ? voiceDb : std::max (f.levelDb, f.hfFloorDb + 20.0);
        const double reference = cfg.relative ? voice : 0.0;
        d.sRelDb = powerToDb (s) - voice;
        d.shRelDb = powerToDb (sh) - voice;
        const double sLevel = powerToDb (s) - reference;
        const double shLevel = powerToDb (sh) - reference;

        // Detection Focus moves the two thresholds in opposite directions (+-4 dB).
        const double tS = cfg.thresholdDb - 4.0 * cfg.focus;
        const double tSh = cfg.thresholdDb + 4.0 * cfg.focus;
        double grS = softKneeReduction (sLevel - tS, cfg.ratio, cfg.kneeDb);
        double grSh = softKneeReduction (shLevel - tSh, cfg.ratio, cfg.kneeDb);

        // Adaptive Reduction: typical sibilants of this voice are spared, outliers are not.
        const double peakRel = std::max (d.sRelDb, d.shRelDb);
        d.severity = smoothstep (peakRel - typicalRelDb, -3.0, 6.0);
        const double adapt = 1.0 - clamp01 (cfg.adaptiveReduction) * (1.0 - d.severity);
        grS *= adapt;
        grSh *= adapt;

        // Which region the event lives in (spectral peak re the split frequency).
        const double shareS = smoothstep (std::log2 (std::max (eventPeakHz, 100.0) / cfg.splitHz), -0.3, 0.3);
        d.requestS = grS * eventConfidence * (0.25 + 0.75 * shareS);
        d.requestSh = grSh * eventConfidence * (0.25 + 0.75 * (1.0 - shareS));

        // ZIG: guarded reductions; the natural headroom is measured on the region itself.
        d.guardS = IntelligibilityGuard::solve (d.requestS, d.sRelDb - cfg.naturalDb, c, cfg.weights);
        d.guardSh = IntelligibilityGuard::solve (d.requestSh, d.shRelDb - cfg.naturalDb, c, cfg.weights);

        // Vocal Brightness: voiced, non-sibilant frames keep their high band.
        const double vowelGuard = 1.0 - clamp01 (cfg.brightness) * p[kClassVoiced] * (1.0 - p[kClassSibilant]);
        d.s = std::min (d.guardS.reductionDb * vowelGuard, cfg.rangeDb);
        d.sh = std::min (d.guardSh.reductionDb * vowelGuard, cfg.rangeDb);

        if (cfg.stage2)
        {
            const double region = shareS >= 0.5 ? sLevel - d.s : shLevel - d.sh;
            const double over = region - ((shareS >= 0.5 ? tS : tSh) + cfg.stage2OffsetDb);
            d.stage2 = std::min (softKneeReduction (over, 8.0, 3.0) * eventConfidence * vowelGuard, cfg.stage2RangeDb);
            const double primary = std::max (d.s, d.sh);
            d.stage2 = std::clamp (std::min (d.stage2, cfg.maxReductionDb - primary), 0.0, cfg.stage2RangeDb);
        }
        d.broadband = std::min (std::max (d.s, d.sh), cfg.rangeDb);
        return d;
    }

private:
    int shFrom = 0, sFrom = 1, sTo = 2;
};

} // namespace zygote::dsp
