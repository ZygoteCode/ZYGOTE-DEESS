# Strategia di benchmark

Regole generali (dalla specifica, sezioni 12 e 17):

- **Nessun numero senza misura.** Ogni valore nei report viene da uno script in `Research/Python/`
  che usa il motore di produzione (`zygote_render`, lo stesso codice del plugin) e indica materiale,
  impostazioni e versione del DSP.
- **A parità di lavoro.** I confronti tra rilevatori o tra processori si fanno alla stessa
  riduzione media delle sibilanti; poi si confrontano gli effetti collaterali (fricative, occlusive,
  vocali, stabilità). Più riduzione non è "meglio".
- **Tre categorie di materiale**, come chiede la specifica (12.7):
  - **A. Sibilanti semplici:** voce normale, sibilanti moderate.
  - **B. Sibilanti problematiche:** dure, lunghe, brillanti, dopo compressione o saturazione.
  - **C. Consonanti ad alta frequenza da non attenuare:** /f v θ ð h/, burst e aspirazione di
    /t k p/, respiri, vocali brillanti.
- **Il falso positivo pesa più del falso negativo.** Una /f/ o una /t/ attenuata è un danno; una /s/
  lasciata un po' alta è un difetto minore. I report riportano sempre i falsi positivi per classe.

## 1. Benchmark del rilevatore (ZSCE + ZTPE)

**Unità di misura.** Righe di telemetria a 1 ms. Le righe a meno di 3 ms da un cambio di etichetta
sono escluse, perché il confine dipende da come si etichetta e non dal rilevatore. Si aggiungono
metriche per evento: un evento sibilante etichettato conta come rilevato se un evento ZTPE lo
sovrappone almeno per il 30 %.

**Metriche:**

| Metrica | Definizione |
|---|---|
| Precision, Recall, F1 | sibilante contro tutto il resto, soglia 0,5 sulla probabilità |
| FPR per classe | quota di righe di ciascuna classe non sibilante classificate sibilanti |
| Event detection accuracy | eventi etichettati rilevati / eventi etichettati; eventi spuri / eventi rilevati |
| Detection latency | dall'inizio etichettato dell'evento all'inizio dell'evento ZTPE (mediana, 90° percentile) |
| Event boundary error | errore sull'inizio e sulla fine dell'evento (ms) |
| Confidence calibration | curva di affidabilità (probabilità prevista contro frequenza osservata) ed ECE a 10 classi |
| Precision-Recall | curva al variare della soglia |

**Rilevatori confrontati.** Tutti girano nello stesso motore, con la stessa analisi:

1. **ZSCE appreso:** modello addestrato offline (parte lineare più 16 unità tanh), coefficienti
   congelati in `ClassifierModel.h`; accanto, il modello di v0.1.0 come riferimento.
2. **ZSCE regole:** regole deterministiche dalla letteratura, soglie calibrate sul corpus sintetico.
3. **Classico:** livello della banda alta rispetto alla voce sopra una soglia, cioè il comportamento
   di un de-esser a soglia relativa; la soglia è scelta per il miglior F1.
4. **Rapporto banda alta / banda piena:** la famiglia "level independent" (dbx 902 / FG-DS), con la
   soglia scelta per il miglior F1.

**Materiale.** Corpus sintetico di test (semi, parlanti e catene disgiunti dal train); parlato reale
PTDB-TUG con etichette di fono, 6 parlanti e frasi mai visti, come registrato e attraverso catene
casuali (`dataset_specification.md`, §3); canto di sole vocali di 6 cantanti mai visti, dove ogni
sibilante è un falso allarme (§4).

## 2. Benchmark del processore

Ogni processore viene calibrato alla stessa riduzione delle sibilanti sul materiale di prova
(bisezione sulla soglia). Poi si misura:

| Metrica | Definizione |
|---|---|
| Attenuazione delle sibilanti | variazione d'energia (dB) sui campioni etichettati sibilanti, uscita allineata della latenza |
| Preservazione delle fricative | variazione d'energia su /f v θ ð h/ |
| Preservazione dei transienti | variazione d'energia e del picco su burst e aspirazione delle occlusive |
| Preservazione della brillantezza | variazione d'energia sopra 3 kHz sulle vocali |
| Spectral envelope deviation | distanza log-spettrale (LSD, bande di terzo d'ottava) sulle vocali |
| Gain stability | deviazione standard della riduzione dentro gli eventi; energia di modulazione sopra 30 Hz del guadagno (zipper) |
| Phase deviation | differenza di ritardo di gruppo tra uscita e ingresso nelle zone non attenuate |
| Mono compatibility | variazione di livello di L+R rispetto all'ingresso, sui casi stereo |
| CPU e latenza | `zygote_perf` (Analysis: `Research/Reports/perf.md`) e test di latenza misurata |

**Processori confrontati, alla stessa riduzione:**

- ZYDA nelle varie modalità e nei vari engine di processing;
- un de-esser split-band classico (compressore con side-chain passa-alto, attenuazione della banda alta);
- un de-esser wide-band classico;
- ZYDA con la guardia spenta, per isolare l'effetto di ZIG.

## 3. Intelligibilità

STOI ed ESTOI analizzano il segnale fino a circa 4,5 kHz (`docs/research/scientific_literature.md`)
e sono quasi ciechi proprio nella banda delle sibilanti. PESQ (P.862) è stato ritirato dall'ITU nel
2024. Per questo non sono metriche primarie di questo progetto. Le metriche primarie sono quelle per
segmento fonetico del §2, insieme ai test d'ascolto (§6). L'ASR (word error rate) richiederebbe un
modello ML esterno ed è fuori dal perimetro v0.x.

## 4. Lookahead

- **Latenza dichiarata = latenza misurata**, con un impulso dopo silenzio, per ogni performance mode
  a 44,1 / 48 / 88,2 / 96 / 176,4 / 192 kHz. È un test automatico.
- **Cattura dell'onset:** riduzione nei primi 10 ms delle sibilanti in funzione del lookahead
  (0, 2, 5, 10, 20, 30 ms).
- **Preservazione dei transienti** in funzione del lookahead, sui gruppi occlusiva + sibilante
  (/ts/, /ks/, /st/).
- **Allineamento** di uscita, dry, mix, delta e ascolti per ogni modo. È un test automatico.

## 5. Confronto con i prodotti commerciali

Dalla 0.4.0 si fa con un host VST3 offline (§9): stessi file, stessa riduzione media sulle sibilanti, metriche
del §2 sulle altre voci. Resta da fare l'ascolto cieco del §6.

Finché non c'è, i documenti riportano solo le misure: **nessuno afferma che ZYGOTE DEESS suoni meglio di un
prodotto commerciale.**

## 6. Test d'ascolto (protocollo, non eseguito)

- **ABX** per l'udibilità delle differenze tra due impostazioni.
- **Valutazione multi-stimolo** (stile MUSHRA, con riferimento nascosto e ancora), con loudness
  allineata e ordine randomizzato. Attributi valutati: naturalezza, intelligibilità, brillantezza,
  aggressività, perdita di consonanti, lisca, artefatti, qualità generale.
- **Ascoltatori:** almeno 10 con esperienza di mixaggio, più tipi di voce (maschile, femminile,
  parlato, canto).
- **Analisi:** test non parametrici con correzione per confronti multipli. Nessuna affermazione di
  superiorità statistica senza un campione adeguato.

## 7. Regressione

Ogni build esegue i test automatici: latenza, trasparenza bit-exact, invarianza a blocchi, assenza
di allocazioni, robustezza, comportamento sui segnali di prova, preset e caricamento del VST3 in un
host. I report di misura si rigenerano con gli script indicati in testa a ciascun report.

**Confronto con la versione precedente.** Quando una versione promette di non cambiare il suono, la
promessa si prova: `regression_check.py` elabora centinaia di casi (940 nella 0.6.0) con il renderer pubblicato e con quello nuovo e
pretende campioni, latenza e telemetria identici, bit per bit. La prova è sensibile: spostare l'uscita di
0,0001 dB la fa fallire. Il renderer di riferimento si compila dal tag della versione.

## 8. Stadi facoltativi (S Leveler, De-Whistle)

`validate_leveler.py`, stesse impostazioni per tutte le voci. Si progetta con `--train` (14 voci e 14 cantanti
di addestramento); le 6 voci e i 6 cantanti di prova si usano una volta, a progetto chiuso.

- **Uniformità:** livello di ogni sibilante sopra 2 kHz rispetto alle vocali entro 1,5 s; distanza tra il 10° e il
  90° percentile dentro una voce, e mediane a confronto tra le voci.
- **Fischi:** quota di sibilanti con un picco stretto che supera di 3 dB quello che il rumore semplice della
  stessa durata raggiunge nel 99 % dei casi.
- **Costo:** variazione sugli altri suoni; sul canto senza consonanti ogni intervento è un falso allarme.

## 9. Confronto con i de-esser in commercio (dalla 0.4.0)

`benchmark_rivals.py`: ogni processore gira come VST3 nello stesso host offline (`Tools/HostTool`, stereo, 48 kHz,
blocchi da 512), con il suo controllo principale cercato per bisezione finché toglie in media **3 dB alle
sibilanti** di 4 voci di taratura; poi tutto il resto è misurato su altre voci (`--dev` durante lo sviluppo, le
voci di prova solo per il report). La latenza è misurata sull'audio (correlazione sotto 1 kHz), non presa da
quella dichiarata.

## 10. Controllo anti-regressione per misure (dalla 0.4.0)

Quando una versione cambia il suono di proposito, il confronto bit per bit non vale più. `quality_gate.py`
confronta la versione pubblicata e la build per ogni misura (rilevamento per fono, costo su ogni suono,
attacchi, uniformità, fischi, canto) con una direzione e un margine di rumore: una modifica entra solo senza
righe peggiori. Si lavora sulle voci di addestramento; `--test` produce il report finale sulle voci di prova.

## 11. Bus, master, voci doppie, cori, compressore, riverbero (dalla 0.4.0)

- `validate_music.py`: canzoni vere con le tracce separate (MUSDB18, estratti di 7 s): riduzione sulle sibilanti
  del cantante e riduzione senza sibilanti cantate (piatti, hi-hat, strumenti).
- `validate_ensembles.py`: voci reali attorno a un compressore e a un riverbero commerciali; voci doppie, sezioni e
  cori del Choral Singing Dataset, con le sibilanti di ogni cantante prese dalla sua traccia.

## 12. Dentro un DAW vero (dalla 0.5.0)

`reaper_test.py`: REAPER carica il VST3 vero, rende una voce reale e il risultato si
confronta campione per campione con il renderer offline: latenza compensata, stesso suono, automazione, progetto salvato e
riaperto. REAPER gira su un desktop di Windows che non si vede mai, con un profilo suo: le impostazioni e i progetti
dell'utente non si toccano.

## 13. CPU tra due versioni (dalla 0.5.0)

`cpu_pairs.py`: i due renderer in coppie alternate, tempo CPU del processo (kernel + utente) per secondo di audio, minimo
delle coppie. Tre materiali: voce mono su traccia stereo, voce in stereo vero, caso peggiore. Il tempo a orologio non si usa:
su una macchina condivisa oscilla di 2–5 volte.

## 14. Aliasing del guadagno (dalla 0.5.0)

`measure_aliasing.py`: il guadagno letto dal motore, applicato a 48 kHz e a 384 kHz; la differenza riportata a 48 kHz è
l'aliasing ([decisione 0015](../decisions/0015-no-oversampling.md)).

## 15. Motori Neural e Studio (dalla 0.6.0)

- **Classic non cambia:** `regression_check.py` confronta i renderer 0.5.0 e 0.6.0, bit per bit, in 940 casi.
- **Il plugin è la rete addestrata:** `neural_same.py` confronta plugin e PyTorch su 200 registrazioni, ogni millisecondo, per ogni ritardo, e le decisioni del motore con quelle del giudice.
- **Contro la 0.5.0:** `quality_gate.py --test` con `--set engine=1` e `2`. Due misure nuove. *Energia ridotta*: quota dell'energia delle S che perde almeno 1 dB; dice quanta S viene trattata,
  non quanto forte. *Rilevamento*: tra motori diversi è solo informativo, perché gli eventi non nascono allo stesso modo.
- **L'inizio di una S** (`start`, giudice e `neural_tune.py`): scarto rms, S per S, tra primi 10 ms e resto. La media dei primi 10 ms da sola inganna: cresce anche se si schiaccia l'inizio delle S deboli.
- **Resistenza** (`neural_modes.py`): modalità, prestazioni, frequenze, livelli, rumore, stanza, filtri, codec, gate, pause tagliate, batteria, altre voci, canto.
- **Cose da studio vere:** PLAY premuto su una S, S dopo un secondo di nulla, voce che cala di colpo, pause lunghe.
