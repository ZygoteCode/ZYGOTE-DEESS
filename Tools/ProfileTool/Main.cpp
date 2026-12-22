// zygote_profile: where the ZYDA engine spends its time (Windows). A worker thread runs the engine
// on the zygote_perf worst case while the main thread stops it about every millisecond, reads its
// instruction pointer and lets it go. Each sample is resolved, through the PDB, to the innermost
// (also inlined) function and to its source line; the totals are printed, hottest first.
//
//   zygote_profile [--seconds 8] [--fs 48000] [--performance 2] [--optional] [--mono] [--top 30]
//
// Build: scripts\profile.ps1 (Release code generation with debug information).
#include "Engine/ZSCI/ZydaProcessor.h"

#include <windows.h>
#include <dbghelp.h>

#include <algorithm>
#include <atomic>
#include <chrono>
#include <cmath>
#include <cstdio>
#include <map>
#include <random>
#include <string>
#include <thread>
#include <unordered_map>
#include <vector>

#pragma comment(lib, "dbghelp.lib")
#pragma comment(lib, "winmm.lib")

using namespace zygote;

namespace
{
struct Where
{
    std::string function, line;
};

Where resolve (HANDLE process, DWORD64 address)
{
    alignas (SYMBOL_INFO) char buffer[sizeof (SYMBOL_INFO) + 512] {};
    auto* symbol = reinterpret_cast<SYMBOL_INFO*> (buffer);
    symbol->SizeOfStruct = sizeof (SYMBOL_INFO);
    symbol->MaxNameLen = 511;
    Where w { "?", "?" };
    DWORD64 displacement = 0;
    // innermost inline frame first
    const DWORD frames = SymAddrIncludeInlineTrace (process, address);
    DWORD context = 0, frameIndex = 0;
    if (frames > 0 && SymQueryInlineTrace (process, address, 0, address, address, &context, &frameIndex)
        && SymFromInlineContext (process, address, context, &displacement, symbol))
        w.function = symbol->Name;
    else if (SymFromAddr (process, address, &displacement, symbol))
        w.function = symbol->Name;
    IMAGEHLP_LINE64 line {};
    line.SizeOfStruct = sizeof (line);
    DWORD column = 0;
    if ((frames > 0 && SymGetLineFromInlineContext (process, address, context, 0, &column, &line))
        || SymGetLineFromAddr64 (process, address, &column, &line))
    {
        std::string file = line.FileName;
        const auto slash = file.find_last_of ("\\/");
        w.line = (slash == std::string::npos ? file : file.substr (slash + 1)) + ":" + std::to_string (line.LineNumber);
    }
    return w;
}
} // namespace

int main (int argc, char** argv)
{
    double seconds = 8.0, fs = 48000.0;
    int performance = 2, top = 30, channels = 2;
    bool optional = false;
    for (int i = 1; i < argc; ++i)
    {
        const std::string a = argv[i];
        auto next = [&] { return i + 1 < argc ? std::string (argv[++i]) : std::string(); };
        if (a == "--seconds") seconds = std::stod (next());
        else if (a == "--fs") fs = std::stod (next());
        else if (a == "--performance") performance = std::stoi (next());
        else if (a == "--top") top = std::stoi (next());
        else if (a == "--optional") optional = true;
        else if (a == "--mono") channels = 1;
    }

    dsp::ZydaParameters p;
    p.performance = (dsp::PerformanceMode) performance;
    p.mode = dsp::DeessMode::IntelligentHybrid;
    p.lookahead = dsp::LookaheadChoice::Ms10;
    p.stage2 = true;
    p.stereo = dsp::StereoMode::AdaptiveLink;
    p.leveler = p.whistle = optional;
    const int block = 512;
    dsp::ZydaProcessor proc;
    proc.setParameters (p);
    proc.prepare (fs, block, channels);

    // The zygote_perf material: vowel-like tones alternating with sibilant-like noise.
    const int total = (int) (fs * 4.0);
    std::vector<float> l ((std::size_t) total), r ((std::size_t) total);
    std::mt19937 rng (7);
    std::normal_distribution<float> noise (0.0f, 1.0f);
    for (int i = 0; i < total; ++i)
    {
        const double t = i / fs;
        const bool sib = std::fmod (t, 0.3) > 0.2;
        const float v = sib ? 0.08f * noise (rng) : (float) (0.2 * std::sin (2.0 * 3.14159265 * 150.0 * t) + 0.05 * std::sin (2.0 * 3.14159265 * 2400.0 * t));
        l[(std::size_t) i] = v;
        r[(std::size_t) i] = 0.9f * v;
    }

    std::atomic<bool> stop { false };
    std::atomic<long long> processed { 0 };
    std::thread worker ([&]
    {
        std::vector<float> a ((std::size_t) block), b ((std::size_t) block);
        for (int start = 0; ! stop.load (std::memory_order_relaxed); start = (start + block) % (total - block))
        {
            std::copy_n (l.begin() + start, block, a.begin());
            std::copy_n (r.begin() + start, block, b.begin());
            float* io[2] { a.data(), b.data() };
            proc.process (io, channels, block);
            processed += block;
        }
    });

    HANDLE process = GetCurrentProcess();
    SymSetOptions (SYMOPT_LOAD_LINES | SYMOPT_DEFERRED_LOADS | SYMOPT_UNDNAME);
    SymInitialize (process, nullptr, TRUE);
    timeBeginPeriod (1);
    std::unordered_map<DWORD64, int> hits;
    int samples = 0;
    const HANDLE thread = (HANDLE) worker.native_handle();
    std::this_thread::sleep_for (std::chrono::milliseconds (300)); // warm up
    const long long before = processed.load();
    const auto t0 = std::chrono::steady_clock::now();
    while (std::chrono::steady_clock::now() - t0 < std::chrono::duration<double> (seconds))
    {
        if (SuspendThread (thread) != (DWORD) -1)
        {
            CONTEXT c {};
            c.ContextFlags = CONTEXT_CONTROL;
            if (GetThreadContext (thread, &c))
            {
                ++hits[c.Rip];
                ++samples;
            }
            ResumeThread (thread);
        }
        Sleep (1);
    }
    const double elapsed = std::chrono::duration<double> (std::chrono::steady_clock::now() - t0).count();
    const long long done = processed.load() - before;
    stop = true;
    worker.join();
    timeEndPeriod (1);

    std::map<std::string, int> byFunction, byLine;
    for (const auto& [address, n] : hits)
    {
        const Where w = resolve (process, address);
        byFunction[w.function] += n;
        byLine[w.line + "  " + w.function] += n;
    }
    auto print = [&] (const std::map<std::string, int>& m, const char* title)
    {
        std::vector<std::pair<int, std::string>> v;
        for (const auto& [k, n] : m)
            v.emplace_back (n, k);
        std::sort (v.rbegin(), v.rend());
        std::printf ("\n%s\n", title);
        for (int i = 0; i < std::min (top, (int) v.size()); ++i)
            std::printf ("%6.2f %%  %s\n", 100.0 * v[(std::size_t) i].first / samples, v[(std::size_t) i].second.c_str());
    };
    std::printf ("zygote_profile: performance %d, %.0f Hz, %d channel(s)%s; %d samples in %.1f s; engine speed %.1f x real time on one core\n",
                 performance, fs, channels, optional ? ", S Leveler and De-Whistle on" : "", samples, elapsed, done / fs / elapsed);
    print (byFunction, "Innermost functions (inlined ones included):");
    print (byLine, "Source lines:");
    SymCleanup (process);
    return 0;
}
