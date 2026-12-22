# Controllo anti-regressione: v0.4.0 contro questa build

6 voci di prova (F03, M03, F06, M06, F09, M09) × 12 frasi e 6 cantanti di prova, mai usati per progettare né per tarare. Ogni misura ha una direzione e un margine di rumore.

| Misura | v0.4.0 | ora | Δ | esito |
|---|---|---|---|---|
| default: detected /s z sh/ (%) | 81.07 | 81.07 | +0.000 | same |
| default: detected /ch j/ (%) | 51.59 | 51.59 | +0.000 | same |
| default: detected /t/ (%) | 7.91 | 7.91 | +0.000 | same |
| default: detected /k p/ (%) | 0.00 | 0.00 | +0.000 | same |
| default: detected /f th/ (%) | 2.29 | 2.29 | +0.000 | same |
| default: detected /v dh/ (%) | 3.72 | 3.72 | +0.000 | same |
| default: detected /h/ (%) | 0.00 | 0.00 | +0.000 | same |
| default: detected vowels (%) | 2.65 | 2.65 | +0.000 | same |
| default: detected pauses (%) | 1.94 | 1.94 | +0.000 | same |
| default: change /s z sh/ (dB) | -3.038 | -3.237 | -0.199 | info |
| default: change /ch j/ (dB) | -1.165 | -1.291 | -0.125 | info |
| default: change /t/ (dB) | -0.049 | -0.058 | -0.009 | same |
| default: change /k p/ (dB) | -0.001 | -0.001 | +0.000 | same |
| default: change /f th/ (dB) | -0.054 | -0.055 | -0.001 | same |
| default: change /v dh/ (dB) | -0.018 | -0.019 | -0.001 | same |
| default: change /h/ (dB) | -0.033 | -0.033 | -0.000 | same |
| default: change vowels (dB) | -0.060 | -0.062 | -0.002 | same |
| default: first 10 ms of /s z sh/ (dB) | -0.777 | -0.966 | -0.188 | better |
| default: sibilants, spread in a voice (dB) | +7.374 | +7.254 | -0.120 | better |
| default: sibilants, range of the medians (dB) | +6.403 | +6.249 | -0.154 | better |
| default: long sibilants that whistle (%) | 36.4 | 36.0 | -0.467 | same |
| zero latency: detected /s z sh/ (%) | 81.07 | 81.07 | +0.000 | same |
| zero latency: detected /ch j/ (%) | 51.59 | 51.59 | +0.000 | same |
| zero latency: detected /t/ (%) | 7.91 | 7.91 | +0.000 | same |
| zero latency: detected /k p/ (%) | 0.00 | 0.00 | +0.000 | same |
| zero latency: detected /f th/ (%) | 2.29 | 2.29 | +0.000 | same |
| zero latency: detected /v dh/ (%) | 3.72 | 3.72 | +0.000 | same |
| zero latency: detected /h/ (%) | 0.00 | 0.00 | +0.000 | same |
| zero latency: detected vowels (%) | 2.65 | 2.65 | +0.000 | same |
| zero latency: detected pauses (%) | 1.94 | 1.94 | +0.000 | same |
| zero latency: change /s z sh/ (dB) | -2.745 | -2.745 | +0.000 | info |
| zero latency: change /ch j/ (dB) | -0.986 | -0.986 | +0.000 | info |
| zero latency: change /t/ (dB) | -0.034 | -0.034 | +0.000 | same |
| zero latency: change /k p/ (dB) | -0.001 | -0.001 | +0.000 | same |
| zero latency: change /f th/ (dB) | -0.047 | -0.047 | +0.000 | same |
| zero latency: change /v dh/ (dB) | -0.016 | -0.016 | +0.000 | same |
| zero latency: change /h/ (dB) | -0.029 | -0.029 | +0.000 | same |
| zero latency: change vowels (dB) | -0.054 | -0.054 | +0.000 | same |
| zero latency: first 10 ms of /s z sh/ (dB) | -0.466 | -0.466 | +0.000 | same |
| zero latency: sibilants, spread in a voice (dB) | +7.487 | +7.487 | +0.000 | same |
| zero latency: sibilants, range of the medians (dB) | +6.681 | +6.681 | +0.000 | same |
| zero latency: long sibilants that whistle (%) | 37.4 | 37.4 | +0.000 | same |
| high quality: detected /s z sh/ (%) | 81.07 | 81.07 | +0.000 | same |
| high quality: detected /ch j/ (%) | 51.59 | 51.59 | +0.000 | same |
| high quality: detected /t/ (%) | 7.91 | 7.91 | +0.000 | same |
| high quality: detected /k p/ (%) | 0.00 | 0.00 | +0.000 | same |
| high quality: detected /f th/ (%) | 2.29 | 2.29 | +0.000 | same |
| high quality: detected /v dh/ (%) | 3.72 | 3.72 | +0.000 | same |
| high quality: detected /h/ (%) | 0.00 | 0.00 | +0.000 | same |
| high quality: detected vowels (%) | 2.65 | 2.65 | +0.000 | same |
| high quality: detected pauses (%) | 1.94 | 1.94 | +0.000 | same |
| high quality: change /s z sh/ (dB) | -3.002 | -3.176 | -0.174 | info |
| high quality: change /ch j/ (dB) | -1.221 | -1.352 | -0.131 | info |
| high quality: change /t/ (dB) | -0.062 | -0.075 | -0.013 | same |
| high quality: change /k p/ (dB) | -0.001 | -0.001 | -0.000 | same |
| high quality: change /f th/ (dB) | -0.069 | -0.070 | -0.001 | same |
| high quality: change /v dh/ (dB) | -0.021 | -0.021 | -0.001 | same |
| high quality: change /h/ (dB) | -0.033 | -0.033 | -0.000 | same |
| high quality: change vowels (dB) | -0.065 | -0.068 | -0.003 | same |
| high quality: first 10 ms of /s z sh/ (dB) | -0.792 | -0.976 | -0.184 | better |
| high quality: sibilants, spread in a voice (dB) | +7.859 | +7.857 | -0.001 | same |
| high quality: sibilants, range of the medians (dB) | +6.149 | +5.955 | -0.194 | better |
| high quality: long sibilants that whistle (%) | 36.9 | 37.4 | +0.467 | same |
| easy: detected /s z sh/ (%) | 81.07 | 81.07 | +0.000 | same |
| easy: detected /ch j/ (%) | 51.59 | 51.59 | +0.000 | same |
| easy: detected /t/ (%) | 7.91 | 7.91 | +0.000 | same |
| easy: detected /k p/ (%) | 0.00 | 0.00 | +0.000 | same |
| easy: detected /f th/ (%) | 2.29 | 2.29 | +0.000 | same |
| easy: detected /v dh/ (%) | 3.72 | 3.72 | +0.000 | same |
| easy: detected /h/ (%) | 0.00 | 0.00 | +0.000 | same |
| easy: detected vowels (%) | 2.65 | 2.65 | +0.000 | same |
| easy: detected pauses (%) | 1.94 | 1.94 | +0.000 | same |
| easy: change /s z sh/ (dB) | -4.252 | -4.252 | +0.000 | info |
| easy: change /ch j/ (dB) | -1.820 | -1.820 | +0.000 | info |
| easy: change /t/ (dB) | -0.153 | -0.153 | +0.000 | same |
| easy: change /k p/ (dB) | -0.002 | -0.002 | +0.000 | same |
| easy: change /f th/ (dB) | -0.121 | -0.121 | +0.000 | same |
| easy: change /v dh/ (dB) | -0.057 | -0.057 | +0.000 | same |
| easy: change /h/ (dB) | -0.003 | -0.003 | +0.000 | same |
| easy: change vowels (dB) | -0.114 | -0.114 | +0.000 | same |
| easy: first 10 ms of /s z sh/ (dB) | -1.785 | -1.785 | +0.000 | same |
| easy: sibilants, spread in a voice (dB) | +6.526 | +6.526 | +0.000 | same |
| easy: sibilants, range of the medians (dB) | +2.620 | +2.620 | +0.000 | same |
| easy: long sibilants that whistle (%) | 19.2 | 19.2 | +0.000 | same |
| easy, zero latency: detected /s z sh/ (%) | 81.07 | 81.07 | +0.000 | same |
| easy, zero latency: detected /ch j/ (%) | 51.59 | 51.59 | +0.000 | same |
| easy, zero latency: detected /t/ (%) | 7.91 | 7.91 | +0.000 | same |
| easy, zero latency: detected /k p/ (%) | 0.00 | 0.00 | +0.000 | same |
| easy, zero latency: detected /f th/ (%) | 2.29 | 2.29 | +0.000 | same |
| easy, zero latency: detected /v dh/ (%) | 3.72 | 3.72 | +0.000 | same |
| easy, zero latency: detected /h/ (%) | 0.00 | 0.00 | +0.000 | same |
| easy, zero latency: detected vowels (%) | 2.65 | 2.65 | +0.000 | same |
| easy, zero latency: detected pauses (%) | 1.94 | 1.94 | +0.000 | same |
| easy, zero latency: change /s z sh/ (dB) | -3.515 | -3.515 | +0.000 | info |
| easy, zero latency: change /ch j/ (dB) | -1.356 | -1.356 | +0.000 | info |
| easy, zero latency: change /t/ (dB) | -0.081 | -0.081 | +0.000 | same |
| easy, zero latency: change /k p/ (dB) | -0.002 | -0.002 | +0.000 | same |
| easy, zero latency: change /f th/ (dB) | -0.125 | -0.125 | +0.000 | same |
| easy, zero latency: change /v dh/ (dB) | -0.062 | -0.062 | +0.000 | same |
| easy, zero latency: change /h/ (dB) | -0.003 | -0.003 | +0.000 | same |
| easy, zero latency: change vowels (dB) | -0.108 | -0.108 | +0.000 | same |
| easy, zero latency: first 10 ms of /s z sh/ (dB) | -0.701 | -0.701 | +0.000 | same |
| easy, zero latency: sibilants, spread in a voice (dB) | +6.814 | +6.814 | +0.000 | same |
| easy, zero latency: sibilants, range of the medians (dB) | +3.596 | +3.596 | +0.000 | same |
| easy, zero latency: long sibilants that whistle (%) | 28.0 | 28.0 | +0.000 | same |
| easy, listen ahead 300 ms: detected /s z sh/ (%) | 81.07 | 81.07 | +0.000 | same |
| easy, listen ahead 300 ms: detected /ch j/ (%) | 51.59 | 51.59 | +0.000 | same |
| easy, listen ahead 300 ms: detected /t/ (%) | 7.91 | 7.91 | +0.000 | same |
| easy, listen ahead 300 ms: detected /k p/ (%) | 0.00 | 0.00 | +0.000 | same |
| easy, listen ahead 300 ms: detected /f th/ (%) | 2.29 | 2.29 | +0.000 | same |
| easy, listen ahead 300 ms: detected /v dh/ (%) | 3.72 | 3.72 | +0.000 | same |
| easy, listen ahead 300 ms: detected /h/ (%) | 0.00 | 0.00 | +0.000 | same |
| easy, listen ahead 300 ms: detected vowels (%) | 2.65 | 2.65 | +0.000 | same |
| easy, listen ahead 300 ms: detected pauses (%) | 1.94 | 1.94 | +0.000 | same |
| easy, listen ahead 300 ms: change /s z sh/ (dB) | -4.252 | -4.131 | +0.121 | info |
| easy, listen ahead 300 ms: change /ch j/ (dB) | -1.820 | -1.618 | +0.201 | info |
| easy, listen ahead 300 ms: change /t/ (dB) | -0.153 | -0.163 | -0.010 | same |
| easy, listen ahead 300 ms: change /k p/ (dB) | -0.002 | +0.000 | +0.002 | same |
| easy, listen ahead 300 ms: change /f th/ (dB) | -0.121 | -0.081 | +0.041 | better |
| easy, listen ahead 300 ms: change /v dh/ (dB) | -0.057 | -0.014 | +0.043 | better |
| easy, listen ahead 300 ms: change /h/ (dB) | -0.003 | -0.000 | +0.003 | same |
| easy, listen ahead 300 ms: change vowels (dB) | -0.114 | -0.095 | +0.019 | same |
| easy, listen ahead 300 ms: first 10 ms of /s z sh/ (dB) | -1.785 | -1.903 | -0.118 | better |
| easy, listen ahead 300 ms: sibilants, spread in a voice (dB) | +6.526 | +6.203 | -0.323 | better |
| easy, listen ahead 300 ms: sibilants, range of the medians (dB) | +2.620 | +2.509 | -0.111 | better |
| easy, listen ahead 300 ms: long sibilants that whistle (%) | 19.2 | 11.7 | -7.477 | better |
| default: singing, time treated as sibilant (%) | 0.012 | 0.012 | +0.000 | same |
| default: singing, time changed by more than 1 dB (%) | 0.000 | 0.000 | +0.000 | same |
| easy: singing, time treated as sibilant (%) | 0.012 | 0.012 | +0.000 | same |
| easy: singing, time changed by more than 1 dB (%) | 0.006 | 0.006 | +0.000 | same |

130 misure: 11 migliori, 107 uguali, 0 peggiori, 12 solo informative. 85 s
