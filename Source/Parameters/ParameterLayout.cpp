#include "Parameters/ParameterLayout.h"

namespace zygote::params
{
bool isExcludedFromPresets (const juce::String& parameterId)
{
    return parameterId == id::bypass || parameterId == id::listen;
}

bool isMonitoringParameter (const juce::String& parameterId)
{
    return parameterId == id::bypass || parameterId == id::listen || parameterId == "autoGain";
}

juce::String formatValue (const dsp::ParamSpec& spec, float value)
{
    using K = dsp::ParamSpec::Kind;
    if (spec.kind == K::Choice)
    {
        const int i = juce::jlimit (0, (int) spec.choices.size() - 1, juce::roundToInt (value));
        return spec.choices[(std::size_t) i];
    }
    if (spec.kind == K::Switch)
        return value >= 0.5f ? "On" : "Off";
    const juce::String unit (spec.unit);
    if (unit == "Hz")
        return value >= 1000.0f ? juce::String (value / 1000.0f, value >= 10000.0f ? 1 : 2) + " kHz"
                                : juce::String (juce::roundToInt (value)) + " Hz";
    if (unit == "%")
        return juce::String (juce::roundToInt (value)) + " %";
    if (unit == ":1")
        return juce::String (value, value < 10.0f ? 1 : 0) + ":1";
    if (unit == "ms")
        return juce::String (value, value < 10.0f ? 1 : 0) + " ms";
    if (unit == "dB")
        return juce::String (value, 1) + " dB";
    return juce::String (juce::roundToInt (value));
}

juce::AudioProcessorValueTreeState::ParameterLayout createParameterLayout()
{
    juce::AudioProcessorValueTreeState::ParameterLayout layout;
    using K = dsp::ParamSpec::Kind;
    for (const auto& s : dsp::parameterSpecs())
    {
        const juce::ParameterID pid { s.id, 1 };
        if (s.kind == K::Choice)
        {
            juce::StringArray names;
            for (const char* c : s.choices)
                names.add (c);
            layout.add (std::make_unique<juce::AudioParameterChoice> (pid, s.name, names, juce::roundToInt (s.defaultValue)));
        }
        else if (s.kind == K::Switch)
        {
            layout.add (std::make_unique<juce::AudioParameterBool> (pid, s.name, s.defaultValue >= 0.5));
        }
        else
        {
            juce::NormalisableRange<float> range ((float) s.min, (float) s.max);
            if (s.centre > s.min && s.centre < s.max)
                range.setSkewForCentre ((float) s.centre);
            const dsp::ParamSpec* spec = &s;
            auto attributes = juce::AudioParameterFloatAttributes()
                                  .withLabel (s.unit)
                                  .withStringFromValueFunction ([spec] (float v, int) { return formatValue (*spec, v); });
            layout.add (std::make_unique<juce::AudioParameterFloat> (pid, s.name, range, (float) s.defaultValue, attributes));
        }
    }
    layout.add (std::make_unique<juce::AudioParameterBool> (juce::ParameterID { id::bypass, 1 }, "Bypass", false));
    return layout;
}

ParameterReader::ParameterReader (juce::AudioProcessorValueTreeState& state)
{
    for (const auto& s : dsp::parameterSpecs())
        if (auto* raw = state.getRawParameterValue (s.id))
            values.emplace_back (&s, raw);
    bypassValue = state.getRawParameterValue (id::bypass);
}

dsp::ZydaParameters ParameterReader::read() const noexcept
{
    dsp::ZydaParameters p;
    for (const auto& [spec, raw] : values)
        spec->apply (p, (double) raw->load (std::memory_order_relaxed));
    return p;
}

} // namespace zygote::params
