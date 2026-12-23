#pragma once

#include <juce_audio_processors/juce_audio_processors.h>

#include "UI/Controls.h"
#include "UI/Displays.h"
#include "UI/LevelerDisplay.h"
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
    frequency display, the analysis panel, level / reduction meters and seven control pages: EASY
    (S Leveler and De-Whistle, three knobs) and the full set (detection, dynamics, preservation,
    processing, stereo & sidechain, output). Every control is bound to a real parameter; the ones
    that do nothing with the current switches are dimmed. Meters are pulled lock-free at 30 Hz. */
class ZygoteDeessEditor final : public juce::AudioProcessorEditor, private juce::Timer
{
public:
    explicit ZygoteDeessEditor (ZygoteDeessProcessor&);
    ~ZygoteDeessEditor() override;

    void paint (juce::Graphics&) override;
    void resized() override;

    enum class Page { Easy = 0, Detection, Dynamics, Preservation, Processing, Stereo, Output };
    static constexpr int kNumPages = 7;
    /** Public for the offline UI snapshot tool. */
    void showPage (Page page);
    void refreshFromProcessor();

private:
    void timerCallback() override { refreshFromProcessor(); }
    void layoutPage (juce::Rectangle<int> area);
    void layoutEasyPage (juce::Rectangle<int> area);
    void updateDimming (bool levelerOn, bool whistleOn);

    /** A control that rests with some position of the S LEVELER or DE-WHISTLE switch. */
    struct Dependent
    {
        juce::Component* component;
        juce::SettableTooltipClient* tip;
        juce::String id, tooltip;
        bool resting = false;
    };

    ZygoteDeessProcessor& processor;
    ui::ZygoteLookAndFeel lookAndFeel;
    juce::TooltipWindow tooltips { this, 600 };

    ui::PresetBar presetBar;
    ui::ChoiceBox mode, engine, performance, lookahead, profile, listen;
    ui::Toggle bypass, autoGain;
    juce::TextButton learnButton { "LEARN PROFILE" };
    // Undo / redo and A/B compare (0.5.0).
    juce::TextButton undoButton { "UNDO" }, redoButton { "REDO" }, slotAButton { "A" }, slotBButton { "B" }, copySlotButton { "A>B" };
    int historyCount = -1;
    void refreshHistoryControls();
    bool keyPressed (const juce::KeyPress&) override;

    ui::SibilanceTimeline timeline;
    ui::SpectrumDisplay spectrum;
    ui::FeaturePanel features;
    ui::LevelerDisplay levelerDisplay;
    ui::LevelMeter inputMeter { "IN", ui::LevelMeter::Kind::Level };
    ui::LevelMeter outputMeter { "OUT", ui::LevelMeter::Kind::Level };
    ui::LevelMeter grMeter { "GR", ui::LevelMeter::Kind::GainReduction };

    std::array<juce::TextButton, kNumPages> pageButtons;
    std::vector<std::vector<juce::Component*>> pages;
    std::vector<std::unique_ptr<juce::Component>> owned;
    std::vector<Dependent> dependents;
    Page page = Page::Easy;

    juce::Rectangle<int> headerArea, pageArea;
    int easyDivider = 0; // x of the line between the two groups of the EASY page
    std::vector<dsp::ZydaMeters> meterScratch;
    std::vector<float> scopeIn, scopeOut;
    dsp::ZydaMeters last;
    int learnTicks = 0;

    JUCE_DECLARE_NON_COPYABLE_WITH_LEAK_DETECTOR (ZygoteDeessEditor)
};

} // namespace zygote
