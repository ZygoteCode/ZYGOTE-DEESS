# S Leveler e De-Whistle su voci reali

6 parlanti di prova (F03, M03, F06, M06, F09, M09), 25 frasi ciascuno, come registrate; 459 sibilanti /s z sh/. Stesse impostazioni per tutte le voci: dove non è scritto altro, Natural Vocal, Balanced, lookahead 5 ms, S Level −12 dB, Evenness 100 %, Lift 3 dB. Livelli sopra 2 kHz, rispetto alle vocali entro 1,5 s da ogni sibilante. A stadi spenti il motore è identico a v0.2.0 ([regression_check.md](regression_check.md)).

## Livello delle sibilanti e costo sugli altri suoni (dB)

| Impostazione | Dentro una voce (10°–90°) | Tra voci: mediane | Livello mediano | Variazione media delle S | /t/ | /k p/ | /f th/ | /ch j/ | vocali |
|---|---|---|---|---|---|---|---|---|---|
| originale | 10.6 | da -12.6 a -4.8 (dev. std 3.1) | -9.9 | +0.0 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 |
| v0.2.0 (soglia) | 8.1 | da -14.1 a -7.5 (dev. std 2.4) | -12.0 | -2.5 | -0.15 | -0.03 | -0.14 | -0.83 | -0.09 |
| S Leveler | 5.8 | da -13.1 a -11.3 (dev. std 0.6) | -12.5 | -3.3 | -0.23 | -0.00 | -0.10 | -2.13 | -0.07 |
| De-Whistle | 8.2 | da -14.3 a -8.0 (dev. std 2.2) | -12.7 | -3.3 | -0.20 | -0.03 | -0.15 | -1.28 | -0.10 |
| S Leveler + De-Whistle | 6.3 | da -13.1 a -11.3 (dev. std 0.6) | -12.5 | -3.4 | -0.24 | -0.00 | -0.07 | -2.22 | -0.06 |
| v0.2.0, 10 ms | 8.0 | da -14.1 a -7.5 (dev. std 2.4) | -12.1 | -2.6 | -0.15 | -0.03 | -0.14 | -0.87 | -0.10 |
| S Leveler + De-Whistle, 10 ms | 6.0 | da -13.6 a -11.6 (dev. std 0.7) | -13.1 | -3.8 | -0.30 | -0.00 | -0.07 | -2.69 | -0.06 |
| S Leveler + De-Whistle, Zero Latency | 6.7 | da -12.9 a -10.5 (dev. std 0.8) | -11.9 | -2.8 | -0.15 | -0.00 | -0.08 | -1.62 | -0.06 |
| S Leveler + De-Whistle, High Quality 10 ms | 6.5 | da -13.5 a -11.7 (dev. std 0.6) | -13.0 | -3.7 | -0.30 | -0.01 | -0.07 | -2.74 | -0.06 |
| S Leveler, Evenness 50 % | 7.5 | da -13.3 a -10.7 (dev. std 0.9) | -12.1 | -3.2 | -0.24 | -0.00 | -0.10 | -2.01 | -0.07 |

## Fischi

Sibilanti più lunghe di 54 ms. *Sporgenza*: picco stretto sopra lo spettro circostante, mediana sulle sibilanti che fischiano nell'originale.

| Impostazione | Sibilanti che fischiano | Sporgenza (dB) | Sibilanti senza fischio peggiorate di oltre 1 dB |
|---|---|---|---|
| originale | 42 % | 11.7 | 0 % |
| v0.2.0 (soglia) | 38 % | 11.2 | 1 % |
| S Leveler | 42 % | 11.2 | 0 % |
| De-Whistle | 19 % | 8.6 | 1 % |
| S Leveler + De-Whistle | 22 % | 8.4 | 1 % |
| v0.2.0, 10 ms | 39 % | 11.1 | 1 % |
| S Leveler + De-Whistle, 10 ms | 15 % | 7.5 | 1 % |
| S Leveler + De-Whistle, Zero Latency | 29 % | 9.8 | 1 % |
| S Leveler + De-Whistle, High Quality 10 ms | 16 % | 7.5 | 2 % |
| S Leveler, Evenness 50 % | 41 % | 11.5 | 0 % |

432 sibilanti lunghe; il rumore semplice della stessa durata arriva a 4.1–8.9 dB nel 99 % dei casi, e la sua sporgenza tipica non è zero: il traguardo non è 0 dB ma l'ordine di grandezza del rumore.

## Canto senza consonanti

6 cantanti (di prova), VocalSet: scale, arpeggi e note lunghe su vocali. Ogni intervento è un falso allarme. 222 s di suono udibile sopra 2 kHz, a finestre di 10 ms.

| Impostazione | Variazione media (dB) | Tempo con più di 1 dB in meno | Tempo con più di 1 dB in più | Estremi, 0,1 % del tempo (dB) |
|---|---|---|---|---|
| v0.2.0 (soglia) | -0.002 | 0.00 % | 0.00 % | -0.1 … +0.0 |
| S Leveler | -0.000 | 0.00 % | 0.00 % | -0.0 … +0.0 |
| De-Whistle | -0.002 | 0.00 % | 0.00 % | -0.1 … +0.0 |
| S Leveler + De-Whistle | -0.000 | 0.00 % | 0.00 % | -0.0 … +0.0 |
| v0.2.0, 10 ms | -0.002 | 0.01 % | 0.00 % | -0.1 … +0.0 |
| S Leveler + De-Whistle, 10 ms | -0.000 | 0.01 % | 0.00 % | -0.0 … +0.0 |
| S Leveler + De-Whistle, Zero Latency | +0.000 | 0.00 % | 0.00 % | -0.0 … +0.0 |
| S Leveler + De-Whistle, High Quality 10 ms | -0.008 | 0.02 % | 0.00 % | -0.0 … +0.0 |
| S Leveler, Evenness 50 % | -0.000 | 0.00 % | 0.00 % | -0.0 … +0.0 |
