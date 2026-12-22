// zygote_host: runs any VST3 plug-in offline on a WAV file, for measurements at equal work against
// other de-essers (Research/Python/benchmark_rivals.py). Parameters are set by name, either as a
// normalised value or as the text the plug-in itself shows ("-20 dB", "Split").
//
//   zygote_host --list <plugin.vst3> [--type name]
//   zygote_host <plugin.vst3> <in.wav> <out.wav> [--type name] [--set "Name=0.25"]... [--text "Name=-20 dB"]...
//               [--block 512] [--info info.json] [--load-state f] [--save-state f]
//   zygote_host --state <plugin.vst3> <out-file> [--type name]     (the plug-in's default state)
//
// --type picks one plug-in of a shell (Waves). The output keeps the plug-in's latency, which is
// written to --info together with the processing time.
#include <juce_audio_formats/juce_audio_formats.h>
#include <juce_audio_processors/juce_audio_processors.h>

#include <chrono>
#include <cstdio>

namespace
{
int fail (const juce::String& message)
{
    std::fprintf (stderr, "%s\n", message.toRawUTF8());
    return 1;
}

std::unique_ptr<juce::AudioPluginInstance> load (const juce::String& path, const juce::String& type, double fs, int block, juce::String& error)
{
    juce::VST3PluginFormat format;
    juce::OwnedArray<juce::PluginDescription> types;
    format.findAllTypesForFile (types, path);
    for (auto* t : types)
        if (type.isEmpty() || t->name.equalsIgnoreCase (type))
            return format.createInstanceFromDescription (*t, fs, block, error);
    error = "no plug-in" + (type.isEmpty() ? juce::String() : " named " + type) + " in " + path + " (" + juce::String (types.size()) + " types)";
    return nullptr;
}

juce::AudioProcessorParameter* find (juce::AudioPluginInstance& p, const juce::String& name)
{
    for (auto* prm : p.getParameters())
        if (prm->getName (256).trim().equalsIgnoreCase (name.trim()))
            return prm;
    return nullptr;
}

bool stereoLayout (juce::AudioPluginInstance& p, int channels)
{
    auto layout = p.getBusesLayout();
    if (layout.inputBuses.isEmpty() || layout.outputBuses.isEmpty())
        return false;
    const auto set = channels == 1 ? juce::AudioChannelSet::mono() : juce::AudioChannelSet::stereo();
    layout.inputBuses.getReference (0) = set;
    layout.outputBuses.getReference (0) = set;
    for (int i = 1; i < layout.inputBuses.size(); ++i)
        layout.inputBuses.getReference (i) = juce::AudioChannelSet::disabled(); // no external sidechain
    return p.setBusesLayout (layout);
}
} // namespace

int main (int argc, char** argv)
{
    juce::ScopedJuceInitialiser_GUI gui;
    juce::StringArray args;
    for (int i = 1; i < argc; ++i)
        args.add (juce::String::fromUTF8 (argv[i]));
    auto option = [&args] (const juce::String& name) { const int i = args.indexOf (name); return i >= 0 && i + 1 < args.size() ? args[i + 1] : juce::String(); };
    const juce::String type = option ("--type");

    if (args.size() >= 3 && args[0] == "--state")
    {
        juce::String error;
        auto p = load (args[1], type, 48000.0, 512, error);
        if (p == nullptr)
            return fail (error);
        juce::MemoryBlock state;
        p->getStateInformation (state);
        return juce::File (args[2]).replaceWithData (state.getData(), state.getSize()) ? 0 : fail ("cannot write " + args[2]);
    }
    if (args.size() >= 2 && args[0] == "--list")
    {
        juce::VST3PluginFormat format;
        juce::OwnedArray<juce::PluginDescription> types;
        format.findAllTypesForFile (types, args[1]);
        for (auto* t : types)
            std::printf ("type: %s | %s | %s\n", t->name.toRawUTF8(), t->manufacturerName.toRawUTF8(), t->version.toRawUTF8());
        juce::String error;
        auto p = load (args[1], type, 48000.0, 512, error);
        if (p == nullptr)
            return fail (error);
        for (auto* prm : p->getParameters())
            std::printf ("%d | %s | %.6f | %s | steps %d | %s\n", prm->getParameterIndex(), prm->getName (256).toRawUTF8(), prm->getValue(),
                         prm->getText (prm->getValue(), 256).toRawUTF8(), prm->getNumSteps(), prm->getLabel().toRawUTF8());
        return 0;
    }
    if (args.size() < 3)
        return fail ("usage: zygote_host <plugin.vst3> <in.wav> <out.wav> [--type name] [--set Name=v]... [--text Name=t]... [--block N] [--info f]");

    juce::AudioFormatManager formats;
    formats.registerBasicFormats();
    std::unique_ptr<juce::AudioFormatReader> reader (formats.createReaderFor (juce::File (args[1])));
    if (reader == nullptr)
        return fail ("cannot read " + args[1]);
    const double fs = reader->sampleRate;
    const int channels = (int) reader->numChannels, total = (int) reader->lengthInSamples;
    const int block = option ("--block").isNotEmpty() ? option ("--block").getIntValue() : 512;
    juce::AudioBuffer<float> input (channels, total);
    reader->read (&input, 0, total, 0, true, true);

    juce::String error;
    auto plugin = load (args[0], type, fs, block, error);
    if (plugin == nullptr)
        return fail (error);
    if (! stereoLayout (*plugin, channels) && ! stereoLayout (*plugin, 2))
        return fail ("no usable bus layout");
    const int pluginChannels = std::max (plugin->getTotalNumInputChannels(), plugin->getTotalNumOutputChannels());

    if (const auto file = option ("--load-state"); file.isNotEmpty())
    {
        juce::MemoryBlock state;
        if (! juce::File (file).loadFileAsData (state))
            return fail ("cannot read " + file);
        plugin->setStateInformation (state.getData(), (int) state.getSize());
    }
    for (int i = 0; i < args.size(); ++i)
    {
        if ((args[i] != "--set" && args[i] != "--text") || i + 1 >= args.size())
            continue;
        const auto name = args[i + 1].upToLastOccurrenceOf ("=", false, false);
        const auto value = args[i + 1].fromLastOccurrenceOf ("=", false, false);
        auto* prm = find (*plugin, name);
        if (prm == nullptr)
            return fail ("no parameter named " + name);
        const float v = args[i] == "--set" ? value.getFloatValue() : prm->getValueForText (value);
        prm->beginChangeGesture();
        prm->setValueNotifyingHost (juce::jlimit (0.0f, 1.0f, v));
        prm->endChangeGesture();
    }

    plugin->setNonRealtime (false);
    plugin->prepareToPlay (fs, block);
    // Some plug-ins apply parameter changes or report latency only once they run: one silent second first.
    juce::AudioBuffer<float> buffer (pluginChannels, block);
    juce::MidiBuffer midi;
    for (int b = 0; b < (int) (fs / block); ++b)
    {
        buffer.clear();
        plugin->processBlock (buffer, midi);
    }
    const int latency = plugin->getLatencySamples();

    juce::AudioBuffer<float> output (channels, total + latency + block);
    double busy = 0.0;
    for (int start = 0; start < total + latency; start += block)
    {
        buffer.clear();
        const int n = std::max (0, std::min (block, total - start));
        for (int ch = 0; ch < pluginChannels; ++ch)
            if (n > 0)
                buffer.copyFrom (ch, 0, input, std::min (ch, channels - 1), start, n);
        const auto t0 = std::chrono::steady_clock::now();
        plugin->processBlock (buffer, midi);
        busy += std::chrono::duration<double> (std::chrono::steady_clock::now() - t0).count();
        for (int ch = 0; ch < channels; ++ch)
            output.copyFrom (ch, start, buffer, std::min (ch, pluginChannels - 1), 0, block);
    }
    if (const auto file = option ("--save-state"); file.isNotEmpty())
    {
        juce::MemoryBlock state;
        plugin->getStateInformation (state);
        juce::File (file).replaceWithData (state.getData(), state.getSize());
    }
    plugin->releaseResources();

    const juce::File out (args[2]);
    out.deleteFile();
    juce::WavAudioFormat wav;
    std::unique_ptr<juce::AudioFormatWriter> writer (wav.createWriterFor (new juce::FileOutputStream (out), fs, (unsigned) channels, 32, {}, 0));
    if (writer == nullptr || ! writer->writeFromAudioSampleBuffer (output, 0, total + latency))
        return fail ("cannot write " + args[2]);
    writer.reset();

    if (const auto info = option ("--info"); info.isNotEmpty())
        juce::File (info).replaceWithText ("{\"latency_samples\": " + juce::String (latency) + ", \"name\": \"" + plugin->getName() + "\", \"seconds_processing\": "
                                           + juce::String (busy, 6) + ", \"seconds_audio\": " + juce::String (total / fs, 6) + "}");
    return 0;
}
