#pragma once

#include "DSP/Core/MathUtils.h"
#include "DSP/Core/OnePole.h"
#include "DSP/Filtering/Svf.h"

#include <array>

namespace zygote::dsp
{
/** Causal, zero-latency analysis filterbank used by every ZYDA detector (docs/mathematics/
    dsp_formulation.md, section 2).

    Third-octave bands at the IEC 61260 nominal centres from 125 Hz up to min(16 kHz, 0.42 fs),
    each a 4th-order band-pass: two cascaded trapezoidal SVF band-passes normalised to unity gain
    at the centre, Q = 4.32 * 0.6436 = 2.78 each, so that the cascade is -3 dB at the third-octave
    edges (|H|^2 = 1 / (1 + Q^2 x^2)^2 = 1/2 at Q x = 0.6436) with 12 dB/oct skirts. A 2nd-order
    bank was tried first: its 6 dB/oct skirts smeared a pure 6.3 kHz tone over the neighbouring
    bands (flatness 0.26, sibilance index 22 dB) and blurred the descriptors that separate
    sibilants from flat fricatives. Band power is the squared band signal smoothed by a
    one-pole with tau_b = max(tau_min, 1.5 / f_b): short enough to follow a sibilant onset in the
    high bands (2 ms by default), long enough to remove the 2 f_b ripple of the squared output in
    the low bands. Because band power is approximately PSD(f_b) * bandwidth_b, power-weighted
    sums over the band centres approximate the linear-frequency spectral moments of the PSD.

    Per sample: two SVFs, one square and one one-pole per band (22 bands at 44.1 kHz and above).
    No allocation, no latency. */
class AnalysisFilterbank
{
public:
    static constexpr int kMaxBands = 24;

    void prepare (double sampleRate, double minSmoothingSeconds = 0.002) noexcept
    {
        static constexpr double kNominal[] = { 125.0, 160.0, 200.0, 250.0, 315.0, 400.0, 500.0, 630.0, 800.0,
                                               1000.0, 1250.0, 1600.0, 2000.0, 2500.0, 3150.0, 4000.0, 5000.0,
                                               6300.0, 8000.0, 10000.0, 12500.0, 16000.0 };
        fs = sampleRate;
        const double fMax = std::min (16000.0, 0.42 * fs);
        const double q = 1.0 / (std::pow (2.0, 1.0 / 6.0) - std::pow (2.0, -1.0 / 6.0)); // third-octave Q
        bands = 0;
        for (const double f : kNominal)
        {
            if (f > fMax + 1.0 || bands >= kMaxBands)
                break;
            const auto b = (std::size_t) bands;
            centre[b] = f;
            bandwidth[b] = f / q;
            filters[b].setParameters (f, q * 0.6436, fs);
            second[b].setParameters (f, q * 0.6436, fs);
            smoothing[b] = onePoleCoefficient (std::max (minSmoothingSeconds, 1.5 / f), fs);
            ++bands;
        }
        reset();
    }

    void reset() noexcept
    {
        for (auto& f : filters)
            f.reset();
        for (auto& f : second)
            f.reset();
        power.fill (0.0);
        last.fill (0.0);
    }

    /** Runs every band on one input sample. */
    void process (double x) noexcept
    {
        for (int i = 0; i < bands; ++i)
        {
            const auto b = (std::size_t) i;
            const double y = second[b].process (filters[b].process (x).bpNormalised).bpNormalised;
            last[b] = y;
            const double p = y * y;
            power[b] = p + smoothing[b] * (power[b] - p);
        }
    }

    [[nodiscard]] int size() const noexcept { return bands; }
    [[nodiscard]] double centreHz (int b) const noexcept { return centre[(std::size_t) b]; }
    [[nodiscard]] double bandwidthHz (int b) const noexcept { return bandwidth[(std::size_t) b]; }
    /** Smoothed band power (linear). */
    [[nodiscard]] double bandPower (int b) const noexcept { return power[(std::size_t) b]; }
    /** Power spectral density estimate at the band centre: band power / bandwidth. */
    [[nodiscard]] double bandPsd (int b) const noexcept { return power[(std::size_t) b] / bandwidth[(std::size_t) b]; }
    /** Last band-pass output sample (unity gain at the centre). */
    [[nodiscard]] double bandSignal (int b) const noexcept { return last[(std::size_t) b]; }
    /** Index of the first band whose centre is at or above f (size() if none). */
    [[nodiscard]] int firstBandAtOrAbove (double f) const noexcept
    {
        for (int b = 0; b < bands; ++b)
            if (centre[(std::size_t) b] >= f - 1.0e-6)
                return b;
        return bands;
    }

private:
    double fs = 48000.0;
    int bands = 0;
    std::array<Svf, kMaxBands> filters {}, second {};
    std::array<double, kMaxBands> centre {}, bandwidth {}, smoothing {}, power {}, last {};
};

} // namespace zygote::dsp
