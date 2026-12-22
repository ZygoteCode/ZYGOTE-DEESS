#include "PluginProcessor/PluginProcessor.h"

#include "PluginEditor/PluginEditor.h"

namespace zygote
{
namespace
{
    const juce::Identifier kCustomProfileType { "CustomProfile" };
}

ZygoteDeessProcessor::ZygoteDeessProcessor()
    : juce::AudioProcessor (BusesProperties()
                                .withInput ("Input", juce::AudioChannelSet::stereo(), true)
                                .withOutput ("Output", juce::AudioChannelSet::stereo(), true)
                                .withInput ("Sidechain", juce::AudioChannelSet::stereo(), false)),
      state (*this, nullptr, "ZygoteDeess", params::createParameterLayout()),
      reader (state),
      presetManager (state),
      history (*this, [] (const juce::String& pid) { return params::isMonitoringParameter (pid); },
               [] (const juce::String& pid) { return params::isExcludedFromPresets (pid); })
{
    // Undo, redo and A/B carry the preset name with the values.
    history.getContext = [this] { return presetManager.getCurrentName(); };
    history.setContext = [this] (const juce::String& name) { presetManager.setCurrentName (name); };
    scopeIn.assign ((std::size_t) kScopeCapacity, 0.0f);
    scopeOut.assign ((std::size_t) kScopeCapacity, 0.0f);
    startTimerHz (20);
}

ZygoteDeessProcessor::~ZygoteDeessProcessor()
{
    stopTimer();
}

bool ZygoteDeessProcessor::isBusesLayoutSupported (const BusesLayout& layouts) const
{
    const auto in = layouts.getMainInputChannelSet();
    const auto out = layouts.getMainOutputChannelSet();
    if (in != out || (in != juce::AudioChannelSet::mono() && in != juce::AudioChannelSet::stereo()))
        return false;
    if (layouts.inputBuses.size() > 1)
    {
        const auto sc = layouts.getChannelSet (true, 1);
        if (! sc.isDisabled() && sc != juce::AudioChannelSet::mono() && sc != juce::AudioChannelSet::stereo())
            return false;
    }
    return true;
}

void ZygoteDeessProcessor::prepareToPlay (double sampleRate, int samplesPerBlock)
{
    const int channels = juce::jlimit (1, 2, getMainBusNumOutputChannels());
    sampleRateValue.store (sampleRate);
    loadMeasurer.reset (sampleRate, samplesPerBlock);
    engine.setParameters (reader.read());
    engine.prepare (sampleRate, samplesPerBlock, channels);
    if (customRestorePending.exchange (false) || customAvailable.load())
        engine.setCustomProfile ({ customS.load(), customSh.load(), customRel.load(), customRise.load(), customDuration.load() });
    const int maxLatency = (int) std::ceil (sampleRate * (dsp::kMaxLookaheadMs + 50.0) * 1.0e-3) + 8192;
    for (auto& d : bypassDelay)
        d.prepare (maxLatency);
    preProcess.assign ((std::size_t) std::max (1, samplesPerBlock), 0.0f);
    bypassMix = reader.bypassed() ? 1.0 : 0.0;
    bypassStep = 1.0 / (0.010 * sampleRate);
    const int latency = engine.latencySamples();
    desiredLatency.store (latency);
    setLatencySamples (latency);
}

void ZygoteDeessProcessor::processBlock (juce::AudioBuffer<float>& buffer, juce::MidiBuffer&)
{
    juce::ScopedNoDenormals noDenormals;
    const int numSamples = buffer.getNumSamples();
    juce::AudioProcessLoadMeasurer::ScopedTimer loadTimer (loadMeasurer, numSamples);
    auto mainBus = getBusBuffer (buffer, true, 0);
    const int channels = juce::jlimit (1, 2, mainBus.getNumChannels());

    const auto p = reader.read();
    engine.setParameters (p);
    desiredLatency.store (dsp::ZydaProcessor::latencyFor (p, getSampleRate()));

    if (const double learn = learnRequest.exchange (0.0); learn > 0.0)
        engine.startLearning (learn);
    if (customRestorePending.exchange (false))
        engine.setCustomProfile ({ customS.load(), customSh.load(), customRel.load(), customRise.load(), customDuration.load() });

    // Scope: mono input before processing.
    if ((int) preProcess.size() < numSamples)
        return; // host exceeded the announced block size: refuse to allocate on the audio thread
    for (int i = 0; i < numSamples; ++i)
    {
        float v = mainBus.getSample (0, i);
        if (channels > 1)
            v = 0.5f * (v + mainBus.getSample (1, i));
        preProcess[(std::size_t) i] = v;
    }

    // Dry copy for the bypass crossfade (delayed by the latency the host compensates).
    const int latency = getLatencySamples();

    const float* sc[2] {};
    int scChannels = 0;
    if (getBusCount (true) > 1 && getBus (true, 1)->isEnabled())
    {
        auto scBus = getBusBuffer (buffer, true, 1);
        scChannels = juce::jmin (2, scBus.getNumChannels());
        for (int ch = 0; ch < scChannels; ++ch)
            sc[ch] = scBus.getReadPointer (ch);
    }

    float* io[2] { mainBus.getWritePointer (0), channels > 1 ? mainBus.getWritePointer (1) : nullptr };
    // Keep the input for the bypass path before the engine overwrites it. The delay lines always
    // run, so a bypass switch is instant and click-free (10 ms crossfade).
    const bool bypassed = reader.bypassed();
    const bool needDry = bypassed || bypassMix > 0.0;
    for (int ch = 0; ch < channels; ++ch)
        for (int i = 0; i < numSamples; ++i)
            bypassDelay[(std::size_t) ch].push ((double) io[ch][i]);

    engine.process (io, channels, numSamples, scChannels > 0 ? sc : nullptr, scChannels);

    if (needDry)
    {
        for (int i = 0; i < numSamples; ++i)
        {
            bypassMix = bypassed ? std::min (1.0, bypassMix + bypassStep) : std::max (0.0, bypassMix - bypassStep);
            for (int ch = 0; ch < channels; ++ch)
            {
                const double dry = bypassDelay[(std::size_t) ch].read (latency + (numSamples - 1 - i));
                io[ch][i] = (float) ((1.0 - bypassMix) * io[ch][i] + bypassMix * dry);
            }
        }
    }

    // Meters and scope for the editor (dropped when the editor is not reading).
    {
        const auto scope = meterFifo.write (1);
        if (scope.blockSize1 > 0)
            meterRing[(std::size_t) scope.startIndex1] = engine.meters();
    }
    {
        const auto w = scopeFifo.write (numSamples);
        auto copy = [&] (int start, int size, int offset)
        {
            for (int k = 0; k < size; ++k)
            {
                const int i = offset + k;
                float out = io[0][i];
                if (channels > 1)
                    out = 0.5f * (out + io[1][i]);
                scopeIn[(std::size_t) (start + k)] = preProcess[(std::size_t) i];
                scopeOut[(std::size_t) (start + k)] = out;
            }
        };
        copy (w.startIndex1, w.blockSize1, 0);
        copy (w.startIndex2, w.blockSize2, w.blockSize1);
    }

    if (engine.hasCustomProfile() && ! engine.isLearning())
        publishCustomProfile();
}

void ZygoteDeessProcessor::publishCustomProfile() noexcept
{
    const auto c = engine.customProfile();
    customS.store (c.sPeakHz);
    customSh.store (c.shPeakHz);
    customRel.store (c.typicalRelDb);
    customRise.store (c.riseMs);
    customDuration.store (c.durationMs);
    customAvailable.store (true);
}

void ZygoteDeessProcessor::processBlockBypassed (juce::AudioBuffer<float>& buffer, juce::MidiBuffer&)
{
    // Host bypass: the input delayed by the reported latency, so the timing does not jump.
    auto mainBus = getBusBuffer (buffer, true, 0);
    const int channels = juce::jlimit (1, 2, mainBus.getNumChannels());
    const int latency = getLatencySamples();
    for (int ch = 0; ch < channels; ++ch)
    {
        auto* data = mainBus.getWritePointer (ch);
        for (int i = 0; i < mainBus.getNumSamples(); ++i)
        {
            bypassDelay[(std::size_t) ch].push ((double) data[i]);
            data[i] = (float) bypassDelay[(std::size_t) ch].read (latency);
        }
    }
}

void ZygoteDeessProcessor::timerCallback()
{
    syncLatencyToHost();
}

void ZygoteDeessProcessor::syncLatencyToHost()
{
    const int wanted = desiredLatency.load();
    if (wanted != getLatencySamples())
        setLatencySamples (wanted);
}

int ZygoteDeessProcessor::popMeters (dsp::ZydaMeters* dest, int maxFrames) noexcept
{
    const auto r = meterFifo.read (juce::jmin (maxFrames, meterFifo.getNumReady()));
    int n = 0;
    for (int i = 0; i < r.blockSize1; ++i)
        dest[n++] = meterRing[(std::size_t) (r.startIndex1 + i)];
    for (int i = 0; i < r.blockSize2; ++i)
        dest[n++] = meterRing[(std::size_t) (r.startIndex2 + i)];
    return n;
}

int ZygoteDeessProcessor::popScope (float* in, float* out, int maxSamples) noexcept
{
    const auto r = scopeFifo.read (juce::jmin (maxSamples, scopeFifo.getNumReady()));
    int n = 0;
    for (int i = 0; i < r.blockSize1; ++i, ++n)
    {
        in[n] = scopeIn[(std::size_t) (r.startIndex1 + i)];
        out[n] = scopeOut[(std::size_t) (r.startIndex1 + i)];
    }
    for (int i = 0; i < r.blockSize2; ++i, ++n)
    {
        in[n] = scopeIn[(std::size_t) (r.startIndex2 + i)];
        out[n] = scopeOut[(std::size_t) (r.startIndex2 + i)];
    }
    return n;
}

juce::AudioProcessorParameter* ZygoteDeessProcessor::getBypassParameter() const
{
    return state.getParameter (params::id::bypass);
}

void ZygoteDeessProcessor::getStateInformation (juce::MemoryBlock& destData)
{
    auto tree = state.copyState();
    tree.setProperty ("stateVersion", params::kStateVersion, nullptr);
    tree.removeChild (tree.getChildWithName (kCustomProfileType), nullptr);
    if (customAvailable.load())
    {
        juce::ValueTree c (kCustomProfileType);
        c.setProperty ("sPeakHz", customS.load(), nullptr);
        c.setProperty ("shPeakHz", customSh.load(), nullptr);
        c.setProperty ("typicalRelDb", customRel.load(), nullptr);
        c.setProperty ("riseMs", customRise.load(), nullptr);
        c.setProperty ("durationMs", customDuration.load(), nullptr);
        tree.appendChild (c, nullptr);
    }
    // A/B compare (0.5.0): the active slot and the stored one.
    tree.removeChild (tree.getChildWithName (EditHistory::kCompareType), nullptr);
    tree.appendChild (history.saveCompareState(), nullptr);
    if (auto xml = tree.createXml())
        copyXmlToBinary (*xml, destData);
}

void ZygoteDeessProcessor::setStateInformation (const void* data, int sizeInBytes)
{
    auto xml = getXmlFromBinary (data, sizeInBytes);
    if (xml == nullptr || ! xml->hasTagName (state.state.getType()))
        return;
    auto tree = juce::ValueTree::fromXml (*xml);
    const auto custom = tree.getChildWithName (kCustomProfileType);
    tree.removeChild (custom, nullptr);
    const auto compare = tree.getChildWithName (EditHistory::kCompareType);
    tree.removeChild (compare, nullptr);

    juce::StringArray present;
    for (const auto& child : tree)
        present.add (child.getProperty ("id").toString());
    state.replaceState (tree);
    // Parameters a session does not contain start from their defaults (JUCE would keep the
    // instance's current values).
    for (auto* prm : getParameters())
        if (auto* ranged = dynamic_cast<juce::RangedAudioParameter*> (prm))
            if (! present.contains (ranged->getParameterID()))
                ranged->setValueNotifyingHost (ranged->getDefaultValue());
    // A/B compare and the undo steps belong to the state just loaded.
    history.restoreCompareState (compare);

    if (custom.isValid())
    {
        customS.store ((double) custom.getProperty ("sPeakHz", 6500.0));
        customSh.store ((double) custom.getProperty ("shPeakHz", 3500.0));
        customRel.store ((double) custom.getProperty ("typicalRelDb", -8.0));
        customRise.store ((double) custom.getProperty ("riseMs", 15.0));
        customDuration.store ((double) custom.getProperty ("durationMs", 120.0));
        customAvailable.store (true);
        customRestorePending.store (true);
    }
}

juce::AudioProcessorEditor* ZygoteDeessProcessor::createEditor()
{
    return new ZygoteDeessEditor (*this);
}

} // namespace zygote

juce::AudioProcessor* JUCE_CALLTYPE createPluginFilter()
{
    return new zygote::ZygoteDeessProcessor();
}
