# Benchmark di elaborazione a parità di lavoro

Ogni processore è calibrato (bisezione sulla soglia) a **3 dB di riduzione media delle sibilanti**, poi si misura che cosa succede a tutto il resto. Valori in dB di variazione d'energia (negativo = attenuato); *vocali HF* = banda sopra 3 kHz delle vocali. ZYDA: Balanced, lookahead 5 ms, Range 12 dB. I processori classici sono implementazioni di riferimento in questo script, **non prodotti commerciali**.

## Voci reali mai viste

PTDB-TUG, 6 parlanti di prova (F03, M03, F06, M06, F09, M09), 5 frasi ciascuno, etichette di fono automatiche ([controllo](alignment_check.md)); calibrazione e misura sulle stesse voci.

| Processore | Soglia | Sibilanti | Fricative /f v th dh h/ | Occlusive | Vocali HF |
|---|---|---|---|---|---|
| ZYDA Natural Vocal | -10.0 | -3.00 | -0.00 | -0.08 | -0.02 |
| ZYDA Intelligent Hybrid | -9.8 | -3.01 | -0.00 | -0.09 | -0.03 |
| ZYDA Intelligent Hybrid, guardia spenta | -5.9 | -3.01 | -0.00 | -0.16 | -0.05 |
| Classico split-band (HP 4,5 kHz, 4:1) | -37.1 | -2.99 | +0.01 | -0.62 | -0.31 |
| Classico wide-band (HP 4,5 kHz, 4:1) | -30.6 | -2.99 | -0.04 | -0.54 | -0.15 |
| Rapporto alta/piena (split-band, 4:1) | -13.3 | -3.01 | -0.04 | -0.93 | -0.49 |

## Voci sintetiche

Etichette esatte (`zd/corpus.py`), calibrazione sulla categoria A. A = 10 enunciati di voci ordinarie (parlato e canto); B = 10 enunciati con sibilanti dure, voce brillante, compressione 6-12 dB, saturazione; C = 8 enunciati senza sibilanti, ricchi di /f v θ ð h t k p d b g/.

| Processore | Soglia | A sibilanti | A fricative | A occlusive | A vocali HF | B sibilanti | B fricative | B occlusive | B vocali HF | C fricative | C occlusive | C vocali HF |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ZYDA Natural Vocal | -19.3 | -3.00 | -0.00 | -0.01 | -0.00 | -4.45 | -0.00 | -0.01 | -0.01 | -0.00 | -0.01 | -0.00 |
| ZYDA Intelligent Hybrid | -18.8 | -3.00 | -0.00 | -0.01 | -0.00 | -4.41 | -0.01 | -0.01 | -0.01 | -0.01 | -0.01 | -0.00 |
| ZYDA Intelligent Hybrid, guardia spenta | -14.6 | -3.00 | -0.05 | -0.06 | -0.00 | -5.15 | -0.69 | -0.07 | -0.04 | -0.66 | -0.08 | -0.01 |
| Classico split-band (HP 4,5 kHz, 4:1) | -38.1 | -3.01 | -0.49 | -1.01 | -0.02 | -6.49 | -2.79 | -2.28 | -0.27 | -1.32 | -0.65 | -0.05 |
| Classico wide-band (HP 4,5 kHz, 4:1) | -33.2 | -3.00 | -0.35 | -1.03 | -0.05 | -11.61 | -3.60 | -4.33 | -1.29 | -0.55 | -0.61 | -0.09 |
| Rapporto alta/piena (split-band, 4:1) | -11.0 | -3.01 | -1.29 | -1.56 | -0.04 | -4.25 | -2.37 | -2.06 | -0.19 | -2.25 | -1.07 | -0.14 |

## Lookahead: cattura dell'onset

ZYDA Intelligent Hybrid, soglia fissa (quella della calibrazione sopra); variazione sopra 3 kHz. *Onset* = primi 10 ms di ogni sibilante; *intera* = sull'intera sibilante; *occlusive* = su burst e aspirazioni.

| Lookahead | Performance | Latenza (campioni) | Reali: onset | intera | occlusive | Sintetiche A: onset | intera | occlusive |
|---|---|---|---|---|---|---|---|---|
| Off | Zero Latency | 0 | -0.62 | -3.35 | -0.17 | -0.16 | -3.21 | -0.01 |
| 1 ms | Low Latency | 48 | -0.81 | -3.49 | -0.20 | -0.31 | -3.29 | -0.01 |
| 2 ms | Low Latency | 96 | -0.86 | -3.53 | -0.20 | -0.38 | -3.30 | -0.02 |
| 5 ms | Balanced | 240 | -0.94 | -3.59 | -0.22 | -0.50 | -3.32 | -0.02 |
| 10 ms | Balanced | 480 | -0.99 | -3.63 | -0.23 | -0.54 | -3.34 | -0.02 |
| 20 ms | High Quality | 1216 | -0.92 | -3.51 | -0.23 | -0.59 | -3.75 | -0.05 |
| 30 ms | High Quality | 1696 | -0.94 | -3.54 | -0.23 | -0.60 | -3.75 | -0.07 |
