#include "DSP/Core/DspInfo.h"
#include "Engine/ZSCI/ParameterSpecs.h"

#include <catch2/catch_test_macros.hpp>

#include <set>
#include <string>

using namespace zygote::dsp;

TEST_CASE ("DSP library links and reports its version", "[smoke]")
{
    const std::string expected = std::to_string (DspInfo::major) + "." + std::to_string (DspInfo::minor) + "." + std::to_string (DspInfo::patch);
    REQUIRE (expected == DspInfo::versionString());
}

TEST_CASE ("Parameter specs are unique, in range and round-trip through ZydaParameters", "[smoke][params]")
{
    std::set<std::string> ids;
    ZydaParameters p;
    for (const auto& s : parameterSpecs())
    {
        INFO (s.id);
        REQUIRE (ids.insert (s.id).second);
        REQUIRE (s.min < s.max);
        REQUIRE (s.defaultValue >= s.min);
        REQUIRE (s.defaultValue <= s.max);
        // The spec default is the struct default (one source of truth).
        REQUIRE (std::abs (s.read (p) - s.defaultValue) < 1.0e-9);
        // Every value written can be read back.
        ZydaParameters q;
        const double v = s.kind == ParamSpec::Kind::Float ? 0.5 * (s.min + s.max) : s.max;
        REQUIRE (setParameter (q, s.id, v));
        REQUIRE (std::abs (s.read (q) - (s.kind == ParamSpec::Kind::Float ? v : s.max)) < 1.0e-9);
        if (s.kind == ParamSpec::Kind::Choice)
            REQUIRE ((int) s.choices.size() == (int) s.max + 1);
    }
    REQUIRE (ids.size() >= 50);
    REQUIRE_FALSE (setParameter (p, "noSuchParameter", 1.0));
}
