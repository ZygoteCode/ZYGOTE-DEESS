// zygote_ui_snapshot - renders the editor off-screen to a PNG after processing synthetic speech-like
// audio (vowels, /s/ bursts, /f/ bursts, a /t/ burst), so the interface can be reviewed without a host.
//
//   zygote_ui_snapshot <out.png> [width height [page [id=value]...]]
//
// page: easy, detection, dynamics, preservation, processing, stereo, output.
#include "PluginEditor/PluginEditor.h"
#include "PluginProcessor/PluginProcessor.h"

#include <cmath>

int main (int argc, char** argv)
{
    if (argc < 2)
    {
        std::printf ("usage: zygote_ui_snapshot <out.png> [width height [page [id=value]...]]\n");
        return 2;
    }
    const juce::File out (juce::File::getCurrentWorkingDirectory().getChildFile (argv[1]));
    const int width = argc >= 4 ? std::atoi (argv[2]) : 1180;
    const int height = argc >= 4 ? std::atoi (argv[3]) : 780;
    const juce::String pageName = argc >= 5 ? juce::String (argv[4]) : juce::String ("easy");

    juce::ScopedJuceInitialiser_GUI juceInit;
    zygote::ZygoteDeessProcessor processor;
    auto set = [&processor] (const char* pid, float v) {
        if (auto* p = processor.getState().getParameter (pid))
            p->setValueNotifyingHost (p->convertTo0to1 (v));
    };
    set ("threshold", -22.0f);
    set ("range", 9.0f);
    set ("mode", 5.0f);        // Intelligent Hybrid
    set ("performance", 2.0f); // Balanced
    for (int i = 5; i < argc; ++i)
    {
        const juce::String a (argv[i]);
        set (a.upToFirstOccurrenceOf ("=", false, false).toRawUTF8(), a.fromFirstOccurrenceOf ("=", false, false).getFloatValue());
    }
    const double fs = 48000.0;
    const int block = 256;
    processor.setPlayConfigDetails (2, 2, fs, block);
    processor.prepareToPlay (fs, block);

    std::unique_ptr<juce::AudioProcessorEditor> editorBase (processor.createEditorAndMakeActive());
    auto* editor = dynamic_cast<zygote::ZygoteDeessEditor*> (editorBase.get());
    if (editor == nullptr)
        return 1;
    editor->setSize (width, height);
    const juce::StringArray pages { "easy", "detection", "dynamics", "preservation", "processing", "stereo", "output" };
    editor->showPage ((zygote::ZygoteDeessEditor::Page) juce::jmax (0, pages.indexOf (pageName)));

    juce::AudioBuffer<float> buffer (2, block);
    juce::MidiBuffer midi;
    juce::Random rng (42);
    juce::IIRFilter sFilter, fFilter;
    sFilter.setCoefficients (juce::IIRCoefficients::makeBandPass (fs, 6800.0, 1.4));
    fFilter.setCoefficients (juce::IIRCoefficients::makeHighPass (fs, 1800.0));
    double phase = 0.0, whistlePhase = 0.0;
    const double loudness[] = { 1.0, 0.35, 0.7, 0.2, 1.3, 0.5, 0.9, 0.28, 0.6 }; // no two S alike, as in real speech
    const int totalBlocks = (int) (13.72 * fs / block); // stops inside a whistling S, with every display at work
    for (int b = 0; b < totalBlocks; ++b)
    {
        for (int i = 0; i < block; ++i)
        {
            const double t = (b * block + i) / fs;
            const double cyc = std::fmod (t, 0.7);
            double v = 0.0;
            if (cyc < 0.32)
            {
                phase += 2.0 * juce::MathConstants<double>::pi * 175.0 / fs;
                for (int k = 1; k * 175.0 < 5000.0; ++k)
                    v += std::sin (k * phase) / k;
                v *= 0.12 * std::sin (juce::MathConstants<double>::pi * cyc / 0.32);
            }
            else if (cyc < 0.48)
            {
                const int n = (int) (t / 0.7);
                v = 0.24 * sFilter.processSingleSampleRaw (rng.nextFloat() * 2.0f - 1.0f);
                whistlePhase += 2.0 * juce::MathConstants<double>::pi * (5200.0 + 2000.0 * (cyc - 0.32)) / fs;
                if (n % 2 == 1)
                    v += 0.12 * std::sin (whistlePhase); // every other S whistles
                v *= loudness[n % 9] * std::sin (juce::MathConstants<double>::pi * (cyc - 0.32) / 0.16);
            }
            else if (cyc < 0.58 && std::fmod (t, 1.4) > 0.7)
                v = 0.03 * std::sin (juce::MathConstants<double>::pi * (cyc - 0.48) / 0.1) * fFilter.processSingleSampleRaw (rng.nextFloat() * 2.0f - 1.0f);
            else if (cyc > 0.62 && cyc < 0.63)
                v = 0.3 * (rng.nextFloat() * 2.0f - 1.0f) * (0.63 - cyc) / 0.01;
            v += 0.0003 * (rng.nextFloat() * 2.0f - 1.0f);
            buffer.setSample (0, i, (float) v);
            buffer.setSample (1, i, (float) (0.95 * v));
        }
        processor.processBlock (buffer, midi);
        if (b % 4 == 0)
            editor->refreshFromProcessor();
    }

    const auto image = editor->createComponentSnapshot (editor->getLocalBounds(), true, 1.0f);
    out.deleteFile();
    juce::FileOutputStream stream (out);
    juce::PNGImageFormat png;
    if (! stream.openedOk() || ! png.writeImageToStream (image, stream))
        return 1;
    std::printf ("wrote %s (%dx%d)\n", out.getFullPathName().toRawUTF8(), image.getWidth(), image.getHeight());
    editorBase.reset();
    return 0;
}
