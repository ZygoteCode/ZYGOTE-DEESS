#include "PluginProcessor/ChannelGroups.h"

#include <array>
#include <utility>

namespace zygote
{
namespace
{
using T = juce::AudioChannelSet::ChannelType;

constexpr std::array<std::pair<T, T>, 13> kMirrored { {
    { T::left, T::right }, { T::leftCentre, T::rightCentre }, { T::leftSurround, T::rightSurround },
    { T::leftSurroundSide, T::rightSurroundSide }, { T::leftSurroundRear, T::rightSurroundRear }, { T::wideLeft, T::wideRight },
    { T::topFrontLeft, T::topFrontRight }, { T::topSideLeft, T::topSideRight }, { T::topRearLeft, T::topRearRight },
    { T::bottomFrontLeft, T::bottomFrontRight }, { T::bottomSideLeft, T::bottomSideRight },
    { T::bottomRearLeft, T::bottomRearRight }, { T::proximityLeft, T::proximityRight } } };

bool isDiscrete (T t) noexcept { return (int) t >= (int) T::discreteChannel0; }

bool mirrored (T a, T b, int first) noexcept
{
    if (isDiscrete (a) && isDiscrete (b))
        return first % 2 == 0; // channels without a position: 1-2, 3-4, ...
    for (const auto& [l, r] : kMirrored)
        if ((a == l && b == r) || (a == r && b == l))
            return true;
    return false;
}
} // namespace

ChannelGroups channelGroups (const juce::AudioChannelSet& layout)
{
    ChannelGroups out;
    const int n = juce::jmin (layout.size(), ChannelGroups::kMaxChannels);
    std::array<bool, ChannelGroups::kMaxChannels> taken {};
    for (int c = 0; c < n; ++c)
    {
        const T type = layout.getTypeOfChannel (c);
        if (taken[(std::size_t) c])
            continue;
        if (type == T::LFE || type == T::LFE2)
        {
            out.delayedOnly.push_back (c);
            continue;
        }
        ChannelGroups::Group g { c, -1 };
        for (int d = c + 1; d < n && g.second < 0; ++d)
        {
            const bool next = ! isDiscrete (type) || d == c + 1;
            if (next && ! taken[(std::size_t) d] && mirrored (type, layout.getTypeOfChannel (d), c))
            {
                g.second = d;
                taken[(std::size_t) d] = true;
            }
        }
        if (type == T::centre)
            out.main = (int) out.groups.size();
        out.groups.push_back (g);
    }
    if (out.groups.empty()) // no layout from the host, or nothing but an LFE: one mono engine
        out.groups.push_back ({ 0, -1 });
    return out;
}

bool isSupportedMainLayout (const juce::AudioChannelSet& layout)
{
    return ! layout.isDisabled() && layout.size() >= 1 && layout.size() <= ChannelGroups::kMaxChannels && layout.getAmbisonicOrder() < 0;
}
} // namespace zygote
