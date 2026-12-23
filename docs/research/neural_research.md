# Ricerca per il motore neurale (0.6.0)

Data: 2026-12-23. Ricerca mirata, non una rassegna sistematica. Per ogni voce: che cosa dice la fonte e che cosa se ne è
preso. La formulazione che ne deriva è in [`neural_formulation.md`](../mathematics/neural_formulation.md).

## 1. De-esser con reti neurali già in commercio o pubblicati

| Prodotto o lavoro | Che cosa dichiara | Limite dichiarato | Fonte |
|---|---|---|---|
| sonible smart:deess | rete che riconosce S, Z, Sh, Ch, T, P in tempo reale e ne trova inizio e fine senza soglia | "look ahead of approximately 70ms": non adatto dove serve latenza zero; una voce alla volta, da riascoltare a ogni cambio di voce; fatica sui mix | [sonible](https://www.sonible.com/smartdeess/) |
| Three-Body Future DS (giugno 2026) | rilevamento spettrale dei picchi; nessuna rete dichiarata | latenza non dichiarata | [Rekkerd](https://rekkerd.org/three-body-technology-future-ds-spectral-de-esser-plugin/) |
| Techivation AI-De-Esser, Antares Vocal De-Esser | regolazione assistita dei parametri | — | [KVR](https://www.kvraudio.com/news/techivation-releases-ai-de-esser-plugin-vst-au-and-aax-61774), [Antares](https://www.antarestech.com/blog/introducing-vocal-de-esser) |
| Un prototipo accademico con una rete convoluzionale | meno attenuazioni sbagliate dei plugin esistenti, giudizio favorevole di professionisti | riassunto secondario: autori e sede non verificati | [SciSpace](https://scispace.com/topics/de-essing-1t5ikt25) |

Spazio libero: nessuno dichiara una rete a **5 ms o a latenza zero**, né controlli classici che restano validi con la rete.

## 2. Che cosa sappiamo dalle misure sui rivali

[`onset_profile.py`](../../Research/Python/onset_profile.py), 122 sibilanti di voci di sviluppo, −3 dB di lavoro per tutti:
variazione sopra 3 kHz nei primi millisecondi.

| | −5…−2 ms | 0…2 | 4…6 | 8…10 | 20…30 | 40…60 | primi 10 ms |
|---|---|---|---|---|---|---|---|
| ZYGOTE DEESS 0.5.0 | −0,2 | −0,3 | −0,6 | −1,0 | −2,1 | −2,7 | −0,73 |
| ZYGOTE DEESS 0.5.0, 15 ms | −0,2 | −0,7 | −1,0 | −1,3 | −2,1 | −2,5 | −1,09 |
| FabFilter Pro-DS (15 ms) | −0,7 | −1,3 | −1,7 | −2,0 | −2,7 | −3,1 | −1,71 |
| oeksound soothe2 (43 ms) | −1,0 | −1,3 | −1,6 | −1,8 | −2,7 | −3,0 | −1,71 |
| Accusonus ERA 6 (43 ms) | −1,1 | −1,8 | −2,3 | −2,5 | −3,7 | −3,8 | −2,34 |

I migliori cominciano 5 ms prima della S e tengono un guadagno quasi costante; ZYGOTE sale per 30 ms, perché aspetta di essere
sicuro e segue il livello, che nella S cresce di 10 dB. La forma ideale è quella di chi lavora a mano: **un guadagno per S, dal primo
campione**. Per averla con 5 ms bisogna sapere subito che è una S e quanto sarà forte: è una previsione, quindi un lavoro per
una rete.

## 3. Reti piccole e causali

- GTCRN e LiSenNet, reti per la pulizia della voce in tempo reale, stanno in 33 e 56 milioni di moltiplicazioni al secondo
  ([LiSenNet, arXiv 2409.13285](https://arxiv.org/pdf/2409.13285); confronto in lavori successivi). Preso: l'ordine di grandezza. La rete
  dal vivo di ZNSE ne fa circa 123 milioni con un passo di **1 ms** invece di 16.
- Prevedere il fotogramma successivo toglie un passo di latenza
  ([arXiv 2409.10358](https://arxiv.org/pdf/2409.10358), [arXiv 2204.09911](https://arxiv.org/pdf/2204.09911)). Preso: i ritardi $k=-1$ e $-2$ per
  Zero Latency.
- Un modello per molte latenze: lookahead scelto all'uso ([arXiv 2606.25621](https://arxiv.org/pdf/2606.25621),
  [arXiv 2606.19688](https://arxiv.org/pdf/2606.19688)). Preso: una sola rete, uno strato finale per ritardo.
- Nel riconoscimento dei foni spostare la finestra di 50 ms verso il passato non peggiora il risultato su TIMIT
  ([arXiv 1606.09163](https://arxiv.org/pdf/1606.09163)): i foni si riconoscono anche dal contesto che li precede.
- Memorie lineari fisse (HiPPO, [arXiv 2008.07669](https://arxiv.org/pdf/2008.07669)): considerate per evitare la ricorrenza; scartate a favore delle
  convoluzioni dilatate, che si addestrano in parallelo e imparano la propria memoria.

- **Due velocità.** Una parte lenta che ascolta il contesto e regola una parte veloce costa molto meno a pari memoria: una rete lenta che
  modula una veloce a bassissima latenza ([arXiv 2411.02019](https://arxiv.org/abs/2411.02019)), metà dei passi con un operatore adattivo
  ([arXiv 2606.12328](https://arxiv.org/abs/2606.12328)). Preso: dalla memoria di 14 ms in su la rete va a un passo ogni 4 ms e regola quella veloce con
  una scala e una somma per canale e per millisecondo.
- **Pesi condivisi tra bande.** Le reti piccole per parole chiave che trattano la frequenza come un'immagine riconoscono lo stesso disegno a
  frequenze diverse ([arXiv 2106.04140](https://arxiv.org/abs/2106.04140)). Preso: un piccolo rivelatore davanti alla rete, uguale per tutte le 22 bande.
- **Inizi etichettati male.** Per note, cambi di voce e battute i lavori migliori tollerano o spostano le etichette vicine all'inizio
  ([arXiv 2010.01815](https://arxiv.org/abs/2010.01815), [arXiv 2205.07086](https://arxiv.org/abs/2205.07086), [arXiv 2407.21658](https://arxiv.org/abs/2407.21658)). Qui
  si è preferito togliere l'errore alla fonte: [`sharpen_labels.py`](../../Research/Python/sharpen_labels.py) rimette ogni inizio e ogni fine dove il rumore
  comincia e finisce davvero, e una S si conta da 4 ms prima, così il dubbio sull'istante cade fuori.

## 4. Previsioni come distribuzioni

- Il punteggio CRPS è l'integrale su tutte le soglie dell'errore quadratico della probabilità di superarle; nella versione pesata per
  soglia ha una forma chiusa per la logistica ([Wessel et al. 2025, arXiv 2407.15900](https://arxiv.org/html/2407.15900v4), appendice B.1.2, che la attribuisce ad Allen et al.
  2021). Preso: l'idea di essere giusti per ogni soglia; qui l'errore è sulla riduzione in dB, non sulla probabilità.
- La derivata seconda del prezzo di un'opzione rispetto allo strike è la densità del prezzo futuro (Breeden e Litzenberger 1978, *J. Business* 51;
  esposizione in [arXiv 1305.5963](https://arxiv.org/pdf/1305.5963)). Preso: la proposizione 4.
- **Tarare la probabilità**: una rete addestrata su scene costruite apposta dà probabilità giuste nell'ordine ma non nel valore. Una retta sul
  logit, adattata su voci ordinarie (Platt 1999), le corregge. Preso: una retta per ogni ritardo, scritta nei pesi all'esportazione.
- La forma chiusa $s\ln(1+e^{(\mu-T)/s})$ non compariva nelle fonti trovate: è dimostrata nel documento e controllata con un integrale numerico
  nei test.

## 5. Addestrare in fretta

- **airbench** (Jordan, [arXiv 2404.00498](https://arxiv.org/abs/2404.00498), [codice](https://github.com/KellerJordan/cifar10-airbench)): 94 % su CIFAR-10 in 2,6 s di A100, con il caricatore dei dati
  sulla scheda video. Preso: niente dati fuori dalla scheda.
- **Muon** ([Jordan 2024](https://kellerjordan.github.io/posts/muon/)): il passo di ogni matrice interna è reso quasi ortogonale; record di CIFAR-10 da 3,3 a 2,6 s, NanoGPT
  1,35 volte più veloce. Preso: per le matrici interne, AdamW per il resto, come indica l'autore. Controllato: coseno 0,985 con la
  matrice ortogonale esatta.
- **Tasso di apprendimento dritto a zero**: con un tempo fissato conviene farlo scendere in linea retta fino a zero
  ([arXiv 1905.04753](https://arxiv.org/abs/1905.04753); per modelli grandi [arXiv 2502.15938](https://arxiv.org/abs/2502.15938)). Preso al posto del coseno.
- **Media dei pesi**: la lunghezza della media conta e i pesi con lunghezza fissata si addestrano meglio
  ([arXiv 2312.02696](https://arxiv.org/abs/2312.02696)). Preso: media sull'ultimo decimo, righe di norma fissa; in più le statistiche delle
  normalizzazioni si rimisurano per i pesi mediati prima di ogni giudizio.
- **Distillazione con informazione privilegiata** (Lopez-Paz et al. 2016, [arXiv 1511.03643](https://arxiv.org/abs/1511.03643)): un insegnante che vede più dello
  studente gli passa ciò che sa. Preso: la rete Studio sente il futuro e insegna a quella dal vivo.

## 6. Anticipo articolatorio

Uno studio con segmenti troncati ([Lulaci et al. 2024](https://www.frontiersin.org/journals/psychology/articles/10.3389/fpsyg.2024.1446240/full)) mostra che da 15 ms di /s/ gli ascoltatori prevedono già la
vocale seguente. La direzione che serve qui (dalla vocale alla S che arriva) non è stata trovata: quanto si può anticipare lo dicono le
misure della rete, non la letteratura.
