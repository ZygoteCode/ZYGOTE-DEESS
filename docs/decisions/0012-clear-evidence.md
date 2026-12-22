# 0012 — Le prove nette non aspettano la rampa di durata

Data: 2026-12-22.

**Contesto.** Nei primi 10 ms di una sibilante ZYGOTE DEESS 0.3.0 era il più lento dei de-esser misurati
(−0,5 dB contro −1,0…−2,4). La diagnosi su 308 sibilanti reali: a 11 ms dall'inizio la probabilità di
sibilante è già 0,70, ma la confidenza dell'evento solo 0,35, perché sale con la durata dell'evento (rampa di
15 ms) per non colpire gli scoppi delle /t/.

**Decisione.** La confidenza prende il massimo tra la rampa e la **prova netta**
$E=S(\tilde P;0{,}55;0{,}75)\,(1-S(\hat P_{plos};0{,}05;0{,}15))$: probabilità alta e nessun segno di
occlusiva. Nei primi 1–5 ms le sibilanti reali hanno in media $\hat P_{sib}$ 0,87 e $\hat P_{plos}$ 0,05, le
/t/ 0,69 e 0,24: la prova separa e la rampa resta per ciò che è ambiguo. Lo S Leveler chiude in più il suo
cancello mentre suona uno scoppio.

**Misure** (14 voci di addestramento contro 0.3.0): primi 10 ms −0,54 → −0,64 dB di serie, −1,04 → −1,27 dB con
lo S Leveler, −0,28 → −0,33 dB senza lookahead; nessun costo misurato peggiore.

**Limite.** Una rampa più corta di serie (Event Duration) avrebbe accelerato anche gli scoppi.
