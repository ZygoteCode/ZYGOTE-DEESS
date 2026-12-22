# 0014 — Listen Ahead: lo S Leveler sente ogni S fino alla fine

Data: 2026-12-22.

**Contesto.** Lo S Leveler dà un guadagno per S, ma deve deciderlo mentre la S cresce: con pochi millisecondi di
lookahead predice il livello medio da quello che ha sentito (errore 3 dB dopo 10 ms, 1,9 dB dopo 30 ms) e confronta
con la voce sentita prima. Per questo nella stessa voce restavano circa 5 dB tra S forti e deboli. Nel lavoro di
post-produzione la latenza non conta: un fonico sente la S intera, e la vocale dopo, prima di decidere.

**Decisione.** Nuovo controllo *Listen Ahead* (`levelerLookahead`: Off, 300 ms), attivo con lo S Leveler acceso.
1. Le lane restano quelle di sempre. Dopo di esse un post-stadio ritarda l'uscita di $D$ campioni in più (la latenza
   totale è 300 ms) e applica il guadagno del Leveler con lo shelf di sempre.
2. Il Leveler tiene una linea del tempo di segmenti, uno per S, in campioni d'ingresso: inizio 3 ms prima dell'evento,
   fine 3 ms dopo l'ultimo passo con $P(\text{sibilante}) > 0{,}4$.
3. Il guadagno di un segmento è quello predetto mentre la S suona e quello **esatto** quando finisce: livello = media
   di potenza della banda alta sull'intera S. Fino a quando il segmento comincia a uscire si affina il riferimento
   della voce con i frame sonori sentiti **dopo** la S:
   $$P_\text{rif} = \frac{w\,P_\text{prima} + \sum_\text{dopo} P\,\Delta t}{w + T_\text{dopo}},\qquad w = 500\ \text{ms}$$
4. All'uscita: rampa lineare di 1,5 ms prima e 4 ms dopo il segmento, lisciatura di 1 ms, collegamento stereo come
   nel Leveler normale, i burst delle occlusive passano (gate dei transienti ritardato di $D$).
5. Alzare una S richiede certezza: un evento con $P$ media sotto 0,45–0,65 non viene mai alzato (/h/, respiri);
   le riduzioni restano intere.
6. Con De-Whistle acceso, ciò che i tagli tolgono a una S si sottrae al suo guadagno; le lane prendono 15 ms di
   lookahead, quanto serve a De-Whistle.

**Misure** (14 voci di addestramento, S Leveler + De-Whistle, contro lo stesso in 0.4.0):

| | 0.4.0 | Listen Ahead 300 ms |
|---|---|---|
| S forti e deboli nella stessa voce | 5,21 dB | 4,81 dB |
| Mediane delle 14 voci | 3,98 dB | 3,96 dB |
| S lunghe che fischiano | 16,4 % | 9,6 % |
| /t/ | −0,27 dB | −0,21 dB |
| /f th/ | −0,09 dB | −0,07 dB |
| Primi 10 ms | −1,27 dB | −1,41 dB |

**Alternative scartate.**
- *50, 100 e 200 ms:* migliorano l'uniformità nella voce, ma con meno contesto dopo la S le mediane delle voci si
  allontanano (4,1–4,6 dB contro 3,98): solo 300 ms migliora tutto.
- *Riferimento prima e dopo a pari peso:* il "dopo" (circa 100–200 ms di vocali) è rumoroso: uniformità 5,58 dB.
- *Livello del predittore invece della media esatta:* 5,1 contro 4,4 dB.
- *Certezza anche sulle riduzioni:* /h/ e /t/ meglio, ma le /z/ e le S brevi ridotte meno (uniformità 4,87 dB).
- *Congelare il guadagno quando la S comincia a uscire anche se non è finita:* peggio per le S più lunghe del ritardo;
  ora seguono la loro stima finché suonano.
