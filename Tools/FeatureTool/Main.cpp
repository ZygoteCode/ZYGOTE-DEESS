// zygote_features: what the ZNSE networks hear, computed by the code of the plug-in, for the training scripts
// (Research/Python/extract_neural.py). Raw little-endian streams, no files:
//
//   stdin   repeated: int32 sample rate, int32 samples, float32 audio[samples]
//   stdout  for each: int32 frames, float32 row[frames][34]: 22 band levels (dB), voice level (dB),
//           10 memory levels (dB re voice), trust
//
// Every recording starts from a fresh state, as after a transport start.
#include "DSP/Core/Denormals.h"
#include "Engine/ZNSE/NeuralFrontEnd.h"

#include <cstdint>
#include <cstdio>
#include <vector>

#if defined(_WIN32)
    #include <fcntl.h>
    #include <io.h>
#endif

using namespace zygote::dsp;

int main()
{
#if defined(_WIN32)
    _setmode (_fileno (stdin), _O_BINARY);
    _setmode (_fileno (stdout), _O_BINARY);
#endif
    constexpr int kColumns = NeuralFrontEnd::kBands + 1 + NeuralFrontEnd::kHigh + 1;
    std::vector<float> audio, rows;
    std::int32_t head[2];
    while (std::fread (head, sizeof (std::int32_t), 2, stdin) == 2)
    {
        const double fs = head[0];
        const auto n = (std::size_t) std::max (0, head[1]);
        if (! (fs >= 8000.0 && fs <= 400000.0))
            return 2;
        audio.resize (n);
        if (std::fread (audio.data(), sizeof (float), n, stdin) != n)
            return 3;
        AnalysisFilterbank bank;
        bank.prepare (fs);
        NeuralFrontEnd front;
        front.prepare (fs, bank);
        rows.clear();
        rows.reserve ((n / (std::size_t) front.frameSamples() + 1) * kColumns);
        for (const float x : audio)
        {
            bank.process (sanitise ((double) x));
            if (! front.process (bank))
                continue;
            for (int b = 0; b < NeuralFrontEnd::kBands; ++b)
                rows.push_back ((float) front.bandDb (b));
            rows.push_back ((float) front.voiceDb());
            for (int k = 0; k < NeuralFrontEnd::kHigh; ++k)
                rows.push_back ((float) front.memoryDb (k));
            rows.push_back ((float) front.trust());
        }
        const auto frames = (std::int32_t) (rows.size() / kColumns);
        std::fwrite (&frames, sizeof (frames), 1, stdout);
        std::fwrite (rows.data(), sizeof (float), rows.size(), stdout);
        std::fflush (stdout);
    }
    return 0;
}
