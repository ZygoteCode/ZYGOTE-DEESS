#pragma once

#include "DSP/Core/MathUtils.h"
#include "DSP/Filtering/Svf.h"

namespace zygote::dsp
{
/** ZSSE method A (adaptive spectral separation, IIR, zero latency): a dynamic band cut
        y = x - (1 - g) * BP_norm(x; fc, Q)
    BP_norm has unity gain and zero phase at fc, so the cut depth at fc is exactly g, and with
    g = 1 the output is bit-identical to the input (exact complementary identity of the TPT SVF).
    The centre follows the sibilant peak of the event at the control rate (the TPT structure is
    modulation-safe). Returns y; band() is the band component (for monitoring). */
class DynamicBandCut
{
public:
    void prepare (double sampleRate) noexcept
    {
        fs = sampleRate;
        setBand (6000.0, 1.0);
        reset();
    }

    void reset() noexcept
    {
        svf.reset();
        lastBand = 0.0;
    }

    void setBand (double centreHz, double q) noexcept
    {
        centre = std::clamp (centreHz, 200.0, 0.45 * fs);
        quality = std::clamp (q, 0.2, 12.0);
        svf.setParameters (centre, quality, fs);
    }

    double process (double x, double gain) noexcept
    {
        lastBand = svf.process (x).bpNormalised;
        return x - (1.0 - gain) * lastBand;
    }

    [[nodiscard]] double band() const noexcept { return lastBand; }
    [[nodiscard]] double centreHz() const noexcept { return centre; }
    [[nodiscard]] double q() const noexcept { return quality; }

private:
    double fs = 48000.0, centre = 6000.0, quality = 1.0;
    Svf svf;
    double lastBand = 0.0;
};

/** Split-band attenuation: y = x - (1 - g) * HP4(x; fc), HP4 = two cascaded TPT SVF high-passes
    (Butterworth, 24 dB/oct). Complementary by construction: g = 1 gives y == x exactly; g < 1 is
    a dynamic high shelf whose phase is that of the minimum-phase high-pass - no crossover sum,
    so no notch at the split frequency. */
class DynamicSplit
{
public:
    void prepare (double sampleRate) noexcept
    {
        fs = sampleRate;
        setFrequency (4000.0);
        reset();
    }

    void reset() noexcept
    {
        a.reset();
        b.reset();
        lastHigh = 0.0;
    }

    void setFrequency (double hz) noexcept
    {
        cutoff = std::clamp (hz, 500.0, 0.45 * fs);
        a.setParameters (cutoff, 0.5411961, fs);   // 4th-order Butterworth pole pairs
        b.setParameters (cutoff, 1.3065630, fs);
    }

    double process (double x, double gain) noexcept
    {
        lastHigh = b.process (a.process (x).hp).hp;
        return x - (1.0 - gain) * lastHigh;
    }

    [[nodiscard]] double high() const noexcept { return lastHigh; }
    [[nodiscard]] double frequency() const noexcept { return cutoff; }

private:
    double fs = 48000.0, cutoff = 4000.0;
    Svf a, b;
    double lastHigh = 0.0;
};

} // namespace zygote::dsp
