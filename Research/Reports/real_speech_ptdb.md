# De-essing su voci reali mai viste (PTDB-TUG e VocalSet)

6 parlanti di prova (F03, M03, F06, M06, F09, M09), 30 frasi ciascuno, come registrate; etichette di fono automatiche ([controllo](alignment_check.md)). Processore completo: Natural Vocal, Balanced, lookahead 5 ms, Range 8 dB. Valori: variazione dell'energia sopra 2 kHz dentro ogni fono, dall'ingresso all'uscita, media sui segmenti (dB).

Colonne: soglia predefinita (−12 dB), soglia −20 dB, e pari lavoro, cioè la soglia di ciascuna versione che dà la stessa riduzione media di 3 dB sulle sibilanti (v0.3.0: -12.3 dB, v0.4.0: -12.3 dB).

| Fono | Segmenti | v0.3.0, -12 dB | v0.4.0, -12 dB | v0.3.0, -20 dB | v0.4.0, -20 dB | v0.3.0, pari lavoro | v0.4.0, pari lavoro |
|---|---|---|---|---|---|---|---|
| /s/ | 365 | -3.10 | -3.10 | -4.03 | -4.07 | -3.14 | -3.15 |
| /z/ | 214 | -2.66 | -2.68 | -3.79 | -3.87 | -2.71 | -2.74 |
| /sh zh/ | 73 | -3.56 | -3.58 | -4.42 | -4.48 | -3.60 | -3.63 |
| /ch jh/ | 83 | -1.02 | -1.00 | -1.56 | -1.55 | -1.04 | -1.03 |
| /f th/ | 151 | -0.09 | -0.04 | -0.15 | -0.07 | -0.09 | -0.04 |
| /v dh/ | 247 | -0.08 | -0.03 | -0.12 | -0.05 | -0.08 | -0.03 |
| /h/ | 96 | -0.06 | -0.04 | -0.09 | -0.06 | -0.06 | -0.04 |
| /t/ | 279 | -0.27 | -0.18 | -0.38 | -0.26 | -0.27 | -0.19 |
| /k p/ | 336 | -0.03 | -0.00 | -0.04 | -0.00 | -0.03 | -0.00 |
| /b d g/ | 343 | -0.03 | -0.02 | -0.05 | -0.02 | -0.03 | -0.02 |
| vocali | 2574 | -0.13 | -0.03 | -0.19 | -0.05 | -0.14 | -0.03 |
| sonoranti | 1488 | -0.08 | -0.02 | -0.11 | -0.03 | -0.08 | -0.03 |

Quota di segmenti ridotti di almeno 1 dB:

| Fono | v0.3.0, -12 dB | v0.4.0, -12 dB | v0.3.0, -20 dB | v0.4.0, -20 dB | v0.3.0, pari lavoro | v0.4.0, pari lavoro |
|---|---|---|---|---|---|---|
| /s/ | 75 % | 75 % | 86 % | 87 % | 75 % | 75 % |
| /z/ | 67 % | 68 % | 79 % | 80 % | 67 % | 68 % |
| /sh zh/ | 82 % | 82 % | 90 % | 90 % | 82 % | 82 % |
| /ch jh/ | 39 % | 37 % | 55 % | 54 % | 40 % | 39 % |
| /f th/ | 3 % | 1 % | 6 % | 3 % | 3 % | 1 % |
| /v dh/ | 2 % | 1 % | 4 % | 2 % | 2 % | 1 % |
| /h/ | 2 % | 1 % | 2 % | 1 % | 2 % | 1 % |
| /t/ | 6 % | 5 % | 10 % | 7 % | 6 % | 5 % |
| /k p/ | 0 % | 0 % | 0 % | 0 % | 0 % | 0 % |
| /b d g/ | 0 % | 0 % | 0 % | 0 % | 0 % | 0 % |
| vocali | 4 % | 1 % | 6 % | 1 % | 4 % | 1 % |
| sonoranti | 2 % | 0 % | 3 % | 1 % | 2 % | 0 % |

## Canto di sole vocali (6 cantanti di prova): qui non dovrebbe succedere nulla

| Versione, soglia | Tempo con almeno 1 dB di riduzione | Variazione media | 1 % peggiore |
|---|---|---|---|
| v0.3.0, -12 dB | 0.00 % | -0.001 dB | -0.02 dB |
| v0.3.0, pari lavoro | 0.00 % | -0.001 dB | -0.02 dB |
| v0.4.0, -12 dB | 0.00 % | -0.001 dB | -0.02 dB |
| v0.4.0, pari lavoro | 0.00 % | -0.001 dB | -0.02 dB |
