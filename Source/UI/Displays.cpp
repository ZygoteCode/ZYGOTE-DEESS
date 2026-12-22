#include "UI/Displays.h"

namespace zygote::ui
{
namespace c = colours;

//==================================================================================================
void SibilanceTimeline::push (const dsp::ZydaMeters& m, double sampleRate)
{
    Frame f;
    f.seconds = (float) (m.blockSamples / std::max (1.0, sampleRate));
    f.inDb = m.inputPeakDb;
    f.outDb = m.outputPeakDb;
    f.grS = m.grSDb;
    f.grSh = m.grShDb;
    f.grStage2 = m.grStage2Db;
    f.grBroadband = m.processing == (int) dsp::Processing::WideBand ? m.grBroadbandDb : 0.0f;
    f.level = m.levelerGainDb;
    f.probability = m.sibilanceProbability;
    f.confidence = m.confidence;
    f.event = m.eventActive;
    f.fric = m.cFric;
    f.trans = m.cTrans;
    ring[(std::size_t) write] = f;
    write = (write + 1) % kCapacity;
    count = std::min (count + 1, kCapacity);
}

void SibilanceTimeline::paint (juce::Graphics& g)
{
    auto bounds = getLocalBounds().toFloat();
    drawPanel (g, bounds);
    auto r = bounds.reduced (10.0f, 8.0f);
    auto title = r.removeFromTop (16.0f);
    g.setFont (font (11.5f, true));
    g.setColour (c::textSecondary);
    g.drawText ("SIBILANCE TIMELINE", title, juce::Justification::centredLeft);
    g.setColour (c::textMuted);
    g.setFont (font (11.0f));
    g.drawText (juce::String (juce::roundToInt (windowSeconds)) + " s", title, juce::Justification::centredRight);

    auto probStrip = r.removeFromBottom (22.0f);
    r.removeFromBottom (4.0f);
    const float pxPerSecond = r.getWidth() / (float) windowSeconds;

    // Level grid (dBFS, 0 .. -60) and reduction scale (0 .. 24 dB from the top).
    auto yLevel = [r] (float db) { return r.getY() + r.getHeight() * juce::jlimit (0.0f, 1.0f, -db / 60.0f); };
    auto yGr = [r] (float gr) { return r.getY() + r.getHeight() * 0.5f * juce::jlimit (0.0f, 1.0f, gr / 24.0f); };
    g.setColour (c::panelEdge.withAlpha (0.5f));
    for (float db : { -12.0f, -24.0f, -36.0f, -48.0f })
        g.drawHorizontalLine ((int) yLevel (db), r.getX(), r.getRight());

    // Lookahead window at the right edge.
    if (latencySeconds > 0.0)
    {
        const float w = juce::jmin (r.getWidth() * 0.2f, (float) latencySeconds * pxPerSecond);
        g.setColour (c::probability.withAlpha (0.08f));
        g.fillRect (juce::Rectangle<float> (r.getRight() - w, r.getY(), w, r.getHeight()));
        g.setColour (c::textMuted);
        g.setFont (font (10.0f));
        g.drawText ("LOOKAHEAD " + juce::String (latencySeconds * 1000.0, 1) + " ms",
                    juce::Rectangle<float> (r.getRight() - 140.0f, r.getBottom() - 14.0f, 136.0f, 14.0f), juce::Justification::centredRight);
    }

    if (count == 0)
        return;

    // Walk backwards from the newest frame, placing frames by time.
    juce::Path inPath, outPath, grS, grSh, gr2, prob;
    float x = r.getRight();
    bool first = true;
    float lastX = x;
    std::vector<juce::Point<float>> sTop, shTop, s2Top, liftTop;
    for (int k = 0; k < count && x > r.getX(); ++k)
    {
        const Frame& f = ring[(std::size_t) ((write - 1 - k + kCapacity) % kCapacity)];
        const float w = std::max (0.5f, f.seconds * pxPerSecond);
        const float x0 = x - w;
        if (f.event)
        {
            g.setColour (c::regionS.withAlpha (0.06f + 0.18f * f.confidence));
            g.fillRect (juce::Rectangle<float> (x0, r.getY(), w + 0.5f, r.getHeight()));
        }
        // input level as a filled envelope
        const float yIn = yLevel (f.inDb);
        g.setColour (c::metalDark.withAlpha (0.55f));
        g.fillRect (juce::Rectangle<float> (x0, yIn, w + 0.5f, r.getBottom() - yIn));
        if (f.fric > 0.5f)
        {
            g.setColour (c::protect.withAlpha (0.8f));
            g.fillRect (juce::Rectangle<float> (x0, r.getBottom() - 4.0f, w + 0.5f, 4.0f));
        }
        if (f.trans > 0.5f)
        {
            g.setColour (c::transient.withAlpha (0.8f));
            g.fillRect (juce::Rectangle<float> (x0, r.getBottom() - 8.0f, w + 0.5f, 3.0f));
        }
        const float xm = x0 + 0.5f * w;
        const auto pOut = juce::Point<float> (xm, yLevel (f.outDb));
        const auto pProb = juce::Point<float> (xm, probStrip.getBottom() - probStrip.getHeight() * f.probability);
        if (first)
        {
            outPath.startNewSubPath (pOut);
            prob.startNewSubPath (pProb);
            first = false;
        }
        else
        {
            outPath.lineTo (pOut);
            prob.lineTo (pProb);
        }
        const float down = std::max (0.0f, f.level);
        sTop.emplace_back (xm, yGr (f.grS + down));
        shTop.emplace_back (xm, yGr (f.grSh));
        s2Top.emplace_back (xm, yGr (f.grS + down + f.grStage2 + f.grBroadband));
        liftTop.emplace_back (xm, yGr (std::max (0.0f, -f.level)));
        x = x0;
        lastX = x0;
    }

    auto fillFromTop = [&] (const std::vector<juce::Point<float>>& pts, juce::Colour col)
    {
        if (pts.size() < 2)
            return;
        juce::Path p;
        p.startNewSubPath (pts.front().x, r.getY());
        for (const auto& pt : pts)
            p.lineTo (pt);
        p.lineTo (pts.back().x, r.getY());
        p.closeSubPath();
        g.setColour (col.withAlpha (0.45f));
        g.fillPath (p);
        g.setColour (col);
        juce::Path edge;
        edge.startNewSubPath (pts.front());
        for (const auto& pt : pts)
            edge.lineTo (pt);
        g.strokePath (edge, juce::PathStrokeType (1.2f));
    };
    fillFromTop (s2Top, c::stage2);
    fillFromTop (shTop, c::regionSh);
    if (levelerOn)
        fillFromTop (liftTop, c::sLift);
    fillFromTop (sTop, c::regionS);

    g.setColour (c::accent);
    g.strokePath (outPath, juce::PathStrokeType (1.3f));

    g.setColour (c::panelRaised);
    g.fillRoundedRectangle (probStrip, 3.0f);
    g.setColour (c::probability);
    g.strokePath (prob, juce::PathStrokeType (1.2f));
    g.setColour (c::textMuted);
    g.setFont (font (10.0f));
    g.drawText ("SIBILANCE PROBABILITY", probStrip.reduced (4.0f, 0.0f), juce::Justification::centredLeft);
    juce::ignoreUnused (lastX);

    // Legend, on the title row: inside the plot the reduction curves, which hang from the top, hid it.
    auto legend = title.withTrimmedLeft (juce::GlyphArrangement::getStringWidth (font (11.5f, true), "SIBILANCE TIMELINE") + 22.0f)
                      .withTrimmedRight (36.0f);
    // While the S Leveler is on the SH and stage 2 reductions rest: their place goes to its raises.
    std::vector<std::pair<const char*, juce::Colour>> items { { "S REDUCTION", c::regionS } };
    if (levelerOn)
        items.push_back ({ "S LIFT", c::sLift });
    else
        items.insert (items.end(), { { "SH REDUCTION", c::regionSh }, { "STAGE 2", c::stage2 } });
    items.insert (items.end(), { { "OUTPUT", c::accent }, { "FRICATIVE KEPT", c::protect }, { "TRANSIENT KEPT", c::transient } });
    g.setFont (font (10.0f, true));
    for (const auto& [text, col] : items)
    {
        g.setColour (col);
        g.fillRect (legend.removeFromLeft (8.0f).withSizeKeepingCentre (8.0f, 8.0f));
        legend.removeFromLeft (4.0f);
        g.setColour (c::textSecondary);
        const float tw = juce::GlyphArrangement::getStringWidth (font (10.0f, true), text) + 12.0f;
        g.drawText (text, legend.removeFromLeft (tw), juce::Justification::centredLeft);
    }
}

//==================================================================================================
SpectrumDisplay::SpectrumDisplay()
{
    fifoIn.assign ((std::size_t) kSize, 0.0f);
    fifoOut.assign ((std::size_t) kSize, 0.0f);
    work.assign ((std::size_t) (2 * kSize), 0.0f);
    specIn.assign ((std::size_t) (kSize / 2), -120.0f);
    specOut.assign ((std::size_t) (kSize / 2), -120.0f);
}

void SpectrumDisplay::pushSamples (const float* in, const float* out, int n)
{
    for (int i = 0; i < n; ++i)
    {
        fifoIn[(std::size_t) fifoPos] = in[i];
        fifoOut[(std::size_t) fifoPos] = out[i];
        if (++fifoPos >= kSize)
        {
            fifoPos = 0;
            analyse();
        }
    }
}

void SpectrumDisplay::analyse()
{
    auto run = [this] (const std::vector<float>& src, std::vector<float>& dst)
    {
        std::copy (src.begin(), src.end(), work.begin());
        std::fill (work.begin() + kSize, work.end(), 0.0f);
        window.multiplyWithWindowingTable (work.data(), (size_t) kSize);
        fft.performFrequencyOnlyForwardTransform (work.data());
        for (int k = 0; k < kSize / 2; ++k)
        {
            const float db = juce::Decibels::gainToDecibels (work[(std::size_t) k] * 4.0f / kSize, -120.0f);
            float& v = dst[(std::size_t) k];
            v = db > v ? 0.6f * db + 0.4f * v : 0.85f * v + 0.15f * db;
        }
    };
    run (fifoIn, specIn);
    run (fifoOut, specOut);
}

void SpectrumDisplay::setState (const dsp::ZydaMeters& m, double freqLow, double freqHigh, double scLow, double scHigh, double sampleRate)
{
    meters = m;
    lowHz = freqLow;
    highHz = freqHigh;
    scLowHz = scLow;
    scHighHz = scHigh;
    fs = sampleRate;
}

juce::Rectangle<float> SpectrumDisplay::plotArea() const
{
    return getLocalBounds().toFloat().reduced (10.0f, 8.0f).withTrimmedTop (16.0f).withTrimmedBottom (14.0f);
}

float SpectrumDisplay::xForHz (float hz, juce::Rectangle<float> r) const
{
    const float t = std::log (juce::jlimit (40.0f, 20000.0f, hz) / 40.0f) / std::log (20000.0f / 40.0f);
    return r.getX() + t * r.getWidth();
}

float SpectrumDisplay::hzForX (float x, juce::Rectangle<float> r) const
{
    return 40.0f * std::pow (20000.0f / 40.0f, juce::jlimit (0.0f, 1.0f, (x - r.getX()) / std::max (1.0f, r.getWidth())));
}

//==================================================================================================
void SpectrumDisplay::setBandParameters (juce::RangedAudioParameter* low, juce::RangedAudioParameter* high)
{
    band = { low, high };
    setTooltip ("Drag the edges of the shaded band to set Freq Low and Freq High; double-click an edge to reset it.");
}

float SpectrumDisplay::handleX (int handle) const { return xForHz ((float) (handle == 0 ? lowHz : highHz), plotArea()); }

int SpectrumDisplay::handleAt (juce::Point<float> p) const
{
    const auto r = plotArea();
    if (band[0] == nullptr || band[1] == nullptr || ! r.expanded (8.0f, 4.0f).contains (p))
        return -1;
    const float d0 = std::abs (p.x - handleX (0)), d1 = std::abs (p.x - handleX (1));
    return std::min (d0, d1) > 8.0f ? -1 : (d0 <= d1 ? 0 : 1);
}

void SpectrumDisplay::moveHandle (int handle, float hz)
{
    // The engine keeps the edges at least a third of an octave apart; the handles do not promise more.
    hz = handle == 0 ? std::min (hz, 0.8f * (float) highHz) : std::max (hz, 1.25f * (float) lowHz);
    auto& p = *band[(std::size_t) handle];
    const auto range = p.getNormalisableRange();
    hz = juce::jlimit (range.start, range.end, hz);
    (handle == 0 ? lowHz : highHz) = hz;
    p.setValueNotifyingHost (p.convertTo0to1 (hz));
    repaint();
}

void SpectrumDisplay::mouseMove (const juce::MouseEvent& e)
{
    const int h = handleAt (e.position);
    if (h == hovered)
        return;
    hovered = h;
    setMouseCursor (h >= 0 ? juce::MouseCursor::LeftRightResizeCursor : juce::MouseCursor::NormalCursor);
    repaint();
}

void SpectrumDisplay::mouseExit (const juce::MouseEvent&)
{
    if (dragged < 0 && hovered >= 0)
    {
        hovered = -1;
        repaint();
    }
}

void SpectrumDisplay::mouseDown (const juce::MouseEvent& e)
{
    dragged = e.mods.isLeftButtonDown() ? handleAt (e.position) : -1;
    if (dragged >= 0)
        band[(std::size_t) dragged]->beginChangeGesture();
}

void SpectrumDisplay::mouseDrag (const juce::MouseEvent& e)
{
    if (dragged >= 0)
        moveHandle (dragged, hzForX (e.position.x, plotArea()));
}

void SpectrumDisplay::mouseUp (const juce::MouseEvent&)
{
    if (dragged >= 0)
        band[(std::size_t) dragged]->endChangeGesture();
    dragged = -1;
}

void SpectrumDisplay::mouseDoubleClick (const juce::MouseEvent& e)
{
    const int h = handleAt (e.position);
    if (h < 0)
        return;
    auto& p = *band[(std::size_t) h];
    p.beginChangeGesture();
    p.setValueNotifyingHost (p.getDefaultValue());
    p.endChangeGesture();
}
//==================================================================================================

float SpectrumDisplay::yForDb (float db, juce::Rectangle<float> r) const
{
    return r.getY() + r.getHeight() * juce::jlimit (0.0f, 1.0f, (0.0f - db) / 96.0f);
}

void SpectrumDisplay::paint (juce::Graphics& g)
{
    auto bounds = getLocalBounds().toFloat();
    drawPanel (g, bounds);
    const auto r = plotArea();
    g.setFont (font (11.5f, true));
    g.setColour (c::textSecondary);
    g.drawText ("FREQUENCY", bounds.reduced (10.0f, 8.0f).removeFromTop (16.0f), juce::Justification::centredLeft);

    // Grid
    g.setFont (font (9.5f));
    for (float hz : { 100.0f, 1000.0f, 2000.0f, 5000.0f, 10000.0f })
    {
        const float x = xForHz (hz, r);
        g.setColour (c::panelEdge.withAlpha (0.6f));
        g.drawVerticalLine ((int) x, r.getY(), r.getBottom());
        g.setColour (c::textMuted);
        g.drawText (hz >= 1000.0f ? juce::String (hz / 1000.0f, 0) + "k" : juce::String ((int) hz),
                    juce::Rectangle<float> (x - 20.0f, r.getBottom() + 1.0f, 40.0f, 12.0f), juce::Justification::centred);
    }

    // Detection range and split frequency.
    const float x0 = xForHz ((float) lowHz, r), x1 = xForHz ((float) highHz, r);
    g.setColour (c::regionS.withAlpha (0.07f));
    g.fillRect (juce::Rectangle<float> (x0, r.getY(), x1 - x0, r.getHeight()));
    const float xs = xForHz (meters.splitHz, r);
    g.setColour (c::textMuted.withAlpha (0.7f));
    for (float y = r.getY(); y < r.getBottom(); y += 6.0f)
        g.drawVerticalLine ((int) xs, y, std::min (y + 3.0f, r.getBottom()));

    // Sidechain filter curve (2nd-order high-pass and low-pass), top strip.
    {
        juce::Path sc;
        for (int i = 0; i <= 200; ++i)
        {
            const float hz = 40.0f * std::pow (500.0f, (float) i / 200.0f);
            const double wl = hz / scLowHz, wh = hz / scHighHz;
            double mag = 1.0;
            if (scLowHz > 20.5)
                mag *= wl * wl / std::sqrt ((1.0 - wl * wl) * (1.0 - wl * wl) + 2.0 * wl * wl);
            if (scHighHz < 19999.0)
                mag *= 1.0 / std::sqrt ((1.0 - wh * wh) * (1.0 - wh * wh) + 2.0 * wh * wh);
            const float y = r.getY() + 2.0f + 14.0f * juce::jlimit (0.0f, 1.0f, (float) (-20.0 * std::log10 (mag + 1.0e-9) / 24.0));
            const float x = xForHz (hz, r);
            i == 0 ? sc.startNewSubPath (x, y) : sc.lineTo (x, y);
        }
        g.setColour (c::textMuted);
        g.strokePath (sc, juce::PathStrokeType (1.0f));
    }

    // Spectra.
    auto spectrumPath = [&] (const std::vector<float>& spec, bool closed)
    {
        juce::Path p;
        bool started = false;
        for (int k = 1; k < kSize / 2; ++k)
        {
            const float hz = (float) (k * fs / kSize);
            if (hz < 40.0f || hz > 20000.0f)
                continue;
            const auto pt = juce::Point<float> (xForHz (hz, r), yForDb (spec[(std::size_t) k], r));
            if (! started)
            {
                if (closed)
                {
                    p.startNewSubPath (pt.x, r.getBottom());
                    p.lineTo (pt);
                }
                else
                    p.startNewSubPath (pt);
                started = true;
            }
            else
                p.lineTo (pt);
        }
        if (closed && started)
        {
            p.lineTo (r.getRight(), r.getBottom());
            p.closeSubPath();
        }
        return p;
    };
    g.setColour (c::metalDark.withAlpha (0.6f));
    g.fillPath (spectrumPath (specIn, true));
    g.setColour (c::accent);
    g.strokePath (spectrumPath (specOut, false), juce::PathStrokeType (1.2f));

    // Current attenuation bands (bell shapes scaled by their reduction).
    auto bell = [&] (float centre, float grDb, juce::Colour col, float widthOct)
    {
        if (grDb < 0.05f)
            return;
        juce::Path p;
        const float top = r.getY() + 18.0f;
        for (int i = 0; i <= 80; ++i)
        {
            const float o = -widthOct + 2.0f * widthOct * i / 80.0f;
            const float hz = centre * std::pow (2.0f, o);
            const float w = 0.5f * (1.0f + std::cos (juce::MathConstants<float>::pi * o / widthOct));
            const auto pt = juce::Point<float> (xForHz (hz, r), top + w * grDb * 3.0f);
            i == 0 ? p.startNewSubPath (pt) : p.lineTo (pt);
        }
        g.setColour (col.withAlpha (0.35f));
        g.fillPath (p);
        g.setColour (col);
        g.strokePath (p, juce::PathStrokeType (1.4f));
    };
    // Handles of the detection band: a line and a grip on each edge, with the frequency while in use.
    if (band[0] != nullptr && band[1] != nullptr)
        for (int h = 0; h < 2; ++h)
        {
            const bool active = h == dragged || (dragged < 0 && h == hovered);
            const float x = handleX (h);
            g.setColour (c::regionS.withAlpha (active ? 1.0f : 0.45f));
            g.fillRect (x - 0.75f, r.getY(), 1.5f, r.getHeight());
            g.fillRoundedRectangle (x - 3.0f, r.getCentreY() - 11.0f, 6.0f, 22.0f, 3.0f);
            if (active)
            {
                const double hz = h == 0 ? lowHz : highHz;
                const juce::String text = hz >= 1000.0 ? juce::String (hz / 1000.0, 2) + " kHz" : juce::String ((int) hz) + " Hz";
                const auto box = juce::Rectangle<float> (62.0f, 16.0f).withCentre ({ juce::jlimit (r.getX() + 31.0f, r.getRight() - 31.0f, x), r.getBottom() - 12.0f });
                g.setColour (c::panel.withAlpha (0.9f));
                g.fillRoundedRectangle (box, 3.0f);
                g.setColour (c::textPrimary);
                g.setFont (font (10.5f, true));
                g.drawText (text, box, juce::Justification::centred);
            }
        }

    bell (meters.cutHzSh, meters.grShDb, c::regionSh, 0.9f);
    bell (meters.cutHzS, meters.grSDb, c::regionS, 0.7f);
    bell (meters.eventPeakHz, meters.grStage2Db, c::stage2, 0.25f);

    // S Leveler: everything above the corner moves together (raises are drawn upwards).
    if (std::abs (meters.levelerGainDb) > 0.05f && meters.levelerHz > 0.0f)
    {
        const float top = r.getY() + 18.0f;
        juce::Path p;
        p.startNewSubPath (xForHz (0.5f * meters.levelerHz, r), top);
        for (int i = 0; i <= 60; ++i)
        {
            const float hz = 0.5f * meters.levelerHz * std::pow (40000.0f / meters.levelerHz, (float) i / 60.0f);
            const float q = hz / meters.levelerHz, w = q * q * q * q / (1.0f + q * q * q * q);
            p.lineTo (xForHz (hz, r), top + w * meters.levelerGainDb * 3.0f);
        }
        const auto col = meters.levelerGainDb > 0.0f ? c::regionS : c::sLift;
        juce::Path fill (p);
        fill.lineTo (r.getRight(), top);
        fill.closeSubPath();
        g.setColour (col.withAlpha (0.3f));
        g.fillPath (fill);
        g.setColour (col);
        g.strokePath (p, juce::PathStrokeType (1.4f));
    }
    for (std::size_t k = 0; k < meters.whistleDb.size(); ++k)
        bell (meters.whistleHz[k], meters.whistleDb[k], c::whistle, 0.09f);

    g.setColour (c::textMuted);
    g.setFont (font (10.0f));
    g.drawText ("IN", juce::Rectangle<float> (r.getRight() - 90.0f, r.getY(), 40.0f, 12.0f), juce::Justification::centredRight);
    g.setColour (c::accent);
    g.drawText ("OUT", juce::Rectangle<float> (r.getRight() - 44.0f, r.getY(), 40.0f, 12.0f), juce::Justification::centredRight);
}

//==================================================================================================
void FeaturePanel::setState (const dsp::ZydaMeters& m, double sampleRate, double cpuLoad)
{
    meters = m;
    fs = sampleRate;
    cpu = cpuLoad;
    for (int k = 0; k < dsp::kNumEventClasses; ++k)
        smoothClasses[(std::size_t) k] = 0.7f * smoothClasses[(std::size_t) k] + 0.3f * m.classes[(std::size_t) k];
}

void FeaturePanel::paint (juce::Graphics& g)
{
    auto bounds = getLocalBounds().toFloat();
    drawPanel (g, bounds);
    auto r = bounds.reduced (10.0f, 8.0f);
    auto title = r.removeFromTop (16.0f);
    g.setFont (font (11.5f, true));
    g.setColour (c::textSecondary);
    g.drawText ("ANALYSIS", title, juce::Justification::centredLeft);
    r.removeFromTop (4.0f);

    auto left = r.removeFromLeft (r.getWidth() * 0.5f).reduced (0.0f, 0.0f);
    auto right = r.withTrimmedLeft (8.0f);

    auto bar = [&g] (juce::Rectangle<float>& area, const juce::String& name, float v, juce::Colour col, const juce::String& text)
    {
        auto row = area.removeFromTop (13.0f);
        area.removeFromTop (1.5f);
        g.setFont (font (10.0f));
        g.setColour (c::textSecondary);
        g.drawText (name, row.removeFromLeft (78.0f), juce::Justification::centredLeft);
        auto valueArea = row.removeFromRight (48.0f);
        g.setColour (c::panelRaised);
        g.fillRoundedRectangle (row.reduced (0.0f, 3.0f), 2.0f);
        g.setColour (col);
        g.fillRoundedRectangle (row.reduced (0.0f, 3.0f).withWidth (row.getWidth() * juce::jlimit (0.0f, 1.0f, v)), 2.0f);
        g.setColour (c::textPrimary);
        g.drawText (text, valueArea, juce::Justification::centredRight);
    };

    static const char* classNames[] = { "SIBILANT", "FRICATIVE", "VOICED", "PLOSIVE", "BREATH", "SILENCE" };
    const juce::Colour classColours[] = { c::regionS, c::protect, c::accent, c::transient, c::metalLight, c::textMuted };
    for (int k = 0; k < dsp::kNumEventClasses; ++k)
        bar (left, classNames[k], smoothClasses[(std::size_t) k], classColours[k], juce::String (smoothClasses[(std::size_t) k], 2));
    left.removeFromTop (4.0f);
    bar (left, "C SIB", meters.cSib, c::regionS, juce::String (meters.cSib, 2));
    bar (left, "C FRIC", meters.cFric, c::protect, juce::String (meters.cFric, 2));
    bar (left, "C TRANS", meters.cTrans, c::transient, juce::String (meters.cTrans, 2));
    bar (left, "C HARM", meters.cHarm, c::accent, juce::String (meters.cHarm, 2));
    bar (left, "C INTELL", meters.cIntell, c::meterMid, juce::String (meters.cIntell, 2));

    bar (right, "CENTROID", meters.centroidHz / 12000.0f, c::metalLight, juce::String (meters.centroidHz / 1000.0f, 1) + " kHz");
    bar (right, "FLATNESS", meters.flatness, c::metalLight, juce::String (meters.flatness, 2));
    bar (right, "SIB. INDEX", meters.contrastDb / 50.0f, c::metalLight, juce::String (juce::roundToInt (meters.contrastDb)) + " dB");
    bar (right, "VOICING", meters.periodicity, c::metalLight, juce::String (meters.periodicity, 2));
    bar (right, "ZCR", meters.zcrHz / 12000.0f, c::metalLight, juce::String (meters.zcrHz / 1000.0f, 1) + " k/s");
    bar (right, "GUARD COST", meters.guardCost / 100.0f, c::protect, juce::String (juce::roundToInt (meters.guardCost)));
    right.removeFromTop (6.0f);

    g.setFont (font (10.0f));
    auto line = [&g, &right] (const juce::String& k, const juce::String& v)
    {
        auto row = right.removeFromTop (14.0f);
        g.setColour (c::textMuted);
        g.drawText (k, row.removeFromLeft (92.0f), juce::Justification::centredLeft);
        g.setColour (c::textPrimary);
        g.drawText (v, row, juce::Justification::centredLeft);
    };
    static const char* processingNames[] = { "Auto", "Wide Band", "Split Band", "Multiband", "Spectral", "Hybrid" };
    juce::String proc = processingNames[juce::jlimit (0, 5, meters.processing)];
    if (meters.spectralActive)
        proc << " (STFT)";
    if (meters.spectralUnavailable)
        proc << " - spectral needs HQ/Ultra";
    line ("PROCESSING", proc);
    line ("LATENCY", juce::String (meters.latencySamples) + " smp, " + juce::String (1000.0 * meters.latencySamples / fs, 2) + " ms, "
                         + (meters.linearPhaseActive ? "linear ph." : "min. phase"));
    line ("CPU", juce::String (cpu * 100.0, 1) + " %   STEREO CORR. " + juce::String (meters.outputCorrelation, 2));
    line ("PROFILE", juce::String (meters.typicalSPeakHz / 1000.0f, 1) + " / " + juce::String (meters.typicalShPeakHz / 1000.0f, 1)
                         + " kHz, " + juce::String (juce::roundToInt (meters.typicalRelDb)) + " dB, " + juce::String ((int) meters.profileEvents) + " events");
    if (meters.levelerOn)
    {
        const float gain = std::abs (meters.levelerGainDb) < 0.05f ? 0.0f : -meters.levelerGainDb;
        line ("S LEVELER", (gain > 0.0f ? "+" : "") + juce::String (gain, 1) + " dB,  USUAL S " + juce::String (meters.levelerTypicalDb, 1) + " dB");
    }
    if (meters.learning || meters.learnProgress > 0.0f)
        line ("LEARN", meters.learning ? juce::String (juce::roundToInt (meters.learnProgress * 100.0f)) + " %" : juce::String ("custom profile ready"));
}

} // namespace zygote::ui
