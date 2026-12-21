#pragma once

#include "Engine/ZSCI/ZydaProcessor.h"
#include "UI/Theme.h"

#include <array>

namespace zygote::ui
{
/** EASY page: what the S Leveler and De-Whistle are doing. The last sibilants, newest on the right,
    each as sung and as it leaves the plugin, against the wanted level, this voice's usual level and
    the range usual in speech; and the whistle being cut, shown long enough to be read. */
class LevelerDisplay final : public juce::Component
{
public:
    static constexpr int kShown = 24;
    /** Middle half of 413 sibilants of 14 voices reading sentences, on the scale of this display. */
    static constexpr float kUsualTopDb = -5.0f, kUsualBottomDb = -12.0f;

    void push (const dsp::ZydaMeters& m, double seconds);
    void setTarget (double db) { targetDb = (float) db; }
    void paint (juce::Graphics&) override;

private:
    struct Sibilant
    {
        float sung = 0.0f, after = 0.0f;
    };

    std::array<Sibilant, kShown> ring {};
    int write = 0, count = 0, events = 0;
    dsp::ZydaMeters meters;
    float targetDb = -12.0f;
    float whistleHz = 0.0f, whistleDb = 0.0f;
    double whistleAge = 1.0e9;
};

} // namespace zygote::ui
