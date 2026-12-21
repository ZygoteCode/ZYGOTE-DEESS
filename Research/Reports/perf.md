# zygote_perf (DSP 0.3.0)

| performance | fs (Hz) | block | latency (samples) | median per block (us) | p99 per block (us) | load at the median (%) | mean load (%) |
|---|---|---|---|---|---|---|---|
| Zero Latency | 44100 | 64 | 0 | 72.5 | 175.9 | 5.00 | 5.66 |
| Zero Latency | 44100 | 512 | 0 | 622.9 | 813.1 | 5.37 | 5.27 |
| Zero Latency | 48000 | 64 | 0 | 69.7 | 141.7 | 5.23 | 5.80 |
| Zero Latency | 48000 | 512 | 0 | 610.2 | 732.0 | 5.72 | 5.60 |
| Zero Latency | 96000 | 64 | 0 | 55.4 | 96.7 | 8.31 | 8.05 |
| Zero Latency | 96000 | 512 | 0 | 465.1 | 662.4 | 8.72 | 7.97 |
| Zero Latency | 192000 | 64 | 0 | 49.7 | 120.5 | 14.91 | 15.61 |
| Zero Latency | 192000 | 512 | 0 | 425.2 | 557.9 | 15.95 | 15.59 |
| Low Latency | 44100 | 64 | 221 | 88.8 | 209.8 | 6.12 | 6.63 |
| Low Latency | 44100 | 512 | 221 | 757.0 | 942.9 | 6.52 | 6.54 |
| Low Latency | 48000 | 64 | 240 | 84.9 | 142.4 | 6.37 | 6.79 |
| Low Latency | 48000 | 512 | 240 | 739.9 | 1219.5 | 6.94 | 7.04 |
| Low Latency | 96000 | 64 | 480 | 73.0 | 125.4 | 10.95 | 11.40 |
| Low Latency | 96000 | 512 | 480 | 615.4 | 829.9 | 11.54 | 11.58 |
| Low Latency | 192000 | 64 | 960 | 68.1 | 141.2 | 20.43 | 21.84 |
| Low Latency | 192000 | 512 | 960 | 562.4 | 804.5 | 21.09 | 21.06 |
| Balanced | 44100 | 64 | 441 | 91.6 | 258.5 | 6.31 | 7.11 |
| Balanced | 44100 | 512 | 441 | 772.9 | 1021.4 | 6.66 | 6.69 |
| Balanced | 48000 | 64 | 480 | 86.6 | 236.5 | 6.50 | 7.45 |
| Balanced | 48000 | 512 | 480 | 720.1 | 826.2 | 6.75 | 6.80 |
| Balanced | 96000 | 64 | 960 | 67.0 | 115.1 | 10.05 | 9.77 |
| Balanced | 96000 | 512 | 960 | 391.6 | 490.6 | 7.34 | 7.46 |
| Balanced | 192000 | 64 | 1920 | 41.2 | 69.1 | 12.36 | 12.93 |
| Balanced | 192000 | 512 | 1920 | 344.0 | 393.8 | 12.90 | 12.93 |
| High Quality | 44100 | 64 | 697 | 127.8 | 217.6 | 8.81 | 7.51 |
| High Quality | 44100 | 512 | 697 | 846.1 | 971.2 | 7.29 | 7.40 |
| High Quality | 48000 | 64 | 736 | 125.6 | 223.6 | 9.42 | 8.05 |
| High Quality | 48000 | 512 | 736 | 832.0 | 981.0 | 7.80 | 7.91 |
| High Quality | 96000 | 64 | 1472 | 53.1 | 223.7 | 7.97 | 13.68 |
| High Quality | 96000 | 512 | 1472 | 714.4 | 754.5 | 13.40 | 13.42 |
| High Quality | 192000 | 64 | 2944 | 47.9 | 343.2 | 14.37 | 25.30 |
| High Quality | 192000 | 512 | 2944 | 674.8 | 720.3 | 25.30 | 25.32 |
| Ultra | 44100 | 64 | 1024 | 66.5 | 231.4 | 4.58 | 7.13 |
| Ultra | 44100 | 512 | 1024 | 826.8 | 873.3 | 7.12 | 7.13 |
| Ultra | 48000 | 64 | 1024 | 64.0 | 234.5 | 4.80 | 7.67 |
| Ultra | 48000 | 512 | 1024 | 816.6 | 857.3 | 7.66 | 7.66 |
| Ultra | 96000 | 64 | 2048 | 52.4 | 359.1 | 7.86 | 13.59 |
| Ultra | 96000 | 512 | 2048 | 726.6 | 794.6 | 13.62 | 13.72 |
| Ultra | 192000 | 64 | 4096 | 48.9 | 658.9 | 14.67 | 26.47 |
| Ultra | 192000 | 512 | 4096 | 942.5 | 1034.9 | 35.34 | 26.04 |

Worst case: Intelligent Hybrid, Stage 2 on, Adaptive Link stereo, lookahead 10 ms (clamped per mode), alternating vowel-like and sibilant-like material; one core of the development machine. The machine was shared with other builds: the load at the median is the robust figure, the mean and p99 include interference.

## S Leveler and De-Whistle on

Offline renderer on 27 s of real speech in stereo at 48 kHz, file reading and writing included; 13 pairs of runs with the stages off and on, alternated so that other
work on the machine disturbs both alike; mean of the 5 fastest. Real-time load of one core.

| performance | both off (%) | both on (%) | added (points) |
|---|---|---|---|
| Zero Latency | 5.79 | 6.54 | +0.75 |
| Balanced | 4.78 | 5.35 | +0.56 |
| High Quality, Hybrid | 8.54 | 8.60 | +0.06 |
