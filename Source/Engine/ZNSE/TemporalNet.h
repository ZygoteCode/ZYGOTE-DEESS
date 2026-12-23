#pragma once

#include <algorithm>
#include <array>
#include <cmath>
#include <cstddef>
#include <cstdint>
#include <cstring>
#include <vector>

#if defined(_M_X64) || defined(__SSE2__)
    #include <xmmintrin.h>
    #define ZYGOTE_NEURAL_SSE 1
#endif

namespace zygote::dsp
{
/** y = W x + b in float. The rows are stored in groups of 16, column by column, so that four SSE registers hold the sums
    of a group while the inputs go by. Every machine does the same operations in the same order: same bits everywhere. */
class DenseMatrix
{
public:
    static constexpr int kGroup = 16;

    void resize (int rowCount, int columnCount)
    {
        rows = rowCount;
        columns = columnCount;
        groups = (rows + kGroup - 1) / kGroup;
        weights.assign ((std::size_t) (groups * kGroup * columns), 0.0f);
        bias.assign ((std::size_t) (groups * kGroup), 0.0f);
    }

    void set (int r, int c, float v) noexcept { weights[(std::size_t) ((r / kGroup) * kGroup * columns + c * kGroup + r % kGroup)] = v; }
    void setBias (int r, float v) noexcept { bias[(std::size_t) r] = v; }

    [[nodiscard]] int paddedRows() const noexcept { return groups * kGroup; }
    [[nodiscard]] int rowCount() const noexcept { return rows; }
    [[nodiscard]] int columnCount() const noexcept { return columns; }

    /** The columns come in `parts` blocks of the same length (the steps of a convolution); out: paddedRows() values. */
    void multiply (const float* const* x, int parts, float* out) const noexcept
    {
        const int each = columns / parts;
        const float* w = weights.data();
        for (int g = 0; g < groups; ++g)
        {
            const float* b = bias.data() + g * kGroup;
            float* o = out + g * kGroup;
#if ZYGOTE_NEURAL_SSE
            __m128 s0 = _mm_loadu_ps (b), s1 = _mm_loadu_ps (b + 4), s2 = _mm_loadu_ps (b + 8), s3 = _mm_loadu_ps (b + 12);
            for (int p = 0; p < parts; ++p)
                for (int c = 0; c < each; ++c, w += kGroup)
                {
                    const __m128 v = _mm_set1_ps (x[p][c]);
                    s0 = _mm_add_ps (s0, _mm_mul_ps (v, _mm_loadu_ps (w)));
                    s1 = _mm_add_ps (s1, _mm_mul_ps (v, _mm_loadu_ps (w + 4)));
                    s2 = _mm_add_ps (s2, _mm_mul_ps (v, _mm_loadu_ps (w + 8)));
                    s3 = _mm_add_ps (s3, _mm_mul_ps (v, _mm_loadu_ps (w + 12)));
                }
            _mm_storeu_ps (o, s0);
            _mm_storeu_ps (o + 4, s1);
            _mm_storeu_ps (o + 8, s2);
            _mm_storeu_ps (o + 12, s3);
#else
            for (int i = 0; i < kGroup; ++i)
                o[i] = b[i];
            for (int p = 0; p < parts; ++p)
                for (int c = 0; c < each; ++c, w += kGroup)
                    for (int i = 0; i < kGroup; ++i)
                        o[i] += x[p][c] * w[i];
#endif
        }
    }

private:
    int rows = 0, columns = 0, groups = 0;
    std::vector<float> weights, bias;
};

/** The weights of a ZNSE network (written by Research/Python/zn/export.py): read once, shared, never changed. */
struct TemporalWeights
{
    int inputs = 0, width = 0, kernel = 0, ahead = 0, hidden = 0, outputs = 0;
    std::vector<int> dilations, lags;
    DenseMatrix enter, leave;
    std::vector<DenseMatrix> layers, heads; // one head per lag
    bool valid = false;

    /** data: 32-bit words. False (and valid == false) if they do not describe a network. */
    bool read (const std::uint32_t* data, std::size_t words)
    {
        valid = false;
        std::size_t at = 0;
        const auto next = [&]() -> std::int32_t { return at < words ? (std::int32_t) data[at++] : 0; };
        if (next() != 0x314E535A) // "ZSN1"
            return false;
        inputs = next();
        width = next();
        kernel = next();
        ahead = next();
        hidden = next();
        outputs = next();
        const int layerCount = next(), lagCount = next();
        const auto sane = [] (int v, int top) { return v > 0 && v <= top; };
        if (! sane (inputs, 256) || ! sane (width, 512) || ! sane (kernel, 8) || ahead < 0 || ahead >= kernel || ! sane (hidden, 512)
            || ! sane (outputs, 128) || ! sane (layerCount, 32) || ! sane (lagCount, 64))
            return false;
        dilations.resize ((std::size_t) layerCount);
        for (auto& d : dilations)
        {
            d = next();
            if (! sane (d, 4096))
                return false;
        }
        lags.resize ((std::size_t) lagCount);
        for (auto& l : lags)
            l = next();
        // A matrix: one bias and one scale per row, then the row as 16-bit integers, two in a word.
        const auto matrix = [&] (DenseMatrix& m, int rows, int columns)
        {
            m.resize (rows, columns);
            for (int r = 0; r < rows; ++r)
            {
                float bias = 0.0f, scale = 0.0f;
                if (at + 2 + (std::size_t) (columns + 1) / 2 > words)
                    return false;
                std::memcpy (&bias, data + at++, 4);
                std::memcpy (&scale, data + at++, 4);
                m.setBias (r, bias);
                for (int c = 0; c < columns; ++c)
                {
                    const std::uint32_t w = data[at + (std::size_t) (c / 2)];
                    m.set (r, c, scale * (float) (std::int16_t) (std::uint16_t) (c % 2 == 0 ? w & 0xffffu : w >> 16));
                }
                at += (std::size_t) (columns + 1) / 2;
            }
            return true;
        };
        layers.resize ((std::size_t) layerCount);
        heads.resize ((std::size_t) lagCount);
        bool ok = matrix (enter, width, inputs);
        for (auto& l : layers)
            ok = ok && matrix (l, 2 * width, kernel * width);
        ok = ok && matrix (leave, 2 * hidden, width);
        for (auto& h : heads)
            ok = ok && matrix (h, outputs, hidden);
        valid = ok && at == words;
        return valid;
    }
};

/** Runs a ZNSE network one millisecond at a time. A layer is a dilated convolution with a rational gate and a residual:

        (a, b) = W0 h[t - 2 d] + W1 h[t - d] + W2 h[t] + c,     h'[t] = h[t - ahead d] + a (1 + b / (1 + |b|)) / 2

    Its memory is a ring of past inputs. A layer with `ahead` > 0 speaks about an earlier instant: delay() is the sum.
    No allocation after prepare(); copies of a prepared network do not allocate either. */
class TemporalNet
{
public:
    void prepare (const TemporalWeights& w)
    {
        weights = &w;
        rings.assign (w.layers.size(), {});
        int widest = std::max (w.enter.paddedRows(), std::max (w.leave.paddedRows(), 64));
        totalDelay = 0;
        for (std::size_t i = 0; i < rings.size(); ++i)
        {
            rings[i].length = (w.kernel - 1) * w.dilations[i] + 1;
            rings[i].values.assign ((std::size_t) (rings[i].length * w.width), 0.0f);
            widest = std::max (widest, w.layers[i].paddedRows());
            totalDelay += w.ahead * w.dilations[i];
        }
        for (const auto& h : w.heads)
            widest = std::max (widest, h.paddedRows());
        state.assign ((std::size_t) widest, 0.0f);
        sum.assign ((std::size_t) widest, 0.0f);
        reset();
    }

    void reset() noexcept
    {
        for (auto& r : rings)
        {
            std::fill (r.values.begin(), r.values.end(), 0.0f);
            r.now = 0;
        }
    }

    [[nodiscard]] bool ready() const noexcept { return weights != nullptr && weights->valid; }
    /** Milliseconds between the newest input and the instant the hidden state speaks about. */
    [[nodiscard]] int delay() const noexcept { return totalDelay; }
    [[nodiscard]] const TemporalWeights& model() const noexcept { return *weights; }

    /** One more millisecond of input (model().inputs values). */
    void advance (const float* x) noexcept
    {
        const TemporalWeights& w = *weights;
        const int width = w.width;
        const float* in[1] { x };
        w.enter.multiply (in, 1, state.data());
        for (std::size_t i = 0; i < rings.size(); ++i)
        {
            Ring& r = rings[i];
            r.now = r.now + 1 == r.length ? 0 : r.now + 1;
            std::memcpy (r.at (r.now, width), state.data(), (std::size_t) width * sizeof (float));
            const float* steps[8];
            for (int k = 0; k < w.kernel; ++k)
                steps[k] = r.at (r.back ((w.kernel - 1 - k) * w.dilations[i]), width);
            w.layers[i].multiply (steps, w.kernel, sum.data());
            const float* old = r.at (r.back (w.ahead * w.dilations[i]), width);
            gated (sum.data(), sum.data() + width, width, old, state.data());
        }
        const float* last[1] { state.data() };
        w.leave.multiply (last, 1, sum.data());
        gated (sum.data(), sum.data() + w.hidden, w.hidden, nullptr, state.data());
    }

    /** What the network says with the head of one lag (an index into model().lags): model().outputs values. */
    void read (int lag, float* out) noexcept
    {
        const TemporalWeights& w = *weights;
        const float* hidden[1] { state.data() };
        w.heads[(std::size_t) std::clamp (lag, 0, (int) w.heads.size() - 1)].multiply (hidden, 1, sum.data());
        std::memcpy (out, sum.data(), (std::size_t) w.outputs * sizeof (float));
    }

private:
    struct Ring
    {
        std::vector<float> values;
        int length = 1, now = 0;
        [[nodiscard]] float* at (int i, int width) noexcept { return values.data() + (std::size_t) i * (std::size_t) width; }
        [[nodiscard]] int back (int steps) const noexcept { return now >= steps ? now - steps : now - steps + length; }
    };

    /** out = base + a (1 + b / (1 + |b|)) / 2 */
    static void gated (const float* a, const float* b, int n, const float* base, float* out) noexcept
    {
        for (int i = 0; i < n; ++i)
        {
            const float g = 0.5f + 0.5f * (b[i] / (1.0f + std::abs (b[i])));
            out[i] = (base != nullptr ? base[i] : 0.0f) + a[i] * g;
        }
    }

    const TemporalWeights* weights = nullptr;
    std::vector<Ring> rings;
    std::vector<float> state, sum;
    int totalDelay = 0;
};

} // namespace zygote::dsp
