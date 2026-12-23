#include "PluginProcessor/PluginProcessor.h"

#include "PluginEditor/PluginEditor.h"

namespace zygote
{
namespace
{
    const juce::Identifier kCustomProfileType { "CustomProfile" };
    constexpr juce::int64 kLongAgo = juce::int64 { 1 } << 40; // samples of silence before the first sound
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
    if (in != out || ! isSupportedMainLayout (in))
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
    const int channels = juce::jlimit (1, ChannelGroups::kMaxChannels, getMainBusNumOutputChannels());
    // A host may set only the number of channels: then the layout is the usual one for that number.
    auto layout = getChannelLayoutOfBus (false, 0);
    if (layout.size() != channels)
        layout = juce::AudioChannelSet::canonicalChannelSet (channels);
    const auto split = channelGroups (layout);
    sampleRateValue.store (sampleRate);
    loadMeasurer.reset (sampleRate, samplesPerBlock);
    lastParameters = reader.read();
    voices.resize (split.groups.size());
    for (std::size_t i = 0; i < voices.size(); ++i)
    {
        auto& v = voices[i];
        if (v.engine == nullptr)
            v.engine = std::make_unique<dsp::ZydaProcessor>();
        v.channels = split.groups[i];
        v.silentFor = kLongAgo; // at rest until the first sound
        v.untouched = true;
        v.engine->setParameters (lastParameters);
        v.engine->prepare (sampleRate, samplesPerBlock, v.channels.size());
    }
    delayedOnly = split.delayedOnly;
    mainVoice = split.main;
    resting.store (0);
    if (customRestorePending.exchange (false) || customAvailable.load())
        setCustomProfileOnAll ({ customS.load(), customSh.load(), customRel.load(), customRise.load(), customDuration.load() });
    // The longest latency any setting can ask for (Listen Ahead, or lookahead plus an STFT) and one block.
    const double longestMs = std::max (dsp::kMaxLookaheadMs + 50.0, dsp::levelerLookaheadMilliseconds (dsp::LevelerLookahead::Ms300) + 1.0);
    const int maxLatency = (int) std::ceil (sampleRate * longestMs * 1.0e-3) + std::max (8192, samplesPerBlock);
    bypassDelay.resize ((std::size_t) channels);
    for (auto& d : bypassDelay)
        d.prepare (maxLatency);
    preProcess.assign ((std::size_t) std::max (1, samplesPerBlock), 0.0f);
    bypassMix = reader.bypassed() ? 1.0 : 0.0;
    bypassStep = 1.0 / (0.010 * sampleRate);
    const int latency = mainEngine().latencySamples();
    desiredLatency.store (latency);
    setLatencySamples (latency);
}

namespace
{
bool isSilent (const float* const* data, int channels, int samples) noexcept
{
    for (int ch = 0; ch < channels; ++ch)
        if (juce::FloatVectorOperations::findMinAndMax (data[ch], samples) != juce::Range<float> {})
            return false;
    return true;
}

bool sameParameters (const dsp::ZydaParameters& a, const dsp::ZydaParameters& b) noexcept
{
    for (const auto& spec : dsp::parameterSpecs())
        if (spec.read (a) != spec.read (b))
            return false;
    return true;
}

/** What the editor sees of an engine at rest: its settings, and silence. */
dsp::ZydaMeters atRest (dsp::ZydaMeters m, int samples) noexcept
{
    m.grSDb = m.grShDb = m.grStage2Db = m.grBroadbandDb = m.grTotalDb = m.levelerGainDb = 0.0f;
    m.sibilanceProbability = m.confidence = 0.0f;
    m.eventActive = false;
    m.eventPhase = 0;
    m.classes = {};
    m.classes[(std::size_t) dsp::kClassSilence] = 1.0f;
    m.cSib = m.cFric = m.cTrans = m.cHarm = m.guardCost = 0.0f;
    m.inputPeakDb = m.outputPeakDb = m.inputRmsDb = m.outputRmsDb = m.removedRmsDb = -120.0f;
    m.whistleDb = {};
    m.blockSamples = samples;
    return m;
}
} // namespace

void ZygoteDeessProcessor::reset()
{
    // Called with no block in progress; nothing is allocated, so any thread will do.
    for (auto& v : voices)
    {
        v.engine->restart();
        v.silentFor = kLongAgo;
        v.untouched = true;
    }
    for (auto& d : bypassDelay)
        d.reset();
    bypassMix = reader.bypassed() ? 1.0 : 0.0;
}

void ZygoteDeessProcessor::processBlock (juce::AudioBuffer<float>& buffer, juce::MidiBuffer&)
{
    process (buffer, reader.bypassed());
}

void ZygoteDeessProcessor::processBlockBypassed (juce::AudioBuffer<float>& buffer, juce::MidiBuffer&)
{
    // A host with a bypass of its own: the same path as the plug-in's Bypass. The engines go on
    // hearing the input, so nothing old comes out when the host switches back.
    process (buffer, true);
}

void ZygoteDeessProcessor::process (juce::AudioBuffer<float>& buffer, bool bypassed)
{
    juce::ScopedNoDenormals noDenormals;
    const int numSamples = buffer.getNumSamples(), most = (int) preProcess.size();
    if (voices.empty() || numSamples == 0)
        return; // not prepared, or nothing to do
    juce::AudioProcessLoadMeasurer::ScopedTimer loadTimer (loadMeasurer, numSamples);
    // An offline render starts from nothing even in a host that goes straight from playing to rendering:
    // the same project gives the same file, whatever was played before.
    const bool offline = isNonRealtime();
    if (offline && ! wasOffline)
        reset();
    wasOffline = offline;
    if (numSamples <= most)
        return processPart (buffer, bypassed);
    // The host exceeds the block size it announced: parts of that size, and still no allocation.
    for (int start = 0; start < numSamples; start += most)
    {
        juce::AudioBuffer<float> part (buffer.getArrayOfWritePointers(), buffer.getNumChannels(), start, juce::jmin (most, numSamples - start));
        processPart (part, bypassed);
    }
}

void ZygoteDeessProcessor::processPart (juce::AudioBuffer<float>& buffer, bool bypassed)
{
    const int numSamples = buffer.getNumSamples();
    auto mainBus = getBusBuffer (buffer, true, 0);
    const int channels = juce::jmin (mainBus.getNumChannels(), (int) bypassDelay.size());

    const auto p = reader.read();
    const bool changed = ! sameParameters (p, lastParameters);
    lastParameters = p;
    for (auto& v : voices)
        v.engine->setParameters (p);
    desiredLatency.store (dsp::ZydaProcessor::latencyFor (p, getSampleRate()));

    if (const double learn = learnRequest.exchange (0.0); learn > 0.0)
    {
        mainEngine().startLearning (learn);
        learnedShared = false;
    }
    if (customRestorePending.exchange (false))
        setCustomProfileOnAll ({ customS.load(), customSh.load(), customRel.load(), customRise.load(), customDuration.load() });

    // Mono view of a block for the editor's spectrum: each pair as its mid, the pairs summed.
    const auto monoSample = [&] (int i)
    {
        float sum = 0.0f;
        for (const auto& v : voices)
            if (v.channels.first < channels)
                sum += v.channels.second >= 0 && v.channels.second < channels
                         ? 0.5f * (mainBus.getSample (v.channels.first, i) + mainBus.getSample (v.channels.second, i))
                         : mainBus.getSample (v.channels.first, i);
        return sum;
    };
    for (int i = 0; i < numSamples; ++i)
        preProcess[(std::size_t) i] = monoSample (i);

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
    const bool scSilent = scChannels == 0 || p.sidechain == dsp::SidechainSource::Internal || isSilent (sc, scChannels, numSamples);

    // Keep the input for the bypass path before the engines overwrite it. The delay lines always
    // run, so a bypass switch is instant and click-free (10 ms crossfade).
    const bool needDry = bypassed || bypassMix > 0.0;
    for (int ch = 0; ch < channels; ++ch)
    {
        const float* data = mainBus.getReadPointer (ch);
        for (int i = 0; i < numSamples; ++i)
            bypassDelay[(std::size_t) ch].push ((double) data[i]);
    }

    // The engines. One that has had only digital silence for its latency and a second more holds
    // nothing but silence: it rests until a signal or a new setting arrives, and its output is the
    // silence already in the buffer.
    const juce::int64 restAfter = (juce::int64) (getSampleRate() + mainEngine().latencySamples());
    dsp::ZydaMeters shown;
    bool haveShown = false;
    int atRestNow = 0;
    for (auto& v : voices)
    {
        const int n = v.channels.size();
        if (v.channels.first >= channels || v.channels.second >= channels)
            continue;
        float* io[2] { mainBus.getWritePointer (v.channels.first), n > 1 ? mainBus.getWritePointer (v.channels.second) : nullptr };
        const bool silent = scSilent && (v.untouched || ! changed) && isSilent (io, n, numSamples);
        v.silentFor = silent ? std::min (v.silentFor, kLongAgo) + numSamples : 0;
        dsp::ZydaMeters m;
        if (v.silentFor > restAfter)
        {
            ++atRestNow;
            m = atRest (v.engine->meters(), numSamples);
        }
        else
        {
            v.untouched = false;
            v.engine->process (io, n, numSamples, scChannels > 0 ? sc : nullptr, scChannels);
            m = v.engine->meters();
        }
        // The editor follows the group with the loudest sibilant of the moment, the main one otherwise.
        const bool isMain = &v == &voices[(std::size_t) mainVoice];
        const float in = haveShown ? std::max (shown.inputPeakDb, m.inputPeakDb) : m.inputPeakDb;
        const float out = haveShown ? std::max (shown.outputPeakDb, m.outputPeakDb) : m.outputPeakDb;
        if (! haveShown || (m.eventActive && (! shown.eventActive || m.inputRmsDb > shown.inputRmsDb)) || (isMain && ! shown.eventActive))
            shown = m;
        shown.inputPeakDb = in;
        shown.outputPeakDb = out;
        haveShown = true;
    }
    resting.store (atRestNow);

    for (const int ch : delayedOnly)
    {
        if (ch >= channels)
            continue;
        auto* data = mainBus.getWritePointer (ch);
        for (int i = 0; i < numSamples; ++i)
            data[i] = (float) bypassDelay[(std::size_t) ch].read (latency + (numSamples - 1 - i));
    }

    if (needDry)
    {
        for (int i = 0; i < numSamples; ++i)
        {
            bypassMix = bypassed ? std::min (1.0, bypassMix + bypassStep) : std::max (0.0, bypassMix - bypassStep);
            for (int ch = 0; ch < channels; ++ch)
            {
                auto* data = mainBus.getWritePointer (ch);
                const double dry = bypassDelay[(std::size_t) ch].read (latency + (numSamples - 1 - i));
                data[i] = (float) ((1.0 - bypassMix) * data[i] + bypassMix * dry);
            }
        }
    }

    // Meters and scope for the editor (dropped when the editor is not reading).
    {
        const auto scope = meterFifo.write (1);
        if (scope.blockSize1 > 0 && haveShown)
            meterRing[(std::size_t) scope.startIndex1] = shown;
    }
    {
        const auto w = scopeFifo.write (numSamples);
        auto copy = [&] (int start, int size, int offset)
        {
            for (int k = 0; k < size; ++k)
            {
                const int i = offset + k;
                scopeIn[(std::size_t) (start + k)] = preProcess[(std::size_t) i];
                scopeOut[(std::size_t) (start + k)] = monoSample (i);
            }
        };
        copy (w.startIndex1, w.blockSize1, 0);
        copy (w.startIndex2, w.blockSize2, w.blockSize1);
    }

    if (mainEngine().hasCustomProfile() && ! mainEngine().isLearning())
    {
        publishCustomProfile();
        if (! learnedShared)
        {
            const auto c = mainEngine().customProfile();
            for (auto& v : voices)
                if (v.engine.get() != &mainEngine())
                    v.engine->setCustomProfile (c);
            learnedShared = true;
        }
    }
}

void ZygoteDeessProcessor::setCustomProfileOnAll (const dsp::ZydaProcessor::CustomProfile& c) noexcept
{
    for (auto& v : voices)
        v.engine->setCustomProfile (c);
}

void ZygoteDeessProcessor::publishCustomProfile() noexcept
{
    const auto c = mainEngine().customProfile();
    customS.store (c.sPeakHz);
    customSh.store (c.shPeakHz);
    customRel.store (c.typicalRelDb);
    customRise.store (c.riseMs);
    customDuration.store (c.durationMs);
    customAvailable.store (true);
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
    // Sessions saved before the Neural engine existed (state version 1 and 2) go on with the engine they were made with.
    if (! present.contains (params::id::engine))
        if (auto* e = state.getParameter (params::id::engine))
            e->setValueNotifyingHost (e->convertTo0to1 ((float) (int) dsp::DetectorEngine::Classic));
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
