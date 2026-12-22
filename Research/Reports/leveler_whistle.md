# S Leveler e De-Whistle su voci reali

6 parlanti di prova (F03, M03, F06, M06, F09, M09), 25 frasi ciascuno, come registrate; 459 sibilanti /s z sh/. Stesse impostazioni per tutte le voci: dove non è scritto altro, Natural Vocal, Balanced, lookahead 5 ms, S Level −12 dB, Evenness 100 %, Lift 3 dB. Livelli sopra 2 kHz, rispetto alle vocali entro 1,5 s da ogni sibilante. *Soglia* = i due stadi spenti, cioè il de-esser a soglia di questa versione ([no_regression.md](no_regression.md)).

## Livello delle sibilanti e costo sugli altri suoni (dB)

| Impostazione | Dentro una voce (10°–90°) | Tra voci: mediane | Livello mediano | Variazione media delle S | /t/ | /k p/ | /f th/ | /ch j/ | vocali |
|---|---|---|---|---|---|---|---|---|---|
| originale | 10.6 | da -12.6 a -4.8 (dev. std 3.1) | -9.9 | +0.0 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 |
| soglia (predefinito) | 8.0 | da -14.1 a -7.7 (dev. std 2.3) | -12.3 | -2.7 | -0.11 | -0.00 | -0.04 | -0.92 | -0.03 |
| S Leveler | 5.9 | da -13.1 a -11.4 (dev. std 0.6) | -12.5 | -3.4 | -0.21 | -0.00 | -0.10 | -2.04 | -0.07 |
| De-Whistle | 8.0 | da -14.5 a -8.1 (dev. std 2.2) | -12.9 | -3.5 | -0.17 | -0.00 | -0.06 | -1.37 | -0.03 |
| S Leveler + De-Whistle | 6.3 | da -13.1 a -11.4 (dev. std 0.6) | -12.5 | -3.4 | -0.22 | -0.00 | -0.07 | -2.16 | -0.06 |
| soglia, 10 ms | 7.8 | da -14.3 a -7.7 (dev. std 2.3) | -12.4 | -2.8 | -0.12 | -0.00 | -0.04 | -1.02 | -0.03 |
| S Leveler + De-Whistle, 10 ms | 6.0 | da -13.6 a -11.8 (dev. std 0.6) | -13.1 | -3.8 | -0.27 | -0.00 | -0.07 | -2.59 | -0.07 |
| S Leveler + De-Whistle, Zero Latency | 6.8 | da -13.0 a -10.6 (dev. std 0.8) | -11.9 | -2.9 | -0.12 | -0.00 | -0.08 | -1.51 | -0.06 |
| S Leveler + De-Whistle, High Quality 10 ms | 6.5 | da -13.6 a -11.8 (dev. std 0.6) | -13.1 | -3.8 | -0.27 | -0.01 | -0.07 | -2.64 | -0.07 |
| S Leveler, Evenness 50 % | 7.6 | da -13.3 a -10.9 (dev. std 0.9) | -12.3 | -3.3 | -0.22 | -0.00 | -0.10 | -1.93 | -0.07 |
| S Leveler, Listen Ahead | 5.5 | da -13.4 a -11.5 (dev. std 0.7) | -12.4 | -3.3 | -0.15 | -0.00 | -0.09 | -1.72 | -0.05 |
| S Leveler + De-Whistle, Listen Ahead | 6.0 | da -13.4 a -11.6 (dev. std 0.6) | -12.7 | -3.6 | -0.19 | -0.00 | -0.07 | -2.03 | -0.05 |

## Fischi

Sibilanti più lunghe di 54 ms. *Sporgenza*: picco stretto sopra lo spettro circostante, mediana sulle sibilanti che fischiano nell'originale.

| Impostazione | Sibilanti che fischiano | Sporgenza (dB) | Sibilanti senza fischio peggiorate di oltre 1 dB |
|---|---|---|---|
| originale | 42 % | 11.7 | 0 % |
| soglia (predefinito) | 38 % | 11.0 | 1 % |
| S Leveler | 43 % | 11.2 | 1 % |
| De-Whistle | 19 % | 8.4 | 1 % |
| S Leveler + De-Whistle | 22 % | 8.4 | 0 % |
| soglia, 10 ms | 39 % | 11.0 | 1 % |
| S Leveler + De-Whistle, 10 ms | 15 % | 7.6 | 1 % |
| S Leveler + De-Whistle, Zero Latency | 29 % | 9.8 | 1 % |
| S Leveler + De-Whistle, High Quality 10 ms | 16 % | 7.5 | 3 % |
| S Leveler, Evenness 50 % | 42 % | 11.5 | 0 % |
| S Leveler, Listen Ahead | 42 % | 11.7 | 0 % |
| S Leveler + De-Whistle, Listen Ahead | 16 % | 7.6 | 0 % |

432 sibilanti lunghe; il rumore semplice della stessa durata arriva a 4.1–8.9 dB nel 99 % dei casi, e la sua sporgenza tipica non è zero: il traguardo non è 0 dB ma l'ordine di grandezza del rumore.

## Canto senza consonanti

6 cantanti (di prova), VocalSet: scale, arpeggi e note lunghe su vocali. Ogni intervento è un falso allarme. 222 s di suono udibile sopra 2 kHz, a finestre di 10 ms.

| Impostazione | Variazione media (dB) | Tempo con più di 1 dB in meno | Tempo con più di 1 dB in più | Estremi, 0,1 % del tempo (dB) |
|---|---|---|---|---|
| soglia (predefinito) | -0.002 | 0.00 % | 0.00 % | -0.1 … +0.0 |
| S Leveler | +0.000 | 0.00 % | 0.00 % | -0.0 … +0.0 |
| De-Whistle | -0.002 | 0.00 % | 0.00 % | -0.1 … +0.0 |
| S Leveler + De-Whistle | +0.000 | 0.00 % | 0.00 % | -0.0 … +0.0 |
| soglia, 10 ms | -0.002 | 0.00 % | 0.00 % | -0.1 … +0.0 |
| S Leveler + De-Whistle, 10 ms | +0.000 | 0.00 % | 0.00 % | -0.0 … +0.0 |
| S Leveler + De-Whistle, Zero Latency | +0.000 | 0.00 % | 0.00 % | -0.0 … +0.0 |
| S Leveler + De-Whistle, High Quality 10 ms | +0.000 | 0.00 % | 0.01 % | -0.0 … +0.0 |
| S Leveler, Evenness 50 % | +0.000 | 0.00 % | 0.00 % | -0.0 … +0.0 |
| S Leveler, Listen Ahead | -0.000 | 0.00 % | 0.00 % | -0.0 … +0.0 |
| S Leveler + De-Whistle, Listen Ahead | -0.000 | 0.00 % | 0.00 % | -0.0 … +0.0 |
