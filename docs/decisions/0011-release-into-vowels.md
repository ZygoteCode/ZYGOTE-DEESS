# 0011 — La riduzione non entra nella vocale dopo la sibilante

Data: 2026-12-22.

**Contesto.** Il confronto con altri de-esser a parità di lavoro ([`rivals.md`](../../Research/Reports/rivals.md)) ha
mostrato che ZYGOTE DEESS 0.3.0 toglieva alle vocali sopra 3 kHz molto più dei de-esser classici (−0,13 dB
contro −0,02 di FabFilter Pro-DS sulle voci di sviluppo). La causa: finita la S, la riduzione si spegne con
il rilascio (40 ms di serie), e dopo 20 ms ne resta ancora circa il 60 %, già dentro la vocale.

**Decisione.** Il fattore di rilascio di ogni lane si moltiplica per $1-0{,}97\,S(\Delta_A;4,10)$, dove
$\Delta_A$ è di quanti dB la banda alta dell'audio **che sta uscendo** (ritardata del lookahead) è sotto il
massimo dell'evento. Dentro la sibilante $\Delta_A$ resta sotto 4 dB e non cambia nulla; quando arriva la
vocale scende di 10 dB o più e il rilascio diventa fino a trenta volte più rapido (2 ms al minimo). L'attacco
non è toccato.

**Misure** (14 voci di addestramento, impostazioni di serie, contro 0.3.0): vocali −0,23 → −0,09 dB, /t/
−0,35 → −0,19, /k p/ −0,05 → −0,00, /f th/ −0,29 → −0,15, lavoro sulle sibilanti invariato. Lo stesso in ogni
modo di prestazione ([`quality_gate.py`](../../Research/Python/quality_gate.py)).

**Alternative scartate.**
- *Rilascio di serie più corto:* toglierebbe stabilità dentro le sibilanti irregolari.
- *Soglie di 10–20 dB e fattore 0,9:* metà del beneficio; le soglie 4–10 dB sono il punto in cui il
  lavoro sulle sibilanti comincia appena a calare (−0,05 dB).
