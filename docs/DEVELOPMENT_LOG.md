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
