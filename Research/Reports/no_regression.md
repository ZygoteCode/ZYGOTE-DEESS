# Controllo anti-regressione: v0.3.0 contro questa build

6 voci di prova (F03, M03, F06, M06, F09, M09) × 12 frasi e 6 cantanti di prova, mai usati per progettare né per tarare. Ogni misura ha una direzione e un margine di rumore.

| Misura | v0.3.0 | ora | Δ | esito |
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
| default: change /s z sh/ (dB) | -3.001 | -3.038 | -0.037 | info |
| default: change /ch j/ (dB) | -1.186 | -1.165 | +0.020 | info |
| default: change /t/ (dB) | -0.139 | -0.049 | +0.089 | better |
| default: change /k p/ (dB) | -0.037 | -0.001 | +0.036 | better |
| default: change /f th/ (dB) | -0.160 | -0.054 | +0.106 | better |
| default: change /v dh/ (dB) | -0.042 | -0.018 | +0.024 | better |
| default: change /h/ (dB) | -0.061 | -0.033 | +0.028 | better |
| default: change vowels (dB) | -0.174 | -0.060 | +0.114 | better |
| default: first 10 ms of /s z sh/ (dB) | -0.633 | -0.777 | -0.145 | better |
| default: sibilants, spread in a voice (dB) | +7.340 | +7.374 | +0.034 | same |
| default: sibilants, range of the medians (dB) | +6.359 | +6.403 | +0.044 | same |
| default: long sibilants that whistle (%) | 36.4 | 36.4 | +0.000 | same |
| zero latency: detected /s z sh/ (%) | 81.07 | 81.07 | +0.000 | same |
| zero latency: detected /ch j/ (%) | 51.59 | 51.59 | +0.000 | same |
| zero latency: detected /t/ (%) | 7.91 | 7.91 | +0.000 | same |
| zero latency: detected /k p/ (%) | 0.00 | 0.00 | +0.000 | same |
| zero latency: detected /f th/ (%) | 2.29 | 2.29 | +0.000 | same |
| zero latency: detected /v dh/ (%) | 3.72 | 3.72 | +0.000 | same |
| zero latency: detected /h/ (%) | 0.00 | 0.00 | +0.000 | same |
| zero latency: detected vowels (%) | 2.65 | 2.65 | +0.000 | same |
| zero latency: detected pauses (%) | 1.94 | 1.94 | +0.000 | same |
| zero latency: change /s z sh/ (dB) | -2.680 | -2.745 | -0.065 | info |
| zero latency: change /ch j/ (dB) | -1.008 | -0.986 | +0.023 | info |
| zero latency: change /t/ (dB) | -0.121 | -0.034 | +0.086 | better |
| zero latency: change /k p/ (dB) | -0.034 | -0.001 | +0.034 | better |
| zero latency: change /f th/ (dB) | -0.150 | -0.047 | +0.104 | better |
| zero latency: change /v dh/ (dB) | -0.037 | -0.016 | +0.022 | better |
| zero latency: change /h/ (dB) | -0.056 | -0.029 | +0.027 | better |
| zero latency: change vowels (dB) | -0.167 | -0.054 | +0.113 | better |
| zero latency: first 10 ms of /s z sh/ (dB) | -0.372 | -0.466 | -0.094 | better |
| zero latency: sibilants, spread in a voice (dB) | +7.502 | +7.487 | -0.014 | same |
| zero latency: sibilants, range of the medians (dB) | +6.668 | +6.681 | +0.013 | same |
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
| high quality: change /s z sh/ (dB) | -2.967 | -3.002 | -0.035 | info |
| high quality: change /ch j/ (dB) | -1.227 | -1.221 | +0.006 | info |
| high quality: change /t/ (dB) | -0.146 | -0.062 | +0.085 | better |
| high quality: change /k p/ (dB) | -0.033 | -0.001 | +0.031 | better |
| high quality: change /f th/ (dB) | -0.166 | -0.069 | +0.097 | better |
| high quality: change /v dh/ (dB) | -0.046 | -0.021 | +0.026 | better |
| high quality: change /h/ (dB) | -0.057 | -0.033 | +0.024 | better |
| high quality: change vowels (dB) | -0.167 | -0.065 | +0.102 | better |
| high quality: first 10 ms of /s z sh/ (dB) | -0.652 | -0.792 | -0.140 | better |
| high quality: sibilants, spread in a voice (dB) | +7.912 | +7.859 | -0.053 | same |
| high quality: sibilants, range of the medians (dB) | +6.083 | +6.149 | +0.066 | same |
| high quality: long sibilants that whistle (%) | 37.4 | 36.9 | -0.467 | same |
| easy: detected /s z sh/ (%) | 81.07 | 81.07 | +0.000 | same |
| easy: detected /ch j/ (%) | 51.59 | 51.59 | +0.000 | same |
| easy: detected /t/ (%) | 7.91 | 7.91 | +0.000 | same |
| easy: detected /k p/ (%) | 0.00 | 0.00 | +0.000 | same |
| easy: detected /f th/ (%) | 2.29 | 2.29 | +0.000 | same |
| easy: detected /v dh/ (%) | 3.72 | 3.72 | +0.000 | same |
| easy: detected /h/ (%) | 0.00 | 0.00 | +0.000 | same |
| easy: detected vowels (%) | 2.65 | 2.65 | +0.000 | same |
| easy: detected pauses (%) | 1.94 | 1.94 | +0.000 | same |
| easy: change /s z sh/ (dB) | -4.135 | -4.252 | -0.117 | info |
| easy: change /ch j/ (dB) | -1.807 | -1.820 | -0.013 | info |
| easy: change /t/ (dB) | -0.177 | -0.153 | +0.024 | better |
| easy: change /k p/ (dB) | -0.002 | -0.002 | +0.000 | same |
| easy: change /f th/ (dB) | -0.121 | -0.121 | -0.001 | same |
| easy: change /v dh/ (dB) | -0.054 | -0.057 | -0.003 | same |
| easy: change /h/ (dB) | -0.004 | -0.003 | +0.001 | same |
| easy: change vowels (dB) | -0.113 | -0.114 | -0.001 | same |
| easy: first 10 ms of /s z sh/ (dB) | -1.442 | -1.785 | -0.343 | better |
| easy: sibilants, spread in a voice (dB) | +6.521 | +6.526 | +0.005 | same |
| easy: sibilants, range of the medians (dB) | +2.855 | +2.620 | -0.235 | better |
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
| easy, zero latency: change /s z sh/ (dB) | -3.390 | -3.515 | -0.125 | info |
| easy, zero latency: change /ch j/ (dB) | -1.390 | -1.356 | +0.034 | info |
| easy, zero latency: change /t/ (dB) | -0.107 | -0.081 | +0.026 | better |
| easy, zero latency: change /k p/ (dB) | -0.002 | -0.002 | +0.000 | same |
| easy, zero latency: change /f th/ (dB) | -0.126 | -0.125 | +0.000 | same |
| easy, zero latency: change /v dh/ (dB) | -0.059 | -0.062 | -0.003 | same |
| easy, zero latency: change /h/ (dB) | -0.004 | -0.003 | +0.001 | same |
| easy, zero latency: change vowels (dB) | -0.111 | -0.108 | +0.002 | same |
| easy, zero latency: first 10 ms of /s z sh/ (dB) | -0.543 | -0.701 | -0.158 | better |
| easy, zero latency: sibilants, spread in a voice (dB) | +6.837 | +6.814 | -0.023 | same |
| easy, zero latency: sibilants, range of the medians (dB) | +3.896 | +3.596 | -0.301 | better |
| easy, zero latency: long sibilants that whistle (%) | 29.0 | 28.0 | -0.935 | same |
| default: singing, time treated as sibilant (%) | 0.012 | 0.012 | +0.000 | same |
| default: singing, time changed by more than 1 dB (%) | 0.000 | 0.000 | +0.000 | same |
| easy: singing, time treated as sibilant (%) | 0.012 | 0.012 | +0.000 | same |
| easy: singing, time changed by more than 1 dB (%) | 0.006 | 0.006 | +0.000 | same |

109 misure: 27 migliori, 72 uguali, 0 peggiori, 10 solo informative. 117 s
