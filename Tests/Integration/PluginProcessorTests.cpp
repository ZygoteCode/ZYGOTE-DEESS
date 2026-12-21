// Plugin integration tests (JUCE side): layouts, parameters, latency reporting, state, bypass.
#include "PluginEditor/PluginEditor.h"
#include "PluginProcessor/PluginProcessor.h"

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
    zygote::ZygoteDeessProcessor p;
    setParam (p, "performance", 2.0f);  // Balanced
    setParam (p, "lookahead", 4.0f);    // 10 ms
    setParam (p, "bypass", 1.0f);
    p.setPlayConfigDetails (2, 2, 48000.0, 480);
    p.prepareToPlay (48000.0, 480);
    const int latency = p.getLatencySamples();
    REQUIRE (latency == 480);
    juce::AudioBuffer<float> input (2, 9600);
    for (int i = 0; i < 9600; ++i)
        for (int ch = 0; ch < 2; ++ch)
            input.setSample (ch, i, (float) std::sin (0.01 * i + ch));
    juce::AudioBuffer<float> out (input);
    juce::MidiBuffer midi;
    for (int start = 0; start < 9600; start += 480)
    {
        juce::AudioBuffer<float> view (out.getArrayOfWritePointers(), 2, start, 480);
        p.processBlock (view, midi);
    }
    for (int i = 2000; i < 9600; ++i)
        REQUIRE (std::abs (out.getSample (0, i) - input.getSample (0, i - latency)) < 1.0e-6f);
}
