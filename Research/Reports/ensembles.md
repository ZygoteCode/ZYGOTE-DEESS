# ZYGOTE DEESS con un compressore e un riverbero veri, su voci doppie e cori veri

6 voci di prova (F03, M03, F06, M06, F09, M09), 8 frasi ciascuna. Compressore: FabFilter Pro-C 2, Clean, soglia −30 dB, 4:1, attacco 5 ms, rilascio 80 ms, guadagno automatico. Riverbero: FabFilter Pro-R 2, 100 % bagnato, resto predefinito. Livelli delle sibilanti sopra 2 kHz rispetto alle vocali entro 1,5 s. **Non è un ascolto.**

## Prima e dopo il compressore

| Catena | Livello mediano delle S (dB re vocali) | S forti e deboli (10°–90°) |
|---|---|---|
| original | -9.5 | 9.8 |
| compressed | -4.0 | 7.4 |
| Compressed Vocals Balanced, then compressor | -6.0 | 7.3 |
| default, then compressor | -5.4 | 7.0 |
| S Leveler, then compressor | -6.0 | 6.1 |
| compressor, then Compressed Vocals Post Compressor | -10.2 | 8.0 |
| compressor, then default | -7.4 | 6.9 |
| compressor, then S Leveler | -11.4 | 5.8 |

## Ritorno del riverbero

Energia sopra 4 kHz del segnale bagnato, con ZYGOTE DEESS sulla mandata, rispetto alla mandata senza.

| De-esser sulla mandata | Ritorno sopra 4 kHz |
|---|---|
| default | -2.56 dB |
| S Leveler | -3.13 dB |

## Voci doppie, sezioni e coro (Choral Singing Dataset)

Primi 60 s di ogni brano (3 brani). *Lavoro*: riduzione media mentre almeno un cantante canta una sibilante (presa dalla sua traccia). *S prese*: quota di quei momenti ridotta di più di 1 dB. *Fuori dalle S*: tempo ridotto di più di 1 dB a più di 20 ms da ogni sibilante.

| Impostazione | Gruppo | Lavoro (dB) | S prese | Fuori dalle S |
|---|---|---|---|---|
| default | double (12) | 0.23 | 6 % | 0.00 % |
| default | section (12) | 0.19 | 4 % | 0.00 % |
| default | choir (3) | 0.05 | 1 % | 0.00 % |
| Doubled Vocals Balanced | double (12) | 0.74 | 20 % | 0.01 % |
| Doubled Vocals Balanced | section (12) | 0.53 | 15 % | 0.00 % |
| Doubled Vocals Balanced | choir (3) | 0.10 | 2 % | 0.00 % |
| Choir Balanced | double (12) | 0.82 | 23 % | 0.02 % |
| Choir Balanced | section (12) | 0.60 | 17 % | 0.01 % |
| Choir Balanced | choir (3) | 0.13 | 2 % | 0.00 % |
| S Leveler | double (12) | 0.09 | 4 % | 0.01 % |
| S Leveler | section (12) | 0.03 | 1 % | 0.00 % |
| S Leveler | choir (3) | 0.02 | 1 % | 0.00 % |

261 s
