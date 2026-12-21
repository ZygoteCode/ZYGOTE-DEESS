# 0009 — S Leveler: un guadagno per sibilante al posto della soglia, spento di fabbrica

Data: 2026-12-21.

**Contesto.** Due delle lamentele più pesanti trovate nella ricerca ([`user_pain_points.md`](../research/user_pain_points.md))
sono il dilemma della soglia (o passa la S forte o si rovina quella debole) e la taratura da rifare a ogni
voce. Le misure su voci reali le confermano: con le stesse impostazioni la riduzione media va da 1,2 a
4 dB; dentro una voce le S ballano di circa 10 dB e dopo il de-esser ne restano circa 8.

**Decisione.** Uno stadio nuovo, [ZSLE](../architecture/sibilance_leveler.md), che non ha una soglia: l'utente
dice quanto forti vuole le S rispetto alla voce e ogni sibilante riceve **un** guadagno, in giù o in su.

- **Sostituisce** gli stadi a soglia mentre è acceso, non si somma: due decisioni sul livello della stessa S
  si contraddirebbero.
- **Spento di fabbrica**, anche nei 200 preset esistenti e nelle sessioni salvate. Da spento il motore è
  identico bit per bit a v0.2.0.
- Ha un **riferimento di voce suo**, la media della potenza. Quello dello stadio a soglia, una media in dB, è
  impreciso il doppio, ma cambiarlo avrebbe cambiato il suono di chi già usa il plugin.
- Il livello di una S si conosce solo alla fine: viene **previsto** da quanto sentito finora e dalla S
  tipica di quella voce.
- Con De-Whistle acceso il guadagno **sconta l'energia che i tagli portano via**. Il livellatore misura prima
  dei tagli: senza lo sconto le S finivano 1,2 dB sotto il livello chiesto.
- Una pagina **EASY** con due interruttori e tre manopole è la prima dell'interfaccia. I controlli senza
  effetto vengono attenuati.

**Misure.** Sulle voci di progetto, con le stesse impostazioni per tutte (12 frasi per voce): differenza dentro
una voce 9,7 → 5,7 dB (7,6 con la soglia); mediane delle voci sparse di 1,1 dB (dev. std) contro 3,5
nell'originale e 2,7 con la soglia; costo sulle altre consonanti pari a quello della soglia. Sulle voci di
prova: [`leveler_whistle.md`](../../Research/Reports/leveler_whistle.md).

**Alternative scartate.**
- *Soglia che si adatta alla voce:* avvicina le voci tra loro ma lascia la differenza tra una S e l'altra.
- *Rapporto infinito (limitatore di sibilanti):* uniforma solo quelle sopra la soglia e insegue ogni picco
  dentro la S, che è l'effetto "lisca" segnalato dagli utenti.
- *Media del livello invece del massimo:* il guadagno si muoverebbe per tutta la S.
- *Analisi dell'intera S prima di suonarla:* servirebbero 100–150 ms di latenza.
- *Accenderlo di fabbrica:* cambierebbe il suono delle sessioni esistenti.
