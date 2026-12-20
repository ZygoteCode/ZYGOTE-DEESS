# ZSCE su parlato reale (PTDB-TUG SA1/SA2)

Etichette semi-automatiche (laringografo + energia della banda alta + numero e ordine delle sibilanti attese nella frase): misurano l'accordo con un etichettatore offline non causale, non la verità fonetica. Righe a meno di 5 ms da un cambio di etichetta escluse. Classe 'altra frizione' = segmenti sordi ad alta energia non scelti come sibilanti (burst e aspirazioni di /t k d g/, /h/).

Sibilanti trovate dall'etichettatore / attese: 84 / 100 (40 file).

| Rilevatore | Precision | Recall | F1 | FPR su altra frizione | FPR su sonoro | FPR su silenzio |
|---|---|---|---|---|---|---|
| ZSCE appreso (addestrato solo su sintetico) | 0.494 | 0.564 | 0.527 | 0.109 | 0.033 | 0.000 |
| ZSCE regole | 0.581 | 0.462 | 0.514 | 0.079 | 0.017 | 0.000 |
| Classico: banda alta >= -7 dB re voce | 0.044 | 0.956 | 0.085 | 0.698 | 0.621 | 0.606 |

Eventi ZTPE (modo Intelligent Hybrid, Balanced): sibilanti etichettate rilevate 69/84 (82 %); segmenti di altra frizione che hanno acceso un evento 52/260 (20 %).

Riduzione applicata (S + SH, dB, media): sibilanti 6.26, altra frizione 1.13, sonoro 0.533.

Eventi ZTPE > 20 ms per frase, tutti: SA1 6.80, SA2 2.75.
Conteggio per frase (eventi ZTPE > 20 ms con confidenza > 0,5 contro sibilanti attese: SA1 4, SA2 1), 40 file: esatto in 48 %, entro +-1 in 70 %; differenza media +0.70 (positiva = eventi in più). SA1: 4.95 eventi in media; SA2: 1.45.

Spettrogrammi con le etichette (controllo visivo): `Research/Generated/ptdb/` (non nel repository).
