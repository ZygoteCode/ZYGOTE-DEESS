# Benchmark di elaborazione a parità di lavoro

Ogni processore è calibrato (bisezione sulla soglia) a **3 dB di riduzione media delle sibilanti sulla categoria A**, poi misurato sulle tre categorie della specifica. Materiale sintetico ed etichettato (`zd/corpus.py`): A = 10 enunciati di voci ordinarie (parlato e canto); B = 10 enunciati con sibilanti dure, voce brillante, compressione 6-12 dB, saturazione; C = 8 enunciati senza sibilanti, ricchi di /f v θ ð h t k p d b g/. Valori in dB di variazione d'energia (negativo = attenuato); 'vocali HF' = banda sopra 3 kHz delle vocali. ZYDA: modo Balanced, lookahead 5 ms, Range 12 dB. I processori classici sono implementazioni di riferimento in questo script, non prodotti commerciali.

| Processore | Soglia | A sibilanti | A fricative | A occlusive | A vocali HF | B sibilanti | B fricative | B occlusive | B vocali HF | C fricative | C occlusive | C vocali HF |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ZYDA Natural Vocal | -33.8 | -3.00 | -0.01 | -0.19 | -0.03 | -4.75 | -0.05 | -0.27 | -0.16 | -0.00 | -0.08 | -0.01 |
| ZYDA Intelligent Hybrid | -31.5 | -3.00 | -0.01 | -0.20 | -0.03 | -4.39 | -0.04 | -0.26 | -0.17 | -0.00 | -0.08 | -0.01 |
| ZYDA Intelligent Hybrid, guardia spenta | -17.8 | -3.00 | -0.06 | -0.29 | -0.05 | -4.62 | -0.30 | -0.42 | -0.27 | -0.29 | -0.28 | -0.09 |
| Classico split-band (HP 4,5 kHz, 4:1) | -38.0 | -2.99 | -0.48 | -1.00 | -0.02 | -6.48 | -2.79 | -2.27 | -0.27 | -1.31 | -0.64 | -0.05 |
| Classico wide-band (HP 4,5 kHz, 4:1) | -33.2 | -3.00 | -0.35 | -1.03 | -0.05 | -11.61 | -3.60 | -4.33 | -1.29 | -0.55 | -0.61 | -0.09 |
| Rapporto alta/piena (split-band, 4:1) | -10.9 | -3.00 | -1.28 | -1.55 | -0.04 | -4.24 | -2.37 | -2.05 | -0.19 | -2.25 | -1.07 | -0.14 |

## Lookahead: cattura dell'onset

ZYDA Intelligent Hybrid, soglia fissa (quella della calibrazione sopra), modo Balanced o High Quality. *Onset* = riduzione nei primi 10 ms di ogni sibilante; *intera* = riduzione sull'intera sibilante; *occlusive* = variazione sui burst e sulle aspirazioni (categoria A).

| Lookahead | Performance | Latenza (campioni) | Onset (dB) | Intera (dB) | Occlusive (dB) |
|---|---|---|---|---|---|
| Off | Zero Latency | 0 | -0.17 | -2.86 | -0.17 |
| 1 ms | Low Latency | 48 | -0.26 | -2.92 | -0.18 |
| 2 ms | Low Latency | 96 | -0.28 | -2.95 | -0.19 |
| 5 ms | Balanced | 240 | -0.34 | -3.00 | -0.20 |
| 10 ms | Balanced | 480 | -0.46 | -3.06 | -0.21 |
| 20 ms | High Quality | 1216 | -0.74 | -3.44 | -0.24 |
| 30 ms | High Quality | 1696 | -0.87 | -3.47 | -0.26 |
