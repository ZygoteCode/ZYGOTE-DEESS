# ZSCE classifier fit (2026-12-21)

Modello: softmax di una parte lineare più 16 unità tanh, 28 ingressi, 734 coefficienti; L2 = 0.0001, pesi di classe alla radice quadrata, L-BFGS (220 iterazioni).

Addestramento: real speech 387705 righe, peso 55 %; synthetic 110771 righe, peso 30 %; sung vowels 82171 righe, peso 15 %. Voci reali: PTDB-TUG, 14 parlanti, etichette di fono automatiche ([controllo](alignment_check.md)). Prove: 6 parlanti e frasi mai visti (F03, M03, F06, M06, F09, M09, scelti prima di guardare i risultati), 72 enunciati sintetici con altri semi, 6 altri cantanti. Righe ogni 4 ms, a più di 5 ms (3 ms per il sintetico) da un cambio di etichetta. Soglia 0,5.

## Voci reali come registrate: sibilante contro il resto

| Rilevatore | Precision | Recall | F1 | AP | Falsi positivi su /f v th dh h/ | su rilasci e schiocchi | su suoni sonori | su respiri |
|---|---|---|---|---|---|---|---|---|
| **ZSCE v0.2.0** | 0.952 | 0.834 | 0.889 | 0.957 | 1.1 % | 3.0 % | 0.2 % | 0.0 % |
| ZSCE v0.1.0 (solo sintetico) | 0.906 | 0.554 | 0.688 | 0.843 | 0.5 % | 3.2 % | 0.5 % | 0.0 % |
| ZSCE regole | 0.926 | 0.562 | 0.699 | 0.712 | 0.5 % | 5.7 % | 0.2 % | 0.1 % |
| Classico: banda alta ≥ -6 dB re voce (soglia migliore su questa prova) | 0.356 | 0.679 | 0.467 | 0.329 | 7.3 % | 22.3 % | 16.2 % | 1.9 % |

## Voci reali attraverso catene di ripresa casuali: sibilante contro il resto

| Rilevatore | Precision | Recall | F1 | AP | Falsi positivi su /f v th dh h/ | su rilasci e schiocchi | su suoni sonori | su respiri |
|---|---|---|---|---|---|---|---|---|
| **ZSCE v0.2.0** | 0.922 | 0.884 | 0.903 | 0.954 | 3.0 % | 5.0 % | 0.4 % | 0.1 % |
| ZSCE v0.1.0 (solo sintetico) | 0.875 | 0.660 | 0.752 | 0.863 | 0.9 % | 5.9 % | 0.8 % | 0.0 % |
| ZSCE regole | 0.916 | 0.590 | 0.718 | 0.725 | 0.9 % | 6.6 % | 0.2 % | 0.1 % |
| Classico: banda alta ≥ -3 dB re voce (soglia migliore su questa prova) | 0.479 | 0.622 | 0.541 | 0.390 | 6.0 % | 23.1 % | 8.2 % | 1.1 % |

## Voci sintetiche: sibilante contro il resto

| Rilevatore | Precision | Recall | F1 | AP | Falsi positivi su /f v th dh h/ | su rilasci e schiocchi | su suoni sonori | su respiri |
|---|---|---|---|---|---|---|---|---|
| **ZSCE v0.2.0** | 0.995 | 0.960 | 0.977 | 0.997 | 0.5 % | 0.2 % | 0.0 % | 0.0 % |
| ZSCE v0.1.0 (solo sintetico) | 0.984 | 0.968 | 0.976 | 0.994 | 0.1 % | 1.5 % | 0.1 % | 0.0 % |
| ZSCE regole | 0.960 | 0.827 | 0.888 | 0.920 | 1.7 % | 6.9 % | 0.0 % | 0.0 % |
| Classico: banda alta ≥ -7 dB re voce (soglia migliore su questa prova) | 0.649 | 0.714 | 0.680 | 0.537 | 23.4 % | 17.8 % | 7.0 % | 0.0 % |

## Per fono, voci reali come registrate

*frames*: istanti chiamati sibilante; *events*: segmenti con almeno 20 ms di fila.

| Phone | Instances | v0.1.0: frames | v0.1.0: events | v0.2.0: frames | v0.2.0: events |
|---|---|---|---|---|---|
| /s/ | 889 | 57.4 % | 71.8 % | 87.6 % | 93.9 % |
| /z/ | 560 | 57.9 % | 67.5 % | 81.2 % | 91.8 % |
| /sh zh/ | 174 | 47.1 % | 54.0 % | 82.3 % | 90.8 % |
| /ch jh/ | 189 | 43.6 % | 40.7 % | 61.1 % | 63.0 % |
| /f th/ | 423 | 0.2 % | 0.0 % | 1.0 % | 1.4 % |
| /v dh/ | 638 | 0.8 % | 0.3 % | 1.1 % | 0.8 % |
| /h/ | 310 | 0.4 % | 0.3 % | 1.3 % | 1.3 % |
| /t/ | 736 | 7.8 % | 2.6 % | 8.3 % | 3.5 % |
| /k/ | 492 | 0.1 % | 0.0 % | 0.1 % | 0.0 % |
| /p/ | 361 | 0.0 % | 0.0 % | 0.0 % | 0.0 % |
| /b d g/ | 908 | 2.7 % | 0.4 % | 1.5 % | 0.4 % |
| /tr dr/ | 78 | 15.7 % | 11.5 % | 27.0 % | 21.8 % |
| vowels | 6743 | 0.6 % | 0.4 % | 0.3 % | 0.2 % |
| sonorants | 3883 | 0.3 % | 0.1 % | 0.2 % | 0.3 % |
| pause: silence | – | 0.0 % | – | 0.0 % | – |
| pause: clicks | – | 3.7 % | – | 3.0 % | – |
| pause: breaths | – | 0.0 % | – | 0.0 % | – |

## Per parlante di prova (F1)

| Parlante | v0.1.0 | v0.2.0 |
|---|---|---|
| F03 | 0.864 | 0.927 |
| M03 | 0.643 | 0.867 |
| F06 | 0.329 | 0.762 |
| M06 | 0.811 | 0.941 |
| F09 | 0.581 | 0.893 |
| M09 | 0.689 | 0.906 |

## Canto reale di sole vocali (VocalSet, 6 cantanti di prova)

11.2 minuti di scale, arpeggi e note tenute: ogni sibilante è un falso allarme.

| Rilevatore | Tempo chiamato sibilante | Eventi ≥ 20 ms al minuto |
|---|---|---|
| ZSCE v0.1.0 | 2.17 % | 15.72 |
| **ZSCE v0.2.0** | 0.02 % | 0.09 |

## Frequenza di campionamento (una sequenza per parlante di prova, ricampionata)

| Frequenza | Precision | Recall | F1 |
|---|---|---|---|
| 44.1 kHz | 0.957 | 0.856 | 0.904 |
| 48 kHz | 0.958 | 0.839 | 0.894 |
| 96 kHz | 0.963 | 0.805 | 0.877 |
| 192 kHz | 0.964 | 0.796 | 0.872 |

## Matrice di confusione, voci reali come registrate (righe = etichetta, colonne = v0.2.0)

| | sibilant | nonsibilant | vowel | plosive | breath | silence | recall |
|---|---|---|---|---|---|---|---|
| **sibilant** | 31320 | 2710 | 1036 | 1431 | 53 | 17 | 0.857 |
| **nonsibilant** | 371 | 13061 | 6344 | 1245 | 676 | 1787 | 0.556 |
| **vowel** | 775 | 5757 | 213243 | 6243 | 641 | 7959 | 0.909 |
| **plosive** | 514 | 1236 | 575 | 9698 | 315 | 1464 | 0.703 |
| **breath** | 2 | 192 | 42 | 172 | 2595 | 195 | 0.811 |
| **silence** | 362 | 2523 | 6105 | 1271 | 1515 | 76102 | 0.866 |
