# CPU (DSP 0.4.0)

## 0.3.0 against 0.4.0

Offline renderer of each version, stereo. The figure is the **CPU time of the process** (kernel + user, as Windows counts it) per second
of audio, that is the real-time load of one core, file reading and writing included. Seven pairs, alternated; the table gives the
minimum of each version. Time spent waiting while other programs run is not counted, so the comparison holds on a shared machine.

**Worst case**: Intelligent Hybrid, Stage 2 on, Adaptive Link stereo, lookahead 10 ms (clamped per mode), vowel-like tones alternating
with sibilant-like noise (a third of the time).

| Performance | fs (Hz) | 0.3.0 | 0.4.0 | faster |
|---|---|---|---|---|
| Zero Latency | 48000 | 5.70 % | 4.69 % | 1.22x |
| Zero Latency | 96000 | 10.16 % | 7.66 % | 1.33x |
| Zero Latency | 192000 | 17.45 % | 13.54 % | 1.29x |
| Balanced | 48000 | 7.11 % | 5.62 % | 1.27x |
| Balanced | 96000 | 12.34 % | 8.75 % | 1.41x |
| Balanced | 192000 | 22.66 % | 18.75 % | 1.21x |
| High Quality | 48000 | 11.48 % | 10.47 % | 1.10x |
| High Quality | 96000 | 21.09 % | 19.53 % | 1.08x |
| High Quality | 192000 | 39.58 % | 35.94 % | 1.10x |
| Ultra | 48000 | 12.03 % | 10.39 % | 1.16x |
| Ultra | 96000 | 21.88 % | 20.31 % | 1.08x |
| Ultra | 192000 | 40.89 % | 38.02 % | 1.08x |

**Real speech**: eight sentences of one PTDB-TUG speaker at 48 kHz, the right channel at 0.8 times the left.

| Setting | 0.3.0 | 0.4.0 | faster |
|---|---|---|---|
| Zero Latency | 5.47 % | 4.17 % | 1.31x |
| Balanced (default) | 6.58 % | 4.82 % | 1.37x |
| High Quality, Intelligent Hybrid | 11.64 % | 10.23 % | 1.14x |
| Balanced, S Leveler + De-Whistle | 7.70 % | 6.11 % | 1.26x |

## Per block, DSP only (zygote_perf)

The worst case above, processed block by block without files; wall time of each block, so other programs running at the same time
add to it. Three runs a few minutes apart; the table gives the best of the three for each row.

| performance | fs (Hz) | block | latency (samples) | median per block (us) | load at the median (%) | the three runs (%) | 0.3.0 run, 21 Dec (%) |
|---|---|---|---|---|---|---|---|
| Zero Latency | 44100 | 64 | 0 | 62.1 | 4.28 | 4.28 / 4.47 / 4.40 | 5.00 |
| Zero Latency | 44100 | 512 | 0 | 528.9 | 4.56 | 4.56 / 4.80 / 4.68 | 5.37 |
| Zero Latency | 48000 | 64 | 0 | 56.2 | 4.21 | 4.45 / 4.71 / 4.21 | 5.23 |
| Zero Latency | 48000 | 512 | 0 | 497.6 | 4.67 | 4.74 / 4.93 / 4.67 | 5.72 |
| Zero Latency | 96000 | 64 | 0 | 47.9 | 7.19 | 7.20 / 7.68 / 7.19 | 8.31 |
| Zero Latency | 96000 | 512 | 0 | 395.2 | 7.41 | 7.43 / 7.80 / 7.41 | 8.72 |
| Zero Latency | 192000 | 64 | 0 | 39.6 | 11.88 | 12.39 / 13.29 / 11.88 | 14.91 |
| Zero Latency | 192000 | 512 | 0 | 344.9 | 12.93 | 12.93 / 13.84 / 13.01 | 15.95 |
| Low Latency | 44100 | 64 | 221 | 74.3 | 5.12 | 5.24 / 5.12 / 5.16 | 6.12 |
| Low Latency | 44100 | 512 | 221 | 604.4 | 5.21 | 5.47 / 5.30 / 5.21 | 6.52 |
| Low Latency | 48000 | 64 | 240 | 71.6 | 5.37 | 5.54 / 5.38 / 5.37 | 6.37 |
| Low Latency | 48000 | 512 | 240 | 602.5 | 5.65 | 5.87 / 5.76 / 5.65 | 6.94 |
| Low Latency | 96000 | 64 | 480 | 60.2 | 9.03 | 9.32 / 9.38 / 9.03 | 10.95 |
| Low Latency | 96000 | 512 | 480 | 499.7 | 9.37 | 9.80 / 9.73 / 9.37 | 11.54 |
| Low Latency | 192000 | 64 | 960 | 55.3 | 16.59 | 16.80 / 17.01 / 16.59 | 20.43 |
| Low Latency | 192000 | 512 | 960 | 453.2 | 17.00 | 17.29 / 17.80 / 17.00 | 21.09 |
| Balanced | 44100 | 64 | 441 | 75.8 | 5.22 | 5.22 / 5.44 / 5.22 | 6.31 |
| Balanced | 44100 | 512 | 441 | 610.9 | 5.26 | 5.44 / 5.48 / 5.26 | 6.66 |
| Balanced | 48000 | 64 | 480 | 73.4 | 5.51 | 5.55 / 5.51 / 5.52 | 6.50 |
| Balanced | 48000 | 512 | 480 | 605.7 | 5.68 | 5.68 / 5.98 / 5.74 | 6.75 |
| Balanced | 96000 | 64 | 960 | 60.3 | 9.04 | 9.46 / 9.51 / 9.04 | 10.05 |
| Balanced | 96000 | 512 | 960 | 496.9 | 9.32 | 9.74 / 9.91 / 9.32 | 7.34 |
| Balanced | 192000 | 64 | 1920 | 56.5 | 16.95 | 17.40 / 16.95 / 17.16 | 12.36 |
| Balanced | 192000 | 512 | 1920 | 464.1 | 17.40 | 18.01 / 17.74 / 17.40 | 12.90 |
| High Quality | 44100 | 64 | 697 | 175.1 | 12.07 | 12.93 / 12.50 / 12.07 | 8.81 |
| High Quality | 44100 | 512 | 697 | 1174.3 | 10.11 | 10.55 / 10.36 / 10.11 | 7.29 |
| High Quality | 48000 | 64 | 736 | 172.6 | 12.95 | 13.58 / 13.82 / 12.95 | 9.42 |
| High Quality | 48000 | 512 | 736 | 1125.8 | 10.55 | 11.04 / 11.14 / 10.55 | 7.80 |
| High Quality | 96000 | 64 | 1472 | 74.2 | 11.13 | 11.55 / 12.35 / 11.13 | 7.97 |
| High Quality | 96000 | 512 | 1472 | 1016.1 | 19.05 | 19.93 / 19.90 / 19.05 | 13.40 |
| High Quality | 192000 | 64 | 2944 | 68.8 | 20.64 | 20.97 / 21.90 / 20.64 | 14.37 |
| High Quality | 192000 | 512 | 2944 | 1000.7 | 37.53 | 38.61 / 39.19 / 37.53 | 25.30 |
| Ultra | 44100 | 64 | 1024 | 93.8 | 6.46 | 6.46 / 6.71 / 6.68 | 4.58 |
| Ultra | 44100 | 512 | 1024 | 1169.7 | 10.07 | 10.28 / 10.39 / 10.07 | 7.12 |
| Ultra | 48000 | 64 | 1024 | 90.2 | 6.77 | 6.77 / 7.15 / 6.88 | 4.80 |
| Ultra | 48000 | 512 | 1024 | 1149.3 | 10.77 | 10.99 / 11.13 / 10.77 | 7.66 |
| Ultra | 96000 | 64 | 2048 | 75.8 | 11.37 | 11.37 / 11.76 / 11.66 | 7.86 |
| Ultra | 96000 | 512 | 2048 | 1073.1 | 20.12 | 20.81 / 20.50 / 20.12 | 13.62 |
| Ultra | 192000 | 64 | 4096 | 69.0 | 20.70 | 21.21 / 20.70 / 21.12 | 14.67 |
| Ultra | 192000 | 512 | 4096 | 1386.9 | 52.01 | 53.32 / 52.01 / 52.80 | 35.34 |

The last column is the single run published with 0.3.0, on 21 December. Against it some rows came out lower and some higher, but it is
not a comparison: that run is not self-consistent (with blocks of 512, Balanced costs about the same at 96 kHz as at 48 kHz there,
while Zero Latency costs 1.5 times as much), and wall time on a shared machine depends on the load of the moment. The comparison is
the first section.
