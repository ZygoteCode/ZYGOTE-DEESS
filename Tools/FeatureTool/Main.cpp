// zygote_features: what the ZNSE networks hear, computed by the code of the plug-in, for the training scripts
// (Research/Python/extract_neural.py). Raw little-endian streams, no files:
//
//   stdin   repeated: int32 sample rate, int32 samples, float32 audio[samples]
//   stdout  for each: int32 frames, float32 row[frames][34]: 22 band levels (dB), voice level (dB),
//           10 memory levels (dB re voice), trust
//
// With --answers every row goes on with what the networks of this build answer to it: their 33 inputs, the outputs of every
// lag of the live network, those of the studio network (Research/Python/neural_same.py compares them with PyTorch).
//
// Every recording starts from a fresh state, as after a transport start.
#include "DSP/Core/Denormals.h"
#include "Engine/ZNSE/Models/NeuralModels.h"
#include "Engine/ZNSE/NeuralFrontEnd.h"
#include "Engine/ZNSE/TemporalNet.h"

#include <cstdint>
#include <cstdio>
#include <cstring>
#include <vector>

#if defined(_WIN32)
    #include <fcntl.h>
    #include <io.h>
#endif

using namespace zygote::dsp;

int main (int argc, char** argv)
{
#if defined(_WIN32)
    _setmode (_fileno (stdin), _O_BINARY);
    _setmode (_fileno (stdout), _O_BINARY);
#endif
    const bool answers = argc > 1 && std::strcmp (argv[1], "--answers") == 0;
    const TemporalWeights &live = models::liveWeights(), &studio = models::studioWeights();
    if (answers && ! (live.valid && studio.valid))
        return 4;
    std::size_t columns = NeuralFrontEnd::kBands + 1 + NeuralFrontEnd::kHigh + 1;
    if (answers)
        columns += NeuralFrontEnd::kInputs + live.lags.size() * (std::size_t) live.outputs + (std::size_t) studio.outputs;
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
        TemporalNet nets[2];
        if (answers)
        {
            nets[0].prepare (live);
            nets[1].prepare (studio);
        }
        rows.clear();
        rows.reserve ((n / (std::size_t) front.frameSamples() + 1) * columns);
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
            if (! answers)
                continue;
            const auto& input = front.inputVector();
            rows.insert (rows.end(), input.begin(), input.end());
            for (auto& net : nets)
            {
                net.advance (input.data());
                for (int lag = 0; lag < (int) net.model().lags.size(); ++lag)
                {
                    const std::size_t at = rows.size();
                    rows.resize (at + (std::size_t) net.model().outputs);
                    net.read (lag, rows.data() + at);
                }
            }
        }
        const auto frames = (std::int32_t) (rows.size() / columns);
        std::fwrite (&frames, sizeof (frames), 1, stdout);
        std::fwrite (rows.data(), sizeof (float), rows.size(), stdout);
        std::fflush (stdout);
    }
    return 0;
}
