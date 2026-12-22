#pragma once

#include <juce_audio_processors/juce_audio_processors.h>

#include "DSP/Core/DelayLine.h"
#include "Engine/ZSCI/ZydaProcessor.h"
#include "Parameters/ParameterLayout.h"
#include "PluginProcessor/ChannelGroups.h"
#include "Presets/PresetManager.h"
#include "Utilities/EditHistory.h"

#include <array>
#include <atomic>
#include <vector>

namespace zygote
{
/** ZYGOTE DEESS plugin processor: wraps the JUCE-independent ZYDA engine.
    Main bus of any discrete layout up to 16 channels (in == out), one engine per pair of mirrored
    speakers or single channel (ChannelGroups), plus an optional mono/stereo sidechain bus. The
    engines run every block (also while bypassed, so switching back is seamless), except on digital
    silence that has already left them and before the first sound: a render does not depend on how many
    silent blocks the host sent before it. Bypass crossfades to the input delayed by the reported
    latency. Latency changes (performance mode, lookahead) are computed on the audio thread and reported
    to the host from the message thread. Meters and scope samples reach the editor through lock-free
    FIFOs. */
class ZygoteDeessProcessor final : public juce::AudioProcessor, private juce::Timer
{
public:
    ZygoteDeessProcessor();
    ~ZygoteDeessProcessor() override;

    void prepareToPlay (double sampleRate, int samplesPerBlock) override;
    void releaseResources() override {}
    /** The host has stopped the plug-in (VST3 setProcessing): it starts again from nothing. */
    void reset() override;
    bool isBusesLayoutSupported (const BusesLayout& layouts) const override;
    void processBlock (juce::AudioBuffer<float>&, juce::MidiBuffer&) override;
    void processBlockBypassed (juce::AudioBuffer<float>&, juce::MidiBuffer&) override;

    juce::AudioProcessorEditor* createEditor() override;
    bool hasEditor() const override { return true; }

    const juce::String getName() const override { return "ZYGOTE DEESS"; }
    bool acceptsMidi() const override { return false; }
    bool producesMidi() const override { return false; }
    bool isMidiEffect() const override { return false; }
    double getTailLengthSeconds() const override { return 0.0; }
    int getNumPrograms() override { return 1; }
    int getCurrentProgram() override { return 0; }
    void setCurrentProgram (int) override {}
    const juce::String getProgramName (int) override { return {}; }
    void changeProgramName (int, const juce::String&) override {}

    void getStateInformation (juce::MemoryBlock& destData) override;
    void setStateInformation (const void* data, int sizeInBytes) override;
    juce::AudioProcessorParameter* getBypassParameter() const override;

    juce::AudioProcessorValueTreeState& getState() noexcept { return state; }
    presets::PresetManager& getPresetManager() noexcept { return presetManager; }
    /** Undo / redo and A/B compare of the user's edits (message thread). */
    EditHistory& getEditHistory() noexcept { return history; }

    /** Editor: pulls the meter frames written since the last call (one per audio block). */
    int popMeters (dsp::ZydaMeters* dest, int maxFrames) noexcept;
    /** Editor: pulls scope samples (mono input before / output after processing). */
    int popScope (float* in, float* out, int maxSamples) noexcept;
    [[nodiscard]] double currentSampleRate() const noexcept { return sampleRateValue.load(); }

    /** Sibilance Profile learning (any thread; carried out on the audio thread). */
    void requestLearn (double seconds) noexcept { learnRequest.store (seconds); }
    [[nodiscard]] bool hasCustomProfile() const noexcept { return customAvailable.load(); }

    /** Measured DSP load of the audio callback (0..1 of the real-time budget). */
    [[nodiscard]] double cpuLoad() const noexcept { return loadMeasurer.getLoadAsProportion(); }

    /** Message thread: reports the latency of the current settings to the host if it changed
        (called by the 20 Hz timer; public so tests can drive it without a message loop). */
    void syncLatencyToHost();

    /** Latency the host has been told about (message thread). */
    [[nodiscard]] int reportedLatency() const noexcept { return getLatencySamples(); }

    /** Engines in use and how many of them rest on silence (tests, editor). */
    [[nodiscard]] int numEngines() const noexcept { return (int) voices.size(); }
    [[nodiscard]] int numResting() const noexcept { return resting.load(); }

private:
    /** One engine and the channels it works on. */
    struct Voice
    {
        std::unique_ptr<dsp::ZydaProcessor> engine;
        ChannelGroups::Group channels;
        juce::int64 silentFor = 0; // samples of digital silence at its inputs
        bool untouched = true;     // nothing processed since prepareToPlay()
    };

    void timerCallback() override;
    void process (juce::AudioBuffer<float>& buffer, bool bypassed);
    void processPart (juce::AudioBuffer<float>& buffer, bool bypassed); // at most the announced block size
    void publishCustomProfile() noexcept;
    [[nodiscard]] dsp::ZydaProcessor& mainEngine() noexcept { return *voices[(std::size_t) mainVoice].engine; }
    void setCustomProfileOnAll (const dsp::ZydaProcessor::CustomProfile& c) noexcept;

    juce::AudioProcessorValueTreeState state;
    params::ParameterReader reader;
    presets::PresetManager presetManager;
    EditHistory history;
    std::vector<Voice> voices; // at least one
    std::vector<int> delayedOnly;
    int mainVoice = 0;
    dsp::ZydaParameters lastParameters;
    std::atomic<int> resting { 0 };
    juce::AudioProcessLoadMeasurer loadMeasurer;

    std::atomic<int> desiredLatency { 0 };
    std::atomic<double> sampleRateValue { 48000.0 };

    static constexpr int kMeterCapacity = 256;
    juce::AbstractFifo meterFifo { kMeterCapacity };
    std::array<dsp::ZydaMeters, kMeterCapacity> meterRing {};

    static constexpr int kScopeCapacity = 1 << 15;
    juce::AbstractFifo scopeFifo { kScopeCapacity };
    std::vector<float> scopeIn, scopeOut;
    std::vector<float> preProcess;

    std::vector<dsp::DelayLine> bypassDelay; // one per channel
    double bypassMix = 0.0, bypassStep = 0.0;
    bool wasOffline = false;

    std::atomic<double> learnRequest { 0.0 };
    std::atomic<bool> customAvailable { false }, customRestorePending { false };
    bool learnedShared = true; // the profile learnt by the main engine has reached the others
    std::atomic<double> customS { 6500.0 }, customSh { 3500.0 }, customRel { -8.0 }, customRise { 15.0 }, customDuration { 120.0 };

    JUCE_DECLARE_NON_COPYABLE_WITH_LEAK_DETECTOR (ZygoteDeessProcessor)
};

} // namespace zygote
