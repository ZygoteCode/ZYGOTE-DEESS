# De-essing su voci reali mai viste (PTDB-TUG e VocalSet)

6 parlanti di prova (F03, M03, F06, M06, F09, M09), 30 frasi ciascuno, come registrate; etichette di fono automatiche ([controllo](alignment_check.md)). Processore completo: Natural Vocal, Balanced, lookahead 5 ms, Range 8 dB. Valori: variazione dell'energia sopra 2 kHz dentro ogni fono, dall'ingresso all'uscita, media sui segmenti (dB).

Colonne: soglia predefinita (−12 dB), soglia −20 dB, e pari lavoro, cioè la soglia di ciascuna versione che dà la stessa riduzione media di 3 dB sulle sibilanti (v0.1.0: -43.9 dB, v0.2.0: -12.3 dB).

| Fono | Segmenti | v0.1.0, -12 dB | v0.2.0, -12 dB | v0.1.0, -20 dB | v0.2.0, -20 dB | v0.1.0, pari lavoro | v0.2.0, pari lavoro |
|---|---|---|---|---|---|---|---|
| /s/ | 365 | -1.75 | -3.10 | -2.28 | -4.03 | -3.20 | -3.14 |
| /z/ | 214 | -1.49 | -2.66 | -2.10 | -3.79 | -3.15 | -2.71 |
| /sh zh/ | 73 | -1.42 | -3.56 | -1.78 | -4.42 | -2.43 | -3.60 |
| /ch jh/ | 83 | -0.58 | -1.02 | -0.86 | -1.56 | -1.47 | -1.04 |
| /f th/ | 151 | -0.03 | -0.09 | -0.05 | -0.15 | -0.10 | -0.09 |
| /v dh/ | 247 | -0.04 | -0.08 | -0.06 | -0.12 | -0.10 | -0.08 |
| /h/ | 96 | -0.01 | -0.06 | -0.02 | -0.09 | -0.05 | -0.06 |
| /t/ | 279 | -0.20 | -0.27 | -0.29 | -0.38 | -0.48 | -0.27 |
| /k p/ | 336 | -0.02 | -0.03 | -0.03 | -0.04 | -0.05 | -0.03 |
| /b d g/ | 343 | -0.02 | -0.03 | -0.04 | -0.05 | -0.08 | -0.03 |
| vocali | 2574 | -0.06 | -0.13 | -0.09 | -0.19 | -0.15 | -0.14 |
| sonoranti | 1488 | -0.04 | -0.08 | -0.06 | -0.11 | -0.09 | -0.08 |

Quota di segmenti ridotti di almeno 1 dB:

| Fono | v0.1.0, -12 dB | v0.2.0, -12 dB | v0.1.0, -20 dB | v0.2.0, -20 dB | v0.1.0, pari lavoro | v0.2.0, pari lavoro |
|---|---|---|---|---|---|---|
| /s/ | 48 % | 75 % | 61 % | 86 % | 74 % | 75 % |
| /z/ | 43 % | 67 % | 54 % | 79 % | 70 % | 67 % |
| /sh zh/ | 34 % | 82 % | 44 % | 90 % | 66 % | 82 % |
| /ch jh/ | 16 % | 39 % | 30 % | 55 % | 53 % | 40 % |
| /f th/ | 0 % | 3 % | 1 % | 6 % | 4 % | 3 % |
| /v dh/ | 1 % | 2 % | 2 % | 4 % | 3 % | 2 % |
| /h/ | 0 % | 2 % | 0 % | 2 % | 1 % | 2 % |
| /t/ | 4 % | 6 % | 6 % | 10 % | 14 % | 6 % |
| /k p/ | 0 % | 0 % | 0 % | 0 % | 0 % | 0 % |
| /b d g/ | 0 % | 0 % | 1 % | 0 % | 1 % | 0 % |
| vocali | 1 % | 4 % | 3 % | 6 % | 5 % | 4 % |
| sonoranti | 1 % | 2 % | 1 % | 3 % | 2 % | 2 % |

## Canto di sole vocali (6 cantanti di prova): qui non dovrebbe succedere nulla

| Versione, soglia | Tempo con almeno 1 dB di riduzione | Variazione media | 1 % peggiore |
|---|---|---|---|
| v0.1.0, -12 dB | 0.96 % | -0.039 dB | -0.93 dB |
| v0.1.0, pari lavoro | 2.72 % | -0.118 dB | -3.09 dB |
| v0.2.0, -12 dB | 0.00 % | -0.001 dB | -0.02 dB |
| v0.2.0, pari lavoro | 0.00 % | -0.001 dB | -0.02 dB |
