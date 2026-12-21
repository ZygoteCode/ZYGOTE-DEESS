# De-essing su voci reali mai viste (PTDB-TUG e VocalSet)

6 parlanti di prova (F03, M03, F06, M06, F09, M09), 30 frasi ciascuno, come registrate; etichette di fono automatiche ([controllo](alignment_check.md)). Processore completo: Natural Vocal, Balanced, lookahead 5 ms, Range 8 dB. Valori: variazione dell'energia sopra 2 kHz dentro ogni fono, dall'ingresso all'uscita, media sui segmenti (dB).

Colonne: soglia predefinita (−12 dB), soglia −20 dB, e pari lavoro, cioè la soglia di ciascuna versione che dà la stessa riduzione media di 3 dB sulle sibilanti (v0.1.0: -43.9 dB, v0.2.0: -16.5 dB).

| Fono | Segmenti | v0.1.0, -12 dB | v0.2.0, -12 dB | v0.1.0, -20 dB | v0.2.0, -20 dB | v0.1.0, pari lavoro | v0.2.0, pari lavoro |
|---|---|---|---|---|---|---|---|
| /s/ | 365 | -1.75 | -2.61 | -2.28 | -3.39 | -3.20 | -3.09 |
| /z/ | 214 | -1.49 | -2.16 | -2.10 | -3.09 | -3.15 | -2.73 |
| /sh zh/ | 73 | -1.42 | -3.06 | -1.78 | -3.76 | -2.43 | -3.50 |
| /ch jh/ | 83 | -0.58 | -0.81 | -0.86 | -1.21 | -1.47 | -1.04 |
| /f th/ | 151 | -0.03 | -0.07 | -0.05 | -0.11 | -0.10 | -0.10 |
| /v dh/ | 247 | -0.04 | -0.06 | -0.06 | -0.10 | -0.10 | -0.09 |
| /h/ | 96 | -0.01 | -0.05 | -0.02 | -0.07 | -0.05 | -0.06 |
| /t/ | 279 | -0.20 | -0.21 | -0.29 | -0.31 | -0.48 | -0.27 |
| /k p/ | 336 | -0.02 | -0.02 | -0.03 | -0.03 | -0.05 | -0.03 |
| /b d g/ | 343 | -0.02 | -0.02 | -0.04 | -0.04 | -0.08 | -0.03 |
| vocali | 2574 | -0.06 | -0.12 | -0.09 | -0.16 | -0.15 | -0.15 |
| sonoranti | 1488 | -0.04 | -0.07 | -0.06 | -0.10 | -0.09 | -0.09 |

Quota di segmenti ridotti di almeno 1 dB:

| Fono | v0.1.0, -12 dB | v0.2.0, -12 dB | v0.1.0, -20 dB | v0.2.0, -20 dB | v0.1.0, pari lavoro | v0.2.0, pari lavoro |
|---|---|---|---|---|---|---|
| /s/ | 48 % | 72 % | 61 % | 81 % | 74 % | 79 % |
| /z/ | 43 % | 61 % | 54 % | 77 % | 70 % | 73 % |
| /sh zh/ | 34 % | 78 % | 44 % | 86 % | 66 % | 85 % |
| /ch jh/ | 16 % | 27 % | 30 % | 49 % | 53 % | 36 % |
| /f th/ | 0 % | 3 % | 1 % | 5 % | 4 % | 5 % |
| /v dh/ | 1 % | 2 % | 2 % | 3 % | 3 % | 2 % |
| /h/ | 0 % | 1 % | 0 % | 2 % | 1 % | 1 % |
| /t/ | 4 % | 4 % | 6 % | 8 % | 14 % | 6 % |
| /k p/ | 0 % | 0 % | 0 % | 0 % | 0 % | 0 % |
| /b d g/ | 0 % | 0 % | 1 % | 0 % | 1 % | 0 % |
| vocali | 1 % | 4 % | 3 % | 5 % | 5 % | 5 % |
| sonoranti | 1 % | 2 % | 1 % | 3 % | 2 % | 2 % |

## Canto di sole vocali (6 cantanti di prova): qui non dovrebbe succedere nulla

| Versione, soglia | Tempo con almeno 1 dB di riduzione | Variazione media | 1 % peggiore |
|---|---|---|---|
| v0.1.0, -12 dB | 0.96 % | -0.039 dB | -0.93 dB |
| v0.1.0, pari lavoro | 2.72 % | -0.118 dB | -3.09 dB |
| v0.2.0, -12 dB | 0.00 % | -0.000 dB | -0.00 dB |
| v0.2.0, pari lavoro | 0.00 % | -0.001 dB | -0.01 dB |
