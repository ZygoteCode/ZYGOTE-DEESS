#include "UI/LevelerDisplay.h"

namespace zygote::ui
{
namespace c = colours;

void LevelerDisplay::push (const dsp::ZydaMeters& m, double seconds)
{
    if (m.levelerEvents < events || ! m.levelerOn)
        write = count = 0; // switched off or started again
    else if (m.levelerEvents > events)
    {
        ring[(std::size_t) write] = { m.levelerLastLevelDb, m.levelerLastLevelDb - m.levelerLastGainDb };
        write = (write + 1) % kShown;
        count = std::min (count + 1, kShown);
    }
    events = m.levelerEvents;

    // The deepest cut of the last second and a half: a whistle is too short to be read live.
    whistleAge += seconds;
    const auto k = (std::size_t) (std::max_element (m.whistleDb.begin(), m.whistleDb.end()) - m.whistleDb.begin());
    if (m.whistleDb[k] > 1.0f && (whistleAge > 1.5 || m.whistleDb[k] >= whistleDb))
    {
        whistleDb = m.whistleDb[k];
        whistleHz = m.whistleHz[k];
        whistleAge = 0.0;
    }
    meters = m;
}

void LevelerDisplay::paint (juce::Graphics& g)
{
    const auto bounds = getLocalBounds().toFloat();
    drawPanel (g, bounds);
    auto r = bounds.reduced (10.0f, 7.0f);
    auto title = r.removeFromTop (15.0f);
    g.setFont (font (11.5f, true));
    g.setColour (c::textSecondary);
    g.drawText ("LAST SIBILANTS", title, juce::Justification::centredLeft);

    // Whistle read-out, on the title row.
    g.setFont (font (11.0f));
    if (meters.whistleOn)
    {
        const bool recent = whistleAge < 1.5;
        g.setColour (recent ? c::whistle : c::textMuted);
        g.drawText (recent ? "WHISTLE " + juce::String (whistleHz / 1000.0f, 1) + " kHz  -" + juce::String (juce::roundToInt (whistleDb)) + " dB"
                           : juce::String ("NO WHISTLE"),
                    title, juce::Justification::centredRight);
    }

    // Legend.
    auto legend = title.withTrimmedLeft (juce::GlyphArrangement::getStringWidth (font (11.5f, true), "LAST SIBILANTS") + 16.0f);
    auto key = [&g, &legend] (const char* text, juce::Colour col, bool filled)
    {
        const auto dot = legend.removeFromLeft (8.0f).withSizeKeepingCentre (7.0f, 7.0f);
        g.setColour (col);
        filled ? g.fillEllipse (dot) : g.drawEllipse (dot, 1.3f);
        legend.removeFromLeft (4.0f);
        g.setColour (c::textSecondary);
        g.setFont (font (10.0f, true));
        g.drawText (text, legend.removeFromLeft (juce::GlyphArrangement::getStringWidth (font (10.0f, true), text) + 12.0f),
                    juce::Justification::centredLeft);
    };
    key ("AS SUNG", c::metalLight, false);
    key ("AFTER", c::leveler, true);

    r.removeFromTop (4.0f);
    constexpr float topDb = 3.0f, bottomDb = -24.0f;
    auto plot = r.withTrimmedLeft (26.0f).withTrimmedRight (62.0f).withTrimmedBottom (5.0f);
    auto y = [&plot] (float db) { return plot.getY() + plot.getHeight() * juce::jlimit (0.0f, 1.0f, (topDb - db) / (topDb - bottomDb)); };

    const float alpha = meters.levelerOn ? 1.0f : 0.35f;
    g.setFont (font (9.5f));
    for (float db = 0.0f; db >= -24.0f; db -= 6.0f)
    {
        g.setColour (c::panelEdge.withAlpha (0.6f * alpha));
        g.drawHorizontalLine ((int) y (db), plot.getX(), plot.getRight());
        g.setColour (c::textMuted.withMultipliedAlpha (alpha));
        g.drawText (juce::String ((int) db), juce::Rectangle<float> (r.getX(), y (db) - 6.0f, 22.0f, 12.0f), juce::Justification::centredRight);
    }
    g.setColour (c::protect.withAlpha (0.08f * alpha));
    g.fillRect (juce::Rectangle<float>::leftTopRightBottom (plot.getX(), y (kUsualTopDb), plot.getRight(), y (kUsualBottomDb)));

    if (! meters.levelerOn)
    {
        g.setColour (c::textSecondary);
        g.setFont (font (12.0f));
        g.drawFittedText ("S LEVELER is off: sibilants above the threshold are reduced (DETECTION and DYNAMICS pages).\n"
                          "Turn it on to bring every S to the level you choose against the voice.",
                          plot.toNearestInt(), juce::Justification::centred, 3);
        return;
    }

    // The two lines and their names, kept apart when they are close.
    const float yTarget = y (targetDb), yTypical = y (meters.levelerTypicalDb);
    float labelTarget = yTarget, labelTypical = yTypical;
    if (count >= 3 && std::abs (labelTarget - labelTypical) < 12.0f)
    {
        const float middle = 0.5f * (labelTarget + labelTypical), sign = labelTypical <= labelTarget ? -1.0f : 1.0f;
        labelTypical = middle + sign * 6.0f;
        labelTarget = middle - sign * 6.0f;
    }
    auto name = [&] (const juce::String& text, float at, juce::Colour col)
    {
        g.setColour (col);
        g.setFont (font (10.0f, true));
        g.drawText (text, juce::Rectangle<float> (plot.getRight() + 5.0f, at - 6.0f, 60.0f, 12.0f), juce::Justification::centredLeft);
    };
    if (count >= 3)
    {
        g.setColour (c::metalLight.withAlpha (0.7f));
        const float dashes[] = { 4.0f, 4.0f };
        g.drawDashedLine ({ plot.getX(), yTypical, plot.getRight(), yTypical }, dashes, 2, 1.0f);
        name ("THIS VOICE", labelTypical, c::metalLight);
    }
    g.setColour (c::leveler);
    g.fillRect (juce::Rectangle<float> (plot.getX(), yTarget - 0.75f, plot.getWidth(), 1.5f));
    name ("WANTED", labelTarget, c::leveler);

    if (count == 0)
    {
        g.setColour (c::textSecondary);
        g.setFont (font (12.0f));
        g.drawText ("Waiting for the first S...", plot.withTrimmedBottom (plot.getHeight() * 0.72f), juce::Justification::centred);
        return;
    }
    const float slot = plot.getWidth() / (float) kShown;
    for (int k = 0; k < count; ++k)
    {
        const auto& s = ring[(std::size_t) ((write - 1 - k + 2 * kShown) % kShown)];
        const float x = plot.getRight() - ((float) k + 0.5f) * slot;
        const float ySung = y (s.sung), yAfter = y (s.after);
        g.setColour ((s.after <= s.sung ? c::regionS : c::sLift).withAlpha (0.8f));
        g.fillRect (juce::Rectangle<float>::leftTopRightBottom (x - 1.25f, std::min (ySung, yAfter), x + 1.25f, std::max (ySung, yAfter)));
        g.setColour (c::panel);
        g.fillEllipse (juce::Rectangle<float> (7.0f, 7.0f).withCentre ({ x, ySung }));
        g.setColour (c::metalLight);
        g.drawEllipse (juce::Rectangle<float> (7.0f, 7.0f).withCentre ({ x, ySung }), 1.3f);
        g.setColour (c::leveler);
        g.fillEllipse (juce::Rectangle<float> (7.0f, 7.0f).withCentre ({ x, yAfter }));
    }
}

} // namespace zygote::ui
