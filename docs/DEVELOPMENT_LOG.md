# Diario di sviluppo

## 2026-12-20 · M0–M3 · Ambiente, ricerca

**Richiesta del proprietario:** progetto separato da ZYGOTE COMP, con queste regole:
- stile grafico uguale a ZYGOTE COMP;
- ricerca con agenti in parallelo;
- README in inglese;
- commit e push di ogni blocco;
- a ogni aggiornamento importante una release completa (non pre-release) con changelog in inglese
  e VST3.

**Ambiente:**
- Toolchain: MSVC di VS 2026, CMake e Ninja di VS, JUCE 9.0.7, Catch2 3.16.1, tutti copiati da
  ZYGOTE COMP in `External/`.
- Python 3.11 con NumPy 2.4.6, SciPy 1.17.1, Matplotlib 3.11.2, in un `.venv` creato con uv.
- Codici del plugin Zygt/ZgDe: ZgDs era già usato da ZYGOTE DISTORT.

**Ricerca:**
- **Agenti:** 5 in parallelo, su concorrenti principali, concorrenti secondari e catene modulari,
  fonetica, metodi DSP, lamentele dei fonici.
- **Sintesi:** un report di circa 15.000 parole con 215 fonti.
- **Documenti richiesti dalla specifica:** competitive analysis, letteratura, lamentele, analisi
  fonetica.

**Esiti che hanno guidato il progetto:**
- **Soglia:** relativa o adattiva, è la norma tra i concorrenti.
- **Lamentele principali:** lisca, dilemma della soglia, voce spenta.
- **Intensità contro picco:** le sibilanti si distinguono dalle fricative non sibilanti per
  intensità (circa −10 contro −17/−18 dB rispetto alla vocale) e per un picco definito, non per la
  posizione del picco.
- **Indice di sibilanza** (Koenig et al. 2013).
- **Metriche:** STOI ed ESTOI sono ciechi sopra 4,5 kHz; PESQ è stato ritirato.
- **Latenza:** HPSS non è causale, quindi la latenza zero richiede un percorso IIR.

## 2026-12-20 · M4–M14 · Motore ZYDA e plugin

**Implementazione** (dettagli in `docs/architecture/*`, `docs/mathematics/dsp_formulation.md`):
- banco di filtri e descrittori;
- ZSCE: regole più modello logistico;
- ZTPE, ZCFM, ZIG (in forma chiusa), ZDCE (regioni /s/ e /sh/, soglia relativa, stage 2);
- ZLPE (rampa più ritardo, Auto);
- ZSSE/ZRPE: tagli dinamici IIR e motore STFT con mappa armonica;
- ZSCI: stereo, side-chain, ascolti, profilo, telemetria;
- un solo registro dei parametri (52 più bypass);
- plugin JUCE con l'interfaccia di COMP: timeline, frequenza, analisi, 6 pagine;
- strumenti offline: render, perf, snapshot dell'interfaccia.

**Errori trovati e corretti** (in ordine, ognuno misurato):
1. **Banco di filtri del 2° ordine:** un seno puro a 6,3 kHz dava flatness 0,26 e indice di
   sibilanza 22 dB; i fianchi a 6 dB/ott spalmavano l'energia. Passato al 4° ordine (due SVF in
   cascata, −3 dB ai bordi di terzo d'ottava).
2. **Zero-crossing rate:** con la media esponenziale degli attraversamenti oscillava del ±12 % su un
   seno a 1 kHz. Ora si contano gli attraversamenti per intervallo di controllo, mediati su 4 ms.
3. **Soglie delle regole dalla letteratura:** non si trasferiscono alla misura a terzi d'ottava. Le
   sibilanti sintetiche avevano indice ~16 dB contro i 20–45 dB di Koenig, misurati su FFT, e le
   regole le chiamavano non sibilanti. Le due soglie sono ora calibrate sui dati.
4. **Test di comportamento:** usava una /s/ a risonanza larga (2° ordine, troppa energia sotto
   3 kHz) che il classificatore chiama giustamente "piatta". Sostituita con una /s/ compatta.
5. **Etichettatore semi-automatico PTDB-TUG:**
   - il laringografo ha solo ~10 dB tra rumore e sonorità, quindi "massimo − 30 dB" marcava tutto
     come sonoro;
   - sfarfalla dentro le fricative, spezzando le sibilanti in frammenti.

   Ora la soglia è relativa al pavimento del laringografo, la sonorità passa per un filtro mediano
   e i frammenti si uniscono.
6. **Test di latenza dell'host:** `runDispatchLoopUntil` non esiste senza modal loops; la
   sincronizzazione della latenza è ora un metodo pubblico chiamato dal timer.

**Revisione del codice contro le formule.** L'agente che ha scritto la documentazione matematica a
partire dal codice ha trovato difetti reali. Sono stati tutti misurati, poi corretti:

7. **Lookahead:** vedeva in avanti solo la lunghezza della rampa (1 ms) invece del lookahead. In
   più la confidenza dell'evento, che cresce con la durata, non veniva riportata all'onset: con 5 ms
   di lookahead l'onset riceveva circa un terzo della riduzione. Ora la richiesta è divisa in livello
   e confidenza, e la confidenza raggiunta nei successivi L − A campioni vale dal primo campione
   dell'evento. Un nuovo test verifica la riduzione piena all'onset.
8. **Split-band:** $y = x - (1-g)\,\mathrm{HP}_4(x)$ esaltava la zona del taglio (+2,6 dB per una
   richiesta di −6 dB), perché HP4 è sfasato di 180° al taglio. Lo stesso errore era nella baseline
   classica del benchmark, che infatti "aumentava" le sibilanti. Ora c'è uno scaffale alto TPT
   monotono nel plugin e un crossover Linkwitz-Riley nella baseline; un test verifica che non ci
   sia esaltazione.
9. **Parametri riapplicati a ogni blocco:** azzeravano il fattore d'attacco adattivo, quindi senza
   lookahead l'uscita dipendeva dalla dimensione del blocco, e ricalcolavano la rampa Auto anche
   durante un evento. Ora si riapplicano solo quando qualcosa cambia.
10. **Altri difetti:**
    - limiti invertiti nel `clamp` dello split con intervalli stretti (comportamento indefinito);
    - stadio 2 fuori dalla guardia;
    - severità misurata su una grandezza diversa da quella del profilo;
    - eventi contati due volte nel profilo in stereo;
    - maschere STFT "larghe" non piatte;
    - ascolti non allineati all'uscita;
    - rampa Auto che occupava tutto il lookahead e annullava l'anticipazione: ora è limitata a L/2.
11. **CPU:** il coefficiente di release veniva ricalcolato con un'esponenziale per campione in 12
    modellatori; ora si calcola al passo di controllo, e i modellatori opzionali (stadio 2, banda
    larga, monitor) girano solo se servono.

**Benchmark.** Con la guardia attiva ZYDA non raggiunge 6 dB di riduzione media sulle voci
ordinarie: la riduzione satura al livello naturale, per progetto. Il confronto a parità di lavoro
usa quindi 3 dB, il limite oltre il quale le fonti riportano la lisca.

**Risultati:** sono nei report di `Research/Reports/` (classificatore, parlato reale, elaborazione,
CPU), in `docs/presets/` e in `README.md`.

## 2026-12-21 · v0.2.0 · Voci reali

**Richiesta del proprietario:** migliorare il classificatore con parlato reale usando PTDB-TUG, già sul
disco, e scaricando solo il dizionario CMUdict (3,6 MB). CMU ARCTIC, proposto prima, è a 16 kHz: non
contiene la parte alta delle sibilanti.

**Etichette.** I testi delle frasi c'erano, i tempi dei foni no. Allineatore scritto in NumPy e
addestrato sul dataset stesso. Il primo giro sembrava buono, ma i controlli hanno trovato tre errori:
1. **Pause:** i modelli di /h v dh/ si mangiavano le pause (durate oltre 600 ms), perché il livello
   iniziale del silenzio era sbagliato di 17 dB in banda alta. Ora parte dal rumore misurato di ogni
   parlante.
2. **Respiri:** finivano nelle /h/. Ora hanno un modello proprio.
3. **Inizio dei rumori:** era 20–35 ms in anticipo; lo mostravano sia il laringografo sia gli
   spettrogrammi. Ora i limiti si ritoccano sul livello della banda alta.

**Diagnosi rovesciata.** Il controllo di v0.1.0, con etichette deboli, diceva "troppi falsi allarmi".
Con etichette vere il difetto era l'opposto: il 45 % degli istanti di sibilante non veniva visto. Sul
canto, invece, le vocali forti e brillanti facevano scattare il rilevatore 15,7 volte al minuto.

**Difetti del motore, invisibili sul sintetico** ([decisione 0008](decisions/0008-region-energy-and-event-duration.md)):
- riduzione divisa male tra le due regioni, perché seguiva il picco;
- conferma dell'evento troppo lenta per sibilanti di 80–90 ms;
- protezione armonica che risparmiava i fischi delle /s/ in High Quality e Ultra.

**Preset.** Tarati prima su sorgenti sintetiche, con alcune soglie finite a fondo scala. Ora si tarano
su voci reali, contando ogni sibilante allo stesso modo invece che per energia, e si verificano su voci
mai usate: 185 su 200 a bersaglio, scarto mediano 0,1 dB.

**Controllo a occhio sul canto con testo.** Cinque brani di vocadito, senza etichette: la riduzione
parte sui rumori visibili nello spettrogramma e non sulle vocali. È un controllo qualitativo, non una
validazione.

**Regola per il futuro.** Il corpus sintetico resta utile per la verità esatta, ma ogni scelta che
dipende dalla forma o dalla durata delle sibilanti va misurata sulle voci reali.

## 2026-12-21 · v0.3.0 · Livellare ogni S, togliere i fischi

**Richiesta del proprietario:** le due migliorie più utili trovate misurando i margini di v0.2.0, senza la
minima regressione e con un interruttore ciascuna. Più una pagina semplice con tre controlli.

**Prima la rete, poi il lavoro.** Il renderer di v0.2.0 è stato messo da parte e `regression_check.py` scritto
prima di toccare il motore: 623 casi, identici bit per bit, rilanciati dopo ogni modifica. Prima della
release sono diventati 903, con ogni controllo ai due estremi e 60 combinazioni a caso.

**Che cosa hanno insegnato le misure.**
- *Il riferimento conta più del guadagno.* La media in dB della voce oscilla di 5 dB attorno alle vocali vicine,
  la media della potenza di 2,6–2,9. Con la prima nessun livellatore può funzionare.
- *Una S che fischia sembra una vocale.* Il rilevatore di periodicità la trova sonora e il taglio si apriva e
  si richiudeva. L'ha scoperto un test con un fischio che scivola; con un fischio fermo sembrava tutto a
  posto. Ora si guarda anche la banda bassa: una voce ha un corpo.
- *Due stadi giusti possono sbagliare insieme.* Il livellatore misurava la S con il fischio dentro, poi il
  fischio veniva tolto: 1,2 dB sotto il livello chiesto. Ora il guadagno sconta l'energia dei tagli.
- *La STFT proteggeva i fischi.* Per la mappa armonica un picco stretto e stabile è voce: i tagli vanno dopo.

**Interfaccia.** Diciannove controlli non hanno effetto con il livellatore acceso: l'elenco è stato misurato, non
dedotto, e un test lo tiene vero. L'editor li attenua e il suggerimento spiega perché.

**Validazione.** Una sola volta, a motore chiuso, su voci e cantanti mai usati
([`leveler_whistle.md`](../Research/Reports/leveler_whistle.md)): differenza tra S forti e deboli 10,6 → 5,8 dB
(8,1 con la soglia), mediane delle voci entro 1,8 dB invece di 7,8, S che fischiano dal 42 al 15 %.

**Non fatto.** Nessun ascolto. Le S cantate restano sintetiche: il canto reale disponibile è di sole vocali.

## 2026-12-22 · v0.4.0 · Contro i rivali, misura per misura

**Richiesta del proprietario:** migliorare tutto senza peggiorare nulla: affricate, uniformità dello S Leveler,
fischi, attacchi senza lookahead, bus e master, compressore, riverbero, voci doppie e cori, CPU, e un confronto
vero con i de-esser in commercio.

**Prima gli strumenti.**
- Un host VST3 offline (`zygote_host`) fa girare qualunque plugin su un file: FabFilter Pro-DS, iZotope RX 12
  De-ess e Nectar 4, oeksound soothe2, Accusonus ERA 6, IK De Esser, TDR Nova e Airwindows DeEss (questi due
  scaricati con il permesso del proprietario). sonible smart:deess non elabora fuori dal suo host (licenza),
  le shell Waves cercano WMIC.exe e non si caricano.
- Un profilatore a campionamento (`zygote_profile`) dice riga per riga dove va il tempo.
- Un controllo per misure (`quality_gate.py`): da quando il suono cambia di proposito, i bit non bastano più.

**CPU, identica bit per bit.** Le finestre scorrevoli facevano tre o quattro divisioni intere a campione, 36
volte per campione stereo; il banco di filtri e lo YIN lavoravano una banda e un ritardo alla volta. Con indici
per confronto, SSE2 e somme indipendenti (ognuna nello stesso ordine) il motore è 1,2 volte più veloce e i 935
casi del confronto con v0.3.0 sono identici. Poi un rilascio che arriva a zero esatto (sotto 1e-6 dB) toglie gli
`exp` inutili: 1,3–1,4 volte in tutto.

**Cosa ha insegnato il confronto con i rivali.** Su voci di sviluppo, a parità di lavoro, ZYGOTE DEESS era già il
migliore sulle /t/ e sulle sibilanti spinte verso la lisca, ma il più lento nei primi 10 ms e il più caro sulle
vocali. Due correzioni, misurate e accettate dal controllo:
- il rilascio diventa fino a trenta volte più rapido quando l'audio in uscita è già nella vocale
  ([0011](decisions/0011-release-into-vowels.md)): vocali −0,23 → −0,09 dB, /t/ −0,35 → −0,19;
- le prove nette non aspettano la rampa di durata ([0012](decisions/0012-clear-evidence.md)): primi 10 ms
  −0,54 → −0,64 dB, −1,04 → −1,27 con lo S Leveler.

**Cosa non è entrato, e perché.**
- *Affricate:* la frizione di /ch j/ è già presa all'88 % e al 77 %; manca lo scoppio iniziale, che è
  acusticamente una /t/. Ogni regola che lo recupera colpisce le /t/ il doppio delle volte.
- *Uniformità dello S Leveler:* il riferimento di voce è già al limite di ciò che si sa senza vedere il futuro
  (2,55 dB contro 2,52 del migliore trovato). Togliere lo sbilanciamento di +0,7 dB ha peggiorato l'uniformità
  (le S deboli toccano il tetto di Lift). Scendere davvero richiede 0,3–0,5 s di latenza.
- *Fischi:* memoria per voce, gamma più ampia, media più corta, tre tagli, /z/ sonore: ognuna non guadagnava o
  costava qualcosa altrove (/h/, uniformità, fischi senza lookahead). La leva vera resta il lookahead a 10 ms.
- *Musica nell'addestramento:* con la batteria il rilevatore scambia per sibilanza la batteria da sola il 2 %
  del tempo invece del 10 %, ma nel mix lavora la metà sulle S del cantante e peggiora sulle /t/. Con i mix
  etichettati dalle tracce trova il 72 % delle S cantate invece del 41 %, ma i falsi su piatti e strumenti
  quadruplicano. Rimasto in sviluppo.

**Verifiche su materiale vero.** Su 94 canzoni le riduzioni sbagliate nel mix sono rare (0,05 % del tempo di
serie). Un compressore vero alza le S di 5,5 dB rispetto alle vocali: il de-esser va messo dopo. Sui cori il
rilevamento è prudente, perché la S di un cantante cade sulla vocale di un altro.

**Validazione finale** (una volta, a progetto chiuso, voci e cantanti di prova). Il controllo per misure con 6
frasi per voce dava 22 misure migliori e 4 peggiori, tutte di uniformità della modalità a soglia (+0,1–0,3 dB su
6 voci). Rifatto con 12 frasi: 27 migliori, 72 uguali, nessuna peggiore; anche la validazione dello S Leveler,
con 25 frasi, dà per la stessa modalità 8,1 → 8,0 dB. Le quattro righe erano rumore di una misura su 6 voci e 6
frasi: pubblicato il report con 12 frasi, scritto qui anche l'altro.

**CPU, come si confrontano due versioni.** La tabella per blocco di `zygote_perf`, rifatta tre volte, dava High
Quality e Ultra il 35–48 % sopra quella pubblicata con 0.3.0, mentre Zero Latency e Low Latency erano il 13–20 %
sotto. Nessuna modifica di 0.4.0 tocca il percorso STFT, e la corsa di 0.3.0 non era coerente con sé stessa
(Balanced a 96 kHz costava come a 48 kHz, Zero Latency 1,5 volte). Anche le coppie alternate a tempo di orologio
oscillavano di 2–5 volte tra una corsa e l'altra, con la macchina condivisa. Misurando il tempo CPU del processo
(kernel + utente, che non conta le attese per altri programmi), minimo di sette coppie alternate, le oscillazioni
scendono sotto il 10 % e 0.4.0 risulta più veloce in ogni modo e frequenza: 1,08–1,41 volte nel caso peggiore,
1,37 sul parlato con le impostazioni predefinite. Da ora il confronto CPU tra versioni si fa così (`perf.md`).

## 2026-12-22 · v0.5.0 · Sentire la S fino in fondo

**Richiesta del proprietario:** che dopo questa versione non manchi più nulla: ogni funzione, latenza minima, tutta la
concorrenza battuta.

**Attacchi.** Una traccia della confidenza e della richiesta sui primi 40 ms di 190 sibilanti (`diagnose_onsets.py`) ha
mostrato il motivo del ritardo contro i rivali: una S cresce di 10 dB nei primi 40 ms e il lookahead anticipava la
confidenza ma non il livello. Ora, dentro l'evento, anche il livello ([0013](decisions/0013-level-anticipation.md)).

**Listen Ahead.** Lo S Leveler con 300 ms di latenza sente ogni S fino alla fine e la voce dopo, e dà un guadagno
esatto per S ([0014](decisions/0014-listen-ahead.md)). La prima versione non era meglio di quella normale: il
riferimento "dopo", 100 ms di vocali, pesava quanto un secondo intero prima. Con il peso giusto migliora tutto, ma solo
da 300 ms: a 50, 100 e 200 ms le voci si allontanavano tra loro.

**Cosa ha trovato REAPER.** Il plug-in vero in un DAW vero (`reaper_test.py`), confrontato campione per campione con il
renderer, ha scoperto tre difetti che nessun test vedeva:
- dopo ogni S lo shelf di Listen Ahead teneva fino a 0,01 dB sulla vocale per 0,7 s: il guadagno lisciato non arrivava mai
  a zero;
- riaprendo un progetto il suono poteva cambiare un poco: REAPER manda blocchi vuoti prima del render, e la fase dei
  passi di controllo dipendeva da quanti; ora il motore aspetta il primo suono;
- rileggendo il codice per il multicanale: il ritardo del bypass aveva posto per 80 ms, Listen Ahead ne chiede 300.

Il primo harness apriva finestre sullo schermo del proprietario, una delle quali chiedeva di salvare: ora REAPER gira su un
desktop di Windows separato che non si vede mai, e lo script risponde alle sue domande.

**Ripartire da zero.** Un host che non riattiva il plug-in tra un render e l'altro otteneva due file diversi dallo stesso
progetto. Da lì `restart()`: come un motore nuovo, a ogni stop dell'host e all'inizio di ogni render offline. Il test ha poi
mostrato che nemmeno `prepare()` ripuliva tutto: se lo stop cadeva dentro una S, l'evento restava attivo per i primi 12
campioni.

**Solo VST3.** CLAP e LV2 erano stati aggiunti e provati in REAPER; il proprietario vuole un plug-in solo VST3, quindi sono
usciti prima della release, e con loro lo Standalone delle versioni precedenti.

**CPU.** Una voce mono su traccia stereo si analizzava due volte: ora una ([0017](decisions/0017-twin-channels.md)). Tutte le
ottimizzazioni sono identiche al bit.

**Rilettura prima della build.** Un blocco più grande di quello annunciato dall'host usciva non elaborato e senza ritardo: ora
si divide in parti, sempre senza allocare. Un host con un bypass suo fermava i motori, che al ritorno avrebbero emesso l'audio
rimasto nelle linee di ritardo (300 ms con Listen Ahead): ora quel bypass segue la stessa strada di BYPASS. Nel VST3 l'host
passa sempre dal parametro, quindi nessuno l'ha mai sentito.

**Taratura dei preset.** La prima corsa si è fermata dopo 15 minuti: un renderer terminato senza messaggio, con la memoria
della macchina quasi esaurita da altre compilazioni. Ora l'errore riporta il codice di uscita e la taratura riprende da dove
era arrivata.

**Cosa non è entrato, e perché.**
- *Oversampling:* l'aliasing del guadagno sta a −90 dB ([0015](decisions/0015-no-oversampling.md)).
- *Prove nette più permissive all'attacco:* /t/ peggiori per un guadagno minimo.
- *Listen Ahead a 50–200 ms:* sopra.

**Uso.** Surround fino a 9.1.6 ([0016](decisions/0016-surround-and-silence.md)); undo, redo e A/B;
bordi della banda trascinabili nel display di frequenza.

## 2026-12-25 · v0.6.0 · Le reti neurali

**Richiesta del proprietario:** battere i rivali anche sui primi 10 ms delle S, con reti neurali proprie, matematica originale e un addestramento breve sulla sua RTX 2060; prima
sistemare tutto, poi un solo addestramento vero, e solo al suo ordine.

**L'idea.** I rivali tolgono subito perché reagiscono a ogni scoppio di acuti, e pagano su /t/ e /f/. Togliere subito *solo* dalle S chiede di sapere, dal primo millisecondo, che arriva una S e
quanto sarà forte. La rete non dà un guadagno: dà una probabilità e una distribuzione, e la curva dell'utente fa il resto in forma chiusa
([0018](decisions/0018-neural-engine.md), [formulazione](mathematics/neural_formulation.md)).

**Prima dell'addestramento.** Reti di prova da pochi minuti hanno trovato quasi tutti i difetti a costo quasi nullo:
- il fronte del parlato imparava il ronzio delle pause come voce: dopo 15 s di pausa strumentale la prima S perdeva 5 dB invece di 2;
- dopo il silenzio digitale ogni S sembrava una /t/: la riduzione restava al 9 % invece dell'80: ora il 12 % delle scene ha un gate o una pausa tagliata;
- il giudice misurava il livello di Studio un sesto di secondo prima del motore;
- a 192 kHz le reti toglievano 0,4 dB in più, per la forma dei filtri vicino a metà frequenza;
- la rete Studio, quando insegnava, scriveva come sibilante ogni soffio di 15 ms.

**L'addestramento.** 25 dicembre, al via del proprietario: 22 minuti e 36 secondi, quanto annunciato (22:40). Studio 7443 passi da 71 ms, dal vivo 6631 da 110 ms.

**Due errori scoperti dopo.** Il punteggio dei controlli premiava la media dei primi 10 ms senza limite e aveva scelto la rete dal vivo del passo 4976 invece dell'ultima, migliore in tutto il resto:
corretto il punteggio, presa l'ultima, nessun nuovo addestramento. E una regola fatta per reti timide, che allargava il livello atteso, con le reti vere lo peggiorava di 1–1,5 dB: tolta.

**Taratura sull'audio.** Prudenza, dubbio sugli attacchi e margine d'inizio scelti di nuovo (`neural_tune.py`), sulle voci di validazione. Provati e scartati: meno prudenza su una S già certa (sporca le /t/)
e seguire i picchi dentro una S (nessun effetto sui fischi).

**Sulle voci di prova**, una volta sola: 55 misure migliori e 5 peggiori con Neural, 59 e 6 con Studio. Per questo Classic resta di serie.

**Un difetto vecchio.** Il test che confronta un motore usato con uno nuovo ha trovato lo shelf di S Leveler che, dopo un riavvio, partiva dalla frequenza dell'ultima S: 2·10⁻⁵ di differenza, corretta
anche per Classic.
