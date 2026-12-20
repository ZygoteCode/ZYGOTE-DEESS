#pragma once

#include <juce_audio_processors/juce_audio_processors.h>

#include "UI/Controls.h"
#include "UI/Displays.h"
#include "UI/Meters.h"
#include "UI/PresetBar.h"
#include "UI/ZygoteLookAndFeel.h"

#include <memory>
#include <vector>

namespace zygote
{
class ZygoteDeessProcessor;

/** ZYGOTE DEESS editor, in the visual style of ZYGOTE COMP: header with presets, a row of global
    selectors (mode, performance, lookahead, profile, listen), the sibilance timeline, the
    frequency display, the analysis panel, level / reduction meters and six control pages
    (detection, dynamics, preservation, processing, stereo & sidechain, output). Every control is
    bound to a real parameter. Meters are pulled lock-free at 30 Hz. */
class ZygoteDeessEditor final : public juce::AudioProcessorEditor, private juce::Timer
{
public:
    explicit ZygoteDeessEditor (ZygoteDeessProcessor&);
    ~ZygoteDeessEditor() override;

    void paint (juce::Graphics&) override;
    void resized() override;

    enum class Page { Detection = 0, Dynamics, Preservation, Processing, Stereo, Output };
    /** Public for the offline UI snapshot tool. */
    void showPage (Page page);
    void refreshFromProcessor();

private:
    void timerCallback() override { refreshFromProcessor(); }
    void layoutPage (juce::Rectangle<int> area);

    ZygoteDeessProcessor& processor;
    ui::ZygoteLookAndFeel lookAndFeel;
    juce::TooltipWindow tooltips { this, 600 };

    ui::PresetBar presetBar;
    ui::ChoiceBox mode, performance, lookahead, profile, listen;
    ui::Toggle bypass, autoGain;
    juce::TextButton learnButton { "LEARN PROFILE" };

    ui::SibilanceTimeline timeline;
    ui::SpectrumDisplay spectrum;
    ui::FeaturePanel features;
    ui::LevelMeter inputMeter { "IN", ui::LevelMeter::Kind::Level };
    ui::LevelMeter outputMeter { "OUT", ui::LevelMeter::Kind::Level };
    ui::LevelMeter grMeter { "GR", ui::LevelMeter::Kind::GainReduction };

    std::array<juce::TextButton, 6> pageButtons;
    std::vector<std::vector<juce::Component*>> pages;
    std::vector<std::unique_ptr<juce::Component>> owned;
    Page page = Page::Detection;

    juce::Rectangle<int> headerArea, pageArea;
    std::vector<dsp::ZydaMeters> meterScratch;
    std::vector<float> scopeIn, scopeOut;
    dsp::ZydaMeters last;
    int learnTicks = 0;

    JUCE_DECLARE_NON_COPYABLE_WITH_LEAK_DETECTOR (ZygoteDeessEditor)
};

} // namespace zygote
