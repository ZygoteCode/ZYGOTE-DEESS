// zygote_render: offline renderer driven by the Python research harness (Research/Python).
// Runs the production ZYDA engine on a WAV file in fixed-size blocks, exactly as a host would.
//
//   zygote_render <in.wav> <out.wav> [--set id=value]... [--sidechain sc.wav] [--block N]
//                 [--telemetry tel.npy] [--decimation N] [--learn seconds] [--info info.json]
//
// The output is delayed by the reported latency (written to the info file); the harness aligns it.
#include "DSP/Core/DspInfo.h"
#include "Engine/ZSCI/ParameterSpecs.h"
#include "Engine/ZSCI/Telemetry.h"
#include "Engine/ZSCI/ZydaProcessor.h"
#include "WavFile.h"

#include <cstdio>
#include <fstream>
#include <string>
#include <vector>

using namespace zygote;

namespace
{
int fail (const std::string& message)
{
    std::fprintf (stderr, "zygote_render: %s\n", message.c_str());
    return 1;
}
} // namespace

/** --list-params out.json: the parameter specs (single source of truth) for the Python harness. */
int listParams (const std::string& path)
{
    std::ofstream o (path);
    o << "[\n";
    bool first = true;
    for (const auto& s : dsp::parameterSpecs())
    {
        o << (first ? "" : ",\n") << "  {\"id\": \"" << s.id << "\", \"name\": \"" << s.name << "\", \"group\": \"" << s.group
          << "\", \"kind\": \"" << (s.kind == dsp::ParamSpec::Kind::Float ? "float" : s.kind == dsp::ParamSpec::Kind::Choice ? "choice" : "switch")
          << "\", \"min\": " << s.min << ", \"max\": " << s.max << ", \"default\": " << s.defaultValue << ", \"unit\": \"" << s.unit
          << "\", \"choices\": [";
        for (std::size_t i = 0; i < s.choices.size(); ++i)
            o << (i ? ", " : "") << "\"" << s.choices[i] << "\"";
        o << "]}";
        first = false;
    }
    o << "\n]\n";
    return 0;
}

int main (int argc, char** argv)
{
    if (argc == 3 && std::string (argv[1]) == "--list-params")
        return listParams (argv[2]);
    if (argc < 3)
        return fail ("usage: zygote_render <in.wav> <out.wav> [--set id=value]... [--sidechain sc.wav] [--block N] "
                     "[--telemetry tel.npy] [--decimation N] [--learn seconds] [--info info.json]");

    const std::string inPath = argv[1], outPath = argv[2];
    std::string scPath, telPath, infoPath;
    int block = 256, decimation = 48;
    double learnSeconds = 0.0;
    dsp::ZydaParameters params;

    for (int i = 3; i < argc; ++i)
    {
        const std::string a = argv[i];
        auto next = [&] () -> std::string { return i + 1 < argc ? std::string (argv[++i]) : std::string(); };
        if (a == "--set")
        {
            const std::string kv = next();
            const auto eq = kv.find ('=');
            if (eq == std::string::npos)
                return fail ("bad --set " + kv);
            const std::string key = kv.substr (0, eq);
            const double value = std::stod (kv.substr (eq + 1));
            if (! dsp::setParameter (params, key, value))
                return fail ("unknown parameter " + key);
        }
        else if (a == "--sidechain") scPath = next();
        else if (a == "--telemetry") telPath = next();
        else if (a == "--decimation") decimation = std::max (1, std::stoi (next()));
        else if (a == "--block") block = std::max (1, std::stoi (next()));
        else if (a == "--learn") learnSeconds = std::stod (next());
        else if (a == "--info") infoPath = next();
        else return fail ("unknown option " + a);
    }

    tools::AudioData in, sc;
    std::string error;
    if (! tools::readWav (inPath, in, error))
        return fail (error);
    if (! scPath.empty() && ! tools::readWav (scPath, sc, error))
        return fail (error);

    const int channels = std::min (2, in.numChannels());
    const int n = in.numSamples();
    dsp::ZydaProcessor proc;
    proc.setParameters (params);
    proc.prepare (in.sampleRate, block, channels);
    if (learnSeconds > 0.0)
        proc.startLearning (learnSeconds);

    std::vector<float> tel;
    if (! telPath.empty())
    {
        const int rows = n / decimation + 2;
        tel.assign ((std::size_t) rows * dsp::kTelNumColumns, 0.0f);
        proc.setTelemetry (tel.data(), rows, decimation);
    }

    tools::AudioData out;
    out.sampleRate = in.sampleRate;
    out.channels.assign ((std::size_t) channels, std::vector<float> ((std::size_t) n, 0.0f));
    std::vector<float> scBlock[2];
    for (auto& b : scBlock)
        b.assign ((std::size_t) block, 0.0f);

    for (int start = 0; start < n; start += block)
    {
        const int len = std::min (block, n - start);
        float* ptr[2] {};
        for (int ch = 0; ch < channels; ++ch)
        {
            std::copy (in.channels[(std::size_t) ch].begin() + start, in.channels[(std::size_t) ch].begin() + start + len,
                       out.channels[(std::size_t) ch].begin() + start);
            ptr[ch] = out.channels[(std::size_t) ch].data() + start;
        }
        const float* scPtr[2] {};
        int scChannels = 0;
        if (sc.numSamples() > 0)
        {
            scChannels = std::min (2, sc.numChannels());
            for (int ch = 0; ch < scChannels; ++ch)
            {
                auto& src = sc.channels[(std::size_t) ch];
                for (int k = 0; k < len; ++k)
                    scBlock[ch][(std::size_t) k] = start + k < (int) src.size() ? src[(std::size_t) (start + k)] : 0.0f;
                scPtr[ch] = scBlock[ch].data();
            }
        }
        proc.process (ptr, channels, len, scChannels > 0 ? scPtr : nullptr, scChannels);
    }

    if (! tools::writeWavFloat32 (outPath, out, error))
        return fail (error);
    if (! telPath.empty() && ! tools::writeNpyFloat32 (telPath, tel, proc.telemetryRows(), dsp::kTelNumColumns, error))
        return fail (error);
    if (! infoPath.empty())
    {
        std::ofstream info (infoPath);
        info << "{\n  \"dsp_version\": \"" << dsp::DspInfo::versionString() << "\",\n"
             << "  \"sample_rate\": " << in.sampleRate << ",\n"
             << "  \"latency_samples\": " << proc.latencySamples() << ",\n"
             << "  \"telemetry_decimation\": " << decimation << ",\n"
             << "  \"telemetry_rows\": " << proc.telemetryRows() << ",\n"
             << "  \"custom_profile\": " << (proc.hasCustomProfile() ? "true" : "false") << ",\n"
             << "  \"telemetry_columns\": [";
        for (int i = 0; i < dsp::kTelNumColumns; ++i)
            info << (i ? ", " : "") << "\"" << dsp::kTelemetryNames[(std::size_t) i] << "\"";
        info << "]\n}\n";
    }
    return 0;
}
