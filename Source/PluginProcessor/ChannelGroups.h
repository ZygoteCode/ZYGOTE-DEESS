#pragma once

#include <juce_audio_basics/juce_audio_basics.h>

#include <vector>

namespace zygote
{
/** How the channels of a layout share engines (0.5.0: every discrete layout up to 16 channels, 9.1.6 included).

    Two mirrored speakers (L/R, Ls/Rs, the top pairs...) share one stereo engine, so Stereo Mode and Stereo Link
    act inside the pair exactly as on a stereo track. A speaker without a mirror (the centre) has a mono engine.
    The LFE carries no sibilants: it only gets the latency of the others. Mono and stereo are one group. */
struct ChannelGroups
{
    static constexpr int kMaxChannels = 16;

    struct Group
    {
        int first = 0, second = -1; // channels of the bus; second < 0: one channel
        [[nodiscard]] int size() const noexcept { return second < 0 ? 1 : 2; }
    };

    std::vector<Group> groups;
    std::vector<int> delayedOnly; // LFE
    int main = 0;                 // group that LEARN PROFILE listens to: the centre if there is one (dialogue), else the first
};

[[nodiscard]] ChannelGroups channelGroups (const juce::AudioChannelSet& layout);
[[nodiscard]] bool isSupportedMainLayout (const juce::AudioChannelSet& layout);
} // namespace zygote
