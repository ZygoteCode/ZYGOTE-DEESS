# ZYDA: architettura del motore DSP di ZYGOTE DEESS

Questo documento descrive come è costruito ZYDA, il motore che decide e applica la riduzione delle
sibilanti in ZYGOTE DEESS. È scritto a partire dal codice in `Source/DSP/**` e `Source/Engine/**`
(motore DSP 0.6.0, `Source/DSP/Core/DspInfo.h`). Il codice è l'unica fonte di verità: se testo e
codice divergono vale il codice, e questo documento va corretto.

| Documento collegato | Contenuto |
|---|---|
| [`lookahead_engine.md`](lookahead_engine.md) | ZLPE: lookahead, rampa, allineamenti, latenza per modo e frequenza di campionamento |
| [`consonant_preservation.md`](consonant_preservation.md) | ZCFM e ZIG: vettore consonantico, funzione di costo, pesi, validazione |
| [`sibilance_leveler.md`](sibilance_leveler.md) | ZSLE, S Leveler (facoltativo): un guadagno per sibilante al posto della soglia |
| [`whistle_suppressor.md`](whistle_suppressor.md) | ZWSE, De-Whistle (facoltativo): tagli stretti che seguono il fischio dentro la S |
| [`../mathematics/dsp_formulation.md`](../mathematics/dsp_formulation.md) | formulazione matematica completa: filterbank, descrittori, classificatore, filtri, STFT |
| [`../mathematics/neural_formulation.md`](../mathematics/neural_formulation.md) | ZNSE, motori Neural e Studio (facoltativi): che cosa stimano le reti, come decide il DSP, addestramento, risultati |

## 1. Convenzioni

- **Riduzione di guadagno (GR)** in dB, positiva per l'attenuazione (`MathUtils.h`): un guadagno
  lineare $g$ corrisponde a $\mathrm{GR}=-20\log_{10}g$.
- **Livelli**: potenze $10\log_{10}\max(e,10^{-12})$, ampiezze $20\log_{10}\max(\lvert a\rvert,10^{-6})$;
  pavimento −120 dB.
- **Smoothstep** $S(x;a,b)$: 0 per $x\le a$, 1 per $x\ge b$, $t^2(3-2t)$ con $t=(x-a)/(b-a)$ in
  mezzo. È la mappa di confidenza di tutti i rilevatori: monotona, limitata e $C^1$
  ([`dsp_formulation.md` §0](../mathematics/dsp_formulation.md#0-convenzioni-numeriche)).
- **Costanti di tempo** $\tau$: sempre costanti al 63 % di un filtro a un polo, $a=e^{-1/(\tau f)}$;
  il tempo di salita 10–90 % vale $\tau\ln 9\approx 2{,}2\,\tau$.
- **Simboli**: $f_s$ frequenza di campionamento; $f_c$ frequenza di controllo (circa 4 kHz); $L$
  lookahead in campioni; $A$ lunghezza della rampa; $N$ dimensione della FFT; $P_k$ probabilità
  della classe $k$.
- Stato di rilevatori e filtri in doppia precisione; buffer audio in `float`.
- **Scelta di progetto** indica un valore fissato nel codice senza una misura che lo giustifichi.
  Le motivazioni citate vengono dai commenti del codice o dal report di ricerca
  [`Sibilanti concorrenti scienza e fonici.md`](../research/reports/Sibilanti%20concorrenti%20scienza%20e%20fonici.md).
- **Nota sullo stato del codice** segnala un punto in cui il comportamento del codice non coincide
  con un suo commento o con un altro documento.

## 2. Flusso del segnale

ZYDA separa due percorsi che non si mescolano:

- il **percorso di rilevamento** analizza un segnale di rilevamento (l'ingresso, un sidechain
  esterno o una loro miscela) e produce richieste di livello in dB e la confidenza dell'evento;
- il **percorso audio** ritarda l'ingresso della latenza dichiarata e gli applica filtri o
  guadagni tempo-varianti comandati da quelle richieste.

```text
ingresso x[n] ─┬─────────────────────────────────────────────► ritardo dry (latenza) ─► Input, Mix, Delta
               │
               ├─► RILEVAMENTO (per canale di analisi)
               │     sorgente sidechain (Internal / External / Blend) ─► EQ sidechain (HP, LP)
               │     ─► FeatureExtractor: filterbank 1/3 d'ottava, ZCR, YIN, onset       [ogni campione]
               │     ─► descrittori ─► ZSCE ─► ZTPE + ZCFM ─► ZDCE + ZIG ─► link stereo  [passo di controllo]
               │                                                    │
               │                       richieste di livello (dB) + confidenza dell'evento (ZTPE)
               │                                                    ▼
               └─► AUDIO (per lane) ◄── ZLPE: anticipazione dell'evento, hold, rampa, attack/release, gate
                     ─► ZSSE: ritardo L + filtri IIR dinamici, oppure pre-ritardo + STFT (latenza N)
                     ─► ascolto, Mix, Auto Gain, Output ─► declick ─► uscita y[n]
```

Lo schema, in sequenza:

1. L'ingresso viene scritto in una linea di ritardo "dry" letta alla latenza dichiarata: serve a
   Mix, agli ascolti Input e Removed e all'Auto Gain.
2. Per ogni canale di analisi il segnale di rilevamento passa per l'EQ del sidechain e alimenta il
   `FeatureExtractor`, che lavora a ogni campione (banco di filtri, zero crossing, tracker YIN,
   energia della banda alta) e aggiorna i descrittori ogni `controlInterval()` campioni.
3. A ogni passo di controllo ZSCE classifica il frame, ZTPE aggiorna l'evento e la sua confidenza,
   ZCFM il vettore consonantico, ZDCE calcola per ogni regione la richiesta di livello (quanto
   ridurre *se* il frame è sibilante) e ZIG la corregge; ZSCI combina i canali (link stereo) e
   consegna a ogni lane le richieste di livello, la confidenza dell'evento e i segnali ausiliari
   (picco dell'evento, transienti, presenza, severità).
4. Ogni lane combina richieste e confidenza e le modella nel tempo (ZLPE, con anticipazione
   dell'evento), le attenua dove ci sono transienti allineati con l'uscita e le applica al segnale
   ritardato con i filtri IIR o con la STFT (ZSSE).
5. L'uscita della lane viene miscelata con il dry, compensata in livello se Auto Gain è attivo e
   scalata dall'Output; un declick copre i cambi di topologia.

Due stadi facoltativi, spenti di fabbrica, si inseriscono tra i passi 3 e 4: ZSLE (S Leveler) mette a zero
le richieste a soglia e dà a ogni sibilante un solo guadagno; ZWSE (De-Whistle) aggiunge fino a due tagli
stretti prima degli altri filtri. Con *Listen Ahead* (0.5.0) il guadagno di ZSLE si applica dopo il passo 4, in
un post-stadio che ritarda l'uscita fino a 300 ms ([`sibilance_leveler.md` §10](sibilance_leveler.md#10-listen-ahead-050)).
Da spenti non eseguono codice. Il resto di questo documento descrive il motore senza di loro.

**Tre motori** (dalla 0.6.0, controllo *Engine*). Quello descritto qui è *Classic*, di serie. Con *Neural* e *Studio* al passo 3 ZNSE prende il posto di ZSCE, ZTPE e ZCFM:
ogni millisecondo una rete dà la probabilità di una sibilante e la distribuzione del livello dell'intera sibilante, e la riduzione è il valore atteso della curva dell'utente, in forma
chiusa. Soglia, ratio, knee, range, guardia, modalità, filtri e stadi facoltativi restano questi
([`neural_formulation.md`](../mathematics/neural_formulation.md), [decisione 0018](../decisions/0018-neural-engine.md)).

Il percorso di rilevamento non tocca mai l'audio: attraversa il confine solo come valori di
controllo, ritardati per allinearsi all'audio
([`lookahead_engine.md` §9](lookahead_engine.md#9-allineamento-dei-segnali-di-controllo)). Con
Range = 0 tutte le richieste sono nulle, tutti i guadagni valgono esattamente 1 e i percorsi IIR
restituiscono l'ingresso ritardato bit per bit (test `Transparency: with Range 0 the IIR modes are
bit-exact delays of the input`, `Tests/Unit/ProcessorTests.cpp`); il percorso STFT ricostruisce
l'ingresso con un errore inferiore a −200 dB (test `ZSSE: STFT path reconstructs the input delayed
by exactly N samples`, `Tests/Unit/EngineTests.cpp`).

## 3. Frequenze di aggiornamento e ordine di esecuzione

### 3.1 Livelli di aggiornamento

| Livello | Che cosa si aggiorna | Periodo |
|---|---|---|
| Campione | filterbank (2 SVF per banda), zero crossing, ingresso del tracker YIN, energia veloce e lenta della banda alta, ZLPE, filtri dinamici, linee di ritardo, ingresso della STFT, Auto Gain, declick | $1/f_s$ |
| YIN | periodicità e F0 sul segnale decimato a circa 8 kHz | passo 5 ms, finestra 15 ms |
| Controllo | descrittori, ZSCE, ZTPE, ZCFM, ZDCE + ZIG, link stereo, geometria dei filtri, rilascio e attacco adattivi | $M_c=\max(1,\operatorname{round}(f_s/4000))$ campioni |
| Frame STFT | FFT, mappa armonica, maschera | $N/4$ campioni |
| Blocco | confronto e, se cambiati, applicazione dei parametri; meter | blocco dell'host |

Passo di controllo per frequenza di campionamento (`FeatureExtractor::prepare`):

| $f_s$ (kHz) | 44,1 | 48 | 88,2 | 96 | 176,4 | 192 |
|---|---|---|---|---|---|---|
| $M_c$ (campioni) | 11 | 12 | 22 | 24 | 44 | 48 |
| $f_c$ (Hz) | 4009,09 | 4000 | 4009,09 | 4000 | 4009,09 | 4000 |

Il contatore del passo di controllo e il campionamento decimato di YIN usano l'indice globale dei
campioni, non la posizione nel blocco: le decisioni cadono sugli stessi campioni qualunque sia la
dimensione del blocco. Il test `Block-size invariance` (`ProcessorTests.cpp`) lo verifica con
blocchi di 1, 64, 480 e 2048 campioni, con i parametri impostati una sola volta prima di
`prepare()`. Il plugin chiama `setParameters()` a ogni blocco, ma la configurazione viene
riapplicata solo quando un parametro cambia davvero (§5.5).

### 3.2 Ordine delle operazioni per campione

All'inizio del blocco `ZydaProcessor::process()` applica le impostazioni in attesa e confronta i due canali: se dal
`reset()` sono sempre stati identici al bit (una voce mono su una traccia stereo), un'analisi e una lane bastano per
tutti e due ([decisione 0017](../decisions/0017-twin-channels.md)). Poi, per ogni campione:

1. sostituisce NaN e infiniti con 0 (`sanitise`) e scrive l'ingresso nelle linee dry;
2. prepara gli ingressi di rilevamento: M o S nei modi Mid Only e Side Only, sidechain esterno o
   miscelato se presente;
3. per ogni canale di analisi applica l'EQ del sidechain, alimenta il `FeatureExtractor` e la linea
   di ritardo dell'ascolto Detection; in Adaptive Link somma i segnali delle bande da 2 kHz in su;
4. aggiorna la coerenza stereo (solo Adaptive Link con due analisi);
5. se i descrittori sono stati aggiornati, esegue il passo di controllo (`controlStep()`);
6. elabora ogni lane (`processLane()`): shaper ZLPE, ritardi dei segnali ausiliari, gate dei
   transienti, filtri IIR o STFT, sonde per gli ascolti;
7. calcola l'Auto Gain, sceglie l'uscita secondo Listen, applica il declick, scrive l'uscita e
   aggiorna meter e telemetria.

Il passo di controllo precede l'elaborazione della lane nello stesso campione: le nuove richieste
agiscono già da quel campione.

## 4. Sottosistemi

| Sottosistema | Ruolo | File |
|---|---|---|
| ZSCE | descrittori acustici e classificazione del frame | `DSP/Analysis/SpectralFeatures.h`, `Engine/ZSCE/` |
| ZTPE | eventi, fasi, confidenza temporale | `Engine/ZTPE/EventTracker.h` |
| ZCFM | vettore consonantico $C(t)$ | `Engine/ZCFM/ConsonantFidelityMatrix.h` |
| ZIG | guardia: corregge la richiesta per preservare consonanti e livello naturale | `Engine/ZIG/IntelligibilityGuard.h` |
| ZDCE | richieste di livello per regione (/s/, /sh/, stadio 2, banda larga) | `Engine/ZDCE/DynamicControl.h` |
| ZLPE | combinazione con la confidenza dell'evento, modellazione temporale e lookahead | `Engine/ZLPE/GainShaper.h` |
| ZSSE | applicazione: filtri IIR dinamici (metodo A), STFT con mappa armonica (metodi B + C) | `Engine/ZSSE/` |
| ZSLE | *facoltativo*: livello di ogni sibilante rispetto alla voce, un guadagno per evento | `Engine/ZSLE/SibilanceLeveler.h` |
| ZWSE | *facoltativo*: risonanze strette dentro la sibilante, due tagli che le seguono | `Engine/ZWSE/WhistleSuppressor.h` |
| ZSCI | coordinamento: canali, stereo, sidechain, ascolti, profilo, parametri, telemetria | `Engine/ZSCI/` |

### 4.1 ZSCE: descrittori acustici

`FeatureExtractor` (`SpectralFeatures.h`) calcola i descrittori di un canale di rilevamento senza
latenza e senza allocazioni dopo `prepare()`. La base è un banco di 22 filtri a terzi d'ottava
(centri nominali IEC 61260 da 125 Hz a 16 kHz, limitati a $0{,}42\,f_s$: 21 bande a 32 kHz), ognuno
un passa-banda del 4° ordine formato da due SVF trapezoidali in cascata con $Q=2{,}78$, normalizzati
a guadagno unitario al centro e a −3 dB ai bordi del terzo d'ottava. La potenza di banda è il
quadrato dell'uscita levigato con $\tau_b=\max(2\ \text{ms},\,1{,}5/f_b)$.

| Descrittore | Definizione sintetica | A che cosa serve |
|---|---|---|
| `levelDb`, `lfDb`, `hfDb` | potenza totale; bande 125–1250 Hz; bande ≥ 2 kHz | livelli di riferimento |
| `hfRatioDb` | `hfDb − lfDb` | dominanza della banda alta, indipendente dal livello |
| `centroidHz`, `spreadHz`, `skewness`, `kurtosis` | momenti delle bande ≥ 1 kHz pesati con la potenza di banda | forma spettrale (Forrest et al. 1988; Jongman et al. 2000) |
| `flatness` | media geometrica / media aritmetica della PSD delle bande ≥ 2 kHz | rumore piatto contro picco definito |
| `peakHz` | massimo della PSD nell'intervallo di rilevamento, interpolato | frequenza della sibilante |
| `sDb`, `shDb`, `sRatioDb` | bande ≥ 5 kHz; bande 2–4 kHz; differenza | /s/ contro /sh/ |
| `contrastDb` | PSD massima 2,5–12,5 kHz meno PSD minima 0,8–2 kHz (centri di banda) | indice di sibilanza (Koenig et al. 2013) |
| `zcrHz` | attraversamenti dello zero al secondo, $\tau$ = 4 ms | rumore contro armoniche |
| `periodicity`, `f0Hz` | YIN sul segnale decimato, finestra 15 ms, passo 5 ms | sonorità |
| `onsetDb` | livello della banda alta veloce (1 ms) meno lento (20 ms), ≥ 0 | attacchi e burst |
| `voiceDb`, `relHfDb` | livello medio dei frame sonori ($\tau$ = 1 s); `hfDb − voiceDb` | riferimento relativo |
| `hfFloorDb`, `snrHfDb` | minimo di `hfDb` su circa 4 s; distanza dal minimo | rumore di fondo |
| `runMs`, `preRunDb` | durata della corsa di frame a banda alta dominante; livello massimo da 50 a 5 ms prima | durata e contesto |

Le formule sono in [`dsp_formulation.md` §2–§3](../mathematics/dsp_formulation.md#3-descrittori-acustici).

### 4.2 ZSCE: classificatore

Il classificatore stima a ogni passo di controllo la probabilità di sei classi acustiche: sono
categorie utili al DSP, non fonemi (`SibilanceClassifier.h`).

| Indice | Classe (`EventClass`) | Contenuto | Trattamento atteso |
|---|---|---|---|
| 0 | `kClassSibilant` | /s z ʃ ʒ/ e la frizione di /tʃ dʒ/ | ridurre se eccessiva |
| 1 | `kClassNonSibilant` | /f v θ ð h/: frizione diffusa e debole | non toccare |
| 2 | `kClassVoiced` | vocali e altro suono armonico | non toccare |
| 3 | `kClassPlosive` | burst e aspirazione delle occlusive | non toccare |
| 4 | `kClassBreath` | respiri | non toccare |
| 5 | `kClassSilence` | rumore di fondo, pause | — |

Esistono due implementazioni deterministiche:

- **modello appreso** (`learned()`): 28 ingressi preparati da `classifierInput()` (16 descrittori
  trasformati, più le medie a 8 e 30 ms di sei di essi), standardizzati, combinati da una parte
  lineare e da 16 unità tanh con pesi congelati in `ClassifierModel.h`, normalizzati con softmax. Il
  file è generato da `Research/Python/fit_classifier.py` e riporta la propria provenienza.
  L'addestramento usa voci reali con etichette di fono (PTDB-TUG, 14 parlanti), voci sintetiche
  (`zd/corpus.py`) e canto di sole vocali (VocalSet, 14 cantanti). Su 6 parlanti e frasi mai visti la
  classe sibilante ha precision 0,952, recall 0,834, F1 0,889; sul test sintetico F1 0,977; su 6
  cantanti mai visti 0,09 falsi eventi al minuto (`Research/Reports/classifier_fit.md`). Le etichette
  di fono sono automatiche e controllate (`Research/Reports/alignment_check.md`); motivazioni nella
  [decisione 0007](../decisions/0007-real-speech-training.md);
- **regole** (`rules()`): prodotti di smoothstep sugli indici descritti nella letteratura,
  normalizzati a somma 1. Le due soglie di livello e di indice di sibilanza sono calibrate sul
  corpus sintetico (v0.1.0), perché i valori della letteratura, misurati su spettri FFT, non si
  trasferiscono alla misura a terzi d'ottava; durata dei burst e livello dei respiri sono valori di
  progetto, dato che la letteratura raccolta per il progetto non li fornisce.

`classify()` usa il modello appreso quando il metodo è `Learned`, oppure `Auto` con
`model::kTrained == true`; altrimenti le regole. `ZydaProcessor` non chiama `setMethod()`: il
metodo resta `Auto` e, con il modello attuale (`kTrained = true`), lavora il modello appreso.

ZSCI applica poi due controlli alle probabilità
([`dsp_formulation.md` §4.3](../mathematics/dsp_formulation.md#43-sensitivity-e-spectral-selectivity)):

- **Sensitivity** moltiplica la probabilità sibilante per $e^{\beta}$, $\beta=4(s-0{,}5)$ con $s$ =
  Sensitivity/100, e rinormalizza: per il modello appreso equivale a sommare $\beta$ al logit
  sibilante;
- **Spectral Selectivity** produce la probabilità bersaglio $\hat P_{sib}$ che alimenta ZTPE: con
  selettività alta serve uno spettro compatto (indice di sibilanza alto), con selettività bassa
  conta anche la frizione non sibilante.

ZTPE riceve le probabilità con $\hat P_{sib}$ al posto di $P_{sib}$; ZCFM e ZDCE ricevono le
probabilità dopo Sensitivity e prima di Selectivity.

### 4.3 ZTPE: eventi e fasi

`EventTracker` trasforma la probabilità bersaglio, frame per frame, in eventi con isteresi,
persistenza e fasi.

- $\tilde P$ è la probabilità bersaglio levigata con $\tau$ = 2 ms.
- Un evento inizia quando $\tilde P>\theta_{on}$ e finisce quando $\tilde P<\theta_{off}$ per più
  della persistenza. Con i controlli: $\theta_{on}=\operatorname{clamp}(0{,}2+0{,}6\,c+\Delta_{mode},\,0{,}1,\,0{,}9)$,
  con $c$ = Confidence Threshold/100, e $\theta_{off}=0{,}6\,\theta_{on}$.
- La confidenza, che ZLPE applica alle richieste di livello di ZDCE, è

$$
\mathrm{conf}=\tilde P\cdot\begin{cases}c_0+(1-c_0)\,S(\text{età};0,d_{min}) & \text{evento attivo}\\ c_0 & \text{nessun evento}\end{cases}
\qquad c_0=\operatorname{clamp}(0{,}6-0{,}5\,t_s,\;0{,}05,\;0{,}6)
$$

  con $t_s$ = Transient Sensitivity/100 e $d_{min}$ = Event Duration scalata da modalità e profilo.
  La rampa di durata è la risposta causale alla domanda "burst o fricativa?": un frame riceve piena
  confidenza solo dopo $d_{min}$ ms di evento. Le sibilanti durano circa 148–150 ms (Jongman et al.,
  dati del working paper 1998 citato nel report); la durata dei burst (5–20 ms nel commento di
  `EventTracker.h`, circa 20 ms nelle regole del classificatore) è un valore di progetto, perché il
  report segna le durate dei burst come dato non recuperato. Con il lookahead la confidenza raggiunta
  fino a $L-A$ campioni dopo conta già dal primo campione dell'evento
  ([`lookahead_engine.md` §3](lookahead_engine.md#3-anticipazione-dellevento-e-rampa-di-durata-di-ztpe)).

Fasi (`EventPhase`), valutate in quest'ordine durante un evento attivo (`Idle` fuori dagli eventi):

| Fase | Condizione |
|---|---|
| `Onset` | età < 5 ms |
| `Transition` | periodicità > 0,5 e pendenza < −0,05 dB/ms |
| `Buildup` | pendenza > 0,15 dB/ms |
| `Decay` | pendenza < −0,15 dB/ms |
| `Peak` | livello della banda alta > massimo dell'evento − 1,5 dB |
| `Sustain` | negli altri casi |

La pendenza è la derivata di `hfDb` in dB/ms levigata con $\tau$ = 3 ms. Le fasi `Transition` e
`Decay` accelerano il rilascio (§4.7). Il tracker stima anche la frequenza di picco dell'evento
($\tau$ = 5 ms, solo sui frame con probabilità bersaglio > 0,4) e, alla fine di ogni evento, un
riassunto per il profilo (§5.6): durata, picco medio pesato con la probabilità, livello massimo
della banda alta rispetto alla voce, tempo di salita al massimo, flag `burstLike` (durata minore di
$d_{min}$ e onset iniziale > 8 dB).

### 4.4 ZCFM: vettore consonantico

`ConsonantFidelityMatrix` riassume a ogni passo di controllo che cosa contiene la banda alta, con
quattro stime in [0, 1] e una quinta compilata da ZIG:

| Componente | Definizione | Levigatura |
|---|---|---|
| `sib` | $P_{sib}$ | $\tau$ = 3 ms |
| `fric` | $P_{nonsib}$ | $\tau$ = 3 ms |
| `trans` | $\max\big(P_{plos},\;S(\text{onset};8,16)\,(1-S(\text{run};10,30))\big)$ | attacco 1 ms, rilascio 15 ms |
| `harm` | $P_{voiced}\;S(R_{hf};-22,-6)\;S(\text{periodicità};0{,}4,0{,}8)$ | $\tau$ = 3 ms |
| `intell` | $1-S(\max(0,G^*-E_{nat});0,12)$, dopo la decisione di ZIG | — |

Sono stime acustiche, non misure di comprensione
([`consonant_preservation.md` §2](consonant_preservation.md#2-zcfm-il-vettore-consonantico)).
La guardia ZIG usa solo `fric`, `trans` e `harm`; `sib` serve a meter e telemetria.

### 4.5 ZIG: guardia dell'intelligibilità

Per ciascuna regione, e per lo stadio 2, ZIG sostituisce la richiesta di livello $E$ (dB) con il
minimo di un costo d'intervento convesso:

$$
J(G)=(E-G)^2+\lambda_s\max(0,G-E_{nat})^2+(\lambda_f C_{fric}+\lambda_t C_{trans}+\lambda_h C_{harm})\,G^2
$$

dove $E_{nat}$ è quanto la regione può scendere prima di passare sotto il livello di "sibilanza
naturale" (Natural Sibilance, dB rispetto alla voce). Il minimo ha forma chiusa, è continuo e non
supera mai $E$. ZIG decide quanto ridurre se il frame è sibilante; la confidenza dell'evento si
applica dopo, in ZLPE, quindi la riduzione effettiva è $c\cdot G^*$. Derivazione, mappa dai
controlli ai pesi e test sono in
[`consonant_preservation.md` §3–§4](consonant_preservation.md#3-zig-funzione-di-costo-e-minimo-in-forma-chiusa).

### 4.6 ZDCE: richieste di livello per regione

`DynamicControl::compute()` decide quanto ridurre e in quale regione *se* il frame corrente è
sibilante, a partire dalle potenze di banda del canale di analisi. La confidenza dell'evento non è
un suo ingresso: la applica ZLPE, che può guardare avanti nell'evento (§4.7).

1. **Regioni.** La regione /sh/ va dalla prima banda con centro ≥ $0{,}89\,f_{lo}$ alla banda che
   precede la prima ≥ $0{,}95\,f_{split}$; la regione /s/ prosegue fino alla banda che precede la
   prima ≥ $1{,}12\,f_{hi}$ (o fino all'ultima). Con i valori predefiniti ($f_{lo}$ = 2 kHz,
   $f_{split}\approx$ 4,77 kHz, $f_{hi}$ = 16 kHz): /sh/ = bande 2–4 kHz, /s/ = bande 5–16 kHz.
2. **Riferimento.** Con soglia relativa il livello di regione è in dB rispetto al livello della
   voce (`voiceDb`, condiviso tra canali collegati, §5.1; prima del primo frame sonoro il livello
   totale `levelDb`, lo stesso ripiego dei descrittori); con soglia assoluta è in dB della potenza
   media quadratica di banda (una sinusoide a 0 dBFS nella regione legge −3,01 dB).
3. **Soglie e Focus.** $t_s=T-4\varphi$ e $t_{sh}=T+4\varphi$, con $\varphi$ = Detection Focus/100
   in [−1, 1]: un Focus positivo abbassa la soglia della regione /s/ e alza quella della /sh/.
4. **Curva statica** a ginocchio morbido nella forma di Giannoulis, Massberg & Reiss (2012), con
   Ratio e Knee.
5. **Adaptive Reduction.** Severità $\sigma=S\big((L_{hf}-V)-\rho_{typ};0,6\big)$, con $L_{hf}-V$
   il livello di tutta la banda alta rispetto alla voce e $\rho_{typ}$ il livello tipico delle
   sibilanti di questa voce: è la stessa misura del profilo (§5.6), quindi $\sigma$ vale 0 alla
   sibilante tipica e sotto, 1 a 6 dB sopra. La riduzione è moltiplicata per $1-AR\,(1-\sigma)$: le
   sibilanti tipiche sono risparmiate, quelle anomale no.
6. **Ripartizione tra le regioni**, in base all'energia: con $\Delta=L_s-L_{sh}$ la richiesta /s/ è
   moltiplicata per $0{,}25+0{,}75\,S(\Delta;-12,-3)$ e quella /sh/ per
   $0{,}25+0{,}75\,S(-\Delta;-12,-3)$. Una regione riceve la richiesta piena finché è al massimo
   3 dB più debole dell'altra, un quarto da 12 dB in giù. In v0.1.0 contava la posizione del picco
   dell'evento: le /s/ reali, larghe da 3,5 a 10 kHz, hanno energia in entrambe le regioni e un picco
   che salta dall'una all'altra, e nessuna delle due riceveva la riduzione piena.
7. **ZIG** su ciascuna regione, con $E_{nat}=\rho-N$ misurato sulla regione stessa.
8. **Vocal Brightness.** I frame sonori non sibilanti conservano la banda alta: fattore
   $1-B\,P_{voiced}(1-P_{sib})$.
9. **Range** limita ciascuna regione. Lo **stadio 2** (opzionale) aggiunge una riduzione residua
   attorno al picco dell'evento, sulla regione che lo contiene: curva fissa (ratio 8, knee 3 dB) sul
   livello che resta dopo lo stadio 1, soglia spostata di Stage 2 Threshold, fattore di Vocal
   Brightness, poi ZIG con il margine naturale di ciò che resta; limiti Stage 2 Range e Maximum
   Reduction.
10. La richiesta **a banda larga** è $\min(\max(D_s,D_{sh}),\text{Range})$.

Formule complete in
[`dsp_formulation.md` §6](../mathematics/dsp_formulation.md#6-zdce-e-zig-richieste-per-regione).

### 4.7 ZLPE: modellazione temporale

Ogni lane ha sei `GainShaper`: quattro per le richieste che agiscono sull'audio (/s/, /sh/,
stadio 2, banda larga) e due per le richieste /s/ e /sh/ prima della guardia, usate solo
dall'ascolto Preserved. Ogni shaper riceve la richiesta di livello e la confidenza dell'evento della
lane e applica a ogni campione:

- con lookahead ($L>0$): **ritardo** della richiesta di livello di $L-A$ campioni e **massimo**
  della confidenza sugli ultimi $L-A+1$ campioni, dal campione di livello ritardato fino al presente,
  poi il loro prodotto: la confidenza raggiunta fino a $L-A$ campioni più tardi conta già dal primo
  campione dell'evento (anticipazione dell'evento). Dentro l'evento anche il livello, se cresce, vale già
  quanto varrà $L-A$ campioni dopo ([decisione 0013](../decisions/0013-level-anticipation.md)); confidenza
  anticipata e cancello dell'evento sono calcolati una volta per lane (`ShaperAnticipation`). Senza lookahead
  il prodotto diretto livello × confidenza;
- **hold**: massimo mobile sugli ultimi $H+1$ campioni (Hold, 0–50 ms);
- con lookahead: **rampa** lineare in dB di $A$ campioni (massimo mobile seguito da media mobile,
  senza altro ritardo) e attacco istantaneo; senza lookahead: **attacco** a un polo con costante
  scalata dall'Adaptive Attack;
- **rilascio** a un polo con costante scalata dall'Adaptive Release.

Dopo lo shaper, un **gate dei transienti** allineato con l'uscita moltiplica ogni riduzione per
$1-TG\cdot\mathrm{trans}$ (TG = Transient Protection/100, 0 se la guardia è disattivata). Il
fattore di rilascio adattivo $r$, calcolato a ogni passo di controllo sul canale guida (§5.1), parte
da 1 e vale ($a_r$ = Adaptive Release/100):

- $\times(1-0{,}6\,a_r)$ nelle fasi `Transition` e `Decay`;
- $\times\,\texttt{longEventRelease}\cdot(1+0{,}5\,a_r)$ per eventi più lunghi di 150 ms;
- $\times(1-0{,}5\,a_r\,P_{voiced})$ fuori dagli eventi;
- $\times\big(1-0{,}97\,S(\Delta_A;4,10)\big)$ sempre, dove $\Delta_A$ è di quanti dB la banda alta dell'audio
  **che sta uscendo** è sotto il massimo dell'evento (ritardo del lookahead): finita la sibilante, il
  rilascio diventa fino a trenta volte più rapido e non entra nella vocale. Attacco e corpo della
  sibilante non cambiano ([decisione 0011](../decisions/0011-release-into-vowels.md)).

Un rilascio terminato vale esattamente 0 sotto $10^{-6}$ dB, così il guadagno torna esattamente 1 e il
motore smette di calcolarlo. Sotto lo S Leveler le richieste a soglia sono sempre zero: quando anche tutto ciò che
gli shaper ricordano è zero, gli shaper e i filtri a soglia riposano, e ripartono puliti quando lo S Leveler si
spegne.

Il fattore d'attacco adattivo (solo senza lookahead) è $\kappa_a=1-0{,}7\,a_a\,S(\text{onset};4,12)$,
con $a_a$ = Adaptive Attack/100: gli attacchi più netti vengono seguiti più in fretta. Dettagli,
rampa e latenze in [`lookahead_engine.md`](lookahead_engine.md).

### 4.8 ZSSE: applicazione al segnale

Il commento di `ZydaProcessor.h` chiama le lane di elaborazione "ZSSE/ZRPE": ZRPE indica la
ricostruzione del segnale (IIR o STFT) dentro ZSCI e ZSSE, non un modulo separato. ZSSE comprende
questi metodi (la stessa numerazione è usata in [`technical_roadmap.md`](technical_roadmap.md)):

- **metodo A, filtri IIR dinamici, latenza zero** (`DynamicFilters.h`):
  - taglio dinamico $y=x-(1-g)\,\mathrm{BP}_{norm}(x;f_c,Q)$: profondità esatta $g$ al centro e
    $y\equiv x$ per $g=1$;
  - split dinamico come scaffale alto dinamico (SVF trapezoidale nella forma di shelving di Simper,
    $Q=1/\sqrt2$): guadagno 1 sotto la frequenza di split, $g$ sopra, metà dei dB alla frequenza di
    split, transizione monotona, nessuna esaltazione, $y\equiv x$ per $g=1$. La prima versione,
    $y=x-(1-g)\,\mathrm{HP}_4(x)$, è stata scartata perché esaltava la zona dello split
    ([`dsp_formulation.md` §8.2](../mathematics/dsp_formulation.md#82-split-dinamico));
  - guadagno a banda larga $y=g\,x$;
- **metodi B + C, STFT** (`SpectralEngine.h`): overlap-add pesato con finestre radice di Hann,
  passo $N/4$, latenza esattamente $N$; maschera prodotto di bande di tre forme (Bell, finestra a
  coseno rialzato in $\log_2 f$; Flat, tutti i bin; HighShelf, salita a coseno rialzato in
  $\log_2 f$), pavimento per bin, protezione dei picchi armonici persistenti mentre la voce è sonora;
  guadagni reali, quindi fase nulla in ogni frame. La maschera si calcola una volta per frame, e una banda a
  guadagno 1 non costa nulla;
- **metodo E, ibrido**: nella topologia Hybrid una parte della riduzione degli eventi molto severi
  passa dai tagli stretti a un guadagno a banda larga (broadband assist),
  $a=\text{BA}\cdot S(\sigma;0{,}6,1)\cdot\max(GR_s,GR_{sh})$, con BA = `broadbandAssist` della
  modalità e $\sigma$ severità allineata;
- il **metodo D** (transient-aware) è realizzato come gate dei transienti di ZLPE, non come
  separazione del segnale.

Topologie (`Processing`; con Auto decide la modalità):

| Processing | Percorso IIR | Percorso STFT |
|---|---|---|
| Wide Band | $y=x_L\cdot10^{-\min(GR_{bb}+GR_2,\,\text{Max})/20}$ | una banda Flat con lo stesso guadagno su tutti i bin, senza protezione armonica |
| Split Band | scaffale alto a $f_x=\max(f_{lo},\,\min(f_{ev},f_{typ,s})\,2^{-o})$, guadagno $10^{-\min(\max(GR_s,GR_{sh})+GR_2,\,\text{Max})/20}$ | una banda HighShelf con bordo $f_x$ e salita di 0,5 ottave, stesso guadagno |
| Multiband | tagli /s/, /sh/ e dello stadio 2 in cascata | tre bande Bell (/s/, /sh/, stadio 2) |
| Hybrid | come Multiband, più broadband assist | tre bande Bell più una banda Flat di assist |
| Spectral | convertito in Multiband fuori da High Quality e Ultra | tre bande Bell, senza assist |

Qui $x_L$ è l'ingresso ritardato di $L$, $o=0{,}6+0{,}8\,c$ ottave con $c$ = Character
Preservation/100, $f_{ev}$ il picco dell'evento allineato, $f_{typ,s}$ e $f_{typ,sh}$ i picchi tipici
del profilo e $f_{split}$ la frequenza di split adattiva già limitata all'intervallo di frequenza
(§5.6). Geometria dei filtri, aggiornata a ogni passo di controllo:

- taglio /s/: $Q_s=\operatorname{clamp}(\texttt{cutQ}\cdot2^{1-2c},0{,}3,8)$, centro sul baricentro
  d'energia della regione /s/ (in $\log_2 f$, levigato in 5 ms durante le sibilanti), limitato a
  $[f_{lo},f_{hi}]$;
- taglio /sh/: lo stesso con la regione /sh/ e $Q=0{,}8\,Q_s$;
- con $Q_s$ da 1,4 a 2,4 il centro passa gradualmente dal baricentro al picco $f_{ev}$, se cade in
  quella regione: un taglio largo deve coprire l'energia, uno stretto deve colpire il picco;
- taglio dello stadio 2: centro $f_{ev}$, $Q=4$;
- nella STFT le larghezze sono $2\,\mathrm{BW}(Q_s)$ e $2\,\mathrm{BW}(0{,}8\,Q_s)$ ottave, con
  $\mathrm{BW}(Q)=2\operatorname{asinh}(1/(2Q))/\ln2$ (banda a −3 dB di un passa-banda del 2°
  ordine), e 0,6 ottave per lo stadio 2.

La STFT si usa solo in High Quality e Ultra, e solo se il Processing effettivo è Spectral o Hybrid
oppure Phase = Linear; in ogni altro caso il percorso è IIR. Spectral o Linear richiesti in Zero
Latency, Low Latency o Balanced non attivano la STFT: Spectral diventa Multiband e il motore segnala
`spectralUnavailable` alla GUI. `linearPhaseActive` coincide con l'uso della STFT.

I due percorsi Split non hanno la stessa forma: lo scaffale IIR del 2° ordine passa da circa −0,8 dB
a 2 kHz a −5,9 dB a 8 kHz per una richiesta di −6 dB con $f_x$ = 3,25 kHz (circa due ottave di
transizione), mentre lo scaffale della STFT sale in mezza ottava attorno a $f_x$
([`dsp_formulation.md` §7.4 e §8.2](../mathematics/dsp_formulation.md#82-split-dinamico)).

## 5. ZSCI: coordinamento

`ZydaProcessor` possiede i canali di analisi (ZSCE, ZTPE, ZCFM, ZDCE), le lane di elaborazione
(ZLPE, ZSSE), il link stereo, il sidechain, gli ascolti, il profilo e la telemetria. `prepare()`
alloca; `process()` non alloca, non usa lock e non fa I/O (test `Real-time safety: no allocation in
process(), any mode`).

### 5.1 Modi stereo e link adattivo

| Stereo Mode | Analisi | Lane | Link $\ell$ | Riferimento voce |
|---|---|---|---|---|
| Linked | 2 (L, R) | 2 | Stereo Link/100 | condiviso, $\max(V_L,V_R)$ |
| Independent | 2 | 2 | 0 | condiviso |
| Adaptive Link | 2 | 2 | $\text{Stereo Link}/100\cdot S(\rho;0{,}2,0{,}7)$ | condiviso |
| Mid Only | 1, su $M=(L+R)/2$ | 1, su M | — | proprio |
| Side Only | 1, su $S=(L-R)/2$ | 1, su S | — | proprio |
| Dual Mono | 2 | 2 | 0 | proprio di ciascun canale |

Con un ingresso mono si usano sempre un'analisi e una lane, e così con due canali identici al bit, finché lo restano
(§3.2). Nei modi Mid e Side la componente non
elaborata passa dal ritardo dry e l'uscita è ricostruita come $L=M+S$, $R=M-S$.

Richieste di livello di una lane, con $d$ la propria e $d'$ quella dell'altro canale:

$$d_{lane}=\ell\,\max(d,d')+(1-\ell)\,d$$

per le richieste /s/, /sh/, stadio 2, banda larga e per le due richieste prima della guardia. Poi
le richieste /s/, /sh/, stadio 2 e quelle prima della guardia sono limitate a
$\lvert\text{Gain Floor}\rvert$ dB, quella a banda larga a Maximum Reduction. Il canale **guida** è
l'altro se $\ell>0{,}5$ e il suo $\max(D_s,D_{sh})$ supera il proprio: da lui vengono il picco
dell'evento, l'adattamento di rilascio e attacco. Transienti, presenza e severità della lane sono
$\max(\text{proprio},\,\ell\cdot\text{altro})$; la presenza, cioè
$\max(c_{proprio},\,\ell\cdot c_{altro})$, è anche la confidenza che tutti gli shaper della lane
applicano alle richieste di livello.

Coerenza (calcolata solo in Adaptive Link con due analisi) sui segnali di banda alta $u_L$, $u_R$,
cioè la somma delle uscite dei passa-banda da 2 kHz in su, con medie a un polo di $\tau$ = 30 ms:

$$\rho=\frac{\overline{u_Lu_R}}{\sqrt{\overline{u_L^2}\;\overline{u_R^2}+10^{-24}}}$$

È un coefficiente di correlazione a ritardo zero senza rimozione della media, in [−1, 1]. Con banda
alta coerente tra i canali (sorgente centrata) $\rho\to1$ e il link è pieno; con banda alta
decorrelata il link scende fino a 0 e i canali sono trattati in modo indipendente. Le soglie 0,2 e
0,7 sono una scelta di progetto. Il report di ricerca ricorda, per esempio, che un riverbero stereo
può attivare la detection in modo diverso su L e R (documentazione di E2Deesser).

### 5.2 Sidechain ed EQ del sidechain

- Il plugin espone un bus sidechain opzionale, mono o stereo (`PluginProcessor.cpp`).
- **Internal**: il rilevamento usa l'ingresso (o M/S). **External**: usa il sidechain (canale
  dell'analisi, o l'ultimo disponibile). **Blend**: $(1-k)\,x_{int}+k\,x_{ext}$ con $k$ = Sidechain
  Amount/100. Senza sidechain collegato, External e Blend ricadono su Internal. Nei modi Mid e Side
  anche il sidechain è convertito in M o S.
- **EQ del sidechain**, solo sul rilevamento: passa-alto del 2° ordine (SVF, $Q=1/\sqrt2$) a
  $\operatorname{clamp}(f,20,0{,}4f_s)$, attivo solo se Sidechain Low Cut > 20,5 Hz; passa-basso del
  2° ordine a $\operatorname{clamp}(f,200,0{,}45f_s)$, attivo solo se Sidechain High Cut < 19999 Hz.

### 5.3 Ascolto

| Listen | Uscita |
|---|---|
| Output | $\big(x_d+m\,(y-x_d)\big)\cdot g_{AG}\cdot g_{out}$ |
| Input | $x_d$ |
| Removed (Delta) | $x_d-y$ (senza Mix, Output e Auto Gain) |
| Preserved | $(g_{guard}-g_{req})\cdot\mathrm{BP}(x_d)$ |
| Sibilance Only | $\mathrm{BP}(x_d)\cdot\text{presenza}$ |
| Residual | $\mathrm{BP}(y)\cdot\text{presenza}$ |
| Detection | segnale di rilevamento (dopo sorgente ed EQ del sidechain) ritardato della latenza |

$x_d$ è l'ingresso ritardato della latenza, $y$ l'uscita della lane, $m$ = Mix/100. BP è un
passa-banda SVF normalizzato ($Q$ = 1,4) centrato sul picco dell'evento allineato;
$g_{guard}=10^{-\max(GR_s,GR_{sh})/20}$ usa le riduzioni effettive dopo il gate e
$g_{req}=10^{-\max(r_s,r_{sh})\cdot\text{gate}/20}$ le richieste prima di ZIG, combinate con la
confidenza e modellate come le altre, poi moltiplicate per il gate: Preserved fa sentire la parte
della banda che la guardia ha conservato.
La presenza è la confidenza dell'evento ritardata della latenza, quindi allineata all'uscita. Nei
modi Mid e Side la sonda mono è copiata su entrambi i canali. Listen non viene salvato nei preset
(`ParameterLayout.cpp`).

Le riduzioni usate da Preserved sono allineate al lookahead; una linea di ritardo (`guardDelay`) le
porta all'uscita con `c.latency - c.lookahead` campioni (0 nei modi IIR, $N/2$ nei modi STFT). Il
picco che centra le sonde è letto con ritardo pari alla latenza. Nella prima versione entrambi erano
$N/2$ campioni prima dell'uscita nei modi STFT.

### 5.4 Mix, Output e Auto Gain

- Mix lineare $x_d+m\,(y-x_d)$, con il dry allineato alla latenza; Output $g_{out}=10^{O/20}$ con
  $O\in[-24,24]$ dB.
- **Auto Gain** (confronto A/B a livello allineato). Con $E_{dry}=\sum_{ch}x_d^2$ ed
  $E_{out}=\sum_{ch}\big(x_d+m(y-x_d)\big)^2$, e solo quando $E_{dry}>10^{-8}$, le due energie sono
  mediate con un polo di $\tau$ = 2 s ($P_{dry}$, $P_{out}$) e il guadagno segue con $\tau$ = 0,5 s il
  valore

$$G^\star=\operatorname{clamp}\Big(10\log_{10}\frac{P_{dry}+10^{-20}}{P_{out}+10^{-20}},\;0,\;6\Big)\ \text{dB}.$$

  Compensa solo verso l'alto (da 0 a +6 dB) e solo nell'ascolto Output. Le costanti sono scelte di
  progetto.

### 5.5 Applicazione dei parametri e declick

- `setParameters()` memorizza i parametri; `process()` li confronta, all'inizio del blocco
  successivo, con quelli in uso, valore per valore su tutti i parametri di `ParameterSpecs.cpp`
  (`parametersDiffer()`). Il plugin chiama `setParameters()` a ogni blocco
  (`PluginProcessor::processBlock`), ma `applyConfig()` viene eseguito solo quando almeno un valore è
  cambiato.
- **Cambio di topologia**: cambiano la latenza, l'uso della STFT, il Processing effettivo, il
  Performance mode o lo Stereo Mode. Allora: dissolvenza lineare in uscita di 5 ms;
  `applyConfig()`; reset dei sei shaper di ogni lane e dei due motori STFT; silenzio per
  $w$ = latenza + ($N$ se STFT) campioni mentre il nuovo percorso si riempie; dissolvenza in entrata
  di 5 ms. Durante la transizione i nuovi parametri restano in attesa. Le grandezze di blocco
  (modo Mid/Side, sidechain attivo e quota di Blend, EQ del sidechain attivo, calcolo della
  coerenza) vengono ricalcolate subito dopo il cambio, anche a metà blocco.
- Gli altri cambi sono immediati e non azzerano filtri o rilevatori; con il lookahead Auto la rampa
  in corso viene conservata ([`lookahead_engine.md` §5](lookahead_engine.md#5-lookahead-auto)).
- Impostazioni cambiate prima del primo campione (il caricamento di una sessione) valgono subito, senza
  dissolvenza.
- Il plugin comunica la nuova latenza all'host da un timer a 20 Hz sul thread dei messaggi
  (`desiredLatency`); il bypass del plugin è una dissolvenza di 10 ms verso l'ingresso ritardato
  della latenza riportata.

### 5.6 Profilo di sibilanza e apprendimento

`SibilanceProfile` tiene quattro distribuzioni degli eventi della voce corrente, come istogrammi con
oblio esponenziale: ogni nuovo evento moltiplica i pesi precedenti per 0,97 (memoria efficace di
circa $1/(1-0{,}97)\approx33$ eventi). Gli eventi più brevi di 20 ms o `burstLike` sono ignorati.
Solo il primo canale di analisi alimenta il profilo e l'apprendimento: un profilo per voce, senza
contare due volte gli eventi presenti in entrambi i canali. Non è biometria: contiene solo quattro
statistiche acustiche.

| Istogramma | Bin |
|---|---|
| picco spettrale, separato in /s/ e /sh/ rispetto a $f_{split}$ | 24 bin da 1/6 d'ottava a partire da 1,5 kHz |
| livello massimo della banda alta rispetto alla voce | 60 bin da 1 dB a partire da −40 dB |
| tempo di salita | 50 bin da 2 ms |
| durata | 40 bin da 10 ms |

Le mediane, interpolate dentro il bin, si fondono con i prior: $x_{typ}=(1-w)\,x_{prior}+w\,\tilde x$,
con $w=\min(1,n/20)$ per livello e salita e $w=\min(1,n_s/10)$, $\min(1,n_{sh}/10)$ per i picchi /s/
e /sh/ ($n$ numero efficace di eventi). Prior: $f_{s}=6500\cdot2^{0{,}25v}$ Hz e
$f_{sh}=3500\cdot2^{0{,}15v}$ Hz ($v$ = Vocal Character/100), livello tipico −8 dB, salita 15 ms,
modificati dal controllo Sibilance Profile:

| Sibilance Profile | Effetto |
|---|---|
| Generic | prior da Vocal Character |
| Bright | prior 8000 Hz (/s/) e 4000 Hz (/sh/) |
| Dark | prior 5000 Hz e 3000 Hz |
| Strong Sibilance | soglia −3 dB, Adaptive Reduction ×0,6, livello tipico −4 dB |
| Soft Sibilance | soglia +3 dB, Adaptive Reduction ×1,3, livello tipico −12 dB |
| Long Sibilance | Event Duration ×1,5, persistenza ×2, rilascio ×1,4 |
| Short Sibilance | Event Duration ×0,7, persistenza ×0,5, rilascio ×0,7 |
| Custom | valori appresi (picchi /s/ e /sh/, livello tipico, salita), se esistono |

Usi del profilo:

- **frequenza di split adattiva**: $f_{split}=\operatorname{clamp}(\sqrt{f_{typ,s}\,f_{typ,sh}},3000,6500)$ Hz,
  aggiornata solo se cambia di più del 3 %, poi limitata a $[1{,}1f_{lo},\ \max(1{,}1f_{lo},0{,}8f_{hi})]$
  (`safeSplit()`: i limiti non si invertono mai, anche con un intervallo di frequenza stretto); con i
  prior predefiniti vale $\sqrt{6500\cdot3500}\approx$ 4770 Hz;
- **livello tipico** $\rho_{typ}$ (mediana del massimo della banda alta rispetto alla voce) per la
  severità di ZDCE, che confronta la stessa misura;
- **punto di partenza dei centri dei tagli**, finché non arriva la prima sibilante;
- **rampa del lookahead Auto**, dal tempo di salita tipico.

**Apprendimento** (`startLearning(seconds)`): un secondo profilo senza oblio raccoglie gli eventi; il
conto alla rovescia avanza solo mentre il livello del canale 0 supera di 10 dB il minimo della banda
alta. Alla fine le mediane diventano il profilo Custom (con i valori tipici correnti come ripiego e
120 ms per la durata), che il plugin salva con la sessione.

> **Nota sullo stato del codice.** La durata appresa (`custom.durationMs`) viene salvata con la
> sessione ma il motore non la usa.

### 5.7 Telemetria e meter

- **Telemetria** (`Telemetry.h`): 68 colonne per riga (descrittori, probabilità, stato dell'evento,
  ZCFM, richieste, riduzioni, frequenze dei tagli, ingresso e uscita; le ultime cinque per ZSLE e ZWSE:
  guadagno, livello previsto, riferimento di voce, frequenza e profondità del taglio), una riga ogni `decimation`
  campioni, per l'analisi e l'uscita del canale 0. È lo strumento di misura degli script in
  `Research/Python/`: `fit_classifier.py` usa una riga ogni 48 campioni a 48 kHz, cioè ogni ms.
- **Meter** di blocco (`ZydaMeters`): massimi di riduzione per regione, probabilità, confidenza e
  fase, vettore ZCFM e costo della guardia, livelli e picchi, correlazione d'uscita (stessa formula
  della coerenza, $\tau$ = 30 ms), descrittori principali, profilo, latenza, topologia effettiva,
  Auto Gain. La riduzione totale mostrata è $\min(\max(GR_s,GR_{sh})+GR_2,\ \text{Max})$, con Wide Band
  $\min(GR_{bb}+GR_2,\ \text{Max})$; con S Leveler si aggiunge la sua riduzione (non quando alza). Il meter `cIntell` e la colonna `c_intell` della telemetria
  riportano entrambi il minimo delle due regioni.

### 5.8 Il plug-in attorno al motore

`PluginProcessor` possiede un motore per **gruppo di canali** (`ChannelGroups`): uno stereo per ogni coppia di
diffusori specchiati, uno mono per il centro, nessuno per l'LFE, che riceve solo il ritardo. Mono e stereo sono un gruppo
solo; il massimo è 9.1.6. I meter seguono il gruppo con la sibilante più forte. Un motore che ha avuto solo silenzio
digitale per la sua latenza più un secondo, o che non ha ancora ricevuto il primo suono, non lavora
([decisione 0016](../decisions/0016-surround-and-silence.md)). Un blocco più grande di quello annunciato dall'host si
elabora in parti di quella misura, senza allocare.

Quando l'host ferma il plug-in (`setProcessing` del VST3) e quando passa dal tempo reale a un render
offline, i motori ripartono come nuovi (`ZydaProcessor::restart()`, senza allocare): nessun audio rimasto nelle linee di
ritardo, nessuna statistica della voce sentita prima. Restano le impostazioni e il profilo Custom.

`EditHistory` tiene annulla/ripeti e i due slot A/B come stati completi dei parametri: un gesto su una manopola, un preset o
un cambio di slot è un passo. I due slot si salvano con la sessione.

Il formato è uno solo, VST3, per scelta del proprietario.

## 6. Performance mode

| Performance | Lookahead massimo | Motore | $N$ a 44,1/48 · 88,2/96 · 176,4/192 kHz |
|---|---|---|---|
| Zero Latency | 0 ms | solo IIR, attacco a un polo | — |
| Low Latency | 5 ms | solo IIR | — |
| Balanced (predefinito) | 15 ms | solo IIR | — |
| High Quality | 30 ms | STFT se il Processing effettivo è Spectral o Hybrid, o se Phase = Linear; altrimenti IIR | 512 · 1024 · 2048 |
| Ultra | 30 ms | come High Quality | 1024 · 2048 · 4096 |

$N$ viene da `fftSizeFor()`: $512\,k$ (High Quality) o $1024\,k$ (Ultra), con $k$ che parte da 1 e
raddoppia finché $f_s/(48000\,k)>1{,}5$ (al massimo 8). La finestra resta così di 10,7–11,6 ms in
High Quality e di 21,3–23,2 ms in Ultra.

Latenza (`ZydaProcessor::latencyFor`, funzione pura che il plugin usa anche per riportarla all'host):

$$
L=\operatorname{lround}\!\big(\min(\ell_{scelta},\,\ell_{max})\cdot10^{-3}f_s\big),\qquad
\text{latenza}=\begin{cases}L & \text{percorso IIR}\\ \max(N/2,\,L)-N/2+N & \text{percorso STFT}\end{cases}
$$

con $\ell_{scelta}$ il lookahead scelto in ms (Auto = 10 ms, Custom = 0–30 ms), $\ell_{max}$ il
massimo del modo e `lround` che arrotonda le metà lontano da zero. In Zero Latency la latenza è
esattamente 0 per qualunque scelta, Auto compreso; in Low Latency Auto vale 5 ms. Le tabelle per
tutte le frequenze sono in [`lookahead_engine.md` §7](lookahead_engine.md#7-tabella-delle-latenze). Con S Leveler e
Listen Ahead la latenza totale è 300 ms in ogni modo.
La latenza dichiarata coincide con quella misurata con un impulso dopo il silenzio a 44,1, 48, 88,2,
96, 176,4 e 192 kHz in tutti e cinque i modi (test `Latency: reported value equals the measured
alignment in every performance mode`, con lookahead 10 ms e Processing Hybrid).

## 7. Le 10 modalità

Una modalità (`DeessMode`) è una strategia (`ModeStrategy`, restituita da `strategyFor()` in
`ZydaParameters.cpp`) che modifica la logica del motore; i controlli utente restano attivi e si
combinano con essa in `applyConfig()`. Valori predefiniti di `ModeStrategy`: Processing Hybrid,
`guardScale` 1, `naturalOffsetDb` 0, `adaptiveScale` 1, `thresholdOffsetDb` 0,
`onThresholdOffset` 0, `durationScale` 1, `releaseScale` 1, `persistenceScale` 1, `cutQ` 1,2,
`broadbandAssist` 0, `rangeLimitDb` 24, `longEventRelease` 1, `forceStage2` falso, `guardEnabled` e
`naturalFloorEnabled` veri.

| Modalità | Processing (con Auto) | Cambi rispetto ai valori predefiniti | Intento dichiarato nel commento del codice |
|---|---|---|---|
| Natural Vocal (predefinita) | Hybrid | guardScale 1,3; adaptiveScale 1,4; naturalOffsetDb +2; cutQ 0,9; rangeLimitDb 12 | moderata, carattere prima di tutto: sibilanti tipiche risparmiate, riduzione che satura presto sopra il livello naturale, tagli larghi |
| Precision Sibilance | Multiband | thresholdOffsetDb +3; onThresholdOffset +0,12; cutQ 2,4; durationScale 0,8 | solo le sibilanti più evidenti, taglio stretto che segue il picco |
| Wide Control | Split Band | onThresholdOffset −0,1; guardScale 0,8; cutQ 0,7 | controllo più ampio della regione sibilante e della banda alta aspra |
| Split-Band | Split Band | nessuno | — |
| Full-Band | Wide Band | rangeLimitDb 12; releaseScale 1,2 | — |
| Intelligent Hybrid | Hybrid | broadbandAssist 0,5; cutQ 1,4 | per evento: stretto per /s/ compatte, più largo per /sh/, aiuto a banda larga per gli eventi estremi ("un notch profondo e stretto è ciò che produce la lisca") |
| Broadcast | Multiband | guardScale 1,1; durationScale 0,8; releaseScale 0,8; longEventRelease 1,3; adaptiveScale 0,7 | parlato: costante, sicuro sulle occlusive, deciso sulle sibilanti lunghe |
| Singing | Hybrid | guardScale 1,2; durationScale 1,4; releaseScale 1,3; persistenceScale 1,6; longEventRelease 1,6; cutQ 1,0 | vocali cantate: armoniche protette, sibilanti lunghe con rilascio più lento e distribuito, niente fluttuazioni nelle note tenute |
| Aggressive Repair | Hybrid | forceStage2; guardScale 0,6; naturalOffsetDb −6; onThresholdOffset −0,12; broadbandAssist 0,6; cutQ 0,9 | registrazioni molto problematiche: range profondo, due stadi, bande più larghe, livello naturale più basso |
| Creative | Multiband | guardEnabled falso; naturalFloorEnabled falso; adaptiveScale 0; rangeLimitDb 40; cutQ 1,6 | estremo e controllato: niente guardia, niente pavimento naturale, fino a 40 dB |

Dove agisce ciascun campo (`applyConfig()`, `controlStep()`, `processLane()`):

| Campo | Effetto nel motore |
|---|---|
| `processing` | topologia quando Processing = Auto |
| `guardScale` | moltiplica $\lambda_f$, $\lambda_t$, $\lambda_h$ e, se `naturalFloorEnabled`, $\lambda_s$ |
| `naturalOffsetDb` | si somma a Natural Sibilance |
| `adaptiveScale` | moltiplica Adaptive Reduction (con il fattore del profilo); risultato limitato a [0, 1] |
| `thresholdOffsetDb` | si somma a Threshold (con l'offset del profilo) |
| `onThresholdOffset` | si somma a $\theta_{on}$ prima del limite [0,1; 0,9] |
| `durationScale` | moltiplica Event Duration ($d_{min}\ge1$ ms) |
| `releaseScale` | moltiplica Release |
| `persistenceScale` | moltiplica Event Persistence |
| `cutQ` | $Q$ dei tagli IIR e larghezza delle bande STFT, per $2^{1-2c}$ (Character Preservation), limitato a [0,3; 8]; la regione /sh/ usa $0{,}8\,Q$ |
| `broadbandAssist` | solo Hybrid: quota di $\max(GR_s,GR_{sh})$ spostata su un guadagno a banda larga quando la severità supera 0,6 |
| `rangeLimitDb` | limite di Range; Maximum Reduction effettivo $=\max(\text{Range},\,\min(\text{Max},\,\texttt{rangeLimitDb}+12))$ |
| `longEventRelease` | fattore di rilascio per eventi più lunghi di 150 ms, moltiplicato per $1+0{,}5\,a_r$ |
| `forceStage2` | attiva lo stadio 2 indipendentemente dal controllo Stage 2 |
| `guardEnabled` | se falso: tutti i pesi di ZIG a 0 e gate dei transienti a 0 |
| `naturalFloorEnabled` | se falso: livello naturale a −200 dB (nessuna saturazione) e $\lambda_s=0$ |

I valori sono scelte di progetto; gli intenti sono quelli dei commenti in `strategyFor()`, non
risultati di misura. I pesi effettivi di ZIG per modalità sono in
[`consonant_preservation.md` §4](consonant_preservation.md#4-dai-controlli-ai-pesi).

## 8. Parametri utente e comportamento del motore

I 57 parametri sono definiti una sola volta in `ParameterSpecs.cpp` (ID, nome, intervallo, valore
predefinito) e usati da plugin, preset, renderer offline e documentazione; il plugin aggiunge
`bypass`. Le percentuali sono divise per 100 prima dell'uso; i valori fuori intervallo vengono
limitati da `setParameter()`. Le lettere minuscole indicano il controllo normalizzato (per esempio
$g$ = Intelligibility Guard/100).

### 8.1 Globali e rilevamento

| ID (nome) | Intervallo (predefinito) | Effetto nel motore |
|---|---|---|
| `mode` (Mode) | 10 scelte (Natural Vocal) | strategia, §7 |
| `performance` (Performance) | 5 scelte (Balanced) | lookahead massimo, motore, $N$, §6 |
| `threshold` (Threshold) | −60…+10 dB (−12) | soglia $T$ di ZDCE, più gli offset di modalità e profilo |
| `thresholdMode` (Threshold Mode) | Relative, Absolute (Relative) | riferimento: livello della voce, oppure 0 dB di potenza media quadratica di banda |
| `sensitivity` (Sensitivity) | 0–100 % (50) | $\beta=4(s-0{,}5)$ sul logit sibilante, da −2 a +2 |
| `freqLow` (Frequency Low) | 1–12 kHz (2 kHz) | $f_{lo}=\operatorname{clamp}(\min(f_{low},0{,}8f_{high}),1000,12000)$: inizio della ricerca del picco e della regione /sh/, limite inferiore di centri e split |
| `freqHigh` (Frequency High) | 2–20 kHz (16 kHz) | $f_{hi}=\operatorname{clamp}(\max(f_{high},1{,}25f_{lo}),2000,20000)$: fine della ricerca del picco e della regione /s/, limite superiore dei centri |
| `scLowCut` (Sidechain Low Cut) | 20–8000 Hz (20) | passa-alto 12 dB/ottava sul rilevamento, attivo sopra 20,5 Hz |
| `scHighCut` (Sidechain High Cut) | 1–20 kHz (20 kHz) | passa-basso 12 dB/ottava sul rilevamento, attivo sotto 19999 Hz |
| `selectivity` (Spectral Selectivity) | 0–100 % (50) | $\hat P_{sib}=P_{sib}\,(1-\sigma\,(1-S(C;10,22)))+\max(0,0{,}5-\sigma)\,P_{nonsib}$, $C$ indice di sibilanza |
| `focus` (Detection Focus) | −100…+100 (0) | $t_s=T-4\varphi$, $t_{sh}=T+4\varphi$ |
| `vocalCharacter` (Vocal Character) | −100…+100 (0) | prior $6500\cdot2^{0{,}25v}$ e $3500\cdot2^{0{,}15v}$ Hz; Vocal Brightness $+0{,}2\max(0,v)$ |
| `transientSensitivity` (Transient Sensitivity) | 0–100 % (50) | $c_0=\operatorname{clamp}(0{,}6-0{,}5\,t_s,0{,}05,0{,}6)$, confidenza all'inizio dell'evento |
| `eventDuration` (Event Duration) | 5–80 ms (15) | $d_{min}$ della rampa di confidenza (per modalità e profilo, ≥ 1 ms) |
| `confidenceThreshold` (Confidence Threshold) | 0–100 % (50) | $\theta_{on}=\operatorname{clamp}(0{,}2+0{,}6\,c+\Delta,0{,}1,0{,}9)$, $\theta_{off}=0{,}6\,\theta_{on}$ |

### 8.2 Dinamica e lookahead

| ID (nome) | Intervallo (predefinito) | Effetto nel motore |
|---|---|---|
| `range` (Range) | 0–40 dB (8) | limite per regione dello stadio 1 e della richiesta a banda larga, a sua volta limitato a `rangeLimitDb` |
| `ratio` (Ratio) | 1–20 (4) | pendenza $1-1/R$ della curva statica |
| `knee` (Knee) | 0–24 dB (6) | larghezza $K$ del ginocchio |
| `attack` (Attack) | 0–20 ms (1) | con lookahead: rampa $A=\min(L,\max(1,\operatorname{lround}(t_a f_s)))$, e la finestra della confidenza diventa $L-A$; senza: attacco a un polo con $\tau=t_a\,\kappa_a$ |
| `release` (Release) | 5–500 ms (40) | $\tau_R=\max(0{,}5\ \text{ms},t_r)$ per modalità, profilo e fattore adattivo |
| `hold` (Hold) | 0–50 ms (5) | massimo mobile su $H+1$ campioni, $H=\operatorname{lround}(t_h f_s)$ |
| `maxReduction` (Maximum Reduction) | 0–40 dB (18) | limite totale $\max(\text{Range},\min(\text{Max},\texttt{rangeLimitDb}+12))$: limita lo stadio 2, i guadagni Wide e Split (IIR e STFT) e la richiesta a banda larga |
| `adaptiveAttack` (Adaptive Attack) | 0–100 % (50) | solo senza lookahead: $\kappa_a=1-0{,}7\,a_a\,S(\text{onset};4,12)$ |
| `adaptiveRelease` (Adaptive Release) | 0–100 % (50) | fattore di rilascio $r$, §4.7 |
| `persistence` (Event Persistence) | 0–100 ms (15) | tempo sotto $\theta_{off}$ prima della fine dell'evento (per modalità e profilo) |
| `gainFloor` (Gain Floor) | −60…−3 dB (−30) | limita le richieste /s/, /sh/ e dello stadio 2 a $\lvert\text{floor}\rvert$ dB; guadagno minimo per bin nella STFT |
| `lookahead` (Lookahead) | Off, 1, 2, 5, 10, 15, 20, 30 ms, Custom, Auto (5 ms) | $L$, limitato dal Performance mode; Auto = 10 ms con rampa adattiva |
| `lookaheadCustom` (Lookahead Custom) | 0–30 ms (5) | valore usato con Custom |

### 8.3 Preservazione

| ID (nome) | Intervallo (predefinito) | Effetto nel motore |
|---|---|---|
| `consonantProtection` (Consonant Protection) | 0–100 % (50) | il fattore $2c$ moltiplica $\lambda_f$ e $\lambda_t$ (50 % = neutro) |
| `fricativeProtection` (Fricative Protection) | 0–100 % (60) | $\lambda_f=8\,g\,(2c)\,f$ |
| `transientProtection` (Transient Protection) | 0–100 % (60) | $\lambda_t=12\,g\,(2c)\,t$; profondità del gate dei transienti $TG=t$ |
| `harmonicPreservation` (Harmonic Preservation) | 0–100 % (60) | $\lambda_h=6\,g\,h$; protezione armonica della STFT $p_h=h$ per la sonorità |
| `vocalBrightness` (Vocal Brightness) | 0–100 % (50) | $B=\operatorname{clamp}_{[0,1]}(b+0{,}2\max(0,v))$ nel fattore $1-B\,P_{voiced}(1-P_{sib})$ |
| `intelligibilityGuard` (Intelligibility Guard) | 0–100 % (60) | $g$, comando principale di tutti i pesi; $\lambda_s=8g$ |
| `characterPreservation` (Character Preservation) | 0–100 % (50) | $Q\cdot2^{1-2c}$: più carattere, tagli più larghi; distanza dello split sotto il picco $0{,}6+0{,}8c$ ottave |
| `naturalSibilance` (Natural Sibilance) | −30…0 dB (−14) | livello naturale $N$ (più l'offset della modalità): $E_{nat}=\rho-N$, per lo stadio 2 sul livello che resta dopo lo stadio 1 |
| `adaptiveReduction` (Adaptive Reduction) | 0–100 % (40) | $AR$ (per modalità e profilo) |

### 8.4 Elaborazione, stereo, sidechain e uscita

| ID (nome) | Intervallo (predefinito) | Effetto nel motore |
|---|---|---|
| `processing` (Processing) | Auto, Wide Band, Split Band, Multiband, Spectral, Hybrid (Auto) | topologia, §4.8; Spectral diventa Multiband fuori da High Quality e Ultra |
| `phase` (Phase) | Minimum, Linear (Minimum) | Linear attiva la STFT in High Quality e Ultra; negli altri modi segnala `spectralUnavailable` e non cambia l'audio |
| `stage2` (Stage 2) | Off, On (Off) | attiva lo stadio 2 (sempre attivo in Aggressive Repair) |
| `stage2Threshold` (Stage 2 Threshold) | −6…+12 dB (3) | soglia dello stadio 2 sopra la soglia della regione |
| `stage2Range` (Stage 2 Range) | 0–18 dB (6) | limite dello stadio 2 |
| `profile` (Sibilance Profile) | 8 scelte (Generic) | prior e fattori, §5.6 |
| `stereoMode` (Stereo Mode) | 6 scelte (Linked) | §5.1 |
| `stereoLink` (Stereo Link) | 0–100 % (100) | $\ell$ in Linked e Adaptive Link |
| `sidechain` (Sidechain) | Internal, External, Blend (Internal) | sorgente del rilevamento, §5.2 |
| `sidechainAmount` (Sidechain Amount) | 0–100 % (100) | peso del sidechain esterno in Blend |
| `output` (Output) | −24…+24 dB (0) | guadagno d'uscita (solo ascolto Output) |
| `mix` (Mix) | 0–100 % (100) | miscela dry/wet allineata |
| `autoGain` (Auto Gain) | Off, On (Off) | §5.4 |
| `listen` (Listen) | 7 scelte (Output) | §5.3; escluso dai preset |
| `bypass` (Bypass, solo plugin) | Off, On (Off) | dissolvenza di 10 ms verso l'ingresso ritardato della latenza |

### 8.5 Stadi facoltativi

Aggiunti in fondo all'elenco in 0.3.0 (l'ultimo in 0.5.0): sessioni e preset precedenti non li contengono e partono
dai valori predefiniti, cioè spenti.

| ID (nome) | Intervallo (predefinito) | Effetto nel motore |
|---|---|---|
| `leveler` (S Leveler) | Off, On (Off) | attiva ZSLE al posto degli stadi a soglia |
| `levelerTarget` (S Level) | −20…0 dB (−12) | livello voluto $T$ delle sibilanti rispetto alla voce |
| `levelerEvenness` (S Evenness) | 0–100 % (100) | $e$: 100 = tutte uguali, 0 = si sposta solo la sibilante tipica |
| `levelerLift` (Lift Soft S) | 0–6 dB (3) | $U$: quanto può salire una sibilante debole |
| `whistle` (De-Whistle) | Off, On (Off) | attiva ZWSE |
| `whistleAmount` (Whistle Amount) | 0–100 % (100) | $A$: quota della sporgenza tolta |
| `levelerLookahead` (Listen Ahead) | Off, 300 ms (Off) | Listen Ahead: un guadagno esatto per S, sentita fino alla fine |

**Engine** (dalla 0.6.0, in fondo all'elenco; chi non lo contiene si apre con Classic):

| ID (nome) | Scelte (predefinita) | Effetto nel motore |
|---|---|---|
| `engine` (Engine) | Classic, Neural, Studio (Classic) | chi trova le sibilanti: ZSCE e ZTPE; la rete dal vivo, a qualunque latenza; la rete Studio, circa 170 ms (in Zero e Low Latency quella dal vivo) |

Con S Leveler acceso 19 controlli non hanno effetto ([`sibilance_leveler.md` §7](sibilance_leveler.md#7-che-cosa-sostituisce)).

## 9. Limiti e riferimenti

Che cosa questo documento **non** afferma:

- nessuna superiorità percettiva rispetto ad altri de-esser: il confronto a parità di lavoro è una misura
  ([`rivals.md`](../../Research/Reports/rivals.md)), non un ascolto;
- il classificatore appreso è verificato su parlato inglese letto, registrato con un solo tipo di
  microfono, con etichette di fono automatiche, e su canto di sole vocali; non su canto reale con
  consonanti etichettate né su altre lingue (`Research/Reports/classifier_fit.md`);
- soglie, pesi della guardia e fattori delle modalità sono scelte di progetto da validare
  all'ascolto;
- le misure di CPU sono in [`perf.md`](../../Research/Reports/perf.md).

Proprietà citate e test che le verificano (`Tests/`):

| Proprietà | Test |
|---|---|
| latenza dichiarata = latenza misurata, 6 frequenze × 5 modi | `Latency: reported value equals the measured alignment in every performance mode` |
| Range 0 = ritardo bit-exact nei percorsi IIR | `Transparency: with Range 0 the IIR modes are bit-exact delays of the input` |
| nessuna allocazione in `process()` | `Real-time safety: no allocation in process(), any mode` |
| invarianza alla dimensione del blocco (parametri fissi) | `Block-size invariance: the result does not depend on the host block size` |
| ricostruzione STFT con ritardo esatto $N$ | `ZSSE: STFT path reconstructs the input delayed by exactly N samples` |
| taglio e split bit-exact a guadagno 1, profondità esatta al centro | `ZSSE: dynamic cut and split are bit-exact at unity gain and exact at the centre` |
| forma chiusa di ZIG uguale al minimo per forza bruta | `ZIG: closed form equals a brute-force minimisation of the cost` |
| rampa ZLPE completa quando l'evento raggiunge l'uscita | `ZLPE: a lookahead demand is reached exactly when the event reaches the output` |
| confidenza raggiunta dopo l'inizio dell'evento contata dal primo campione | `ZLPE: confidence reached later in the event counts from its first sample (event anticipation)` |
| split come scaffale monotono, senza esaltazione | `ZSSE: the dynamic split is a monotonic shelf: no boost anywhere` |
| ZSLE: sibilanti forti e deboli al livello chiesto, un guadagno per sibilante | `S Leveler: loud and soft sibilants end up at the level asked for`, `S Leveler: one gain per sibilant, and Lift limits the raise` |
| ZSLE: i controlli attenuati nell'editor non hanno davvero effetto | `S Leveler: the controls the editor dims really change nothing while it is on` |
| ZWSE: il fischio se ne va, la sibilante resta, le vocali sono identiche bit per bit | `De-Whistle: the whistle goes, the sibilant stays`, `De-Whistle: a clean sibilant and a vowel are left alone` |
| i due stadi insieme: la sibilante senza fischio è ancora al livello chiesto | `Both stages: a whistling sibilant without its whistle is still at the level asked for` |
| Listen Ahead: latenza 300 ms, un guadagno per S, vocali identiche bit per bit | `Listen Ahead: every sibilant heard to its end gets one exact gain, its first milliseconds included` |
| due canali uguali: un'analisi, stessa uscita al bit, anche dopo che si separano | `Twin channels: one analysis for two equal inputs, the same output to the last bit, also after they part` |
| dentro un evento una richiesta che cresce è servita dall'inizio | `ZLPE: inside an event a rising request is met from the event's start (level anticipation)` |
| surround: ogni coppia come il plug-in stereo, il centro come quello mono, l'LFE solo ritardato | `Surround: a pair sounds like the stereo plug-in, the centre like the mono one, the LFE is only delayed` |
| dopo uno stop non esce nulla di vecchio, e un render offline non dipende da ciò che si è suonato prima | `Restart: nothing old comes out after a stop, and an offline render does not depend on what was played before` |
| i motori riposano sul silenzio, e il render non dipende dai blocchi vuoti prima | `Silence: engines rest on it, and a render does not depend on the silent blocks before it` |
| i due stadi non cambiano la latenza e si accendono senza clic | `Optional stages: switching them never changes the latency`, `Optional stages: switching them on and off is silent, and off means off` |

Riferimenti (solo fonti presenti nel report di ricerca):

- Forrest, Weismer, Milenkovic & Dougall (1988), "Statistical analysis of word-initial voiceless
  obstruents: preliminary data", J. Acoust. Soc. Am. (PubMed 3411039).
- Giannoulis, Massberg & Reiss (2012), "Digital Dynamic Range Compressor Design — A Tutorial and
  Analysis", J. Audio Eng. Soc. 60(6).
- Jongman, Wayland & Wong (2000), "Acoustic characteristics of English fricatives", J. Acoust. Soc.
  Am. 108(3):1252–1263; numeri dal working paper del 1998 sullo stesso corpus (Zenodo 3733338).
- Koenig, Shadle, Preston & Mooshammer (2013), "Toward improved spectral measures of /s/: results
  from adolescents" (PMC4457315).
