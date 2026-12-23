#include "PluginEditor/PluginEditor.h"

#include "PluginProcessor/PluginProcessor.h"

namespace zygote
{
namespace c = ui::colours;

namespace
{
    struct ControlInfo
    {
        const char* id;
        const char* name;
        const char* tooltip;
    };

    // Pages of controls (every entry is a real parameter of dsp::parameterSpecs()).
    const ControlInfo kEasy[] = {
        { "leveler", "S Leveler", "Brings every S to the level you choose against the voice, with one gain per S, as an engineer does by hand. It takes the place of the threshold, so one setting suits any voice. Off: the threshold de-esser of the other pages." },
        { "levelerTarget", "S Level", "How loud an S should be against the voice. In speech most lie between -5 and -12 dB. Lower is softer; below about -17 dB an S starts to sound like TH." },
        { "levelerEvenness", "Evenness", "100 %: every S at the same level. Lower values keep part of the difference between loud and soft ones; at 0 % they all move together." },
        { "levelerLookahead", "Listen Ahead", "S Leveler: how far ahead it listens. Off: the plug-in's own lookahead, a few ms. 300 ms: every S is heard to its end before it leaves, so it gets one exact gain, judged against the voice before and after it, and its first milliseconds are treated like the rest. The latency becomes that value: for mixing and post-production, not for live use." },
        { "whistle", "De-Whistle", "Finds the whistle inside an S and follows it with a narrow cut, only while the S lasts. Works with or without the S Leveler." },
        { "whistleAmount", "Whistle", "How much of the whistle goes. 100 %: down to the level of the S around it." },
    };
    const ControlInfo kDetection[] = {
        { "threshold", "Threshold", "Level at which a detected sibilant starts to be reduced. Relative mode: dB re the running voice level (robust to level changes and to compression before the de-esser); absolute mode: dBFS." },
        { "thresholdMode", "Threshold Mode", "Relative follows the voice level; Absolute is a fixed dBFS threshold." },
        { "sensitivity", "Sensitivity", "How readily the classifier calls a frame sibilant (shifts its decision). Higher catches softer sibilants, lower only clear ones." },
        { "freqLow", "Freq Low", "Lower edge of the detection and processing range." },
        { "freqHigh", "Freq High", "Upper edge of the detection and processing range." },
        { "scLowCut", "SC Low Cut", "High-pass filter on the detector input (sidechain EQ)." },
        { "scHighCut", "SC High Cut", "Low-pass filter on the detector input (sidechain EQ)." },
        { "selectivity", "Selectivity", "Spectral-shape requirement: high = only compact-spectrum sibilants (/s/, /sh/) are treated; low = any high-band frication, like a classic de-esser." },
        { "focus", "Focus", "Balance between the /sh/ region (negative) and the /s/ region (positive): moves their thresholds in opposite directions." },
        { "vocalCharacter", "Character", "Dark (negative) to bright (positive) voice: shifts the expected sibilant frequencies and protects the high band of bright vowels." },
        { "transientSensitivity", "Transient Sens.", "How strongly short events with a sharp onset (stop bursts) are treated as transients rather than sibilants." },
        { "eventDuration", "Event Duration", "Time an event must last before it gets full confidence. Stop bursts last 5-20 ms, sibilants 50-160 ms." },
        { "confidenceThreshold", "Confidence", "Sibilance probability at which an event starts." },
    };
    const ControlInfo kDynamics[] = {
        { "range", "Range", "Maximum reduction of the primary stage. 3-6 dB is the range engineers report as safe from lisping." },
        { "ratio", "Ratio", "Reduction slope above the threshold." },
        { "knee", "Knee", "Width of the soft knee around the threshold." },
        { "attack", "Attack", "With lookahead: length of the reduction ramp before the event. Without: attack time constant." },
        { "release", "Release", "Release time after an event (scaled by Adaptive Release)." },
        { "hold", "Hold", "Holds the reduction for a moment after the request drops (avoids flutter inside irregular sibilants)." },
        { "maxReduction", "Max Reduction", "Hard limit on the total reduction (primary stage + stage 2)." },
        { "adaptiveAttack", "Adaptive Attack", "Without lookahead: sharper onsets are met faster." },
        { "adaptiveRelease", "Adaptive Release", "Faster release into the next vowel, slower inside long sibilants." },
        { "persistence", "Persistence", "How long an event stays alive after the evidence drops (hysteresis)." },
        { "gainFloor", "Gain Floor", "Deepest attenuation allowed for any single band or spectral bin." },
        { "levelerLift", "Lift Soft S", "S Leveler: the most a soft S may be raised. 0 dB: loud ones come down, soft ones stay as they are." },
    };
    const ControlInfo kPreservation[] = {
        { "intelligibilityGuard", "Intell. Guard", "Master strength of the Intelligibility Guard: the reduction saturates near the natural sibilance level and yields when the high band holds fricatives, transients or harmonics." },
        { "naturalSibilance", "Natural Sibilance", "Level (dB re the voice) below which the guard resists pushing a sibilant: the defence against lisping." },
        { "consonantProtection", "Consonant Prot.", "Overall protection of non-sibilant consonants (scales fricative and transient protection)." },
        { "fricativeProtection", "Fricative Prot.", "Protection of /f v th dh h/: diffuse, weak frication that a classic de-esser often catches." },
        { "transientProtection", "Transient Prot.", "Protection of stop bursts (/t k p/) and sharp onsets, also under the lookahead ramp." },
        { "harmonicPreservation", "Harmonic Pres.", "Protection of harmonic high-band content (bright vowels, sung notes); in the spectral engine harmonic bins are kept." },
        { "vocalBrightness", "Brightness", "Keeps the high band of vowels: no reduction carried into voiced, non-sibilant frames." },
        { "characterPreservation", "Character", "High = wide, shape-preserving reduction across the sibilant band; low = a focused cut on the sibilant peak." },
        { "adaptiveReduction", "Adaptive Red.", "Spares the typical sibilants of this voice and treats the outliers (uses the learned profile)." },
    };
    const ControlInfo kProcessing[] = {
        { "processing", "Processing", "Auto (mode default), Wide Band, Split Band, Multiband (/s/ and /sh/ dynamic cuts), Spectral (STFT, High Quality/Ultra only) or Hybrid." },
        { "phase", "Phase", "Minimum phase (IIR, any latency) or Linear phase (STFT; needs High Quality or Ultra)." },
        { "stage2", "Stage 2", "Second, narrow stage that refines the residual sibilance around the event peak (shares the analysis)." },
        { "stage2Threshold", "Stage 2 Thresh.", "Residual level above the main threshold at which stage 2 acts." },
        { "stage2Range", "Stage 2 Range", "Maximum reduction of stage 2." },
        { "lookaheadCustom", "Custom Lookahead", "Lookahead used when Lookahead is set to Custom." },
    };
    const ControlInfo kStereo[] = {
        { "stereoMode", "Stereo Mode", "Linked, Independent L/R, Adaptive Link (follows the coherence of the high band), Mid only, Side only, Dual Mono (separate voice models)." },
        { "stereoLink", "Stereo Link", "Amount of linking between the channels' reductions (Linked and Adaptive Link)." },
        { "sidechain", "Sidechain", "Internal detection, external sidechain input, or a blend." },
        { "sidechainAmount", "SC Amount", "Share of the external sidechain in the detector (Blend)." },
    };
    const ControlInfo kOutput[] = {
        { "output", "Output", "Output gain." },
        { "mix", "Mix", "Dry/wet mix (latency-aligned)." },
    };

    bool isChoice (juce::AudioProcessorValueTreeState& s, const char* id)
    {
        return dynamic_cast<juce::AudioParameterChoice*> (s.getParameter (id)) != nullptr;
    }
    bool isSwitch (juce::AudioProcessorValueTreeState& s, const char* id)
    {
        return dynamic_cast<juce::AudioParameterBool*> (s.getParameter (id)) != nullptr;
    }
    bool needsLeveler (const juce::String& id) { return id == "levelerTarget" || id == "levelerEvenness" || id == "levelerLift" || id == "levelerLookahead"; }
    bool needsWhistle (const juce::String& id) { return id == "whistleAmount"; }

    const juce::Identifier kPageProperty { "editorPage" }; // the page last chosen, saved with the session
} // namespace

ZygoteDeessEditor::ZygoteDeessEditor (ZygoteDeessProcessor& p)
    : juce::AudioProcessorEditor (p),
      processor (p),
      presetBar (p.getPresetManager(), p.getState()),
      mode (p.getState(), params::id::mode, "Mode", "De-essing strategy: each mode changes the engine logic (processing topology, guard, timing), not only the defaults."),
      engine (p.getState(), params::id::engine, "Engine", "Who finds the sibilants. Neural: a small network trained on real voices, which also expects how loud each S will be and treats it evenly from its first millisecond, at the same latency. Studio: a larger network that hears every S to its end before it is treated: the cleanest result, for mixing and mastering, with about 170 ms of latency that the host compensates (in Zero and Low Latency it works as Neural). Classic: the engine of version 0.5, unchanged; sessions and presets made with it open with it."),
      performance (p.getState(), params::id::performance, "Performance", "Zero Latency (0 samples, no lookahead), Low Latency (up to 5 ms), Balanced (up to 15 ms), High Quality (STFT 512) and Ultra (STFT 1024)."),
      lookahead (p.getState(), params::id::lookahead, "Lookahead", "Analysis ahead of the audio (reported to the host as latency). Auto keeps 10 ms and adapts the ramp to the voice."),
      profile (p.getState(), params::id::profile, "Profile", "Sibilance profile priors; Custom uses the profile learned with LEARN PROFILE."),
      listen (p.getState(), params::id::listen, "Listen", "Output, Input, Removed (delta), Preserved (what the guard kept), Sibilance Only, Residual, Detection (sidechain). All aligned with the latency."),
      bypass (p.getState(), params::id::bypass, "BYPASS", "Latency-compensated bypass with a 10 ms crossfade."),
      autoGain (p.getState(), "autoGain", "GAIN MATCH", "Matches the long-term output level to the input for honest A/B comparisons.")
{
    setLookAndFeel (&lookAndFeel);
    auto& s = p.getState();

    for (auto* comp : std::initializer_list<juce::Component*> { &presetBar, &mode, &engine, &performance, &lookahead, &profile, &listen,
                                                                 &bypass, &autoGain, &learnButton, &timeline, &spectrum, &features,
                                                                 &inputMeter, &outputMeter, &grMeter })
        addAndMakeVisible (comp);

    learnButton.setTooltip ("Analyses 20 s of voice and stores a Custom sibilance profile (peak frequencies, level, rise time).");
    learnButton.onClick = [this] { processor.requestLearn (20.0); learnTicks = 1; };

    spectrum.setBandParameters (s.getParameter ("freqLow"), s.getParameter ("freqHigh"));

    // Undo / redo and A/B compare. A preset load and an A/B switch are one step each.
    for (auto* b : { &undoButton, &redoButton, &slotAButton, &slotBButton, &copySlotButton })
        addAndMakeVisible (b);
    presetBar.onEditBegin = [this] { processor.getEditHistory().beginAction(); };
    presetBar.onEditEnd = [this] { processor.getEditHistory().endAction(); };
    undoButton.setTooltip ("Undo the last edit (Ctrl+Z). A preset and an A/B switch are one step each; host automation is not recorded.");
    redoButton.setTooltip ("Redo the edit just undone (Ctrl+Shift+Z or Ctrl+Y).");
    undoButton.setTitle ("Undo");
    redoButton.setTitle ("Redo");
    undoButton.onClick = [this] { processor.getEditHistory().undo(); refreshHistoryControls(); };
    redoButton.onClick = [this] { processor.getEditHistory().redo(); refreshHistoryControls(); };
    const juce::String slotTip ("A/B compare: A and B each keep a complete set of the sound controls; click to switch. "
                                "Bypass, Listen and Gain Match are shared. Both slots are saved with the session.");
    for (auto* b : { &slotAButton, &slotBButton })
    {
        b->setTooltip (slotTip);
        b->setClickingTogglesState (false);
        b->setColour (juce::TextButton::buttonOnColourId, c::accent.withAlpha (0.55f));
    }
    slotAButton.setTitle ("Compare slot A");
    slotBButton.setTitle ("Compare slot B");
    slotAButton.onClick = [this] { processor.getEditHistory().selectSlot (0); refreshHistoryControls(); };
    slotBButton.onClick = [this] { processor.getEditHistory().selectSlot (1); refreshHistoryControls(); };
    copySlotButton.setTitle ("Copy to the other slot");
    copySlotButton.setTooltip ("Copies the current settings to the other slot.");
    copySlotButton.onClick = [this] { processor.getEditHistory().copyToOtherSlot(); refreshHistoryControls(); };
    setWantsKeyboardFocus (true);

    const juce::StringArray pageNames { "EASY", "DETECTION", "DYNAMICS", "PRESERVATION", "PROCESSING", "STEREO & SIDECHAIN", "OUTPUT" };
    jassert (pageNames.size() == kNumPages);
    const juce::Colour accents[] = { c::leveler, c::probability, c::regionS, c::protect, c::stage2, c::accent, c::metalLight };
    auto makePage = [&] (const ControlInfo* infos, int count, juce::Colour accent)
    {
        std::vector<juce::Component*> list;
        for (int i = 0; i < count; ++i)
        {
            const auto& info = infos[i];
            std::unique_ptr<juce::Component> comp;
            juce::SettableTooltipClient* tip = nullptr;
            if (isChoice (s, info.id))
            {
                auto box = std::make_unique<ui::ChoiceBox> (s, info.id, info.name, info.tooltip);
                tip = &box->box;
                comp = std::move (box);
            }
            else if (isSwitch (s, info.id))
            {
                auto toggle = std::make_unique<ui::Toggle> (s, info.id, juce::String (info.name).toUpperCase(), info.tooltip);
                tip = &toggle->button;
                comp = std::move (toggle);
            }
            else
            {
                auto knob = std::make_unique<ui::Knob> (s, info.id, info.name, accent, info.tooltip);
                tip = &knob->slider;
                comp = std::move (knob);
            }
            const juce::String id (info.id);
            if (dsp::replacedByLeveler (info.id) || needsLeveler (id) || needsWhistle (id))
                dependents.push_back ({ comp.get(), tip, id, info.tooltip });
            addChildComponent (*comp);
            list.push_back (comp.get());
            owned.push_back (std::move (comp));
        }
        pages.push_back (list);
    };
    makePage (kEasy, (int) std::size (kEasy), accents[0]);
    addChildComponent (levelerDisplay);
    pages.back().push_back (&levelerDisplay);
    makePage (kDetection, (int) std::size (kDetection), accents[1]);
    makePage (kDynamics, (int) std::size (kDynamics), accents[2]);
    makePage (kPreservation, (int) std::size (kPreservation), accents[3]);
    makePage (kProcessing, (int) std::size (kProcessing), accents[4]);
    makePage (kStereo, (int) std::size (kStereo), accents[5]);
    makePage (kOutput, (int) std::size (kOutput), accents[6]);

    for (int i = 0; i < kNumPages; ++i)
    {
        auto& b = pageButtons[(std::size_t) i];
        b.setButtonText (pageNames[i]);
        b.setClickingTogglesState (false);
        b.onClick = [this, i, name = pageNames[i]]
        {
            showPage ((Page) i);
            processor.getState().state.setProperty (kPageProperty, name, nullptr);
        };
        addAndMakeVisible (b);
    }

    meterScratch.resize (256);
    scopeIn.resize (1 << 15);
    scopeOut.resize (1 << 15);

    setResizable (true, true);
    setResizeLimits (980, 650, 1800, 1200);
    getConstrainer()->setFixedAspectRatio (1180.0 / 780.0);
    setSize (1180, 780);
    // The page last used in this session; EASY the first time.
    showPage ((Page) juce::jmax (0, pageNames.indexOf (s.state.getProperty (kPageProperty).toString())));
    startTimerHz (30);
}

ZygoteDeessEditor::~ZygoteDeessEditor()
{
    stopTimer();
    setLookAndFeel (nullptr);
}

void ZygoteDeessEditor::showPage (Page newPage)
{
    page = newPage;
    for (std::size_t i = 0; i < pages.size(); ++i)
        for (auto* comp : pages[i])
            comp->setVisible ((int) i == (int) page);
    for (int i = 0; i < kNumPages; ++i)
        pageButtons[(std::size_t) i].setToggleState (i == (int) page, juce::dontSendNotification);
    layoutPage (pageArea);
    repaint (pageArea);
}

void ZygoteDeessEditor::updateDimming (bool levelerOn, bool whistleOn)
{
    for (auto& d : dependents)
    {
        const bool resting = needsWhistle (d.id) ? ! whistleOn : needsLeveler (d.id) ? ! levelerOn : levelerOn;
        if (resting == d.resting)
            continue;
        d.resting = resting;
        d.component->setAlpha (resting ? 0.35f : 1.0f);
        const char* why = needsWhistle (d.id) ? "Waiting: DE-WHISTLE is off (EASY page). "
                          : needsLeveler (d.id) ? "Waiting: S LEVELER is off (EASY page). "
                                                : "Not in use: S LEVELER is on (EASY page) and takes its place. ";
        d.tip->setTooltip (resting ? why + d.tooltip : d.tooltip);
    }
}

void ZygoteDeessEditor::refreshHistoryControls()
{
    auto& history = processor.getEditHistory();
    historyCount = history.getChangeCount();
    undoButton.setEnabled (history.canUndo());
    redoButton.setEnabled (history.canRedo());
    const int slot = history.getActiveSlot();
    slotAButton.setToggleState (slot == 0, juce::dontSendNotification);
    slotBButton.setToggleState (slot == 1, juce::dontSendNotification);
    copySlotButton.setButtonText (slot == 0 ? "A>B" : "B>A");
}

bool ZygoteDeessEditor::keyPressed (const juce::KeyPress& key)
{
    const auto mods = key.getModifiers();
    if (! mods.isCommandDown())
        return false;
    const int code = key.getKeyCode();
    auto& history = processor.getEditHistory();
    if ((code == 'Z' || code == 'z') && ! mods.isShiftDown())
        history.undo();
    else if ((code == 'Z' || code == 'z' || code == 'Y' || code == 'y'))
        history.redo();
    else
        return false;
    refreshHistoryControls();
    return true;
}

void ZygoteDeessEditor::refreshFromProcessor()
{
    if (processor.getEditHistory().getChangeCount() != historyCount)
        refreshHistoryControls();
    const int frames = processor.popMeters (meterScratch.data(), (int) meterScratch.size());
    const double fs = processor.currentSampleRate();
    for (int i = 0; i < frames; ++i)
    {
        const auto& m = meterScratch[(std::size_t) i];
        timeline.push (m, fs);
        levelerDisplay.push (m, m.blockSamples / std::max (1.0, fs));
        last = m;
    }
    const int n = processor.popScope (scopeIn.data(), scopeOut.data(), (int) scopeIn.size());
    spectrum.pushSamples (scopeIn.data(), scopeOut.data(), n);

    auto& s = processor.getState();
    auto value = [&s] (const char* id) { return (double) s.getRawParameterValue (id)->load(); };
    spectrum.setState (last, value ("freqLow"), value ("freqHigh"), value ("scLowCut"), value ("scHighCut"), fs);
    features.setState (last, fs, processor.cpuLoad());
    timeline.setLatency (last.latencySamples / std::max (1.0, fs));
    timeline.setLevelerOn (value ("leveler") >= 0.5);
    levelerDisplay.setTarget (value ("levelerTarget"));
    updateDimming (value ("leveler") >= 0.5, value ("whistle") >= 0.5);

    const float dt = 1.0f / 30.0f;
    inputMeter.push (juce::Decibels::decibelsToGain (last.inputPeakDb), juce::Decibels::decibelsToGain (last.inputPeakDb), 1, dt);
    outputMeter.push (juce::Decibels::decibelsToGain (last.outputPeakDb), juce::Decibels::decibelsToGain (last.outputPeakDb), 1, dt);
    grMeter.push (last.grTotalDb, 0.0f, 1, dt);

    if (learnTicks > 0)
    {
        ++learnTicks;
        learnButton.setButtonText (last.learning ? "LEARNING " + juce::String (juce::roundToInt (last.learnProgress * 100.0f)) + " %"
                                                 : juce::String ("PROFILE LEARNED"));
        if (! last.learning && learnTicks > 15)
        {
            if (processor.hasCustomProfile())
                if (auto* prm = s.getParameter (params::id::profile))
                    prm->setValueNotifyingHost (prm->convertTo0to1 ((float) (int) dsp::SibilanceProfileType::Custom));
            learnTicks = 0;
            learnButton.setButtonText ("LEARN PROFILE");
        }
    }
    presetBar.update();
    timeline.repaint();
    spectrum.repaint();
    features.repaint();
    if (page == Page::Easy)
        levelerDisplay.repaint();
}

void ZygoteDeessEditor::paint (juce::Graphics& g)
{
    g.fillAll (c::background);
    juce::ColourGradient vignette (juce::Colour (0xff1b1e23), (float) getWidth() * 0.5f, 0.0f, c::background,
                                   (float) getWidth() * 0.5f, (float) getHeight(), false);
    g.setGradientFill (vignette);
    g.fillRect (getLocalBounds());

    auto h = headerArea.toFloat();
    g.setColour (c::textPrimary);
    g.setFont (ui::displayFont (h.getHeight() * 0.46f));
    g.drawText ("ZYGOTE DEESS", h.withTrimmedLeft (18.0f), juce::Justification::centredLeft);
    const float titleW = juce::GlyphArrangement::getStringWidth (ui::displayFont (h.getHeight() * 0.46f), "ZYGOTE DEESS");
    g.setColour (c::textMuted);
    g.setFont (ui::font (h.getHeight() * 0.22f, true));
    g.drawText (juce::String (juce::CharPointer_UTF8 ("INTELLIGENT DE-ESSING  \xc2\xb7  ZYDA")), h.withTrimmedLeft (30.0f + titleW),
                juce::Justification::centredLeft);
    g.setColour (c::panelEdge);
    g.drawHorizontalLine (headerArea.getBottom(), 0.0f, (float) getWidth());
    if (page == Page::Easy)
        g.drawVerticalLine (easyDivider, (float) pageArea.getY() + 14.0f, (float) pageArea.getBottom() - 14.0f);
}

void ZygoteDeessEditor::layoutPage (juce::Rectangle<int> area)
{
    if (area.isEmpty() || pages.empty())
        return;
    if (page == Page::Easy)
    {
        layoutEasyPage (area);
        return;
    }
    const auto& list = pages[(std::size_t) page];
    const int maxCells = 13;
    const int w = area.getWidth() / std::max (7, std::min (maxCells, (int) list.size()));
    auto row = area.withSizeKeepingCentre (area.getWidth(), juce::jmin (area.getHeight(), juce::roundToInt (w * 1.45f)));
    for (auto* comp : list)
    {
        auto cell = row.removeFromLeft (w);
        if (dynamic_cast<ui::ChoiceBox*> (comp) != nullptr || dynamic_cast<ui::Toggle*> (comp) != nullptr)
            cell = cell.withSizeKeepingCentre (cell.getWidth(), juce::jmin (cell.getHeight(), 56));
        comp->setBounds (cell.reduced (2, 0));
    }
}

/** Two groups, each a switch followed by its knobs, and the display in the rest of the row. */
void ZygoteDeessEditor::layoutEasyPage (juce::Rectangle<int> area)
{
    const auto& list = pages[(std::size_t) Page::Easy];
    const int w = area.getWidth() / 10, gap = w / 7;
    auto left = area.removeFromLeft (w * 6 + 2 * gap);
    levelerDisplay.setBounds (area.withTrimmedLeft (gap / 2));
    auto row = left.withSizeKeepingCentre (left.getWidth(), juce::jmin (left.getHeight(), juce::roundToInt (w * 1.45f)));
    for (std::size_t i = 0; i < list.size(); ++i)
    {
        auto* comp = list[i];
        if (comp == &levelerDisplay)
            continue;
        const bool isToggle = dynamic_cast<ui::Toggle*> (comp) != nullptr;
        const bool isChoice = dynamic_cast<ui::ChoiceBox*> (comp) != nullptr;
        if (isToggle && i > 0)
        {
            easyDivider = row.getX() + gap / 2;
            row.removeFromLeft (gap);
        }
        auto cell = row.removeFromLeft (w);
        if (isToggle)
            comp->setBounds (cell.withSizeKeepingCentre (cell.getWidth(), juce::jmin (cell.getHeight(), 56)));
        else if (isChoice)
            comp->setBounds (cell.withSizeKeepingCentre (cell.getWidth(), juce::jmin (cell.getHeight(), 64)).reduced (2, 0));
        else
            comp->setBounds (cell.reduced (2, 0));
    }
}

void ZygoteDeessEditor::resized()
{
    auto r = getLocalBounds();
    const float sy = (float) getHeight() / 780.0f;
    auto px = [sy] (float v) { return juce::roundToInt (v * sy); };

    headerArea = r.removeFromTop (px (54.0f));
    presetBar.setBounds (headerArea.withTrimmedLeft (headerArea.getWidth() / 2).reduced (px (10.0f), px (11.0f)));
    {
        // Undo / redo and A/B, just left of the preset bar.
        auto h = headerArea.withWidth (headerArea.getWidth() / 2).reduced (px (6.0f), px (13.0f));
        h = h.removeFromRight (px (250.0f));
        copySlotButton.setBounds (h.removeFromRight (px (42.0f)));
        h.removeFromRight (px (3.0f));
        slotBButton.setBounds (h.removeFromRight (px (28.0f)));
        slotAButton.setBounds (h.removeFromRight (px (28.0f)));
        h.removeFromRight (px (10.0f));
        redoButton.setBounds (h.removeFromRight (px (56.0f)));
        h.removeFromRight (px (3.0f));
        undoButton.setBounds (h.removeFromRight (px (56.0f)));
    }

    auto selectors = r.removeFromTop (px (56.0f)).reduced (px (10.0f), px (4.0f));
    const int unit = selectors.getWidth() / 24;
    mode.setBounds (selectors.removeFromLeft (unit * 3 + unit / 2));
    engine.setBounds (selectors.removeFromLeft (unit * 2 + unit / 4));
    performance.setBounds (selectors.removeFromLeft (unit * 3));
    lookahead.setBounds (selectors.removeFromLeft (unit * 2 + unit / 4));
    profile.setBounds (selectors.removeFromLeft (unit * 2 + unit / 2));
    listen.setBounds (selectors.removeFromLeft (unit * 3));
    auto buttons = selectors.reduced (px (4.0f), px (12.0f));
    learnButton.setBounds (buttons.removeFromLeft (juce::roundToInt (buttons.getWidth() * 0.4f)).reduced (px (3.0f), 0));
    autoGain.setBounds (buttons.removeFromLeft (buttons.getWidth() / 2).reduced (px (4.0f), 0));
    bypass.setBounds (buttons.reduced (px (4.0f), 0));

    auto body = r.reduced (px (10.0f), px (4.0f));
    auto meters = body.removeFromRight (px (118.0f));
    body.removeFromRight (px (8.0f));
    timeline.setBounds (body.removeFromTop (px (220.0f)));
    body.removeFromTop (px (8.0f));
    auto middle = body.removeFromTop (px (210.0f));
    spectrum.setBounds (middle.removeFromLeft (juce::roundToInt (middle.getWidth() * 0.56f)));
    middle.removeFromLeft (px (8.0f));
    features.setBounds (middle);
    body.removeFromTop (px (8.0f));
    auto tabs = body.removeFromTop (px (26.0f));
    const int tw = tabs.getWidth() / kNumPages;
    for (auto& b : pageButtons)
        b.setBounds (tabs.removeFromLeft (tw).reduced (px (2.0f), 0));
    body.removeFromTop (px (6.0f));
    pageArea = body;
    layoutPage (pageArea);

    const int mw = meters.getWidth() / 3;
    inputMeter.setBounds (meters.removeFromLeft (mw).reduced (px (2.0f), 0));
    outputMeter.setBounds (meters.removeFromLeft (mw).reduced (px (2.0f), 0));
    grMeter.setBounds (meters.reduced (px (2.0f), 0));
}

} // namespace zygote
