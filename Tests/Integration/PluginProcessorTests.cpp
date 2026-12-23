// Plugin integration tests (JUCE side): layouts, parameters, latency reporting, state, bypass.
#include "PluginEditor/PluginEditor.h"
#include "PluginProcessor/ChannelGroups.h"
#include "PluginProcessor/PluginProcessor.h"
#include "UI/Displays.h"

#include <catch2/catch_test_macros.hpp>
#include <catch2/generators/catch_generators.hpp>

namespace
{
void setParam (zygote::ZygoteDeessProcessor& p, const char* id, float value)
{
    auto* prm = p.getState().getParameter (id);
    REQUIRE (prm != nullptr);
    prm->setValueNotifyingHost (prm->convertTo0to1 (value));
}

void processSeconds (zygote::ZygoteDeessProcessor& p, double seconds, int block = 256)
{
    juce::AudioBuffer<float> buffer (2, block);
    juce::MidiBuffer midi;
    juce::Random rng (1);
    const int blocks = (int) (seconds * p.getSampleRate() / block);
    for (int b = 0; b < blocks; ++b)
    {
        for (int ch = 0; ch < 2; ++ch)
            for (int i = 0; i < block; ++i)
                buffer.setSample (ch, i, 0.05f * (rng.nextFloat() * 2.0f - 1.0f));
        p.processBlock (buffer, midi);
    }
}

/** Something to de-ess: 200 ms of a buzzing vowel, then 120 ms of bright noise, over and over. */
juce::AudioBuffer<float> voice (int channels, double seconds, int seed = 3)
{
    const int n = (int) (seconds * 48000.0);
    juce::AudioBuffer<float> b (channels, n);
    for (int ch = 0; ch < channels; ++ch)
    {
        juce::Random rng (seed + ch);
        float last = 0.0f;
        for (int i = 0; i < n; ++i)
        {
            const double cycle = std::fmod (i / 48000.0, 0.36);
            float v = 0.0f;
            if (cycle < 0.2)
                for (int k = 1; k < 20; ++k)
                    v += (float) (0.08 / k * std::sin (juce::MathConstants<double>::twoPi * 140.0 * k * i / 48000.0));
            const float w = rng.nextFloat() * 2.0f - 1.0f;
            if (cycle > 0.21 && cycle < 0.33)
                v += 0.12f * (w - last);
            last = w;
            b.setSample (ch, i, v * (1.0f - 0.07f * (float) ch));
        }
    }
    return b;
}

/** Runs a buffer through the plug-in in blocks and returns the output (latency included). */
juce::AudioBuffer<float> play (zygote::ZygoteDeessProcessor& p, const juce::AudioBuffer<float>& in, int block = 512)
{
    juce::AudioBuffer<float> out (in);
    juce::MidiBuffer midi;
    for (int start = 0; start < out.getNumSamples(); start += block)
    {
        juce::AudioBuffer<float> view (out.getArrayOfWritePointers(), out.getNumChannels(), start, juce::jmin (block, out.getNumSamples() - start));
        p.processBlock (view, midi);
    }
    return out;
}

void prepare (zygote::ZygoteDeessProcessor& p, const juce::AudioChannelSet& layout, double fs = 48000.0, int block = 512)
{
    juce::AudioProcessor::BusesLayout l;
    l.inputBuses.add (layout);
    l.inputBuses.add (juce::AudioChannelSet::disabled());
    l.outputBuses.add (layout);
    REQUIRE (p.setBusesLayout (l));
    p.setRateAndBufferSizeDetails (fs, block);
    p.prepareToPlay (fs, block);
}

bool same (const juce::AudioBuffer<float>& a, int channelA, const juce::AudioBuffer<float>& b, int channelB, int offsetB = 0)
{
    for (int i = 0; i < juce::jmin (a.getNumSamples(), b.getNumSamples() - offsetB); ++i)
        if (a.getSample (channelA, i) != b.getSample (channelB, i + offsetB))
            return false;
    return true;
}

/** Where two buffers part (-1: nowhere), for the messages of a failed test. */
int partAt (const juce::AudioBuffer<float>& a, const juce::AudioBuffer<float>& b)
{
    for (int i = 0; i < juce::jmin (a.getNumSamples(), b.getNumSamples()); ++i)
        if (a.getSample (0, i) != b.getSample (0, i))
            return i;
    return -1;
}

float value (zygote::ZygoteDeessProcessor& p, const char* id) { return p.getState().getRawParameterValue (id)->load(); }

/** One finished edit, as a knob makes it. */
void edit (zygote::ZygoteDeessProcessor& p, const char* id, float v)
{
    auto* prm = p.getState().getParameter (id);
    prm->beginChangeGesture();
    prm->setValueNotifyingHost (prm->convertTo0to1 (v));
    prm->endChangeGesture();
}
} // namespace

TEST_CASE ("Plugin exposes every ZYDA parameter plus bypass", "[plugin]")
{
    juce::ScopedJuceInitialiser_GUI juce;
    zygote::ZygoteDeessProcessor p;
    REQUIRE (p.getParameters().size() == (int) zygote::dsp::parameterSpecs().size() + 1);
    REQUIRE (p.getBypassParameter() != nullptr);
    for (const auto& s : zygote::dsp::parameterSpecs())
        REQUIRE (p.getState().getParameter (s.id) != nullptr);
}

TEST_CASE ("Bus layouts: mono and stereo, optional sidechain", "[plugin]")
{
    juce::ScopedJuceInitialiser_GUI juce;
    zygote::ZygoteDeessProcessor p;
    juce::AudioProcessor::BusesLayout stereo;
    stereo.inputBuses.add (juce::AudioChannelSet::stereo());
    stereo.inputBuses.add (juce::AudioChannelSet::disabled());
    stereo.outputBuses.add (juce::AudioChannelSet::stereo());
    REQUIRE (p.checkBusesLayoutSupported (stereo));
    auto withSc = stereo;
    withSc.inputBuses.getReference (1) = juce::AudioChannelSet::stereo();
    REQUIRE (p.checkBusesLayoutSupported (withSc));
    auto mismatch = stereo;
    mismatch.outputBuses.getReference (0) = juce::AudioChannelSet::mono();
    REQUIRE_FALSE (p.checkBusesLayoutSupported (mismatch));
    auto ambisonic = stereo;
    ambisonic.inputBuses.getReference (0) = ambisonic.outputBuses.getReference (0) = juce::AudioChannelSet::ambisonic (1);
    REQUIRE_FALSE (p.checkBusesLayoutSupported (ambisonic));
}

TEST_CASE ("Surround layouts: every channel has exactly one place, mirrored speakers share an engine", "[plugin][surround]")
{
    using S = juce::AudioChannelSet;
    struct Expected { S layout; int engines, lfe; };
    juce::ScopedJuceInitialiser_GUI juce;
    zygote::ZygoteDeessProcessor p;
    for (const auto& e : { Expected { S::mono(), 1, 0 }, Expected { S::stereo(), 1, 0 }, Expected { S::createLCR(), 2, 0 },
                           Expected { S::quadraphonic(), 2, 0 }, Expected { S::create5point1(), 3, 1 }, Expected { S::create7point1(), 4, 1 },
                           Expected { S::create7point1point4(), 6, 1 }, Expected { S::create9point1point6(), 8, 1 },
                           Expected { S::discreteChannels (5), 3, 0 } })
    {
        INFO (e.layout.getDescription());
        const auto g = zygote::channelGroups (e.layout);
        REQUIRE ((int) g.groups.size() == e.engines);
        REQUIRE ((int) g.delayedOnly.size() == e.lfe);
        std::vector<int> seen ((std::size_t) e.layout.size(), 0);
        for (const auto& q : g.groups)
        {
            ++seen[(std::size_t) q.first];
            if (q.second >= 0)
                ++seen[(std::size_t) q.second];
        }
        for (const int c : g.delayedOnly)
            ++seen[(std::size_t) c];
        for (const int count : seen)
            REQUIRE (count == 1);
        prepare (p, e.layout);
        REQUIRE (p.numEngines() == e.engines);
    }
}

TEST_CASE ("Surround: a pair sounds like the stereo plug-in, the centre like the mono one, the LFE is only delayed", "[plugin][surround]")
{
    juce::ScopedJuceInitialiser_GUI juce;
    const bool ahead = GENERATE (false, true);
    zygote::ZygoteDeessProcessor surround, stereo, mono;
    for (auto* p : { &surround, &stereo, &mono })
        if (ahead)
            for (const char* id : { "leveler", "whistle", "levelerLookahead" })
                setParam (*p, id, 1.0f);
    prepare (surround, juce::AudioChannelSet::create5point1());
    prepare (stereo, juce::AudioChannelSet::stereo());
    prepare (mono, juce::AudioChannelSet::mono());
    const int latency = surround.getLatencySamples();
    REQUIRE (latency == (ahead ? 14400 : 240));

    const auto in = voice (6, 3.0);
    const auto pick = [&in] (std::initializer_list<int> channels)
    {
        juce::AudioBuffer<float> b ((int) channels.size(), in.getNumSamples());
        int to = 0;
        for (const int c : channels)
            b.copyFrom (to++, 0, in, c, 0, in.getNumSamples());
        return b;
    };
    const auto out = play (surround, in);
    const auto front = play (stereo, pick ({ 0, 1 }));
    prepare (stereo, juce::AudioChannelSet::stereo());
    const auto rear = play (stereo, pick ({ 4, 5 }));
    const auto centre = play (mono, pick ({ 2 }));
    REQUIRE (same (front, 0, out, 0));
    REQUIRE (same (front, 1, out, 1));
    REQUIRE (same (centre, 0, out, 2));
    REQUIRE (same (rear, 0, out, 4));
    REQUIRE (same (rear, 1, out, 5));
    REQUIRE (same (in, 3, out, 3, latency));
    REQUIRE_FALSE (same (in, 0, out, 0, latency)); // and it does something
}

TEST_CASE ("Silence: engines rest on it, and a render does not depend on the silent blocks before it", "[plugin][silence]")
{
    juce::ScopedJuceInitialiser_GUI juce;
    const auto in = voice (2, 3.0);
    juce::AudioBuffer<float> silent (2, 7 * 512);
    silent.clear();
    zygote::ZygoteDeessProcessor a, b;
    prepare (a, juce::AudioChannelSet::stereo());
    prepare (b, juce::AudioChannelSet::stereo());
    REQUIRE (play (b, silent).getMagnitude (0, silent.getNumSamples()) == 0.0f);
    REQUIRE (b.numResting() == 1);
    // A setting changed before the first sound is simply the setting: no fade at the start.
    for (auto* p : { &a, &b })
        setParam (*p, "performance", 3.0f);
    prepare (a, juce::AudioChannelSet::stereo());
    play (b, silent);
    b.syncLatencyToHost();
    REQUIRE (b.getLatencySamples() == a.getLatencySamples());
    const auto direct = play (a, in), late = play (b, in);
    REQUIRE (same (direct, 0, late, 0));
    REQUIRE (b.numResting() == 0);

    // After a pause of digital silence it rests again, its output is silence, and the next sibilants are
    // treated like those of an engine that has been kept awake by an inaudible hiss (-200 dB).
    juce::AudioBuffer<float> pause (2, 3 * 48000), hiss (2, 3 * 48000);
    pause.clear();
    for (int ch = 0; ch < 2; ++ch)
        for (int i = 0; i < hiss.getNumSamples(); ++i)
            hiss.setSample (ch, i, (i % 2 == 0 ? 1.0e-10f : -1.0e-10f));
    const auto rest = play (a, pause);
    play (b, hiss);
    REQUIRE (a.numResting() == 1);
    REQUIRE (b.numResting() == 0);
    REQUIRE (rest.getMagnitude (24000, rest.getNumSamples() - 24000) == 0.0f);
    const auto after = play (a, in), awake = play (b, in);
    double e1 = 0.0, e2 = 0.0;
    for (int i = 0; i < after.getNumSamples(); ++i)
    {
        e1 += std::pow ((double) after.getSample (0, i), 2.0);
        e2 += std::pow ((double) awake.getSample (0, i), 2.0);
    }
    REQUIRE (std::abs (10.0 * std::log10 (e1 / e2)) < 0.1);
}

TEST_CASE ("Blocks: a host that exceeds the size it announced gets the same sound, and its own bypass leaves nothing old", "[plugin][blocks]")
{
    juce::ScopedJuceInitialiser_GUI juce;
    const auto in = voice (2, 2.5);
    zygote::ZygoteDeessProcessor a, b;
    for (auto* p : { &a, &b })
    {
        setParam (*p, "leveler", 1.0f);
        setParam (*p, "levelerLookahead", 1.0f); // the longest memory there is: 300 ms
        prepare (*p, juce::AudioChannelSet::stereo(), 48000.0, 128);
    }
    const auto announced = play (a, in, 128);
    REQUIRE (same (announced, 0, play (b, in, 1000), 0)); // 1000 = seven parts of 128 and one of 104
    REQUIRE (announced.getMagnitude (0, announced.getNumSamples()) > 0.0f);

    // One second with the host's own bypass: the dry input, late by the latency. After it the output is
    // that of a plug-in that was never bypassed, from the end of the 10 ms fade on.
    prepare (a, juce::AudioChannelSet::stereo(), 48000.0, 480);
    prepare (b, juce::AudioChannelSet::stereo(), 48000.0, 480);
    const auto never = play (a, in, 480);
    juce::AudioBuffer<float> out (in);
    juce::MidiBuffer midi;
    const int from = 24000, to = 72000;
    for (int start = 0; start < out.getNumSamples(); start += 480)
    {
        juce::AudioBuffer<float> view (out.getArrayOfWritePointers(), 2, start, 480);
        start >= from && start < to ? b.processBlockBypassed (view, midi) : b.processBlock (view, midi);
    }
    const int latency = b.getLatencySamples();
    REQUIRE (latency == 14400);
    for (int i = from + 960; i < to; ++i)
        REQUIRE (out.getSample (0, i) == in.getSample (0, i - latency));
    for (int i = to + 960; i < out.getNumSamples(); ++i)
        REQUIRE (out.getSample (0, i) == never.getSample (0, i));
}

TEST_CASE ("Restart: nothing old comes out after a stop, and an offline render does not depend on what was played before", "[plugin][restart]")
{
    juce::ScopedJuceInitialiser_GUI juce;
    const auto in = voice (2, 2.5), before = voice (2, 1.7, 11);
    const bool ahead = GENERATE (false, true);
    zygote::ZygoteDeessProcessor fresh, used;
    for (auto* p : { &fresh, &used })
    {
        setParam (*p, "leveler", ahead ? 1.0f : 0.0f);
        setParam (*p, "levelerLookahead", ahead ? 1.0f : 0.0f);
        prepare (*p, juce::AudioChannelSet::stereo());
    }
    const auto expected = play (fresh, in);

    // A host that suspends the plug-in at stop (VST3 setProcessing), in the middle of a sound.
    play (used, before);
    used.reset();
    juce::AudioBuffer<float> silent (2, 512);
    silent.clear();
    REQUIRE (play (used, silent).getMagnitude (0, 512) == 0.0f);
    used.reset();
    INFO ((ahead ? "Listen Ahead" : "default settings"));
    REQUIRE (partAt (expected, play (used, in)) == -1);

    // The same instance goes from playing to rendering without being prepared again.
    play (used, before);
    used.setNonRealtime (true);
    REQUIRE (partAt (expected, play (used, in)) == -1);
    used.setNonRealtime (false);
    REQUIRE (used.numResting() == 0);
}

TEST_CASE ("Undo and redo: one step per edit, a preset is one step, listening is not an edit", "[plugin][history]")
{
    juce::ScopedJuceInitialiser_GUI juce;
    zygote::ZygoteDeessProcessor p;
    auto& h = p.getEditHistory();
    REQUIRE_FALSE (h.canUndo());
    edit (p, "threshold", -20.0f);
    edit (p, "threshold", -25.0f);
    edit (p, "listen", 2.0f);
    REQUIRE (h.getNumUndoSteps() == 2);
    REQUIRE (h.undo());
    REQUIRE (std::abs (value (p, "threshold") + 20.0f) < 0.01f);
    REQUIRE (h.undo());
    REQUIRE (std::abs (value (p, "threshold") + 12.0f) < 0.01f);
    REQUIRE (value (p, "listen") == 2.0f); // still listening
    REQUIRE_FALSE (h.canUndo());
    REQUIRE (h.redo());
    REQUIRE (std::abs (value (p, "threshold") + 20.0f) < 0.01f);

    const auto name = p.getPresetManager().getCurrentName();
    h.beginAction();
    REQUIRE (p.getPresetManager().load (11));
    h.endAction();
    REQUIRE (p.getPresetManager().getCurrentName() != name);
    REQUIRE (h.undo());
    REQUIRE (std::abs (value (p, "threshold") + 20.0f) < 0.01f);
    REQUIRE (p.getPresetManager().getCurrentName() == name);
}

TEST_CASE ("A/B compare: two complete settings, saved with the session", "[plugin][history][state]")
{
    juce::ScopedJuceInitialiser_GUI juce;
    zygote::ZygoteDeessProcessor p;
    auto& h = p.getEditHistory();
    edit (p, "threshold", -20.0f);
    h.selectSlot (1);
    edit (p, "threshold", -6.0f);
    edit (p, "leveler", 1.0f);
    h.selectSlot (0);
    REQUIRE (std::abs (value (p, "threshold") + 20.0f) < 0.01f);
    REQUIRE (value (p, "leveler") < 0.5f);
    juce::MemoryBlock blob;
    p.getStateInformation (blob);

    zygote::ZygoteDeessProcessor q;
    q.setStateInformation (blob.getData(), (int) blob.getSize());
    REQUIRE (q.getEditHistory().getActiveSlot() == 0);
    REQUIRE (std::abs (value (q, "threshold") + 20.0f) < 0.01f);
    q.getEditHistory().selectSlot (1);
    REQUIRE (std::abs (value (q, "threshold") + 6.0f) < 0.01f);
    REQUIRE (value (q, "leveler") > 0.5f);
    q.getEditHistory().copyToOtherSlot();
    q.getEditHistory().selectSlot (0);
    REQUIRE (std::abs (value (q, "threshold") + 6.0f) < 0.01f);
}

TEST_CASE ("Frequency display: the edges of the band can be dragged, one drag is one undo step", "[plugin][editor]")
{
    juce::ScopedJuceInitialiser_GUI juce;
    zygote::ZygoteDeessProcessor p;
    zygote::ui::SpectrumDisplay d;
    d.setSize (600, 200);
    d.setBandParameters (p.getState().getParameter ("freqLow"), p.getState().getParameter ("freqHigh"));
    const auto refresh = [&] { d.setState ({}, value (p, "freqLow"), value (p, "freqHigh"), 20.0, 20000.0, 48000.0); };
    refresh();
    const auto at = [&d] (float x, float downX)
    {
        const auto now = juce::Time::getCurrentTime();
        return juce::MouseEvent (juce::Desktop::getInstance().getMainMouseSource(), { x, 100.0f }, juce::ModifierKeys::leftButtonModifier,
                                 0.0f, 0.0f, 0.0f, 0.0f, 0.0f, &d, &d, now, { downX, 100.0f }, now, 1, x != downX);
    };
    const auto drag = [&] (float from, float to)
    {
        d.mouseDown (at (from, from));
        for (int i = 1; i <= 10; ++i)
            d.mouseDrag (at (from + (to - from) * (float) i / 10.0f, from));
        d.mouseUp (at (to, from));
        refresh();
    };
    drag (d.handleX (0) + 2.0f, d.handleX (0) + 60.0f);
    const float low = value (p, "freqLow");
    REQUIRE (low > 2500.0f);
    REQUIRE (p.getEditHistory().getNumUndoSteps() == 1);
    drag (d.handleX (0), 590.0f); // against the upper edge: it stops below it
    REQUIRE (value (p, "freqLow") <= 0.8f * value (p, "freqHigh") + 1.0f);
    drag (300.0f, 500.0f); // nowhere near an edge: nothing
    REQUIRE (p.getEditHistory().getNumUndoSteps() == 2);
    REQUIRE (p.getEditHistory().undo());
    REQUIRE (std::abs (value (p, "freqLow") - low) < 1.0f);
    refresh();
    d.mouseDoubleClick (at (d.handleX (0), d.handleX (0)));
    REQUIRE (std::abs (value (p, "freqLow") - 2000.0f) < 1.0f);
}

TEST_CASE ("Latency is reported to the host for every performance mode", "[plugin][latency]")
{
    juce::ScopedJuceInitialiser_GUI juce;
    zygote::ZygoteDeessProcessor p;
    setParam (p, "performance", 0.0f); // Zero Latency
    p.setPlayConfigDetails (2, 2, 48000.0, 256);
    p.prepareToPlay (48000.0, 256);
    REQUIRE (p.getLatencySamples() == 0);

    // Switching mode while running: the new latency is reported from the message thread.
    setParam (p, "performance", 3.0f); // High Quality: STFT 512 + lookahead 5 ms (< N/2)
    processSeconds (p, 0.05);
    p.syncLatencyToHost(); // what the 20 Hz message-thread timer does
    REQUIRE (p.getLatencySamples() == 512);
}

TEST_CASE ("State round trip keeps parameters and the learned custom profile", "[plugin][state]")
{
    juce::ScopedJuceInitialiser_GUI juce;
    zygote::ZygoteDeessProcessor a;
    setParam (a, "threshold", -20.0f);
    setParam (a, "mode", 7.0f);
    juce::MemoryBlock blob;
    a.getStateInformation (blob);
    zygote::ZygoteDeessProcessor b;
    b.setStateInformation (blob.getData(), (int) blob.getSize());
    REQUIRE (std::abs (b.getState().getRawParameterValue ("threshold")->load() + 20.0f) < 0.01f);
    REQUIRE ((int) b.getState().getRawParameterValue ("mode")->load() == 7);
}

TEST_CASE ("A session saved before 0.3.0 opens with S Leveler and De-Whistle off", "[plugin][state]")
{
    juce::ScopedJuceInitialiser_GUI juce;
    zygote::ZygoteDeessProcessor a;
    setParam (a, "threshold", -20.0f);
    juce::MemoryBlock blob;
    a.getStateInformation (blob);
    // The layout of the state is the one of 0.2.0; only the new parameters have to go.
    auto xml = juce::AudioProcessor::getXmlFromBinary (blob.getData(), (int) blob.getSize());
    REQUIRE (xml != nullptr);
    int removed = 0;
    for (const char* id : { "leveler", "levelerTarget", "levelerEvenness", "levelerLift", "whistle", "whistleAmount" })
        if (auto* child = xml->getChildByAttribute ("id", id))
        {
            xml->removeChildElement (child, true);
            ++removed;
        }
    REQUIRE (removed == 6);
    juce::MemoryBlock old;
    juce::AudioProcessor::copyXmlToBinary (*xml, old);

    zygote::ZygoteDeessProcessor b; // an instance where everything new is on
    for (const char* id : { "leveler", "whistle" })
        setParam (b, id, 1.0f);
    setParam (b, "levelerTarget", -6.0f);
    b.setStateInformation (old.getData(), (int) old.getSize());
    auto value = [&b] (const char* id) { return b.getState().getRawParameterValue (id)->load(); };
    REQUIRE (value ("leveler") < 0.5f);
    REQUIRE (value ("whistle") < 0.5f);
    REQUIRE (std::abs (value ("levelerTarget") + 12.0f) < 0.01f);
    REQUIRE (std::abs (value ("threshold") + 20.0f) < 0.01f);
}

TEST_CASE ("Sessions and presets from before the Neural engine keep the Classic one", "[plugin][state][engine]")
{
    juce::ScopedJuceInitialiser_GUI juce;
    zygote::ZygoteDeessProcessor a;
    setParam (a, "engine", 1.0f);
    juce::MemoryBlock blob;
    a.getStateInformation (blob);
    auto value = [] (zygote::ZygoteDeessProcessor& p) { return p.getState().getRawParameterValue ("engine")->load(); };

    zygote::ZygoteDeessProcessor b; // a session of this version comes back as it was
    setParam (b, "engine", 0.0f);
    b.setStateInformation (blob.getData(), (int) blob.getSize());
    REQUIRE (value (b) > 0.5f);

    auto xml = juce::AudioProcessor::getXmlFromBinary (blob.getData(), (int) blob.getSize());
    REQUIRE (xml != nullptr);
    auto* child = xml->getChildByAttribute ("id", "engine");
    REQUIRE (child != nullptr);
    xml->removeChildElement (child, true); // as 0.5.0 wrote it
    juce::MemoryBlock old;
    juce::AudioProcessor::copyXmlToBinary (*xml, old);
    zygote::ZygoteDeessProcessor c;
    setParam (c, "engine", 1.0f);
    c.setStateInformation (old.getData(), (int) old.getSize());
    REQUIRE (value (c) < 0.5f);
}

TEST_CASE ("The editor opens, shows every page and survives every size", "[plugin][editor]")
{
    juce::ScopedJuceInitialiser_GUI juce;
    zygote::ZygoteDeessProcessor p;
    p.setPlayConfigDetails (2, 2, 48000.0, 256);
    p.prepareToPlay (48000.0, 256);
    std::unique_ptr<juce::AudioProcessorEditor> base (p.createEditorAndMakeActive());
    auto* editor = dynamic_cast<zygote::ZygoteDeessEditor*> (base.get());
    REQUIRE (editor != nullptr);
    for (const float on : { 0.0f, 1.0f })
    {
        setParam (p, "leveler", on);
        setParam (p, "whistle", on);
        processSeconds (p, 0.2);
        for (const auto& [w, h] : { std::pair { 980, 648 }, std::pair { 1180, 780 }, std::pair { 1800, 1190 } })
        {
            editor->setSize (w, h);
            for (int page = 0; page < zygote::ZygoteDeessEditor::kNumPages; ++page)
            {
                editor->showPage ((zygote::ZygoteDeessEditor::Page) page);
                editor->refreshFromProcessor();
                REQUIRE (editor->createComponentSnapshot (editor->getLocalBounds()).isValid());
            }
        }
    }
    base.reset();
}

TEST_CASE ("Bypass outputs the input delayed by the reported latency", "[plugin][bypass]")
{
    juce::ScopedJuceInitialiser_GUI juce;
    const bool ahead = GENERATE (false, true); // 10 ms of lookahead, or the longest latency there is
    const double fs = GENERATE (48000.0, 192000.0);
    zygote::ZygoteDeessProcessor p;
    setParam (p, "performance", 2.0f);  // Balanced
    setParam (p, "lookahead", 4.0f);    // 10 ms
    setParam (p, "leveler", ahead ? 1.0f : 0.0f);
    setParam (p, "levelerLookahead", ahead ? 1.0f : 0.0f);
    setParam (p, "bypass", 1.0f);
    p.setPlayConfigDetails (2, 2, fs, 480);
    p.prepareToPlay (fs, 480);
    const int latency = p.getLatencySamples();
    REQUIRE (latency == juce::roundToInt ((ahead ? 0.3 : 0.01) * fs));
    const int n = latency + 48000;
    juce::AudioBuffer<float> input (2, n);
    for (int i = 0; i < n; ++i)
        for (int ch = 0; ch < 2; ++ch)
            input.setSample (ch, i, (float) std::sin (0.01 * i + ch));
    for (const bool hostBypass : { false, true })
    {
        p.prepareToPlay (fs, 480);
        juce::AudioBuffer<float> out (input);
        juce::MidiBuffer midi;
        for (int start = 0; start < n; start += 480)
        {
            juce::AudioBuffer<float> view (out.getArrayOfWritePointers(), 2, start, juce::jmin (480, n - start));
            hostBypass ? p.processBlockBypassed (view, midi) : p.processBlock (view, midi);
        }
        float worst = 0.0f;
        for (int i = latency + 2000; i < n; ++i)
            worst = std::max (worst, std::abs (out.getSample (0, i) - input.getSample (0, i - latency)));
        INFO ((hostBypass ? "host bypass" : "own bypass") << ", latency " << latency);
        REQUIRE (worst < 1.0e-6f);
    }
}
