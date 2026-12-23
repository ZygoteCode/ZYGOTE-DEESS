# 0018 — Motore Neural: la rete dice che cosa sa, il DSP decide

Data: 2026-12-23. Stato: struttura decisa e collaudata; pesi definitivi da addestrare.

**Contesto.** Nella 0.5.0 l'unica misura in cui quasi tutti i rivali facevano meglio era la riduzione nei primi 10 ms delle
sibilanti. La forma del guadagno ([`neural_research.md` §2](../research/neural_research.md)) dice perché: ZYGOTE aspetta di essere
sicuro e segue il livello, quindi sale per 30 ms. Con più lookahead migliora poco (0013). Serve prevedere, dal primo
millisecondo, *che* arriva una sibilante e *quanto* sarà forte.

**Decisione.**
1. **Nuovo controllo Engine**: *Classic* è il motore 0.5.0, bit per bit; *Neural* usa le reti ZNSE. Sessioni e preset senza questo
   parametro si aprono con Classic: nessun progetto esistente cambia suono.
2. **La rete non dà un guadagno.** Dà la probabilità che suoni una sibilante e la distribuzione logistica del livello dell'intera
   sibilante. La riduzione è il valore atteso della curva dell'utente, in forma chiusa
   ([`neural_formulation.md` §4](../mathematics/neural_formulation.md)). Soglia, ratio, knee, range, guardia e modalità restano quelli.
3. **Una rete dal vivo per ogni latenza**: 13 strati finali, da −2 a 28 ms. La latenza dichiarata non cambia; tutto il lookahead meno la
   rampa diventa certezza.
4. **Una rete Studio** per Listen Ahead: sente 158 ms dopo l'istante di cui parla, mette inizio e fine di ogni S al millisecondo; il
   livello è poi misurato, non previsto. Insegna alla rete dal vivo.
5. **Sotto altri suoni** la rete stima quale quota di ogni banda è della sibilante: la banda perde solo ciò che spetta alla sibilante
   (`sharedReduction`).
6. **Il gate degli scoppi non si applica** in Neural: uno scoppio ha già una probabilità bassa, e l'inizio di una S perderebbe la
   riduzione due volte.
7. **S Leveler**: alza una S solo quanto è sicuro del suo livello; il dubbio pesa verso il basso, perché una S alzata per errore è
   peggio di una non alzata.

**Realizzazione.** Tutto in C++ dentro il plugin, SSE2, nessuna libreria, nessuna rete, nessuna allocazione durante l'ascolto. I pesi
sono due file di numeri a 16 bit. Un test confronta l'uscita con quella dell'addestramento.

**Alternative scartate.**
- *Rete che emette il guadagno*: toglierebbe senso ai controlli e andrebbe riaddestrata per ogni impostazione.
- *Rete ricorrente (GRU)*: addestramento sequenziale, molto più lento sulla stessa scheda.
- *Filtraggio neurale del suono*: latenza della finestra, artefatti e molto più calcolo; qui il suono passa ancora solo nei filtri di
  sempre.
- *Più lookahead di serie*: sonible dichiara circa 70 ms; il vincolo di questo progetto è la latenza minima.
