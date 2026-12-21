// Factory presets: all load, all are valid ZYGOTE DEESS presets, and every one runs cleanly.
#include "PluginProcessor/PluginProcessor.h"

#include <catch2/catch_test_macros.hpp>

#include <set>

TEST_CASE ("Factory presets: at least 200, unique names, all categories populated", "[presets]")
{
    juce::ScopedJuceInitialiser_GUI juce;
    zygote::ZygoteDeessProcessor p;
    const auto& presets = p.getPresetManager().getPresets();
    int factory = 0;
    std::set<juce::String> names, categories;
    for (const auto& info : presets)
    {
        if (! info.factory)
            continue;
        ++factory;
        REQUIRE (names.insert (info.name).second);
        categories.insert (info.category);
        REQUIRE (info.description.isNotEmpty());
        REQUIRE (info.intendedResult.isNotEmpty());
        REQUIRE (info.intendedSource.isNotEmpty());
        REQUIRE (info.limitations.isNotEmpty());
        REQUIRE (info.intensity.isNotEmpty());
    }
    REQUIRE (factory >= 200);
    REQUIRE (categories.size() >= 50);
}

TEST_CASE ("Every factory preset loads and processes finite audio", "[presets]")
{
    juce::ScopedJuceInitialiser_GUI juce;
    zygote::ZygoteDeessProcessor p;
    p.setPlayConfigDetails (2, 2, 48000.0, 512);
    p.prepareToPlay (48000.0, 512);
    auto& manager = p.getPresetManager();
    juce::AudioBuffer<float> buffer (2, 512);
    juce::MidiBuffer midi;
    juce::Random rng (9);
    int optional = 0;
    for (int i = 0; i < (int) manager.getPresets().size(); ++i)
    {
        if (! manager.getPresets()[(std::size_t) i].factory)
            continue;
        INFO (manager.getPresets()[(std::size_t) i].name);
        // The new stages run only in the presets written for them: the others sound as they always did.
        const auto& info = manager.getPresets()[(std::size_t) i];
        p.getState().getParameter ("leveler")->setValueNotifyingHost (1.0f);
        p.getState().getParameter ("whistle")->setValueNotifyingHost (1.0f);
        REQUIRE (manager.load (i));
        for (const char* id : { "leveler", "whistle" })
        {
            const bool on = p.getState().getRawParameterValue (id)->load() >= 0.5f;
            REQUIRE (on == info.json.contains ("\"" + juce::String (id) + "\": true"));
            optional += on ? 1 : 0;
        }
        for (int b = 0; b < 8; ++b)
        {
            for (int ch = 0; ch < 2; ++ch)
                for (int k = 0; k < 512; ++k)
                    buffer.setSample (ch, k, 0.1f * (rng.nextFloat() * 2.0f - 1.0f));
            p.processBlock (buffer, midi);
            for (int ch = 0; ch < 2; ++ch)
                for (int k = 0; k < 512; ++k)
                    REQUIRE (std::isfinite (buffer.getSample (ch, k)));
        }
    }
    REQUIRE (optional >= 12); // the presets written for S Leveler and De-Whistle are there
}
