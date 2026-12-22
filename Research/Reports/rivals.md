# ZYGOTE DEESS e gli altri de-esser, a parità di lavoro

Ogni processore è regolato perché tolga in media **3 dB alle sibilanti** /s z sh/ di 4 voci di taratura; poi è misurato su 6 voci di prova mai usate per progettare né per tarare (F03, M03, F06, M06, F09, M09), 198 sibilanti. Tutti girano come VST3 nello stesso host, in stereo a 48 kHz, blocchi da 512. Valori in dB; per le consonanti sopra 2 kHz, per le vocali sopra 3 kHz. **Non è un ascolto.**

| Processore | Sibilanti | /t/ | /k p/ | /f th/ | vocali | /ch j/ | S forti e deboli (dentro una voce) | Mediane delle voci | S spinte sotto −17 dB | S lunghe che fischiano | Primi 10 ms | Latenza | CPU |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| originale | 0 | 0 | 0 | 0 | 0 | 0 | 10.7 | -13.2 … -5.5 | 0 % | 39 % | 0 | — | — |
| ZYGOTE DEESS 0.3.0 | -2.27 | -0.17 | -0.02 | -0.14 | -0.10 | -0.62 | 8.1 | -13.6 … -9.0 | 0.0 % | 35 % | -0.43 | 5.0 ms | 7.6 % |
| ZYGOTE DEESS 0.3.0, S Leveler + De-Whistle | -1.31 | -0.07 | +0.00 | +0.04 | -0.03 | -0.73 | 7.6 | -11.6 … -9.6 | 1.0 % | 14 % | -0.44 | 5.0 ms | 10.3 % |
| FabFilter Pro-DS | -2.73 | -0.35 | -0.05 | -0.56 | -0.03 | -0.00 | 10.5 | -17.0 … -7.0 | 9.6 % | 37 % | -1.27 | 15.0 ms | 0.8 % |
| iZotope RX 12 De-ess | -2.41 | -0.89 | -0.07 | -0.94 | -0.04 | -0.69 | 10.4 | -15.6 … -6.9 | 6.1 % | 37 % | -0.95 | 15.0 ms | 0.6 % |
| iZotope RX 12 De-ess, Spectral | -2.12 | -0.70 | -0.05 | -0.08 | -0.19 | -2.53 | 7.3 | -13.6 … -9.1 | 0.0 % | 37 % | -0.30 | 0.0 ms | 9.9 % |
| oeksound soothe2 | -2.78 | -1.56 | -0.57 | -0.48 | -1.40 | -2.47 | 9.0 | -14.1 … -8.0 | 3.0 % | 18 % | -1.59 | 42.7 ms | 3.7 % |
| iZotope Nectar 4 DeEsser | -2.38 | -0.87 | -0.07 | -0.92 | -0.03 | -0.66 | 10.4 | -15.6 … -6.9 | 6.1 % | 37 % | -0.94 | 15.0 ms | 0.9 % |
| Accusonus ERA 6 De-Esser | -2.77 | -0.78 | -0.09 | -0.73 | -0.05 | -0.14 | 11.4 | -17.5 … -8.4 | 11.1 % | 30 % | -1.87 | 42.7 ms | 12.3 % |
| IK Multimedia De Esser | -1.70 | -0.55 | -0.27 | -0.67 | -0.20 | -0.09 | 9.4 | -16.5 … -5.6 | 4.0 % | 39 % | -0.82 | 0.3 ms (dichiara 0.3) | 0.8 % |
| TDR Nova | -2.13 | -0.60 | -0.11 | -0.24 | -0.59 | -0.66 | 8.3 | -15.0 … -7.5 | 0.0 % | 39 % | -0.68 | 3.8 ms | 6.9 % |
| Airwindows DeEss | -1.34 | -0.23 | -0.10 | -0.07 | -0.12 | -0.07 | 8.2 | -13.7 … -5.9 | 0.0 % | 38 % | -0.37 | 0.0 ms | 0.7 % |
| ZYGOTE DEESS (this build) | -2.26 | -0.08 | -0.00 | -0.04 | -0.05 | -0.62 | 8.0 | -13.6 … -9.1 | 0.0 % | 35 % | -0.50 | 5.0 ms | 6.5 % |
| ZYGOTE DEESS (this build), S Leveler + De-Whistle | -1.29 | -0.07 | +0.00 | +0.04 | -0.03 | -0.67 | 7.7 | -11.6 … -9.5 | 1.0 % | 14 % | -0.52 | 5.0 ms | 8.1 % |

## Impostazioni

| Processore | Controllo cercato | Valore (0–1) | Riduzione raggiunta in taratura | Note |
|---|---|---|---|---|
| ZYGOTE DEESS 0.3.0 | Threshold | 0.1875 | -3.00 dB | defaults: Natural Vocal, Balanced, lookahead 5 ms |
| ZYGOTE DEESS 0.3.0, S Leveler + De-Whistle | S Level | 0.5430 | -2.99 dB | EASY page, everything else at its default |
| FabFilter Pro-DS | Threshold | 0.0000 | -3.00 dB | defaults: Single Vocal, Wide Band, lookahead 12 ms |
| iZotope RX 12 De-ess | Threshold | 0.8965 | -3.02 dB | defaults: Classic, cutoff 2.5 kHz, Fast |
| iZotope RX 12 De-ess, Spectral | Threshold | 0.7227 | -3.01 dB | Spectral algorithm, cutoff 2.5 kHz |
| oeksound soothe2 | depth | 0.5859 | -2.98 dB | defaults (soft mode, emphasis at 5 kHz); a resonance suppressor, not a de-esser |
| iZotope Nectar 4 DeEsser | DEESSER: Threshold | 0.6914 | -2.99 dB | defaults: 2.5 kHz |
| Accusonus ERA 6 De-Esser | Processing | 0.7500 | -2.98 dB | defaults: Normal mode |
| IK Multimedia De Esser | De-Ess | 0.1562 | -2.99 dB | defaults |
| TDR Nova | Band 4 Threshold | 0.4883 | -3.02 dB | band 4 (high shelf at 6 kHz, 2:1, 4/23 ms) made dynamic: its own de-essing set-up |
| Airwindows DeEss | Intense (state) | 0.4707 | -3.00 dB | Airwindows Consolidated running DeEss; Max DS and Frequency at their defaults |
| ZYGOTE DEESS (this build) | Threshold | 0.1875 | -3.00 dB | defaults: Natural Vocal, Balanced, lookahead 5 ms |
| ZYGOTE DEESS (this build), S Leveler + De-Whistle | S Level | 0.5469 | -2.98 dB | EASY page, everything else at its default |
