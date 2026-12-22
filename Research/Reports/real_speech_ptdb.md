# De-essing su voci reali mai viste (PTDB-TUG e VocalSet)

6 parlanti di prova (F03, M03, F06, M06, F09, M09), 30 frasi ciascuno, come registrate; etichette di fono automatiche ([controllo](alignment_check.md)). Processore completo: Natural Vocal, Balanced, lookahead 5 ms, Range 8 dB. Valori: variazione dell'energia sopra 2 kHz dentro ogni fono, dall'ingresso all'uscita, media sui segmenti (dB).

Colonne: soglia predefinita (−12 dB), soglia −20 dB, e pari lavoro, cioè la soglia di ciascuna versione che dà la stessa riduzione media di 3 dB sulle sibilanti (v0.4.0: -12.3 dB, v0.5.0: -10.9 dB).

| Fono | Segmenti | v0.4.0, -12 dB | v0.5.0, -12 dB | v0.4.0, -20 dB | v0.5.0, -20 dB | v0.4.0, pari lavoro | v0.5.0, pari lavoro |
|---|---|---|---|---|---|---|---|
| /s/ | 365 | -3.10 | -3.29 | -4.07 | -4.25 | -3.15 | -3.12 |
| /z/ | 214 | -2.68 | -2.89 | -3.87 | -4.08 | -2.74 | -2.69 |
| /sh zh/ | 73 | -3.58 | -3.78 | -4.48 | -4.66 | -3.63 | -3.61 |
| /ch jh/ | 83 | -1.00 | -1.13 | -1.55 | -1.72 | -1.03 | -1.04 |
| /f th/ | 151 | -0.04 | -0.04 | -0.07 | -0.07 | -0.04 | -0.03 |
| /v dh/ | 247 | -0.03 | -0.03 | -0.05 | -0.06 | -0.03 | -0.03 |
| /h/ | 96 | -0.04 | -0.04 | -0.06 | -0.06 | -0.04 | -0.04 |
| /t/ | 279 | -0.18 | -0.20 | -0.26 | -0.28 | -0.19 | -0.19 |
| /k p/ | 336 | -0.00 | -0.00 | -0.00 | -0.00 | -0.00 | -0.00 |
| /b d g/ | 343 | -0.02 | -0.02 | -0.02 | -0.02 | -0.02 | -0.02 |
| vocali | 2574 | -0.03 | -0.03 | -0.05 | -0.05 | -0.03 | -0.03 |
| sonoranti | 1488 | -0.02 | -0.03 | -0.03 | -0.03 | -0.03 | -0.02 |

Quota di segmenti ridotti di almeno 1 dB:

| Fono | v0.4.0, -12 dB | v0.5.0, -12 dB | v0.4.0, -20 dB | v0.5.0, -20 dB | v0.4.0, pari lavoro | v0.5.0, pari lavoro |
|---|---|---|---|---|---|---|
| /s/ | 75 % | 76 % | 87 % | 88 % | 75 % | 74 % |
| /z/ | 68 % | 69 % | 80 % | 81 % | 68 % | 66 % |
| /sh zh/ | 82 % | 82 % | 90 % | 90 % | 82 % | 82 % |
| /ch jh/ | 37 % | 41 % | 54 % | 55 % | 39 % | 39 % |
| /f th/ | 1 % | 1 % | 3 % | 3 % | 1 % | 1 % |
| /v dh/ | 1 % | 1 % | 2 % | 2 % | 1 % | 1 % |
| /h/ | 1 % | 1 % | 1 % | 1 % | 1 % | 1 % |
| /t/ | 5 % | 5 % | 7 % | 7 % | 5 % | 5 % |
| /k p/ | 0 % | 0 % | 0 % | 0 % | 0 % | 0 % |
| /b d g/ | 0 % | 0 % | 0 % | 1 % | 0 % | 0 % |
| vocali | 1 % | 1 % | 1 % | 1 % | 1 % | 1 % |
| sonoranti | 0 % | 0 % | 1 % | 1 % | 0 % | 0 % |

## Canto di sole vocali (6 cantanti di prova): qui non dovrebbe succedere nulla

| Versione, soglia | Tempo con almeno 1 dB di riduzione | Variazione media | 1 % peggiore |
|---|---|---|---|
| v0.4.0, -12 dB | 0.00 % | -0.001 dB | -0.02 dB |
| v0.4.0, pari lavoro | 0.00 % | -0.001 dB | -0.02 dB |
| v0.5.0, -12 dB | 0.00 % | -0.001 dB | -0.02 dB |
| v0.5.0, pari lavoro | 0.00 % | -0.001 dB | -0.02 dB |
