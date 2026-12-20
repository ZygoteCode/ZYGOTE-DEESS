# ZSCE classifier fit (2026-12-20)

Corpus sintetico etichettato, analisi del motore di produzione (telemetria a 1 ms), righe a meno di 3 ms da un cambio di etichetta escluse. Train: 1328911 righe (192 enunciati); test: 506520 righe (72 enunciati, semi, parlanti e catene disgiunti). Regressione logistica multinomiale, L2 = 1e-3, pesi di classe bilanciati; L-BFGS: CONVERGENCE: NORM OF PROJECTED GRADIENT <= PGTOL.

## Sibilante contro resto (soglia 0,5)

| Rilevatore | Precision | Recall | F1 | Falsi positivi su non-sibilanti | su occlusive | su vocali | su respiri | su silenzio |
|---|---|---|---|---|---|---|---|---|
| ZSCE appreso | 0.984 | 0.967 | 0.975 | 0.001 | 0.014 | 0.001 | 0.000 | 0.007 |
| ZSCE regole (soglie calibrate sul train) | 0.960 | 0.827 | 0.889 | 0.017 | 0.068 | 0.001 | 0.000 | 0.002 |
| Classico: banda alta >= -7 dB re voce | 0.649 | 0.715 | 0.681 | 0.234 | 0.179 | 0.070 | 0.000 | 0.010 |

Soglie delle regole dopo la calibrazione: indice di sibilanza S(contrast; 14, 20) dB, livello re voce S(rel_hf; -28, -20) dB (F1 train 0.903).

## Matrice di confusione: ZSCE appreso (righe = verità, colonne = predizione)

| | sibilant | nonsibilant | vowel | plosive | breath | silence | recall |
|---|---|---|---|---|---|---|---|
| **sibilant** | 83647 | 443 | 35 | 1531 | 22 | 342 | 0.972 |
| **nonsibilant** | 96 | 32461 | 1476 | 4577 | 990 | 834 | 0.803 |
| **vowel** | 417 | 1274 | 237865 | 3523 | 5972 | 3893 | 0.940 |
| **plosive** | 595 | 3567 | 381 | 20300 | 4459 | 167 | 0.689 |
| **breath** | 0 | 0 | 136 | 423 | 4671 | 164 | 0.866 |
| **silence** | 731 | 773 | 321 | 912 | 645 | 88877 | 0.963 |
| precision | 0.978 | 0.843 | 0.990 | 0.649 | 0.279 | 0.943 | |

## Matrice di confusione: ZSCE regole (righe = verità, colonne = predizione)

| | sibilant | nonsibilant | vowel | plosive | breath | silence | recall |
|---|---|---|---|---|---|---|---|
| **sibilant** | 72109 | 2475 | 11047 | 261 | 68 | 60 | 0.838 |
| **nonsibilant** | 1475 | 28284 | 8785 | 149 | 1523 | 218 | 0.700 |
| **vowel** | 5939 | 1838 | 229349 | 103 | 12401 | 3314 | 0.907 |
| **plosive** | 2543 | 13890 | 5440 | 194 | 6360 | 1042 | 0.007 |
| **breath** | 1 | 23 | 2433 | 0 | 2599 | 338 | 0.482 |
| **silence** | 1015 | 10154 | 10624 | 16 | 138 | 70312 | 0.762 |
| precision | 0.868 | 0.499 | 0.857 | 0.268 | 0.113 | 0.934 | |

## Pesi (feature standardizzate)

| feature | sibilant | nonsibilant | vowel | plosive | breath | silence |
|---|---|---|---|---|---|---|
| hf_ratio | -0.22 | +0.18 | -3.10 | +0.52 | +3.05 | -0.43 |
| centroid_khz | -0.29 | +0.99 | +0.67 | -0.95 | -1.65 | +1.22 |
| spread_khz | +0.38 | -0.91 | -0.31 | -0.17 | +0.18 | +0.82 |
| skewness | -0.11 | +0.34 | -0.53 | -0.09 | +0.72 | -0.32 |
| asinh_kurtosis | -1.00 | -0.28 | -0.05 | +0.66 | +0.21 | +0.47 |
| flatness | -2.06 | +1.83 | -0.08 | -0.11 | +0.86 | -0.43 |
| peak_khz | +0.16 | -0.30 | -0.31 | +0.73 | +0.11 | -0.38 |
| contrast | +3.66 | +0.34 | -0.94 | +0.32 | -3.64 | +0.26 |
| s_ratio | +1.95 | -0.29 | -0.96 | +0.59 | -1.54 | +0.25 |
| log_zcr | -0.31 | -0.65 | -1.59 | +0.65 | +0.66 | +1.23 |
| periodicity | +0.18 | +0.06 | +0.90 | -0.48 | -0.07 | -0.59 |
| onset | -0.19 | +0.06 | +0.11 | -0.08 | +0.26 | -0.17 |
| rel_hf | +0.96 | -0.22 | +1.18 | +0.09 | -0.25 | -1.76 |
| snr_hf | +0.49 | +1.02 | -0.09 | +0.58 | -0.42 | -1.58 |
| run_100ms | -0.27 | +0.01 | +0.62 | -0.35 | -0.30 | +0.30 |
| pre_run | +0.08 | +0.34 | +0.02 | -0.43 | -0.18 | +0.16 |
