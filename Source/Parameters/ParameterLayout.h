#pragma once

#include <juce_audio_processors/juce_audio_processors.h>

#include "Engine/ZSCI/ParameterSpecs.h"
#include "Engine/ZSCI/ZydaParameters.h"

#include <utility>
#include <vector>

namespace zygote::params
{
/** Stable identifiers used directly by the plugin code. All the others come from
    dsp::parameterSpecs(). NEVER rename or reuse an ID: hosts store automation by ID. */
namespace id
{
    inline constexpr const char* bypass = "bypass";
    inline constexpr const char* mode = "mode";
    inline constexpr const char* performance = "performance";
    inline constexpr const char* lookahead = "lookahead";
    inline constexpr const char* listen = "listen";
    inline constexpr const char* profile = "profile";
    inline constexpr const char* engine = "engine";
} // namespace id

/** Version of the saved state layout (stored as an attribute; used to migrate old sessions).
    2 (0.5.0): adds the Listen Ahead parameter and the A/B compare slots.
    3 (0.6.0): adds the Engine parameter; a session without it was made with the Classic engine. */
inline constexpr int kStateVersion = 3;

/** Parameters that presets neither store nor apply: bypass and the listening tool. A/B compare leaves
    the same parameters alone. */
bool isExcludedFromPresets (const juce::String& parameterId);

/** Monitoring switches (bypass, listen, gain match): undo and A/B never record them (0.5.0). */
bool isMonitoringParameter (const juce::String& parameterId);

/** Text shown for a value of a ZYDA parameter (units, kHz, choice names). */
juce::String formatValue (const dsp::ParamSpec& spec, float value);

juce::AudioProcessorValueTreeState::ParameterLayout createParameterLayout();

/** Cached raw-value pointers, read once per audio block into dsp::ZydaParameters (RT-safe). */
class ParameterReader
{
public:
    explicit ParameterReader (juce::AudioProcessorValueTreeState& state);
    [[nodiscard]] dsp::ZydaParameters read() const noexcept;
    [[nodiscard]] bool bypassed() const noexcept { return bypassValue != nullptr && bypassValue->load() >= 0.5f; }

private:
    std::vector<std::pair<const dsp::ParamSpec*, std::atomic<float>*>> values;
    std::atomic<float>* bypassValue = nullptr;
};

} // namespace zygote::params
