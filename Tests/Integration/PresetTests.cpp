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
    for (int i = 0; i < (int) manager.getPresets().size(); ++i)
    {
        if (! manager.getPresets()[(std::size_t) i].factory)
            continue;
        INFO (manager.getPresets()[(std::size_t) i].name);
        REQUIRE (manager.load (i));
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
}
