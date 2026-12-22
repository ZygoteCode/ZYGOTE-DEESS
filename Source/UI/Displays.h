#pragma once

#include "Engine/ZSCI/ZydaProcessor.h"
#include "UI/Theme.h"

#include <juce_audio_processors/juce_audio_processors.h>
#include <juce_dsp/juce_dsp.h>

#include <array>
#include <vector>

namespace zygote::ui
{
/** Sibilance timeline (spec 11.1 / 11.2): scrolling history of input and output level, the
    reduction of each region (S, SH, stage 2; the S Leveler counts as S, its raises are drawn in
    amber) growing from the top, the sibilance probability,
    detected events shaded by confidence, protected components (fricative / transient ticks)
    and the lookahead window at the right edge. One frame per audio block, drawn by time. */
class SibilanceTimeline final : public juce::Component
{
public:
    struct Frame
    {
        float seconds = 0.0f;
        float inDb = -120.0f, outDb = -120.0f;
        float grS = 0.0f, grSh = 0.0f, grStage2 = 0.0f, grBroadband = 0.0f;
        float level = 0.0f; // S Leveler gain (> 0 reduces, < 0 raises)
        float probability = 0.0f, confidence = 0.0f;
        bool event = false;
        float fric = 0.0f, trans = 0.0f;
    };

    void push (const dsp::ZydaMeters& m, double sampleRate);
    void setLatency (double seconds) { latencySeconds = seconds; }
    void setWindowSeconds (double s) { windowSeconds = s; }
    void setLevelerOn (bool on) { levelerOn = on; }
    void paint (juce::Graphics&) override;

private:
    static constexpr int kCapacity = 8192;
    std::array<Frame, kCapacity> ring {};
    int write = 0, count = 0;
    double latencySeconds = 0.0, windowSeconds = 5.0;
    bool levelerOn = false;
};

/** Frequency display (spec 11.3): input and output spectra, detection range, split frequency,
    the current attenuation bands with their depth, the S Leveler's shelf, the narrow cuts of
    De-Whistle and the sidechain filter curve. */
class SpectrumDisplay final : public juce::Component, public juce::SettableTooltipClient
{
public:
    SpectrumDisplay();
    /** Makes the edges of the shaded band draggable: Freq Low and Freq High (0.5.0). One drag is one edit for
        the host and for undo; a double-click on an edge resets it. */
    void setBandParameters (juce::RangedAudioParameter* low, juce::RangedAudioParameter* high);
    /** x of an edge in this component (0 low, 1 high): tests and snapshots. */
    [[nodiscard]] float handleX (int handle) const;
    void mouseMove (const juce::MouseEvent&) override;
    void mouseExit (const juce::MouseEvent&) override;
    void mouseDown (const juce::MouseEvent&) override;
    void mouseDrag (const juce::MouseEvent&) override;
    void mouseUp (const juce::MouseEvent&) override;
    void mouseDoubleClick (const juce::MouseEvent&) override;
    /** Feeds scope samples (mono in / out) from the processor. */
    void pushSamples (const float* in, const float* out, int n);
    void setState (const dsp::ZydaMeters& m, double freqLow, double freqHigh, double scLow, double scHigh, double sampleRate);
    void paint (juce::Graphics&) override;

private:
    static constexpr int kOrder = 11, kSize = 1 << kOrder;
    juce::Rectangle<float> plotArea() const;
    float xForHz (float hz, juce::Rectangle<float> r) const;
    float hzForX (float x, juce::Rectangle<float> r) const;
    float yForDb (float db, juce::Rectangle<float> r) const;
    void analyse();
    int handleAt (juce::Point<float> p) const; // 0 low edge, 1 high edge, -1 none
    void moveHandle (int handle, float hz);

    juce::dsp::FFT fft { kOrder };
    juce::dsp::WindowingFunction<float> window { (size_t) kSize, juce::dsp::WindowingFunction<float>::hann };
    std::vector<float> fifoIn, fifoOut, work;
    int fifoPos = 0;
    std::vector<float> specIn, specOut; // smoothed dB per bin
    dsp::ZydaMeters meters;
    double lowHz = 2000.0, highHz = 16000.0, scLowHz = 20.0, scHighHz = 20000.0, fs = 48000.0;
    std::array<juce::RangedAudioParameter*, 2> band {};
    int hovered = -1, dragged = -1;
};

/** Advanced view (spec 11.5): class probabilities, ZCFM vector, descriptors, guard cost,
    latency, processing state, CPU and the learned profile. */
class FeaturePanel final : public juce::Component
{
public:
    void setState (const dsp::ZydaMeters& m, double sampleRate, double cpuLoad);
    void paint (juce::Graphics&) override;

private:
    dsp::ZydaMeters meters;
    double fs = 48000.0, cpu = 0.0;
    std::array<float, dsp::kNumEventClasses> smoothClasses {};
};

} // namespace zygote::ui
