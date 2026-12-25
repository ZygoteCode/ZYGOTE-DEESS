# ZYGOTE DEESS e gli altri de-esser, a parità di lavoro

Ogni processore è regolato perché tolga in media **3 dB alle sibilanti** /s z sh/ di 4 voci di taratura; poi è misurato su 6 voci di prova mai usate per progettare né per tarare (F03, M03, F06, M06, F09, M09), 198 sibilanti. Tutti girano come VST3 nello stesso host, in stereo a 48 kHz, blocchi da 512. Valori in dB; per le consonanti sopra 2 kHz, per le vocali sopra 3 kHz. *Inizio contro resto*: scarto rms, S per S, tra la riduzione dei primi 10 ms e quella del resto. **Non è un ascolto.**

| Processore | Sibilanti | /t/ | /k p/ | /f th/ | vocali | /ch j/ | S forti e deboli (dentro una voce) | Mediane delle voci | S spinte sotto −17 dB | S lunghe che fischiano | Primi 10 ms | Inizio contro resto, rms | Latenza |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| originale | 0 | 0 | 0 | 0 | 0 | 0 | 10.7 | -13.2 … -5.5 | 0 % | 39 % | 0 | 0 | — |
| ZYGOTE DEESS 0.6.0, Classic | -2.17 | -0.07 | -0.00 | -0.04 | -0.05 | -0.61 | 7.9 | -13.6 … -8.9 | 0.0 % | 35 % | -0.56 | 2.60 | 5.0 ms |
| ZYGOTE DEESS 0.6.0, Neural | -2.50 | -0.09 | -0.00 | -0.01 | -0.04 | -1.31 | 7.4 | -13.9 … -9.5 | 0.0 % | 39 % | -1.83 | 1.70 | 5.0 ms |
| ZYGOTE DEESS 0.6.0, Neural, Zero Latency | -2.49 | -0.09 | -0.00 | -0.01 | -0.03 | -1.21 | 7.8 | -14.0 … -9.0 | 0.0 % | 38 % | -1.41 | 1.96 | 0.0 ms |
| ZYGOTE DEESS 0.6.0, Neural, lookahead 15 ms | -2.57 | -0.09 | -0.00 | -0.01 | -0.05 | -1.35 | 7.0 | -14.1 … -9.9 | 0.0 % | 38 % | -1.88 | 1.54 | 15.0 ms |
| ZYGOTE DEESS 0.6.0, Studio | -2.51 | -0.08 | -0.00 | -0.00 | -0.04 | -2.17 | 6.8 | -13.8 … -10.0 | 0.5 % | 39 % | -2.12 | 1.24 | 166.0 ms |
| ZYGOTE DEESS 0.6.0, Neural, S Leveler + De-Whistle | -1.44 | -0.04 | -0.00 | -0.01 | -0.04 | -1.25 | 6.5 | -11.8 … -9.1 | 0.5 % | 13 % | -0.86 | 1.94 | 5.0 ms |
| ZYGOTE DEESS 0.6.0, Studio, S Leveler + De-Whistle | -1.18 | -0.01 | +0.01 | +0.05 | -0.05 | -0.76 | 6.4 | -11.1 … -9.9 | 0.5 % | 10 % | -1.14 | 1.46 | 166.0 ms |
| ZYGOTE DEESS 0.6.0, Classic, S Leveler + De-Whistle, Listen Ahead | -1.72 | -0.09 | -0.00 | -0.01 | -0.05 | -0.80 | 7.0 | -12.7 … -9.7 | 1.0 % | 10 % | -0.84 | 2.31 | 300.0 ms |
| FabFilter Pro-DS | -2.73 | -0.35 | -0.05 | -0.56 | -0.03 | -0.00 | 10.5 | -17.0 … -7.0 | 9.6 % | 37 % | -1.27 | 2.71 | 15.0 ms |
| iZotope RX 12 De-ess | -2.41 | -0.89 | -0.07 | -0.94 | -0.04 | -0.69 | 10.4 | -15.6 … -6.9 | 6.1 % | 37 % | -0.95 | 2.17 | 15.0 ms |
| iZotope RX 12 De-ess, Spectral | -2.12 | -0.70 | -0.05 | -0.08 | -0.19 | -2.53 | 7.3 | -13.6 … -9.1 | 0.0 % | 37 % | -0.30 | 3.20 | 0.0 ms |
| oeksound soothe2 | -2.78 | -1.56 | -0.57 | -0.48 | -1.40 | -2.47 | 9.0 | -14.1 … -8.0 | 3.0 % | 18 % | -1.59 | 1.70 | 42.7 ms |
| iZotope Nectar 4 DeEsser | -2.38 | -0.87 | -0.07 | -0.92 | -0.03 | -0.66 | 10.4 | -15.6 … -6.9 | 6.1 % | 37 % | -0.94 | 2.15 | 15.0 ms |
| Accusonus ERA 6 De-Esser | -2.77 | -0.78 | -0.09 | -0.73 | -0.05 | -0.14 | 11.4 | -17.5 … -8.4 | 11.1 % | 30 % | -1.87 | 2.05 | 42.7 ms |
| IK Multimedia De Esser | -1.70 | -0.55 | -0.27 | -0.67 | -0.20 | -0.09 | 9.4 | -16.5 … -5.6 | 4.0 % | 39 % | -0.82 | 1.75 | 0.3 ms (dichiara 0.3) |
| TDR Nova | -2.13 | -0.60 | -0.11 | -0.24 | -0.59 | -0.66 | 8.3 | -15.0 … -7.5 | 0.0 % | 39 % | -0.68 | 2.13 | 3.8 ms |
| Airwindows DeEss | -1.34 | -0.23 | -0.10 | -0.07 | -0.12 | -0.07 | 8.2 | -13.7 … -5.9 | 0.0 % | 38 % | -0.37 | 2.48 | 0.0 ms |

## Impostazioni

| Processore | Controllo cercato | Valore (0–1) | Riduzione raggiunta in taratura | Note |
|---|---|---|---|---|
| ZYGOTE DEESS 0.6.0, Classic | Threshold | 0.2109 | -2.98 dB | all defaults: Classic engine (the one of 0.5.0), Natural Vocal, Balanced, lookahead 5 ms |
| ZYGOTE DEESS 0.6.0, Neural | Threshold | 0.2812 | -2.98 dB | Neural engine, everything else at its default: lookahead 5 ms |
| ZYGOTE DEESS 0.6.0, Neural, Zero Latency | Threshold | 0.2656 | -2.98 dB | as above, no latency at all |
| ZYGOTE DEESS 0.6.0, Neural, lookahead 15 ms | Threshold | 0.2656 | -2.98 dB | as above, with the latency of FabFilter Pro-DS and iZotope RX |
| ZYGOTE DEESS 0.6.0, Studio | Threshold | 0.2812 | -3.03 dB | Studio engine, everything else at its default: for mixing and mastering |
| ZYGOTE DEESS 0.6.0, Neural, S Leveler + De-Whistle | S Level | 0.5117 | -2.99 dB | EASY page, everything else at its default |
| ZYGOTE DEESS 0.6.0, Studio, S Leveler + De-Whistle | S Level | 0.5195 | -2.99 dB | EASY page with the Studio engine |
| ZYGOTE DEESS 0.6.0, Classic, S Leveler + De-Whistle, Listen Ahead | S Level | 0.5352 | -2.99 dB | EASY page with Listen Ahead (300 ms), Classic engine: the best of 0.5.0 |
| FabFilter Pro-DS | Threshold | 0.0000 | -3.00 dB | defaults: Single Vocal, Wide Band, lookahead 12 ms |
| iZotope RX 12 De-ess | Threshold | 0.8965 | -3.02 dB | defaults: Classic, cutoff 2.5 kHz, Fast |
| iZotope RX 12 De-ess, Spectral | Threshold | 0.7227 | -3.01 dB | Spectral algorithm, cutoff 2.5 kHz |
| oeksound soothe2 | depth | 0.5859 | -2.98 dB | defaults (soft mode, emphasis at 5 kHz); a resonance suppressor, not a de-esser |
| iZotope Nectar 4 DeEsser | DEESSER: Threshold | 0.6914 | -2.99 dB | defaults: 2.5 kHz |
| Accusonus ERA 6 De-Esser | Processing | 0.7500 | -2.98 dB | defaults: Normal mode |
| IK Multimedia De Esser | De-Ess | 0.1562 | -2.99 dB | defaults |
| TDR Nova | Band 4 Threshold | 0.4883 | -3.02 dB | band 4 (high shelf at 6 kHz, 2:1, 4/23 ms) made dynamic: its own de-essing set-up |
| Airwindows DeEss | Intense (state) | 0.4707 | -3.00 dB | Airwindows Consolidated running DeEss; Max DS and Frequency at their defaults |
