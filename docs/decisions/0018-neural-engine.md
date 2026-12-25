# 0018 — Motore Neural: la rete dice che cosa sa, il DSP decide

Data: 2026-12-23, completata il 2026-12-25 con le reti definitive. Stato: nella 0.6.0. **Motore di serie: Classic** (punto 21).

**Contesto.** Nella 0.5.0 l'unica misura in cui quasi tutti i rivali facevano meglio era la riduzione nei primi 10 ms delle
sibilanti. La forma del guadagno ([`neural_research.md` §2](../research/neural_research.md)) dice perché: ZYGOTE aspetta di essere
sicuro e segue il livello, quindi sale per 30 ms. Con più lookahead migliora poco (0013). Serve prevedere, dal primo
millisecondo, *che* arriva una sibilante e *quanto* sarà forte.

**Decisione.**
1. **Nuovo controllo Engine**: *Classic* è il motore 0.5.0, bit per bit; *Neural* usa la rete dal vivo a qualunque latenza; *Studio* usa per tutto il
   de-esser la rete che sente ogni sibilante fino alla fine. Sessioni e preset senza questo parametro si aprono con Classic: nessun progetto
   esistente cambia suono.
2. **La rete non dà un guadagno.** Dà la probabilità che suoni una sibilante e la distribuzione logistica del livello dell'intera
   sibilante. La riduzione è il valore atteso della curva dell'utente, in forma chiusa
   ([`neural_formulation.md` §4](../mathematics/neural_formulation.md)). Soglia, ratio, knee, range, guardia e modalità restano quelli.
3. **Una rete dal vivo per ogni latenza**: 13 strati finali, da −2 a 28 ms. La latenza dichiarata non cambia; tutto il lookahead meno la
   rampa diventa certezza.
4. **Una rete Studio**: sente quasi 160 ms dopo l'istante di cui parla, mette inizio e fine di ogni S al millisecondo. Serve al motore Studio (circa
   170 ms di latenza, la stessa qualunque siano Lookahead e Attack, compensati dalla DAW) e a Listen Ahead; insegna alla rete dal vivo. Con Zero Latency e
   Low Latency il motore Studio usa la rete dal vivo: quei modi mantengono la promessa.
5. **Sotto altri suoni** la rete stima quale quota di ogni banda è della sibilante: la banda perde solo ciò che spetta alla sibilante
   (`sharedReduction`).
6. **Il gate degli scoppi di Classic non si applica** in Neural: toglierebbe riduzione all'inizio di ogni S. La rete distingue da sola quasi
   sempre; Transient Protection aggiunge un dubbio dopo gli attacchi secchi dal silenzio (`AttackDetector`), scelto sull'audio (`neural_tune.py`).
7. **Riferimento di voce**: media di potenza di un secondo invece della media in dB. Con le reti di prova il livello atteso si allargava anche attorno alla S solita di
   quella voce, quanto la rete era incerta; le reti vere sbagliano di 1,9–2,7 dB invece di 3–4, e allargarle peggiorava tutto: regola tolta.
8. **Il livello della voce resta dopo una pausa.** Prima, dopo tre secondi di silenzio, il riferimento tornava alla media in dB, più bassa di 1,5 dB: la prima
   S dopo la pausa perdeva quasi un dB di troppo.
9. **La probabilità è tarata**: una retta per ritardo sul logit, adattata su voci ordinarie, entra nei pesi all'esportazione.
10. **De-Whistle taglia solo dove la rete sente una sibilante**: prima apriva i tagli anche sui picchi di /f/ e /t/.
11. **Il rilascio finisce con la S**: quando la rete dice che è finita resta solo la rampa; Hold conta solo oltre i 5 ms di serie.
12. **S Leveler**: alza una S solo quanto è sicuro del suo livello; il dubbio pesa verso il basso, perché una S alzata per errore è
   peggio di una non alzata.
13. **La rete Studio insegna solo dove mancano le etichette e solo ciò di cui è certa**, con la probabilità già tarata. Prima parlava anche
   sopra le etichette e scriveva come sibilante ogni soffio di 15 ms: la rete dal vivo di prova peggiorava su /t/ e primi 10 ms
   ([`neural_formulation.md` §7](../mathematics/neural_formulation.md)).
14. **Le reti sentono a ogni frequenza di campionamento ciò che sentivano a 48 kHz**: un peso per banda, in forma chiusa, toglie la
   strettoia dei filtri vicino a metà frequenza. Prima a 192 kHz toglievano 0,4 dB in più
   ([`neural_formulation.md` §2](../mathematics/neural_formulation.md)). Classic resta com'era, al bit.
15. **Il ronzio di una pausa non diventa la voce.** Un suono conta per il livello della voce se spicca dalla stanza o se le è vicino. Prima, dopo 15 s
   di pausa strumentale, la prima S della strofa perdeva più di 5 dB invece di 2 (con S Leveler più di 10 invece di 3), e la rete sentiva una voce fino a 40 dB
   più debole del vero. Vale solo con Neural e Studio: Classic resta com'era, al bit
   ([`neural_formulation.md` §2](../mathematics/neural_formulation.md)). Il materiale di addestramento è stato estratto di nuovo.
16. **Il 6 % delle scene di addestramento passa da un gate e un altro 6 % ha una pausa tagliata a mano** fino all'inizio di un suono qualsiasi: dopo il nulla una S
   comincia di colpo come una /t/, e le reti di prova, che non ne avevano mai sentite, la lasciavano quasi intatta
   ([`neural_formulation.md` §7](../mathematics/neural_formulation.md)). Con il doppio di queste scene le S tagliate si riconoscono un po' meglio, ma dopo un taglio la rete
   Studio scambia per S il doppio delle /t/.
17. **Una S appena cominciata parte 2 dB sopra il livello solito della voce**: finché è un po' in dubbio ne arriva solo una quota. Il margine si sceglie S per S: la sola
   media dei primi 10 ms ne vorrebbe di più, e schiaccerebbe l'inizio delle S deboli ([`neural_formulation.md` §4.1](../mathematics/neural_formulation.md)).
18. **Il giudice misura il livello di una S quando il motore ne parla**, non quando la S suona: con Studio tra i due passa un sesto di secondo, e dopo una pausa la
   voce può essere rientrata. Prima scarto di 12,8 dB rms sul motore vero nelle registrazioni corte, ora di 0,01.
19. **Due prudenze.** Per togliere, spegnere altro costa 11 volte più che lasciare un po' di S ($e^{-2{,}4}$); per sapere *dove* suona una S (eventi, De-Whistle, S Leveler)
   2,2 volte ($e^{-0{,}8}$). Con una prudenza sola un attimo di dubbio spezzava la S in due eventi.
20. **La soglia vuol dire lo stesso con ogni motore**: il riferimento di Neural e Studio è spostato di 9,2 e 10,5 dB, e con le impostazioni di serie le sibilanti perdono quanto con
   Classic sulle voci di taratura.
21. **Classic resta il motore di serie.** La regola era: Neural di serie solo se nessuna misura peggiora. Sulle voci di prova 55 misure migliorano e 5 peggiorano
   ([`neural_formulation.md` §9](../mathematics/neural_formulation.md)): con le impostazioni di serie nessuna, ma a latenza zero la /t/ passa da −0,034 a −0,059 dB. In più il costo di calcolo non è
   stato misurato e nessuno ha ancora ascoltato. Neural e Studio si scelgono con Engine o con dieci preset.
22. **Il punteggio dei controlli guarda l'inizio di ogni S contro il resto della stessa S**, non la media dei primi 10 ms: quella media premiava una rete più rozza, che toglieva di più dappertutto.

**Realizzazione.** Tutto in C++ dentro il plugin, SSE2, nessuna libreria, nessuna rete, nessuna allocazione durante l'ascolto. I pesi
sono due file di numeri a 16 bit. Un test confronta l'uscita con quella dell'addestramento; [`neural_same.py`](../../Research/Python/neural_same.py) confronta plugin e
PyTorch su 200 registrazioni vere, a ogni millisecondo e per ogni ritardo (differenza massima 0,00003), e le decisioni del motore con le regole del giudice.

**Alternative scartate.**
- *Rete che emette il guadagno*: toglierebbe senso ai controlli e andrebbe riaddestrata per ogni impostazione.
- *Rete ricorrente (GRU)*: addestramento sequenziale, molto più lento sulla stessa scheda.
- *Filtraggio neurale del suono*: latenza della finestra, artefatti e molto più calcolo; qui il suono passa ancora solo nei filtri di
  sempre.
- *Dubbio dalla sola durata*: a pari attacco secco, dopo 40 ms di rumore è una S nel 31 % dei casi: arriva troppo tardi per bastare.
- *Livello misurato durante la S al posto di quello previsto*: più uniforme (−0,2 dB) ma toglie agli attacchi e agli scoppi.
- *Guadagno ad anello chiuso su tutta la S* (il resto della sibilante compensa ciò che l'inizio ha sbagliato): in simulazione −0,16 dB di
  disuniformità; sull'audio vero, a pari lavoro, −0,11…−0,13 dB ma primi 10 ms peggiori di 0,15 dB. I primi 10 ms contano di più.
- *Memoria del livello solito da 1500 ms invece di 600*: guadagno previsto 0,09 dB, sull'audio nessuno.
- *Più lookahead di serie*: sonible dichiara circa 70 ms; il vincolo di questo progetto è la latenza minima.
