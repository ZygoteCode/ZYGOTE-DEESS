# zygote_perf (DSP 0.2.0)

| performance | fs (Hz) | block | latency (samples) | median per block (us) | p99 per block (us) | load at the median (%) | mean load (%) |
|---|---|---|---|---|---|---|---|
| Zero Latency | 44100 | 64 | 0 | 61.6 | 99.3 | 4.24 | 4.10 |
| Zero Latency | 44100 | 512 | 0 | 420.9 | 686.2 | 3.63 | 4.08 |
| Zero Latency | 48000 | 64 | 0 | 64.9 | 100.8 | 4.87 | 4.86 |
| Zero Latency | 48000 | 512 | 0 | 429.0 | 651.8 | 4.02 | 4.54 |
| Zero Latency | 96000 | 64 | 0 | 36.1 | 84.0 | 5.42 | 6.53 |
| Zero Latency | 96000 | 512 | 0 | 454.4 | 554.1 | 8.52 | 8.05 |
| Zero Latency | 192000 | 64 | 0 | 45.6 | 83.2 | 13.68 | 13.24 |
| Zero Latency | 192000 | 512 | 0 | 387.8 | 507.8 | 14.54 | 13.50 |
| Low Latency | 44100 | 64 | 221 | 84.7 | 150.1 | 5.84 | 6.29 |
| Low Latency | 44100 | 512 | 221 | 720.7 | 889.7 | 6.21 | 5.91 |
| Low Latency | 48000 | 64 | 240 | 76.4 | 153.7 | 5.73 | 5.71 |
| Low Latency | 48000 | 512 | 240 | 570.9 | 858.9 | 5.35 | 5.72 |
| Low Latency | 96000 | 64 | 480 | 67.8 | 115.5 | 10.17 | 10.50 |
| Low Latency | 96000 | 512 | 480 | 589.0 | 893.7 | 11.04 | 12.08 |
| Low Latency | 192000 | 64 | 960 | 63.5 | 105.5 | 19.05 | 19.34 |
| Low Latency | 192000 | 512 | 960 | 374.2 | 634.5 | 14.03 | 15.98 |
| Balanced | 44100 | 64 | 441 | 58.3 | 109.5 | 4.02 | 4.57 |
| Balanced | 44100 | 512 | 441 | 530.2 | 840.3 | 4.57 | 5.15 |
| Balanced | 48000 | 64 | 480 | 79.5 | 128.6 | 5.96 | 6.08 |
| Balanced | 48000 | 512 | 480 | 681.8 | 760.3 | 6.39 | 5.75 |
| Balanced | 96000 | 64 | 960 | 68.6 | 110.0 | 10.29 | 10.56 |
| Balanced | 96000 | 512 | 960 | 576.9 | 681.7 | 10.82 | 10.19 |
| Balanced | 192000 | 64 | 1920 | 45.5 | 111.0 | 13.65 | 16.22 |
| Balanced | 192000 | 512 | 1920 | 405.7 | 631.2 | 15.21 | 16.50 |
| High Quality | 44100 | 64 | 697 | 130.8 | 231.2 | 9.01 | 9.69 |
| High Quality | 44100 | 512 | 697 | 1221.3 | 1367.6 | 10.52 | 9.86 |
| High Quality | 48000 | 64 | 736 | 131.0 | 238.1 | 9.83 | 10.41 |
| High Quality | 48000 | 512 | 736 | 981.0 | 1296.8 | 9.20 | 9.70 |
| High Quality | 96000 | 64 | 1472 | 84.9 | 349.1 | 12.74 | 19.70 |
| High Quality | 96000 | 512 | 1472 | 1055.4 | 1356.9 | 19.79 | 18.34 |
| High Quality | 192000 | 64 | 2944 | 79.3 | 570.4 | 23.79 | 41.38 |
| High Quality | 192000 | 512 | 2944 | 1058.3 | 1316.0 | 39.69 | 37.03 |
| Ultra | 44100 | 64 | 1024 | 95.4 | 351.5 | 6.57 | 9.46 |
| Ultra | 44100 | 512 | 1024 | 864.8 | 1636.8 | 7.45 | 8.37 |
| Ultra | 48000 | 64 | 1024 | 77.8 | 297.1 | 5.83 | 8.06 |
| Ultra | 48000 | 512 | 1024 | 841.0 | 939.8 | 7.88 | 7.93 |
| Ultra | 96000 | 64 | 2048 | 54.6 | 516.4 | 8.19 | 15.08 |
| Ultra | 96000 | 512 | 2048 | 744.0 | 1331.4 | 13.95 | 15.44 |
| Ultra | 192000 | 64 | 4096 | 49.6 | 664.7 | 14.88 | 27.21 |
| Ultra | 192000 | 512 | 4096 | 934.6 | 1630.1 | 35.05 | 28.24 |

Worst case: Intelligent Hybrid, Stage 2 on, Adaptive Link stereo, lookahead 10 ms (clamped per mode), alternating vowel-like and sibilant-like material; one core of the development machine. The machine was shared with other builds: the load at the median is the robust figure, the mean and p99 include interference.
