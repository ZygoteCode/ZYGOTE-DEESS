# ZYGOTE DEESS — Analisi competitiva dei de-esser

Documento di ricerca, non materiale promozionale. È una sintesi delle note di ricerca del 20 dicembre 2026 contenute in
`research_notes/Sibilanti concorrenti scienza e fonici/` (`competitors_primary.md`, `competitors_secondary_modular.md`;
per le segnalazioni degli utenti `user_pain_points.md`). Nessun fatto, numero o riferimento è stato aggiunto rispetto
alle note: ogni fatto porta accanto la fonte indicata nelle note stesse.

## Nota sui marchi

Tutti i nomi di prodotti e di aziende citati in questo documento (tra cui FabFilter Pro-DS, Waves Sibilance, Waves
Renaissance DeEsser, Slate Digital FG-DS 902, Eiosis E2Deesser, SSL DeEss, iZotope RX, Sonnox Oxford SuprEsser,
TDR Nova, oeksound soothe2 e soothe3, Kilohearts Snapin, Multipass e Snap Heap, dbx 902) appartengono ai rispettivi
proprietari. Sono usati solo per identificare i prodotti e confrontarli sul piano tecnico; l'uso non implica
affiliazione né approvazione da parte dei proprietari.

## Come leggere questo documento

- **Fatto documentato**: affermazione con link alla fonte pubblica (manuale, pagina prodotto, recensione).
- **(Inferenza)**: deduzione delle note di ricerca, non verificata; non va trattata come un fatto.
- **(da snippet)**: visto solo come estratto di un motore di ricerca; la pagina non è stata letta per intero.
- **non trovato**: cercato nelle fonti pubbliche consultate senza risultato; non significa che il dato non esista.
- **[OPINIONE]**: giudizio di un recensore o di un utente.
- **Claim**: dichiarazione del produttore. Le note non hanno trovato test indipendenti che confermino i claim di
  trasparenza o di preservazione della voce citati qui.
- I testi dei manuali sono parafrasati in italiano; nomi di prodotti e di parametri restano in originale.

## Metodo e limiti

- Solo fonti pubbliche: manuali ufficiali, pagine prodotto, recensioni di settore. Nessun tentativo di reverse
  engineering: si descrive solo ciò che produttori e recensori dichiarano.
- Questo documento non contiene misure né test d'ascolto propri.
- Le note non hanno trovato confronti ciechi o misure oggettive indipendenti tra questi prodotti, né cifre di consumo
  CPU pubblicate da alcun produttore.
- Alcune pagine non erano raggiungibili (HTTP 403 o timeout): il limite è indicato nel punto in cui il dato serve.

## Indice

1. Schede prodotto (11)
2. Confronto trasversale: latenza e lookahead, tempi, paradigmi di detection, monitoraggio, stereo
3. Cosa replica e cosa non replica una catena di processori generici
4. Implicazioni per ZYGOTE DEESS
5. Lacune aperte

---

## 1. Schede prodotto

Ogni scheda riporta versione e data, la tabella Detection / Processing / Temporal / Spectral / Preservation / Stereo /
Monitoring / Performance / Limitations, altri fatti utili, le inferenze delle note (etichettate) e le lacune.

### 1.1 FabFilter Pro-DS

**Versione e data.** 1.32 del 16 aprile 2026 — [FF download](https://www.fabfilter.com/download); il 19 marzo 2026
un aggiornamento con soli bug fix d'interfaccia — [FF news](https://www.fabfilter.com/news/1773907200/all-plug-ins-updated-with-bug-fixes).
Le versioni 1.01–1.03 risalgono al 2012–2013 secondo un changelog aggregato visto solo come snippet (Softpedia, HTTP 403) —
[Softpedia](https://www.softpedia.com/progChangelog/FabFilter-Pro-DS-Changelog-223483.html). Storico ufficiale completo: non trovato.

**Scopo dichiarato.** Ridurre "s" e "t" diventate eccessive dopo compressione, saturazione o limiting — [FF help index](https://www.fabfilter.com/help/pro-ds).

| Asse | Fatti documentati |
|---|---|
| Detection | Due modi. *Single Vocal*: algoritmo proprietario che, secondo il manuale, separa la sibilanza dalla non sibilanza. *Allround*: il trigger dipende solo dalla banda scelta con i filtri e dalla Threshold, pensato per mix interi — [FF help, Basic controls](https://www.fabfilter.com/help/pro-ds/using/basiccontrols). Allround serve anche come limitazione delle alte frequenze su batteria o mix — [FF product page](https://www.fabfilter.com/products/pro-ds-de-esser-plug-in). Threshold = livello di side-chain oltre il quale scatta la riduzione; un meter circolare mostra il segnale filtrato (ed eventualmente con link stereo) usato per la detection — [Basic controls](https://www.fabfilter.com/help/pro-ds/using/basiccontrols). Side-chain esterno selezionabile; esempio d'uso: una traccia vocale pulita come chiave per de-essare una voce molto processata — [FF help, Advanced controls](https://www.fabfilter.com/help/pro-ds/using/advancedcontrols). |
| Processing | Range scala la riduzione rilevata entro un massimo desiderato — [Basic controls](https://www.fabfilter.com/help/pro-ds/using/basiccontrols). Wide/Full Band abbassa tutto il segnale; Split Band attenua solo le alte, con frequenza di split fissata automaticamente dal passa-alto del side-chain — [Advanced controls](https://www.fabfilter.com/help/pro-ds/using/advancedcontrols). Split band a fase lineare — [product page](https://www.fabfilter.com/products/pro-ds-de-esser-plug-in). Compressione/limitazione program-dependent con elaborazione interna a 64 bit — [FF help index](https://www.fabfilter.com/help/pro-ds). In Single Vocal, con Threshold a -INF dB tutte le sibilanti vengono ridotte circa della stessa quantità, fissata da Range — [Basic controls](https://www.fabfilter.com/help/pro-ds/using/basiccontrols). |
| Temporal | Lookahead fino a 15 ms, circa 10 ms suggerito come punto di partenza sulle voci; con lookahead attivo la latenza è 15 ms più una piccola quota extra con oversampling o split band; con lookahead off, Wide Band e oversampling off la latenza è zero — [Advanced controls](https://www.fabfilter.com/help/pro-ds/using/advancedcontrols). Nessun attack/release/hold regolabile: SOS nota l'assenza di costanti di tempo ma ritiene che l'algoritmo le renda superflue — [Sound On Sound, Sam Inglis, gen 2013](https://www.soundonsound.com/reviews/fabfilter-pro-ds); Tape Op: nessun release regolabile, tempi program-dependent — [Tape Op #94, Dave Hidek](https://tapeop.com/reviews/gear/94/pro-ds-plug-in). |
| Spectral | Filtri HP/LP di detection su qualsiasi intervallo tra 2 e 20 kHz; secondo il manuale le "s" normali stanno intorno a 8–10 kHz; analizzatore di spettro real-time nella barra dei filtri — [Basic controls](https://www.fabfilter.com/help/pro-ds/using/basiccontrols). L'analizzatore mostra lo spettro dopo il filtraggio — [FF help, Metering](https://www.fabfilter.com/help/pro-ds/using/metering). |
| Preservation | Claim: individua la sibilanza nelle voci e la attenua in modo trasparente — [FF help index](https://www.fabfilter.com/help/pro-ds). Consiglio del manuale: lasciare intatta parte del transiente iniziale aiuta a mantenere una "s" naturale — [Advanced controls](https://www.fabfilter.com/help/pro-ds/using/advancedcontrols). Tape Op attribuisce allo split band a fase lineare la conservazione dell'integrità delle alte — [Tape Op #94](https://tapeop.com/reviews/gear/94/pro-ds-plug-in). |
| Stereo | Stereo Link 0–100% (da canali indipendenti a stessa riduzione su entrambi); oltre, mid-only o side-only (pulsante Mid/Side, solo versione stereo); mid-only per una voce solista centrata in mastering, side-only per cori panoramicati — [Advanced controls](https://www.fabfilter.com/help/pro-ds/using/advancedcontrols). |
| Monitoring | Audition Triggering (ascolto dei punti in cui il de-esser interviene) e Audition Sidechain (ascolto del segnale di trigger, anche dopo link/mid-side) — [Basic controls](https://www.fabfilter.com/help/pro-ds/using/basiccontrols); [Advanced controls](https://www.fabfilter.com/help/pro-ds/using/advancedcontrols). Display di livello scorrevole (parti non toccate semitrasparenti, riduzione in verde chiaro, guadagno risultante in verde scuro); meter di uscita e di gain change — [Metering](https://www.fabfilter.com/help/pro-ds/using/metering). Nessun pulsante "delta" dedicato citato nelle pagine consultate. |
| Performance | Oversampling 2x o 4x per ridurre l'aliasing dei cambi di guadagno rapidi, più utile quando il de-esser scatta spesso e con Range alti; aggiunge una piccola latenza e più CPU — [FF help, Oversampling](https://www.fabfilter.com/help/pro-ds/using/oversampling). Oversampling fino a 4x a fase lineare; ottimizzazione SSE, grafica GPU, interpolazione dei parametri, automazione sample-accurate; VST/VST3/AU/AAX Native/AudioSuite/CLAP; Windows 11–Vista, macOS 10.13+ Intel/Apple Silicon — [product page](https://www.fabfilter.com/products/pro-ds-de-esser-plug-in). Cifre CPU: non trovate. |
| Limitations | Niente attack/release manuali (Tape Op lo confronta sfavorevolmente con iZotope e Sonnox) — [Tape Op #94](https://tapeop.com/reviews/gear/94/pro-ds-plug-in). SOS: l'automazione manuale può ancora dare risultati migliori; su un sax in ducking di 8–10 dB una perdita udibile di "aria" — [SOS](https://www.soundonsound.com/reviews/fabfilter-pro-ds). Split band + lookahead: un utente riporta circa 20 ms con lookahead a 1 ms e lo staff risponde che è normale (da snippet del forum ufficiale, pagina non aperta) — [FF forum](https://prod.fabfilter.com/forum/add-comment/1729). |

**Altri fatti.** [OPINIONE di recensore] SOS: su due cantanti maschi molto sibilanti stesso risultato di E2 con
automazione, ma molto più in fretta; su una voce femminile da domare poco, il risultato più naturale tra i plug-in a
disposizione del recensore — [SOS](https://www.soundonsound.com/reviews/fabfilter-pro-ds). Raccomandazioni del manuale:
Wide Band spesso adatto alle voci singole, Split Band ai mix; in mastering Allround + Split Band come limitatore di alte
seguito da un high shelf — [Advanced controls](https://www.fabfilter.com/help/pro-ds/using/advancedcontrols).

**Inferenze delle note (non fatti).**
- (Inferenza) La latenza fissa di 15 ms con lookahead attivo, indipendente dal valore del knob, fa pensare a una linea di
  ritardo dimensionata sul massimo, così che la compensazione del DAW non cambi muovendo il knob.
- (Inferenza) Il fatto che con Threshold a -INF la riduzione diventi uniforme suggerisce un classificatore separato dal
  confronto di livello; l'algoritmo non è pubblico: nessuna conclusione possibile.
- (Inferenza) Lo split a fase lineare legato al passa-alto implica un crossover complementare con latenza aggiuntiva e
  possibile pre-ringing ai bordi della banda; nessuna fonte lo quantifica.
- (Inferenza) La mancanza di release regolabile suggerisce tempi adattivi di default ma esposti all'utente esperto.

**Lacune.** Range numerici di Threshold e Range; latenza esatta di split band e oversampling (solo "piccola"); indicazioni
del manuale su voci maschili/femminili, brillanti o compresse (pagina Quick start in timeout); cifre CPU; storico
versioni ufficiale.

### 1.2 Waves Sibilance

**Versione e data.** Lanciato a novembre 2018 (comunicato del 26 novembre 2018) — [ProSoundWeb](https://www.prosoundweb.com/waves-introduces-sibilance-plugin/).
Disponibile nelle release Waves V10–V17 (dato del riepilogo delle note, senza link specifico); build esatta nel 2026
non trovata (solo "V17" come release Waves).

| Asse | Fatti documentati |
|---|---|
| Detection | Il manuale descrive la tecnologia "Organic ReSynthesis", che scompone il suono in elementi di base (per esempio pitch, formant, amplitude, carrier) prima del processing, e dichiara di usare l'elemento "Formant Weight" per detection e manipolazione — [Waves Sibilance User Guide (PDF)](https://assets.wavescdn.com/pdf/plugins/sibilance.pdf). Detection Width (Narrow 0 – Wide 100, default 50%): stretto per le S, più largo per le SH; troppo stretto lascia sfuggire la sibilante, troppo largo rileva suoni non sibilanti — [User Guide](https://assets.wavescdn.com/pdf/plugins/sibilance.pdf). La pagina prodotto associa lo stretto ai transienti "ess" e il largo ai suoni "shh"; la "detection variabile" citata è lo stesso controllo Detection Width, non un selettore separato — [Waves product page](https://www.waves.com/plugins/sibilance). Il comunicato parla di filtri spettrali che identificano burst indesiderati di energia sibilante — [ProSoundWeb, 26 nov 2018](https://www.prosoundweb.com/waves-introduces-sibilance-plugin/). Tutorial Waves: la tecnologia separa vocali e formanti dal contenuto sibilante; Detection è paragonata a un Q o a una larghezza — [Waves tutorial, Dave Darlington, 21 gen 2019](https://waves.com/how-to-de-ess-vocals-sibilance-plugin-tutorial). |
| Processing | Threshold -80…0 dB (default -12,5 dB); Range 0…-48 dB (default -14 dB) = attenuazione massima — [User Guide](https://assets.wavescdn.com/pdf/plugins/sibilance.pdf). La pagina prodotto dice che ogni suono viene scomposto in elementi come carrier ed envelope, in contrapposizione ai de-esser che agiscono come compressori a banda stretta — [product page](https://www.waves.com/plugins/sibilance). Claim del comunicato: separa la sibilanza lasciando intatto il resto del segnale — [ProSoundWeb](https://www.prosoundweb.com/waves-introduces-sibilance-plugin/). |
| Temporal | Lookahead On/Off (default Off): migliora la detection e aggiunge 12 ms di latenza; tabella del manuale: 529 campioni a 44,1/48 kHz, 1152 a 88,2/96 kHz, 0 senza lookahead — [User Guide](https://assets.wavescdn.com/pdf/plugins/sibilance.pdf). La pagina prodotto dà invece 529 (44,1), 576 (48), 1058 (88,2), 1152 (96 kHz), cioè 12 ms esatti a ogni frequenza — [product page](https://www.waves.com/plugins/sibilance). Componenti Sibilance-Live mono/stereo a latenza zero, senza lookahead, consigliati dal produttore per evitare cambi dinamici di latenza — [User Guide](https://assets.wavescdn.com/pdf/plugins/sibilance.pdf). Nessun attack/release/hold nel manuale. |
| Spectral | Nessun controllo di frequenza esplicito, solo Detection Width. Mode 0 (Wide) = attenuata tutta la banda del suono rilevato; 100 (Split) = solo sopra 4 kHz; valori intermedi sfumano tra i due; valori bassi per SH, alti per S — [User Guide](https://assets.wavescdn.com/pdf/plugins/sibilance.pdf). |
| Preservation | Claim: mantiene timbro, durata e risonanza naturale del suono originale — [User Guide](https://assets.wavescdn.com/pdf/plugins/sibilance.pdf); mantiene la brillantezza togliendo l'asprezza e conserva il tono anche con de-essing pesante — [product page](https://www.waves.com/plugins/sibilance); regge anche un EQ aggressivo che schiarisce molto la voce — [ProSoundWeb](https://www.prosoundweb.com/waves-introduces-sibilance-plugin/). Nessun test indipendente trovato che verifichi questi claim. |
| Stereo | Componenti Mono e Stereo; nessun controllo di link stereo o mid/side nel manuale; la pagina prodotto elenca solo mono e stereo — [User Guide](https://assets.wavescdn.com/pdf/plugins/sibilance.pdf); [product page](https://www.waves.com/plugins/sibilance). |
| Monitoring | Monitor On: si ascoltano solo i suoni sibilanti (anteprima del materiale rilevato/rimosso); Off: segnale processato. Grafico: sibilanti rilevate in giallo sulla forma d'onda, soglia con due linee verdi, riduzione effettiva con una linea gialla sulla scala Range — [User Guide](https://assets.wavescdn.com/pdf/plugins/sibilance.pdf); grafico informativo su occorrenza e quantità del de-essing — [product page](https://www.waves.com/plugins/sibilance). |
| Performance | Latenza 0 o 12 ms (vedi Temporal). Fino a 96 kHz; Windows 10/11 64 bit, macOS 14–27, Intel o Apple Silicon, 16 GB RAM (requisito generico Waves) — [product page](https://www.waves.com/plugins/sibilance). Cifre CPU: non trovate. |
| Limitations | Il produttore raccomanda l'uso su singoli strumenti o voci, non su mix — [User Guide](https://assets.wavescdn.com/pdf/plugins/sibilance.pdf). Non documentati nel manuale: side-chain esterno, frequenza libera, attack/release, link stereo, M/S. Le due tabelle di latenza ufficiali non coincidono (vedi Temporal). Aneddoti di forum non verificati (solo snippet): utenti che passano al Weiss De-Esser quando Sibilance non funziona; lamentele di "lisp" riferite soprattutto al vecchio Waves DeEsser — [KVR forum "Lispy de esser"](https://www.kvraudio.com/forum/viewtopic.php?p=7819453). Nessuna recensione tecnica indipendente (SOS, MusicTech ecc.) trovata. |

**Inferenze delle note (non fatti).**
- (Inferenza) "Carrier and envelope" e "Formant Weight" descrivono un modello sorgente-filtro: è plausibile che la
  detection valuti dove si concentra l'energia dell'inviluppo spettrale e che Detection Width ne regoli l'estensione.
- (Inferenza) Se l'attenuazione rimodella l'inviluppo mantenendo l'eccitazione, si spiegherebbe il claim sulla
  brillantezza; un'elaborazione a frame è compatibile con un lookahead costante in millisecondi (12 ms a ogni sample rate).
- (Inferenza) Mode sembra un crossfade continuo tra guadagno full-band e guadagno sopra 4 kHz: idea UX di un solo knob.
- (Ipotesi da testare) Un'elaborazione a frame potrebbe sfumare i burst rapidi di /t/ e /k/; nessuna fonte lo documenta:
  va misurato nei benchmark di ZYGOTE DEESS.

**Lacune.** Algoritmo reale di Organic ReSynthesis e definizione di "Formant Weight" (non pubblici); build esatta 2026;
consumo CPU; recensioni indipendenti approfondite; esistenza di un side-chain esterno.

### 1.3 Waves Renaissance DeEsser (R-DeEsser)

**Versione e data.** Disponibile nelle release Waves V9–V17 (dato del riepilogo delle note, senza link specifico); anno
di rilascio esatto e build corrente non trovati. SOS lo data all'inizio del secolo — [SOS, recensione E2, 2008](https://www.soundonsound.com/reviews/eiosis-e2-de-esser);
il predecessore Waves DeEsser aveva già split/wideband, frequenza di side-chain, filtro HP/BP, monitor e threshold —
[SOS, Waves DeEsser review, Mike Collins, feb 2000](https://www.soundonsound.com/node/4924112).

| Asse | Fatti documentati |
|---|---|
| Detection | Il manuale definisce il de-esser come un compressore il cui side-chain filtrato misura l'energia alle alte frequenze anziché quella dell'intero spettro; combina tecnologie di Waves C4, Renaissance VOX e Waves DeEsser — [Waves R-DeEsser User Guide (PDF)](https://assets.wavescdn.com/pdf/plugins/renaissance-deesser.pdf). Soglia adattiva che si regola dinamicamente sul segnale d'ingresso, in contrapposizione ai processori a soglia assoluta — [User Guide](https://assets.wavescdn.com/pdf/plugins/renaissance-deesser.pdf). Threshold -80…0 dB (default -40 dB): soglie basse = alta sensibilità, riduzione massima raggiunta subito; soglie alte = attenuazione più dinamica; anche con Threshold a zero c'è un'attenuazione moderata; la soglia non è mai inattiva, per disattivare serve Range = 0. Detection e riduzione sono processi separati — [User Guide](https://assets.wavescdn.com/pdf/plugins/renaissance-deesser.pdf). |
| Processing | Compression Mode Split (default) = riduzione solo alla frequenza di side-chain e attorno; Wideband = riduzione su tutto il segnale. Range -48…0 dB (default -16 dB); il controllo Range si adatta al segnale d'ingresso per un de-essing più uniforme — [User Guide](https://assets.wavescdn.com/pdf/plugins/renaissance-deesser.pdf). De-essing forte o delicato, wideband o split — [Waves product page](https://www.waves.com/plugins/renaissance-deesser). |
| Temporal | Latenza: 64 campioni a 44,1/48 kHz, 128 a 88,2/96 kHz, 256 a 176,4/192 kHz, 67 su TDM 48 kHz — [product page](https://www.waves.com/plugins/renaissance-deesser). Nel manuale non c'è alcun controllo di attack, release o lookahead — [User Guide](https://assets.wavescdn.com/pdf/plugins/renaissance-deesser.pdf). |
| Spectral | Frequency 2–16 kHz (default stampato come "5506 kHz", evidente refuso per circa 5,5 kHz): punto di roll-off del passa-alto o centro del passa-banda; Filter Type HP o BP (bell), default HP. Indicazioni del manuale: sibilanza tipica 4–7 kHz; la "s" di "sweet" circa 6 kHz, quella di "sugar" circa 4 kHz (voce maschile); uso generico poco sotto 4 kHz con HP; uso mirato con BP sulla frequenza esatta (efficace su "sweet", meno su "sugar") — [User Guide](https://assets.wavescdn.com/pdf/plugins/renaissance-deesser.pdf). Claim: filtraggio di precisione che riduce l'impatto sulle frequenze adiacenti — [product page](https://www.waves.com/plugins/renaissance-deesser). |
| Preservation | Secondo il manuale il "Phase-Compensated Crossover" evita colorazione e modulazione di fase che altrimenti nascerebbero come artefatti della modulazione d'ampiezza del compressore; esempio d'uso: controllare una voce dopo un enhancement HF mantenendone la brillantezza — [User Guide](https://assets.wavescdn.com/pdf/plugins/renaissance-deesser.pdf). Claim: colorazione minima — [product page](https://www.waves.com/plugins/renaissance-deesser). |
| Stereo | Componenti mono e stereo; mid/side e multicanale non supportati; nessun controllo di link stereo descritto — [product page](https://www.waves.com/plugins/renaissance-deesser); [User Guide](https://assets.wavescdn.com/pdf/plugins/renaissance-deesser.pdf). |
| Monitoring | Side Chain Listen (Audio/Sidechain): in solo si sente solo il filtraggio del side-chain, non l'effetto del compressore (non è un ascolto delta del materiale rimosso). Grafico frequenza/guadagno: verde = banda del side-chain, rossa = limite del crossover, gialla = attenuazione reale, viola = range; peak hold dell'attenuazione massima; meter di uscita con clip — [User Guide](https://assets.wavescdn.com/pdf/plugins/renaissance-deesser.pdf). |
| Performance | Fino a 192 kHz; nessuna cifra CPU specifica (solo una testimonianza generica sul basso uso di CPU dei plug-in Waves); disponibile anche su piattaforme live (eMotion LV1/ST, DiGiCo, VENUE, SuperRack) — [product page](https://www.waves.com/plugins/renaissance-deesser). |
| Limitations | Il manuale avverte che è facile de-essare troppo: voce spenta o dettaglio HF mancante indicano un eccesso; con ingresso vicino al fondo scala il crossover attivo può far traboccare un campione — [User Guide](https://assets.wavescdn.com/pdf/plugins/renaissance-deesser.pdf). [OPINIONE di recensore] SOS (Sam Inglis, apr 2008): scelta quasi universale dei mix engineer, ma su una voce moderna e brillante raramente basta; su una voce solista maschile risultato di compromesso rispetto a E2; i de-esser convenzionali spinti possono suonare blesi e innaturali — [SOS, Eiosis E2 review](https://www.soundonsound.com/reviews/eiosis-e2-de-esser). |

**Altri fatti.** Posizione in catena raccomandata dal manuale: prima dell'EQ e del compressore principale — [User Guide](https://assets.wavescdn.com/pdf/plugins/renaissance-deesser.pdf);
il tutorial Waves su Sibilance mette invece il de-esser tardi, dopo i boost di alte — [Waves tutorial](https://waves.com/how-to-de-ess-vocals-sibilance-plugin-tutorial).
Le due fonti dello stesso produttore divergono: è una scelta di workflow. Punto di partenza consigliato: Threshold
-22 dB, poi Range — [User Guide](https://assets.wavescdn.com/pdf/plugins/renaissance-deesser.pdf).

**Inferenze delle note (non fatti).**
- (Inferenza) Una soglia adattiva che riduce anche con Threshold a zero implica una soglia relativa a una statistica del
  programma (per esempio un livello medio a lungo termine), concettualmente vicina alla detection a rapporto del dbx 902.
- (Inferenza) 64 campioni di latenza sono troppo pochi per un crossover a fase lineare: il crossover "phase-compensated"
  è verosimilmente a fase minima con compensazione all-pass della somma delle bande.
- (Inferenza) Il modo Split con filtro BP lavora di fatto come un EQ dinamico a campana; con HP come uno shelf dinamico.
- (Inferenza) Senza tempi regolabili né lookahead, su attacchi molto rapidi la prima parte della sibilante potrebbe
  passare; non verificato.

**Lacune.** Anno di rilascio e build corrente; costanti di tempo interne; side-chain esterno (non menzionato); cifre CPU.

### 1.4 Slate Digital FG-DS 902

**Versione e data.** Annunciato a giugno 2022 come modulo per Virtual Mix Rack — [gearnews, Lasse Eilers, 16 giu 2022](https://www.gearnews.com/slate-digital-fg-ds-902-de-esser-plugin);
[Production Expert, 14 giu 2022](https://www.production-expert.com/production-expert-1/slate-digital-fg-ds-announced-dbx-902-de-esser-emulation).
Emula il de-esser hardware dbx 902 dei primi anni '80 (dato del riepilogo delle note). Versione corrente: non trovata.
Disponibile esclusivamente in Virtual Mix Rack Essentials; abbonamento $19.99/mese o $199.99/anno (Complete Access) —
[Slate product page](https://slatedigital.com/fg-ds); al lancio licenza perpetua $149 con iLok 2/3 obbligatorio —
[gearnews](https://www.gearnews.com/slate-digital-fg-ds-902-de-esser-plugin). Un listino B&H lo darebbe come non più
disponibile (snippet non verificato).

| Asse | Fatti documentati |
|---|---|
| Detection | Detection indipendente dal livello, basata sul confronto tra energia alle alte frequenze ed energia a banda piena — [Slate docs, FG-DS 902](https://docs.slatedigital.com/VMR/FG-DS_902.html). Il dbx 902 non ha una soglia fissa: decide quanto de-essare confrontando il livello della frequenza scelta con quello del segnale a banda piena, quindi indipendentemente dal livello d'ingresso — [gearnews](https://www.gearnews.com/slate-digital-fg-ds-902-de-esser-plugin). Manuale dbx 902 (solo snippet, pagine HTTP 403): confronto in dB tra livello HF e livello a banda piena, de-essing di segnali che variano di livello fino a 60 dB — [manuals.online, dbx 902](https://manuals.online/dbx/computer-hardware/902/user-manual/27jjp); [manualmachine, dbx 902](https://manualmachine.com/dbx/902/8397108-user-manual). |
| Processing | HF ONLY off = riduzione sul segnale a banda piena; on = riduzione solo sulle alte; Range = riduzione massima in dB, con una posizione "Norm" per un de-essing sottile e naturale; Out = guadagno d'uscita; Mix = miscela dry/wet — [Slate docs](https://docs.slatedigital.com/VMR/FG-DS_902.html). Il Mix sostituisce il bypass dell'originale; meter LED virtuale della riduzione — [gearnews](https://www.gearnews.com/slate-digital-fg-ds-902-de-esser-plugin). Hardware: VCA dbx con tracking lineare in dB da -100 a +40 dB, accuratezza 1%; ingresso CV per usarlo come controllo di livello automatizzabile — [ManualsLib, dbx 902](https://www.manualslib.com/manual/586761/Dbx-902.html). |
| Temporal | Nessun attack, release, hold o lookahead documentati, né nel manuale Slate né nelle fonti sul plug-in — [Slate docs](https://docs.slatedigital.com/VMR/FG-DS_902.html); [gearnews](https://www.gearnews.com/slate-digital-fg-ds-902-de-esser-plugin). Latenza: non trovata. |
| Spectral | Frequency seleziona le bande per la detection e, in HF ONLY, per l'elaborazione (range non indicato dal manuale Slate) — [Slate docs](https://docs.slatedigital.com/VMR/FG-DS_902.html); 800 Hz–8 kHz secondo gearnews — [gearnews](https://www.gearnews.com/slate-digital-fg-ds-902-de-esser-plugin). Hardware: crossover regolabile tra 800 Hz e 8 kHz; HF only pensato per usi non vocali come la rimozione di click — [ManualsLib](https://www.manualslib.com/manual/586761/Dbx-902.html); filtro a due poli 800 Hz–8 kHz (snippet) — [Gearspace, dbx 902](https://gearspace.com/gear/dbx-902.483/). |
| Preservation | Claim: emulare un de-esser trasparente e musicale che doma le sibilanti in modo "organico" e ricrea fedelmente il tono dell'originale — [Slate product page](https://slatedigital.com/fg-ds); claim del produttore riportato: stesso suono naturale dell'originale — [gearnews](https://www.gearnews.com/slate-digital-fg-ds-902-de-esser-plugin). Nessun test indipendente trovato. |
| Stereo | Nessun controllo di link stereo o mid/side nel manuale — [Slate docs](https://docs.slatedigital.com/VMR/FG-DS_902.html). Non trovato altrove. |
| Monitoring | Listen = ascolto delle sibilanti rimosse; "Touch" attiva Listen automaticamente quando si muove Frequency — [Slate docs](https://docs.slatedigital.com/VMR/FG-DS_902.html); la modalità Listen fa sentire solo l'audio che si sta rimuovendo — [Slate product page](https://slatedigital.com/fg-ds). Meter LED di gain reduction — [gearnews](https://www.gearnews.com/slate-digital-fg-ds-902-de-esser-plugin). |
| Performance | AU/VST/VST3/AAX 64 bit; macOS 14+ supportato (minimo 10.15), Windows 11 (minimo 10); 4 GB RAM — [Slate product page](https://slatedigital.com/fg-ds). Al lancio i requisiti erano macOS 10.14+ e Windows 8/10 — [gearnews](https://www.gearnews.com/slate-digital-fg-ds-902-de-esser-plugin). Latenza, CPU, oversampling: non trovati. |
| Limitations | Nessuna soglia, nessun tempo regolabile, nessun lookahead, nessun link o M/S documentati — [Slate docs](https://docs.slatedigital.com/VMR/FG-DS_902.html). Vive solo dentro Virtual Mix Rack — [Slate product page](https://slatedigital.com/fg-ds). Gearnews nota che l'emulazione Lindell 902, uscita qualche mese prima con molte aggiunte, costa molto meno — [gearnews](https://www.gearnews.com/slate-digital-fg-ds-902-de-esser-plugin). Copertura stampa quasi solo promozionale — [Production Expert](https://www.production-expert.com/production-expert-1/slate-digital-fg-ds-announced-dbx-902-de-esser-emulation). |

**Altri fatti.** L'hardware dbx 902 è un modulo per il mainframe F900A o il miniframe FS900 (snippet) — [Gearspace](https://gearspace.com/gear/dbx-902.483/).
Secondo gli snippet del manuale il modo normale (banda piena) è quello consigliato per la voce, mentre HF ONLY serve per
"de-edging" e "de-clicking" di materiale strumentale — [manuals.online](https://manuals.online/dbx/computer-hardware/902/user-manual/27jjp).
Il successore 500-series dbx 520 copia i controlli del 902: Range 0–20 dB con "Norm" a circa 4–6 dB (dato del 520, non
del 902; da snippet) — [Tape Op, dbx 520 review](https://tapeop.com/reviews/gear/150/520-de-esser-dynamics-processor).

**Inferenze delle note (non fatti).**
- (Inferenza) Confrontare in dB il livello HF con quello a banda piena equivale a misurare l'inclinazione spettrale: un
  guadagno d'ingresso diverso sposta entrambi i livelli della stessa quantità, da qui l'indipendenza dal livello (entro
  circa 60 dB secondo il manuale). Il 902 però non distingue la S da altri suoni brillanti (piatti, chitarre acustiche,
  respiri).
- (Inferenza, calcolo) Con Mix lineare e segnali allineati, uscita = (1-m)x + m*g*x: la riduzione massima è limitata
  dalla quota dry (con m = 50% al massimo circa -6 dB anche con Range alto). Il Mix addolcisce ma limita la profondità.
- (Inferenza) In modalità normale un'emulazione fedele abbassa anche vocale e corpo durante la S: è il ducking classico
  che può produrre lisp o pumping se la riduzione è profonda.
- (Inferenza) Le costanti di tempo dell'originale analogico sono fisse e non ci sono dati pubblici per verificarne la
  fedeltà.

**Lacune.** Latenza, CPU, oversampling e versione corrente; range numerici di Range e Frequency nel manuale Slate;
testo completo del manuale dbx 902 (HTTP 403); recensioni tecniche indipendenti; stato commerciale.

### 1.5 Eiosis E2Deesser (oggi distribuito da Slate Digital)

**Versione e data.** Originale Eiosis del 2008, rimasto fuori catalogo e rilanciato circa nel 2016 (AAX, iLok di
seconda generazione, $149) — [Sound On Sound, Paul White, dic. 2016](https://www.soundonsound.com/reviews/eiosis-e2-de-esser-1216);
oggi documentato e venduto come "Slate Digital Eiosis E2Deesser" — [SOS](https://www.soundonsound.com/reviews/eiosis-e2-de-esser-1216);
[Thomann](https://www.thomann.co.uk/slate_digital_eiosis_e2deesser.htm). Versione corrente (dic. 2026): non trovata.
Nota: controlli chiamati "S-Ratio", "Sibilance" o "Tame" non compaiono nella documentazione pubblica; i controlli reali
sono Mode, Sensitivity, Amount, Auto, Smooth, Sibilant Wide Band Gain, Dry/Wet — [Slate docs](https://docs.slatedigital.com/E2Deesser/E2Deesser.html).

| Asse | Fatti documentati |
|---|---|
| Detection | Architettura dichiarata: l'ingresso alimenta tre unità, il "Sibilants Detection algorithm", il processing "Sibilants" e il processing "Voiced"; la detection si imposta con Mode e si regola con Sensitivity (0% = detection disattivata, 100% = molto drastica, default 50%) — [Slate Digital, E2Deesser docs](https://docs.slatedigital.com/E2Deesser/E2Deesser.html). MusicRadar: Sensitivity imposta la soglia di detection — [MusicRadar, nov. 2016](https://musicradar.com/reviews/tech/eiosis-e2deesser-642962). Mode = preset di detection con parametri nascosti: Solo Vocal, Background Vocals, Voice Over, Guitar Squeaks, Overheads, Stereo Mastering, M/S Mastering, Mid Mastering — [Slate docs](https://docs.slatedigital.com/E2Deesser/E2Deesser.html); [SOS](https://www.soundonsound.com/reviews/eiosis-e2-de-esser-1216). Feature del classificatore: non descritte pubblicamente. |
| Processing | Regola di commutazione: senza sibilanti rilevate esce solo il path Voiced processato, con sibilanti rilevate solo il path Sibilants — [manuale E2Deesser (Slate support, PDF)](https://support.slatedigital.com/hc/en-us/article_attachments/20097019150995); [Slate docs](https://docs.slatedigital.com/E2Deesser/E2Deesser.html). SOS conferma path processati in modo indipendente e uscita che commuta fra i due con crossfade — [SOS](https://www.soundonsound.com/reviews/eiosis-e2-de-esser-1216). Path Voiced: Voiced EQ fino a 4 bande (Bell, High Shelf, Air). Path Sibilants: Sibilants EQ fino a 4 bande (Bell, High Shelf, Low Pass), Sibilant Wide Band Gain (±18 dB), Auto, Smooth. Amount scala insieme Wide Band Gain, Sibilants EQ, Auto e Smooth (default 50%). Auto riduce dinamicamente i picchi di frequenza che causano risonanze sgradevoli; Smooth aggiunge saturazione per ridurre picchi e ampiezze elevate delle sibilanti (SOS: saturazione morbida) — [Slate docs](https://docs.slatedigital.com/E2Deesser/E2Deesser.html); [SOS](https://www.soundonsound.com/reviews/eiosis-e2-de-esser-1216). Dry/Wet. |
| Temporal | Lookahead "Zero Delay" (nessuna latenza), 5 ms, 15 ms; 5 e 15 ms aggiungono latenza compensata dal DAW. Il lookahead non è salvato nella sessione o nel preset, ma in un file globale condiviso da tutte le istanze — [Slate docs](https://docs.slatedigital.com/E2Deesser/E2Deesser.html). Attack/release espliciti: non trovati (un controllo "Response" compare solo in un riassunto di ricerca della versione 2008, non verificato su fonte primaria). |
| Spectral | EQ statici diversi per sibilanti e voce + Auto che riduce in modo dinamico i picchi risonanti — [Slate docs](https://docs.slatedigital.com/E2Deesser/E2Deesser.html). |
| Preservation | La voce non sibilante passa per un path separato e non viene compressa (architettura documentata) — [Slate docs](https://docs.slatedigital.com/E2Deesser/E2Deesser.html). [OPINIONE di recensore] SOS: troppo Auto con notching dinamico profondo può dare un suono molto bleso; tra i pro, artefatti minimi — [SOS](https://www.soundonsound.com/reviews/eiosis-e2-de-esser-1216). |
| Stereo | Solo Vocal = detection uguale su L/R; Background Vocals = detection indipendente per canale (sconsigliato su voci soliste riverberate); Mid Mastering = solo Mid; M/S Mastering = Mid e Side indipendenti — [Slate docs](https://docs.slatedigital.com/E2Deesser/E2Deesser.html). |
| Monitoring | Voiced Listen, Sibilants Listen (senza Wide Band Gain), Sibilants Focus (abbassa il path Voiced); spettrogramma con colormap separate per input e detection, durata massima 10 s, Transport/Loop Sync — [Slate docs](https://docs.slatedigital.com/E2Deesser/E2Deesser.html); path Voiced e Sibilants mostrati in blu e marrone — [MusicRadar](https://musicradar.com/reviews/tech/eiosis-e2deesser-642962). |
| Performance | Idle: "Idle Auto" (default: soglia calcolata dal livello d'ingresso, processing in pausa sotto soglia), "Idle Off", "Idle Manual"; scopo dichiarato: ottimizzare la CPU (SOS: evita anche di processare respiri e room tone) — [Slate docs](https://docs.slatedigital.com/E2Deesser/E2Deesser.html); [SOS](https://www.soundonsound.com/reviews/eiosis-e2-de-esser-1216). Latenza 0 / 5 / 15 ms. Misure CPU pubblicate: non trovate. |
| Limitations | Guitar Squeaks rileva solo squeak con corde smorzate, non mentre le note suonano; Voice Over è più reattivo e può scattare su rumore e respiri (consigliato Idle Manual) — [Slate docs](https://docs.slatedigital.com/E2Deesser/E2Deesser.html). SOS: ottenere il meglio richiede un po' più di tempo di un de-esser tipico; gestisce problemi su cui altri de-esser si arrendono — [SOS](https://www.soundonsound.com/reviews/eiosis-e2-de-esser-1216). MusicRadar, tra i contro: nessun controllo dei parametri interni — [MusicRadar](https://musicradar.com/reviews/tech/eiosis-e2deesser-642962). Lookahead non salvato nel preset. |

**Inferenze delle note (non fatti).**
- (Inferenza) La logica "commutazione tra due path" è concettualmente un gate/crossfade guidato da un classificatore: il
  valore sta nella qualità del classificatore, non nella catena di processing (replicabile con EQ e gain). Per ZYDA la
  detection è il prodotto.
- (Inferenza) Tenere il lookahead fuori dal preset è una scelta discutibile (un preset non riproduce esattamente il
  risultato su un'altra macchina o sessione): ZYGOTE DEESS dovrebbe salvare tutto ciò che altera il suono.

**Lacune.** Feature usate dal classificatore (spettrali, temporali, ML?); versione corrente, attack/release interni,
carico CPU misurato.

### 1.6 SSL DeEss (plug-in Solid State Logic)

**Versione e data.** User Guide del 2022 — [SSL DeEss User Guide (PDF, 2022)](https://www.solidstatelogic.com/assets/uploads/downloads/Brochures/DeEss%20User%20Guide.pdf).
Versione corrente (dic. 2026) e stato attuale del supporto Apple Silicon: non trovati. Posizionamento dichiarato:
strumento correttivo orientato al workflow per la riduzione di precisione della sibilanza e il controllo delle alte —
[SSL guide](https://www.solidstatelogic.com/assets/uploads/downloads/Brochures/DeEss%20User%20Guide.pdf).

| Asse | Fatti documentati |
|---|---|
| Detection | Filtri side-chain HP e LP attivabili separatamente, Butterworth del 3° ordine scelti per essere ripidi ma trasparenti; grafico FFT del side-chain con maniglie trascinabili — [SSL DeEss User Guide](https://www.solidstatelogic.com/assets/uploads/downloads/Brochures/DeEss%20User%20Guide.pdf). Soglia relativa: impostata rispetto alla loudness del segnale e non come valore assoluto; il de-essing avviene indipendentemente da quanto il segnale è forte o piano; alzare il gain prima di DeEss lascia invariata la risposta; per questo la soglia non è disegnata come linea nel grafico — [SSL guide](https://www.solidstatelogic.com/assets/uploads/downloads/Brochures/DeEss%20User%20Guide.pdf). |
| Processing | THRESHOLD (relativa) e AMOUNT (intensità, incluso il massimo gain reduction). BLEND fra SPLIT (attenuazione solo sulla banda definita nella sezione FILTERS) e BROADBAND (attenuazione uguale su tutte le frequenze), con posizioni intermedie (per esempio 50/50); il range massimo di ciascun modo è fisso, e quello BROADBAND è meno estremo perché il ducking dell'intero segnale è più evidente. BRIGHTEN: limita i transienti nella banda filtrata e poi alza tutto il segnale sopra il taglio del passa-alto, per ravvivare il segnale dopo un de-essing pesante — [SSL guide](https://www.solidstatelogic.com/assets/uploads/downloads/Brochures/DeEss%20User%20Guide.pdf). |
| Temporal | Attack/release non esposti (ballistica interna). LOOKAHEAD permette di reagire leggermente prima dell'evento sibilante; il manuale avverte che introduce latenza, senza indicare un valore in ms — [SSL guide](https://www.solidstatelogic.com/assets/uploads/downloads/Brochures/DeEss%20User%20Guide.pdf). |
| Spectral | Banda definita solo dai filtri side-chain; nessun EQ dinamico multibanda — [SSL guide](https://www.solidstatelogic.com/assets/uploads/downloads/Brochures/DeEss%20User%20Guide.pdf). |
| Preservation | Soglia relativa = de-essing anche delle sibilanti deboli; BRIGHTEN compensa la perdita di brillantezza; nessuna logica esplicita per le consonanti non sibilanti (sintesi delle note sul manuale) — [SSL guide](https://www.solidstatelogic.com/assets/uploads/downloads/Brochures/DeEss%20User%20Guide.pdf). |
| Stereo | Stereo, solo MID o solo SIDE — [SSL guide](https://www.solidstatelogic.com/assets/uploads/downloads/Brochures/DeEss%20User%20Guide.pdf). Controllo di link L/R: non trovato. |
| Monitoring | Grafico storico della compressione sul segnale d'ingresso pre-filtro con tre tonalità (giallo brillante ≥ 6 dB di GR, giallo tenue < 6 dB, grigio = intatto); ascolto "FILTERS" del side-chain filtrato; ascolto "COMPRESSOR" = differenza pre/post; AUTO LISTEN attiva FILTERS mentre si toccano HP/LP e COMPRESSOR mentre si toccano AMOUNT/THRESHOLD; meter d'uscita con avviso di clipping; GR istantanea — [SSL guide](https://www.solidstatelogic.com/assets/uploads/downloads/Brochures/DeEss%20User%20Guide.pdf). |
| Performance | OVERSAMPLING automatico contro l'aliasing introdotto dalla compressione: sotto 88,2 kHz si applica 4x (48 kHz → 192 kHz). Preset per tipo di voce (Tenor, Alto, Soprano) e per strumenti; VST, VST3, AU, AAX; al momento della guida non nativo Apple Silicon (testato in Rosetta 2) — [SSL guide](https://www.solidstatelogic.com/assets/uploads/downloads/Brochures/DeEss%20User%20Guide.pdf). Latenza e CPU numeriche: non trovate. |
| Limitations | Soglia relativa non visualizzabile come linea; nessun dato di latenza; supporto ARM nativo assente all'epoca del manuale (2022) — [SSL guide](https://www.solidstatelogic.com/assets/uploads/downloads/Brochures/DeEss%20User%20Guide.pdf). |

**Altri fatti.** Nel manuale di Vocalstrip 2 (de-esser integrato) si raccomanda di disattivare il Lookahead quando si
monitorano ingressi live (snippet del manuale ufficiale, non letto per intero) — [SSL Vocalstrip 2 User Guide (PDF)](https://www.solidstatelogic.com/assets/uploads/downloads/Brochures/Vocalstrip%202%20User%20Guide.pdf).
Un "SSL Native De-Esser" come prodotto separato con manuale dedicato: non trovato.

**Inferenze delle note (non fatti).**
- (Inferenza) La soglia relativa risolve un lamento classico (il de-esser che smette di lavorare quando il cantante si
  allontana o canta piano), ma può aumentare i falsi positivi nei passaggi molto quieti; la guida la presenta solo come
  vantaggio, senza discutere il rischio.
- (Inferenza) BRIGHTEN è un'ammissione esplicita che il de-essing standard opacizza la voce: ZYGOTE DEESS dovrebbe
  misurare la perdita di brillantezza invece di compensarla a valle.

**Lacune.** Latenza di LOOKAHEAD e OVERSAMPLING in campioni/ms; versione corrente e supporto Apple Silicon oggi.

### 1.7 iZotope RX De-ess

**Versione e data.** Documentazione consultata: RX 8 e RX 9 (v9.3.0) — [RX 8 Help, De-ess](https://s3.amazonaws.com/izotopedownloads/docs/rx8/en/de-ess/index.html);
[RX 9 Help, De-ess](https://s3.amazonaws.com/izotopedownloads/docs/rx9/en/de-ess/index.html). RX 12 è la versione corrente
promossa da iZotope; le novità annunciate riguardano Scene Rebalance, Stems View, Music Rebalance/Dialogue Isolate e reti
neurali ricostruite, nessuna novità specifica sul De-ess trovata — [SOS news RX 12](https://www.soundonsound.com/news/izotope-rx-12-here);
[iZotope RX 12 features](https://www.izotope.com/en/products/audio-repair/rx/features/). De-ess è nelle edizioni Standard
e Advanced (doc RX 9) — [RX 9 Help, print](https://s3.amazonaws.com/izotopedownloads/docs/rx9/en/print/index.html).
Scopo: attenuare la sibilanza, cioè i suoni acuti e aspri di S, F, X, SH e C dolce — [RX 8 Help](https://s3.amazonaws.com/izotopedownloads/docs/rx8/en/de-ess/index.html).

| Asse | Fatti documentati |
|---|---|
| Detection | Threshold *Relative* (default) in dB rispetto al livello del parlato, oppure *Absolute* (checkbox) in dBFS; Cutoff Frequency = crossover tra il parlato da preservare e la sibilanza da ridurre, e limite inferiore della detection — [RX 9 Help](https://s3.amazonaws.com/izotopedownloads/docs/rx9/en/de-ess/index.html). Dettagli del detector: non pubblicati. |
| Processing | *Classic*: rileva le sibilanti e le attenua con un inviluppo di guadagno broadband; poiché attenua tutte le frequenze è meno mirato dello Spectral — [RX 9 Help (v9.3.0)](https://s3.amazonaws.com/izotopedownloads/docs/rx9/en/de-ess/index.html); le note di RX 6 descrivevano il lato classico come modello VCA (da snippet della documentazione RX 6) — [RX 6 Help](https://s3.amazonaws.com/izotopedownloads/docs/rx6/24-de-ess/index.html). *Spectral*: descritto come più trasparente e specifico in frequenza; attenua solo le alte frequenze dove la sibilanza è attiva, lasciando intatte le basse; è un compressore multibanda con decine di bande che comprime il livello delle sibilanti, ne modella lo spettro ed evita di modulare il rumore ambiente — [RX 9 Help](https://s3.amazonaws.com/izotopedownloads/docs/rx9/en/de-ess/index.html); [RX 8 Help](https://s3.amazonaws.com/izotopedownloads/docs/rx8/en/de-ess/index.html). |
| Temporal | Speed Fast/Slow: attack e release program-dependent in entrambi i modi. Troubleshooting ufficiale: troppo veloce = transienti smussati e perdita di definizione HF nel transiente iniziale (usare Slow); troppo lento = pumping in alto e troppa attenuazione HF (usare Fast) — [RX 8 Help](https://s3.amazonaws.com/izotopedownloads/docs/rx8/en/de-ess/index.html); [RX 9 Help](https://s3.amazonaws.com/izotopedownloads/docs/rx9/en/de-ess/index.html). Lookahead e latenza: non trovati. |
| Spectral | Spectral Flattening: 0% = compressione uniforme su tutte le bande, forma naturale della sibilante preservata; 100% = forma appiattita verso il profilo di rumore di Spectral Tilt; più si appiattisce, più la sibilante viene ridotta. Spectral Tilt = profilo target: 0 ≈ decadimento tipo rumore rosa, negativo più scuro (tipo marrone), positivo più acuto (tipo bianco); più efficace con Spectral Shaping diverso da zero. Spectral Shaping: bande indipendenti o collegate alle adiacenti (range non documentato) — [RX 9 Help](https://s3.amazonaws.com/izotopedownloads/docs/rx9/en/de-ess/index.html); [RX 8 Help](https://s3.amazonaws.com/izotopedownloads/docs/rx8/en/de-ess/index.html). |
| Preservation | In Spectral sotto il cutoff nulla viene toccato; Flattening 0% conserva la forma naturale della sibilante; Spectral evita di modulare il rumore ambiente — [RX 9 Help](https://s3.amazonaws.com/izotopedownloads/docs/rx9/en/de-ess/index.html). |
| Stereo | Gestione L/R o link: non trovata nelle pagine consultate. |
| Monitoring | Opzione di ascolto solo-sibilanti: non trovata nelle pagine RX 8/9 consultate. |
| Performance | CPU e latenza del plug-in: non trovate. Il modulo esiste sia nell'Audio Editor (offline) sia come plug-in, secondo l'edizione (tabella riassuntiva delle note). |
| Limitations | Fast = transienti smussati; Slow = pumping HF (vedi Temporal) — [RX 8 Help](https://s3.amazonaws.com/izotopedownloads/docs/rx8/en/de-ess/index.html). Nessuna opzione speech/music documentata nella pagina del modulo. |

**Altri fatti.** iZotope ha anche un prodotto separato, Velvet, de-esser "smart" che divide l'ingresso in canali
Sibilance e Tonal (da snippet SOS; non approfondito, fuori scope) — [SOS news Velvet](https://www.soundonsound.com/news/izotope-unveil-velvet-smart-de-esser).

**Inferenze delle note (non fatti).**
- (Inferenza) Spectral Flattening/Tilt rimodella lo spettro della sibilante verso un target invece di abbassare
  uniformemente la banda: a 0% preserva il timbro, a 100% massimizza la riduzione. Va tradotto in un parametro
  misurabile (distanza spettrale dalla forma originale).
- (Inferenza) La soglia relativa al livello del parlato è la stessa idea di SSL (soglia relativa) e Sonnox (Auto Level
  Tracking): per ZYDA un riferimento di livello "voiced" è un requisito, non una feature.

**Lacune.** Latenza del plug-in (RX 11/12), lookahead, opzione "Output sibilance only", preset speech/music (il manuale
RX 11 in PDF supera 10 MB e non è stato letto; la pagina RX 11/12 non è stata trovata); differenze fra RX 11 e RX 12.

### 1.8 Sonnox Oxford SuprEsser

**Versione e data.** Il manuale letto è del 2014 circa — [Sonnox Oxford SuprEsser User Guide (PDF)](https://www.hhb.co.uk/wp-content/uploads/user_manual_20141103153642_61688.pdf);
versione corrente nel 2026: non trovata. Concetto dichiarato: un de-esser semplice più l'accesso a un compressore
specifico in frequenza molto più sofisticato, cioè un dynamic EQ completo; de-essa solo la banda scelta, presentato dal
manuale come modo per evitare una voce sovra-de-essata e blesa senza più alte — [SuprEsser User Guide](https://www.hhb.co.uk/wp-content/uploads/user_manual_20141103153642_61688.pdf).

| Asse | Fatti documentati |
|---|---|
| Detection | Livello della banda (o del segnale wide, secondo il modo) contro una soglia assoluta oppure con Auto Level Tracking (LEVEL TRACKING/AUTO IN, ON di default): la soglia segue il livello generale dell'ingresso wide e THRESHOLD imposta l'offset; consiglio: THRESHOLD 6 dB sotto i picchi per 6 dB di GR relativa. In Band-Band la soglia segue il livello dopo l'elimina-banda, cioè tutto tranne le frequenze problematiche. Tracking: finestra di lavoro di 24 dB (i campioni fuori finestra sono esclusi, così le pause non fanno crollare la soglia e la consonante dopo una pausa non viene sovra-ridotta); con un fade lento la soglia segue fino a 36 dB; risposta più veloce in salita che in discesa; DAMPING = costante di tempo del tracking (0,1–10 s); "After-Silence Start Level" impostabile muovendo la soglia in silenzio (linea fantasma) — [SuprEsser User Guide](https://www.hhb.co.uk/wp-content/uploads/user_manual_20141103153642_61688.pdf). |
| Processing | Coppia di filtri opposti (passa-banda stretto + elimina-banda complementare): un path contiene solo la banda, l'altro l'ingresso senza la banda; rimescolati in parti uguali ridanno l'originale; il segnale passa-banda va sia al side-chain sia al path principale del compressore. Il cuore è una versione potenziata del compressore Oxford Dynamics. Modi TRIGGER/AUDIO: Band-Band (default: ducking solo nella banda, innescato dalla banda), Band-Wide (ducking dell'intero segnale innescato dalla banda = compressore con side-chain EQ), Wide-Band (banda ridotta, innescata dal segnale intero), Wide-Wide (compressore normale). Ratio da 1:1 a ∞:1 e fino a -2,5:1 (ratio negativo per eliminare le "esses" invece di tenerle sotto soglia); Soft Knee 0/5/10/15/20 dB; Makeup 0–24 dB — [SuprEsser User Guide](https://www.hhb.co.uk/wp-content/uploads/user_manual_20141103153642_61688.pdf). |
| Temporal | Threshold da 0 a -84 dBFS; Attack 0,01–52 ms; Hold 0,01–30 s; Release 0,01–3,11 s. Guida del manuale: un attack troppo lento non cattura i fronti duri di consonanti come la T; per il de-essing attack il più veloce possibile senza distorsione, hold minimo; un release troppo veloce fa seguire al guadagno la forma d'onda causando distorsione. Il motore dinamico usa internamente 20 campioni di look-ahead — [SuprEsser User Guide](https://www.hhb.co.uk/wp-content/uploads/user_manual_20141103153642_61688.pdf). |
| Spectral | Frequency 20 Hz–20 kHz; Width 0,2–10 ottave; Slope 12–72 dB/ott. Crossover lineari in fase modellati sui filtri Oxford EQ; in Bandpass Mode coppie di filtri Oxford R3 fino a 72 dB/ottava di separazione. Tipi automatici: WIDTH al minimo (0,2 ottave) → "High-Q Notch" con quattro filtri Oxford EQ Type-2 (fino a 80 dB di GR al centro); bordo a 20 Hz → LF-Cut; bordo a 20 kHz → HF-Cut, che il manuale indica come il modo in cui lavorano alcuni de-esser più primitivi — [SuprEsser User Guide](https://www.hhb.co.uk/wp-content/uploads/user_manual_20141103153642_61688.pdf). |
| Preservation | Ciò che sta fuori banda non viene toccato; fase lineare, nessuna rotazione di fase al crossover (tabella riassuntiva delle note sul manuale) — [SuprEsser User Guide](https://www.hhb.co.uk/wp-content/uploads/user_manual_20141103153642_61688.pdf). |
| Stereo | Gestione L/R, link o M/S: non trovata nel manuale. |
| Monitoring | Listen MIX (crossfade 50%: elimina-banda + passa-banda compresso), INSIDE (solo passa-banda processato, per trovare il problema sweepando), OUTSIDE (solo elimina-banda: il problema sparisce quando la banda è centrata); il Wet/Dry sta dentro il modulo dinamico e funziona come atteso solo in Mix o Inside. Display: FFT dell'ingresso con regione rosa di GR, linea di picco della frequenza più energetica nella banda (un click centra la banda), picco time-domain della banda e linea di soglia (distanza = GR attesa; con ratio 2:1 di default, soglia 12 dB sotto il picco ≈ 6 dB di GR) — [SuprEsser User Guide](https://www.hhb.co.uk/wp-content/uploads/user_manual_20141103153642_61688.pdf). |
| Performance | Latenza (convoluzione con kernel fisso): Standard, kernel 2048 → 1044–3092 campioni; HR, kernel 8192 → 4116–12308 campioni (può superare la compensazione di Pro Tools HD); LL, kernel 512 → 276–3072 campioni, non usabile molto sotto 400 Hz; DS (AAX DSP), kernel 128, filtri da 1 kHz: DSP 93 campioni (1,9 ms a 48 kHz), Native 180 campioni, costante. Con buffer più piccolo del kernel la latenza sale (LL con buffer 256 = 532 campioni). La convoluzione è costosa in CPU; kernel grandi + buffer piccoli possono causare click in monitoraggio (non nel bounce); avviso rosso nella GUI — [SuprEsser User Guide](https://www.hhb.co.uk/wp-content/uploads/user_manual_20141103153642_61688.pdf). DS per HDX/S3L: 3 istanze mono per chip a 48 kHz (tabella riassuntiva delle note). |
| Limitations | Latenza alta e dipendente dal buffer; LL inutilizzabile sotto circa 400 Hz; DS solo a 44,1/48 kHz e con filtri ≥ 1 kHz; una sola banda (tabella riassuntiva delle note) — [SuprEsser User Guide](https://www.hhb.co.uk/wp-content/uploads/user_manual_20141103153642_61688.pdf). |

**Inferenze delle note (non fatti).**
- (Inferenza) Il tracking asimmetrico con finestra di 24 dB è la soluzione documentata più esplicita al problema della
  consonante dopo una pausa sovra-ridotta: è un requisito diretto per ZYDA (stato del riferimento di livello durante le
  pause).
- (Inferenza) Il prezzo della fase lineare è una latenza grande e variabile: ZYGOTE DEESS dovrebbe offrire una modalità a
  latenza fissa, dichiarata e misurata.

**Lacune.** Versione corrente nel 2026; gestione stereo e link.

### 1.9 Tokyo Dawn Records TDR Nova

**Versione e data.** Versione più recente 2.2.3 ("Maintenance update", aggiunto Linux); formati VST2/VST3/AU/AAX —
[TDR Nova, pagina prodotto](https://www.tokyodawn.net/tdr-nova/). Gratuito, con una versione GE a pagamento (dato del
riepilogo delle note). La pagina prodotto cita esplicitamente un problema di sibilanza in una take e la compressione
selettiva in frequenza — [pagina prodotto](https://www.tokyodawn.net/tdr-nova/).

| Asse | Fatti documentati |
|---|---|
| Detection | Livello della banda contro Threshold; nessuna detection sibilante dedicata. Side-chain: INT SC (ingresso stesso), EXT SC, "INT SC (flat)" = side-chain interno senza filtro (dal changelog 2.0.0: disattiva i filtri side-chain interni a 3 dB/ott); i side-chain AAX sono sempre mono; il comportamento del side-chain varia molto fra formati e host — [TDR Nova manual](https://docs.tokyodawn.net/nova-manual/); [pagina prodotto/changelog](https://www.tokyodawn.net/tdr-nova/). |
| Processing | Le bande dell'equalizzatore possono regolare dinamicamente il GAIN in funzione di un segnale di side-chain; esempio d'uso del manuale: ridurre una sibilanza eccessiva in una parte vocale (nessun preset di de-essing nominato). Topologia: equalizzatore dinamico parallelo; a parte i filtri HP/LP d'ingresso il processing è completamente parallelo e ogni banda ha un proprio processore dinamico che ascolta il proprio ingresso di banda. Controlli di banda: Threshold (meter blu = livello side-chain), Ratio (knee implicito dipendente dal ratio, particolarmente morbido a ratio bassi), Attack, Release, Gain ±12 dB applicato dopo la detection, meter giallo di GR; un controllo "Range" non è documentato. SPLIT on = processore indipendente per banda; SPLIT off = la banda segue il detector della W-Band (wideband) con i suoi RATIO/ATTACK/RELEASE; STICKY = la banda ignora la compressione W-Band — [TDR Nova manual](https://docs.tokyodawn.net/nova-manual/). |
| Temporal | Attack/Release per banda (range numerici: non trovati); lookahead: non trovato; latenza e sample rate visibili in Settings > Processing, nessun valore numerico nel manuale — [TDR Nova manual](https://docs.tokyodawn.net/nova-manual/). |
| Spectral | 4 bande dinamiche + W-Band; bande da 10 Hz a 40 kHz, bell o shelf con Q continuo — [TDR Nova manual](https://docs.tokyodawn.net/nova-manual/); HP/LP fino a 72 dB/ott (changelog 1.0.7, tabella riassuntiva delle note). |
| Preservation | Agisce solo nella regione della banda; nessuna logica per consonanti o transienti (tabella riassuntiva delle note). Fase: il manuale non dice se i filtri siano a fase minima o lineare; il Dry Mix è ritardato con una risposta di fase distorta diversa da quella del wet — [TDR Nova manual](https://docs.tokyodawn.net/nova-manual/). |
| Stereo | Process-Target Stereo, Mono, Left, Right, Sum, Diff (Sum/Diff = solo Mid o solo Side), impostazione globale del plug-in; Dual Mono scollega tutti i processori dinamici — [TDR Nova manual](https://docs.tokyodawn.net/nova-manual/). |
| Monitoring | Band solo (CTRL/CMD+SHIFT), GR DELTA che mette in solo le modifiche fatte da tutti i processori dinamici, analizzatore che può seguire il side-chain — [TDR Nova manual](https://docs.tokyodawn.net/nova-manual/). |
| Performance | Qualità Eco (banda interna circa 100 kHz), Precise (default, circa 200 kHz), Precise+ (con nonlinearità interna), opzione "Highest quality rendering" — [TDR Nova manual](https://docs.tokyodawn.net/nova-manual/). CPU numerica: non trovata. |
| Limitations | 4 bande dinamiche + W-Band; massimo 20 preset utente; la compensazione di gain dell'EQ vale solo per i cambi statici — [TDR Nova manual](https://docs.tokyodawn.net/nova-manual/). Lookahead e fase lineare non documentati; side-chain AAX mono. |

**Inferenze delle note (non fatti).**
- (Inferenza) Nova usato come de-esser equivale a un dynamic EQ split-band generico: lavora bene su sibilanti con
  frequenza stabile, ma non distingue una S da un piatto, da una "t" o da un respiro brillante: tutto ciò che supera la
  soglia nella banda viene ridotto.

**Lacune.** Latenza in campioni per modalità di qualità; range di attack/release; tipo di fase dei filtri.

### 1.10 oeksound soothe2 e soothe3

**Versione e data.** soothe3 annunciato il 19 maggio 2026, "ricostruito da zero"; VST3/AU/AAX; $259, upgrade $55 —
[SOS news](https://www.soundonsound.com/news/oeksound-introduce-soothe3). Manuale di soothe3 con ultima modifica il
7 dicembre 2026 — [soothe3 manual](https://oeksound.com/manuals/soothe3/). soothe2 è ora elencato come prodotto legacy —
[Music Manta](https://www.musicmanta.com/news/oeksound-soothe3). Nota di categoria: soothe è un soppressore dinamico di
risonanze, non un de-esser che classifica fonemi.

| Asse | Fatti documentati |
|---|---|
| Detection | soothe2: analizza il segnale per trovare risonanze e applica la riduzione automaticamente; usabile su canali, bus e mastering. Mode soft (default: più trasparente, conserva meglio i transienti, meno dipendente dal livello) o hard (più dipendente dal livello, più potente); i valori di Depth non sono confrontabili fra modi. Selectivity = soglia di prominenza (alta = solo le risonanze più evidenti). Curva di sensibilità: low cut/high cut + 4 bande general purpose (peaking, shelf, band shelf, band reject, tilt) con band listen; la curva agisce come un EQ inverso o di side-chain più che come un target rigido (parafrasi del manuale) — [soothe2 manual](https://oeksound.com/manuals/soothe2/). soothe3: Sharpness e Selectivity fusi nel controllo Detail; Soft mode con soglia adattiva, quasi completamente indipendente dal livello; Hard = soglia fissa stile soothe2; più consapevole del bilanciamento tonale complessivo della sorgente — [SOS news](https://www.soundonsound.com/news/oeksound-introduce-soothe3). |
| Processing | soothe2: Depth = quantità/sensibilità (non dB assoluti; notch fino a 60 dB al massimo); Sharpness = profondità/strettezza dei tagli (valori eccessivi = artefatti) — [soothe2 manual](https://oeksound.com/manuals/soothe2/). soothe3: Depth fino a notch di 40 dB; un Detail più alto dà tagli più profondi e stretti (in Soft, detail alto = costanti di detection un po' più lente); Max cut limita la riduzione massima; fino a 8 bande della curva (boost = più soppressione) — [soothe3 manual](https://oeksound.com/manuals/soothe3/); nuovi Tilt e Max Cut, nodi con 8 forme — [SOS news](https://www.soundonsound.com/news/oeksound-introduce-soothe3). |
| Temporal | soothe2: Attack/Release con valori costanti ma tempi reali dipendenti dalla frequenza (più veloci in alto); release più alti riducono la distorsione di fase dei filtri in movimento rapido — [soothe2 manual](https://oeksound.com/manuals/soothe2/). soothe3: Attack/Release dipendenti dalla frequenza con "attack tilt" — [soothe3 manual](https://oeksound.com/manuals/soothe3/). Latenze: vedi Performance; latenza di soothe2: non trovata nel manuale. |
| Spectral | Tutto lo spettro, concentrabile con la curva di sensibilità (soothe2: low/high cut + 4 bande; soothe3: fino a 8 bande, 8 forme); in soothe3 Tilt separa basso (sotto circa 500 Hz) e alto (sopra circa 2 kHz) — [soothe3 manual](https://oeksound.com/manuals/soothe3/); [soothe2 manual](https://oeksound.com/manuals/soothe2/). |
| Preservation | soothe2 soft conserva meglio i transienti; release più alti riducono la distorsione di fase — [soothe2 manual](https://oeksound.com/manuals/soothe2/). Nessuna nozione di fonema o consonante (tabella riassuntiva delle note). Guida al de-essing di soothe2: Selectivity più bassa per S a banda larga, più alta per S fischianti o blese — [soothe2 manual](https://oeksound.com/manuals/soothe2/). |
| Stereo | soothe2: M/S o L/R, Link (100% = analisi sommata, 0% = dual mono), Balance; side-chain esterno (richiede allineamento temporale) — [soothe2 manual](https://oeksound.com/manuals/soothe2/). soothe3: L/R o M/S, Link, Stereo focus; set di canali LR, C, LFE, Surround, Ceiling con link all/group link; multicanale fino a 9.1.6; side-chain con pulsante SC — [soothe3 manual](https://oeksound.com/manuals/soothe3/); [SOS news](https://www.soundonsound.com/news/oeksound-introduce-soothe3). |
| Monitoring | soothe2: Mix, Trim, Delta (ascolto di ciò che viene rimosso), band listen — [soothe2 manual](https://oeksound.com/manuals/soothe2/). soothe3: band listen in delta di default — [soothe3 manual](https://oeksound.com/manuals/soothe3/). |
| Performance | soothe2: Oversample (risoluzione in frequenza del filtro di riduzione), Resolution (refresh della detection; "eco" dimezza circa la CPU ma può dare artefatti), impostazione separata per il rendering offline; valori alti molto pesanti per la CPU; il bypass interno non risparmia CPU — [soothe2 manual](https://oeksound.com/manuals/soothe2/). soothe3, latenza in campioni a 44,1–48 / 88,2–96 / 176,4–192 kHz: modi regolari 2304 / 4704 / 9408; low latency 0 / 96 / 192 (senza lookahead, qualità forzata "normal", fase minima); linear-phase 3456 / 7008 / 14016; qualità "normal", "high", "ultra" (risoluzione temporale); filtri a fase minima di default — [soothe3 manual](https://oeksound.com/manuals/soothe3/). 2304 campioni a 48 kHz ≈ 48 ms (calcolo delle note). |
| Limitations | soothe3: Hard con detail molto alto può introdurre artefatti; una depth estrema può stravolgere la sorgente fino a renderla irriconoscibile; il low latency rinuncia al lookahead — [soothe3 manual](https://oeksound.com/manuals/soothe3/). soothe2: artefatti a sharpness alta — [soothe2 manual](https://oeksound.com/manuals/soothe2/). Segnalazioni degli utenti (voce "senza vita", fase): vedi `user_pain_points.md`, P6. |

**Inferenze delle note (non fatti).**
- (Inferenza) Differenza concettuale: un de-esser decide se c'è una sibilante adesso e attenua una banda; soothe decide
  quale frequenza sporge rispetto alle vicine e attenua solo quella. Su una S a larga banda, soothe con Selectivity alta
  può lasciarla quasi intatta (il manuale consiglia Selectivity bassa per S broadband); su una S fischiante e stretta può
  essere più chirurgico di un de-esser a banda.
- (Inferenza) La latenza di 2304 campioni nei modi regolari di soothe3 suggerisce un'analisi a blocchi FFT con lookahead
  lungo: poco adatta al tracking se non in low latency, che rinuncia al lookahead (trade-off documentato).

**Lacune.** Latenza di soothe2 in campioni; valori numerici di Attack/Release; misure CPU comparative.

### 1.11 Kilohearts (Snapin, Multipass, Snap Heap): de-esser costruito con moduli generici

**Versione e data.** Kilohearts non vende un de-esser: offre moduli gratuiti e host modulari (riepilogo delle note).
Compressor gratuito con account (Kilohearts Essentials) — [Kilohearts Compressor](https://kilohearts.com/products/compressor);
Multipass venduto separatamente, con band splitter Linkwitz-Riley fino a 5 bande — [Plugin Boutique](https://www.pluginboutique.com/products/2313-Multipass);
Snap Heap oggi non è gratuito: prezzo regolare $29 con trial di 10 giorni (alcune fonti terze lo descrivono ancora come
gratuito: informazione superata) — [Kilohearts, Snap Heap](https://kilohearts.com/products/snap_heap). Versioni: non
riportate nelle note.

| Asse | Fatti documentati |
|---|---|
| Detection | Compressor: con il side-chain attivo l'attenuazione è calcolata da un secondo ingresso e applicata all'ingresso principale; detection RMS o Peak (Peak segue i picchi della forma d'onda) — [Kilohearts Compressor](https://kilohearts.com/products/compressor). In Multipass l'audio di una qualsiasi delle cinque bande (pre-effetti) può fare da sorgente di controllo, per esempio per un envelope follower che modula un parametro; gli envelope follower generano inviluppi dall'ampiezza del segnale in ingresso — [Kilohearts blog, Five Things… Multipass](https://kilohearts.com/blog/five_things_you_might_not_know_about_multipass). Nessuna detection di fonemi. |
| Processing | Multipass divide il segnale in fino a cinque bande, ognuna con la propria lane di Snapin; Enable/Mute/Solo per lane, Mix per lane (0% non processato, 100% processato), 8 macro, ingresso side-chain esterno mappabile in modalità Snapin — [Kilohearts docs, Multipass](https://kilohearts.com/docs/multipass). Compressor: Threshold, Ratio, Attack, Release, Makeup, VU — [Compressor](https://kilohearts.com/products/compressor). Dynamics (gratuito): compressione/espansione upward e downward con Low/High Threshold e Ratio, Attack, Release, Knee, In/Out Gain, Mix; side-chain non menzionato — [Kilohearts Dynamics](https://kilohearts.com/products/dynamics). Compactor (gratuito, Essentials): limiter/ducker con side-chain, Attack, Hold, Release, Threshold, Range (da sintesi di ricerca della pagina ufficiale) — [Kilohearts, Introducing Compactor](https://kilohearts.com/blog/introducing_kilohearts_compactor). Snap Heap: fino a sette catene di effetti seriali o parallele, Snapin utilizzabili in fino a cinque range di frequenza, modulazione modulare (envelope, LFO); side-chain e latenza non menzionati — [Snap Heap](https://kilohearts.com/products/snap_heap). |
| Temporal | Attack/Release del Compressor; Hold in Compactor. Knee, lookahead, stereo link, latenza e filtro side-chain del Compressor: non documentati — [Compressor](https://kilohearts.com/products/compressor). Latenza di Multipass: non documentata nella pagina ufficiale — [docs Multipass](https://kilohearts.com/docs/multipass); il blog avverte che processare le bande esternamente può dare risultati strani se la latenza non è gestita correttamente — [Kilohearts blog](https://kilohearts.com/blog/five_things_you_might_not_know_about_multipass). |
| Spectral | Fino a 5 bande con crossover Linkwitz–Riley per una risposta piatta quando le bande vengono risommate; pendenza del crossover non documentata — [docs Multipass](https://kilohearts.com/docs/multipass). |
| Preservation | Nessuna logica dedicata. Il manuale di Multipass consiglia di disattivare le lane inutili per evitare distorsione di fase non necessaria dai filtri del band splitter — [docs Multipass](https://kilohearts.com/docs/multipass). Una sintesi di ricerca riporta che il marketing presenta lo split come privo di latenza aggiunta, accettando una certa distorsione di fase, e che una recensione descrive i crossover come trasparenti con fase modificata solo leggermente (snippet non verificati sulla pagina originale) — [Bedroom Producers Blog, review Multipass](https://bedroomproducersblog.com/2016/03/15/kilohearts-multipass-review/). |
| Stereo | Stereo link e M/S del Compressor: non trovati. |
| Monitoring | Solo/Mute per lane — [docs Multipass](https://kilohearts.com/docs/multipass). Ascolto side-chain dedicato: non trovato. |
| Performance | CPU e latenza non pubblicate; moduli gratuiti; il Compressor è utilizzabile come plug-in o come Snapin in Phase Plant, Multipass e Snap Heap — [Compressor](https://kilohearts.com/products/compressor). |
| Limitations | Nessun filtro side-chain documentato nel Compressor; nessun lookahead documentato; massimo 5 bande; fase non lineare (tabella riassuntiva delle note). Nessuna fonte pubblica trovata che documenti catene di de-essing specifiche usate dalla community o preset di de-essing. |

**Inferenze delle note (non fatti).**
- (Inferenza) Catena plausibile, non documentata da Kilohearts: Multipass con crossover attorno a 5–6 kHz → Compressor
  in modalità Peak, attack minimo, ratio alto nella lane alta = de-esser split-band; oppure un envelope follower sulla
  banda alta che modula un Gain o un Filter nella lane alta = dynamic EQ grezzo. È equivalente al modo Band-Band di
  SuprEsser ma senza fase lineare, senza soglia relativa e senza ascolto Inside/Outside.
- (Inferenza) Limite strutturale: il crossover fisso non segue la frequenza della sibilante (che varia per cantante e per
  fonema, "s" contro "sh") e l'unica decisione disponibile è "livello sopra soglia".

**Lacune.** Catene di de-essing Kilohearts realmente usate e discusse dagli utenti; pendenza del crossover e latenza di
Multipass.

---

## 2. Confronto trasversale

### 2.1 Latenza, lookahead e costanti di tempo pubblicate

| Prodotto (versione) | Latenza pubblicata | Lookahead | Attack/Release esposti | Oversampling / qualità | CPU |
|---|---|---|---|---|---|
| FabFilter Pro-DS 1.32 | 0 con lookahead off + Wide Band + oversampling off; 15 ms + piccola quota extra con lookahead, split band o oversampling — [FF Advanced controls](https://www.fabfilter.com/help/pro-ds/using/advancedcontrols); [FF Oversampling](https://www.fabfilter.com/help/pro-ds/using/oversampling) | 0–15 ms variabile — [FF Advanced controls](https://www.fabfilter.com/help/pro-ds/using/advancedcontrols) | No, tempi program-dependent — [Tape Op #94](https://tapeop.com/reviews/gear/94/pro-ds-plug-in) | 2x/4x — [FF Oversampling](https://www.fabfilter.com/help/pro-ds/using/oversampling) | Solo "più CPU" con oversampling — [FF Oversampling](https://www.fabfilter.com/help/pro-ds/using/oversampling) |
| Waves Sibilance (release V17) | 0 (Live o lookahead off) / 12 ms: 529, 576, 1058, 1152 campioni a 44,1/48/88,2/96 kHz secondo la pagina prodotto; il manuale dà 529 a 44,1/48 e 1152 a 88,2/96 — [Waves product page](https://www.waves.com/plugins/sibilance); [User Guide](https://assets.wavescdn.com/pdf/plugins/sibilance.pdf) | On/Off, 12 ms — [User Guide](https://assets.wavescdn.com/pdf/plugins/sibilance.pdf) | No — [User Guide](https://assets.wavescdn.com/pdf/plugins/sibilance.pdf) | Non documentato nelle note | Non trovata |
| Waves R-DeEsser (release V17) | 64 / 128 / 256 campioni a 44,1–48 / 88,2–96 / 176,4–192 kHz; 67 su TDM 48 kHz — [Waves product page](https://www.waves.com/plugins/renaissance-deesser) | Nessuno documentato — [User Guide](https://assets.wavescdn.com/pdf/plugins/renaissance-deesser.pdf) | No — [User Guide](https://assets.wavescdn.com/pdf/plugins/renaissance-deesser.pdf) | Non documentato nelle note | Non trovata |
| Slate FG-DS 902 | Non trovata | Nessuno documentato — [Slate docs](https://docs.slatedigital.com/VMR/FG-DS_902.html) | No — [Slate docs](https://docs.slatedigital.com/VMR/FG-DS_902.html) | Non trovato | Non trovata |
| Eiosis E2Deesser | 0 / 5 / 15 ms; impostazione globale, non salvata nel preset — [Slate E2 docs](https://docs.slatedigital.com/E2Deesser/E2Deesser.html) | Zero Delay / 5 / 15 ms — [Slate E2 docs](https://docs.slatedigital.com/E2Deesser/E2Deesser.html) | Non trovati | Non trovato; Idle per risparmiare CPU — [Slate E2 docs](https://docs.slatedigital.com/E2Deesser/E2Deesser.html) | Misure non trovate |
| SSL DeEss | Il LOOKAHEAD introduce latenza, valore non pubblicato — [SSL guide](https://www.solidstatelogic.com/assets/uploads/downloads/Brochures/DeEss%20User%20Guide.pdf) | On/Off — [SSL guide](https://www.solidstatelogic.com/assets/uploads/downloads/Brochures/DeEss%20User%20Guide.pdf) | No, ballistica interna — [SSL guide](https://www.solidstatelogic.com/assets/uploads/downloads/Brochures/DeEss%20User%20Guide.pdf) | 4x automatico sotto 88,2 kHz — [SSL guide](https://www.solidstatelogic.com/assets/uploads/downloads/Brochures/DeEss%20User%20Guide.pdf) | Non trovata |
| iZotope RX De-ess | Non trovata | Non trovato | Speed Fast/Slow, program-dependent — [RX 9 Help](https://s3.amazonaws.com/izotopedownloads/docs/rx9/en/de-ess/index.html) | Non trovato | Non trovata |
| Sonnox SuprEsser | DS 93 campioni (DSP, 1,9 ms a 48 kHz), Native 180; LL 276–3072; Standard 1044–3092; HR 4116–12308 campioni, secondo il buffer — [SuprEsser guide](https://www.hhb.co.uk/wp-content/uploads/user_manual_20141103153642_61688.pdf) | 20 campioni interni — [SuprEsser guide](https://www.hhb.co.uk/wp-content/uploads/user_manual_20141103153642_61688.pdf) | Sì: Attack 0,01–52 ms, Hold 0,01–30 s, Release 0,01–3,11 s — [SuprEsser guide](https://www.hhb.co.uk/wp-content/uploads/user_manual_20141103153642_61688.pdf) | Kernel di convoluzione fissi (LL, Standard, HR, DS) — [SuprEsser guide](https://www.hhb.co.uk/wp-content/uploads/user_manual_20141103153642_61688.pdf) | Convoluzione "costosa", nessuna cifra — [SuprEsser guide](https://www.hhb.co.uk/wp-content/uploads/user_manual_20141103153642_61688.pdf) |
| TDR Nova 2.2.3 | Visibile nel plug-in, valore non pubblicato — [Nova manual](https://docs.tokyodawn.net/nova-manual/) | Non trovato | Sì, per banda (range non trovati) — [Nova manual](https://docs.tokyodawn.net/nova-manual/) | Eco / Precise / Precise+ — [Nova manual](https://docs.tokyodawn.net/nova-manual/) | Non trovata |
| oeksound soothe2 (legacy) | Non trovata — [soothe2 manual](https://oeksound.com/manuals/soothe2/) | Non documentato nelle note | Sì; tempi reali dipendenti dalla frequenza — [soothe2 manual](https://oeksound.com/manuals/soothe2/) | Oversample, Resolution ("eco" ≈ metà CPU) — [soothe2 manual](https://oeksound.com/manuals/soothe2/) | Solo indicazioni qualitative |
| oeksound soothe3 | Regolare 2304 / 4704 / 9408; low latency 0 / 96 / 192; linear-phase 3456 / 7008 / 14016 campioni (a 44,1–48 / 88,2–96 / 176,4–192 kHz) — [soothe3 manual](https://oeksound.com/manuals/soothe3/) | Il low latency vi rinuncia — [soothe3 manual](https://oeksound.com/manuals/soothe3/) | Sì; dipendenti dalla frequenza, "attack tilt" — [soothe3 manual](https://oeksound.com/manuals/soothe3/) | normal / high / ultra — [soothe3 manual](https://oeksound.com/manuals/soothe3/) | Non trovata |
| Kilohearts (Compressor + Multipass) | Non documentata — [Compressor](https://kilohearts.com/products/compressor); [docs Multipass](https://kilohearts.com/docs/multipass) | Non documentato — [Compressor](https://kilohearts.com/products/compressor) | Sì (Compressor); Hold nel Compactor — [Compressor](https://kilohearts.com/products/compressor); [Compactor](https://kilohearts.com/blog/introducing_kilohearts_compactor) | Non documentato | Non pubblicata |

Osservazioni dirette dalla tabella (fatti, con le fonti della tabella):
- Le latenze pubblicate vanno da 0 a oltre 12000 campioni (SuprEsser HR). Per RX De-ess, SSL DeEss, TDR Nova,
  Kilohearts, FG-DS 902 e soothe2 le note non hanno trovato un valore pubblicato; per Pro-DS la quota extra di split band
  e oversampling è descritta solo come "piccola"; per Sibilance le due tabelle ufficiali non coincidono.
- Esistono già modalità a latenza zero: Pro-DS (lookahead off, Wide Band, oversampling off), Sibilance-Live o lookahead
  off, E2Deesser "Zero Delay", soothe3 low latency (0 campioni solo a 44,1/48 kHz; 96 e 192 alle frequenze superiori).
- Nessuno dei quattro concorrenti primari (Pro-DS, Sibilance, R-DeEsser, FG-DS 902) espone attack/release regolabili;
  attack/release espliciti sono documentati solo per SuprEsser, TDR Nova, soothe e il Compressor Kilohearts.
- Le note non hanno trovato cifre di consumo CPU pubblicate da alcun produttore.

### 2.2 Paradigmi di detection documentati

| Paradigma | Prodotti | Fonti |
|---|---|---|
| Soglia assoluta sul livello di una banda filtrata | Pro-DS Allround; TDR Nova (livello di banda contro Threshold); Compressor Kilohearts (Peak/RMS, side-chain); SuprEsser con tracking disattivato; RX con soglia Absolute | [FF Basic controls](https://www.fabfilter.com/help/pro-ds/using/basiccontrols); [Nova manual](https://docs.tokyodawn.net/nova-manual/); [Compressor](https://kilohearts.com/products/compressor); [SuprEsser guide](https://www.hhb.co.uk/wp-content/uploads/user_manual_20141103153642_61688.pdf); [RX 9 Help](https://s3.amazonaws.com/izotopedownloads/docs/rx9/en/de-ess/index.html) |
| Soglia adattiva o relativa al livello del programma | R-DeEsser (soglia adattiva); SSL DeEss (soglia relativa alla loudness); RX De-ess (Relative al livello del parlato, default); SuprEsser (Auto Level Tracking, ON di default); soothe3 Soft (soglia adattiva quasi indipendente dal livello); soothe2 soft (meno dipendente dal livello); Logic DeEsser 2 (modo Relative di default) | [R-DeEsser User Guide](https://assets.wavescdn.com/pdf/plugins/renaissance-deesser.pdf); [SSL guide](https://www.solidstatelogic.com/assets/uploads/downloads/Brochures/DeEss%20User%20Guide.pdf); [RX 9 Help](https://s3.amazonaws.com/izotopedownloads/docs/rx9/en/de-ess/index.html); [SuprEsser guide](https://www.hhb.co.uk/wp-content/uploads/user_manual_20141103153642_61688.pdf); [SOS soothe3](https://www.soundonsound.com/news/oeksound-introduce-soothe3); [soothe2 manual](https://oeksound.com/manuals/soothe2/); [Apple](https://support.apple.com/en-in/102006) |
| Rapporto HF / banda piena, indipendente dal livello | Slate FG-DS 902 (emulazione dbx 902) | [Slate docs](https://docs.slatedigital.com/VMR/FG-DS_902.html); [gearnews](https://www.gearnews.com/slate-digital-fg-ds-902-de-esser-plugin) |
| Classificatore proprietario sibilante / non sibilante | Pro-DS Single Vocal; E2Deesser ("Sibilants Detection algorithm" con commutazione dei path Voiced/Sibilants) | [FF Basic controls](https://www.fabfilter.com/help/pro-ds/using/basiccontrols); [Slate E2 docs](https://docs.slatedigital.com/E2Deesser/E2Deesser.html) |
| Scomposizione in elementi con "Formant Weight" | Waves Sibilance | [Sibilance User Guide](https://assets.wavescdn.com/pdf/plugins/sibilance.pdf) |
| Prominenza spettrale rispetto al contesto (risonanze) | soothe2 (Selectivity), soothe3 (Detail, Soft) | [soothe2 manual](https://oeksound.com/manuals/soothe2/); [SOS soothe3](https://www.soundonsound.com/news/oeksound-introduce-soothe3) |
| Compressione multibanda a decine di bande sopra un cutoff | RX De-ess Spectral | [RX 9 Help](https://s3.amazonaws.com/izotopedownloads/docs/rx9/en/de-ess/index.html) |

Nessuno dei produttori con un classificatore o una scomposizione proprietaria (Pro-DS Single Vocal, E2Deesser, Sibilance)
pubblica le feature usate: le note non trovano descrizioni pubbliche degli algoritmi.

### 2.3 Opzioni di monitoraggio

| Prodotto | Modalità di ascolto documentate | Si ascolta ciò che viene rimosso? | Visualizzazione |
|---|---|---|---|
| Pro-DS | Audition Triggering, Audition Sidechain — [FF Basic controls](https://www.fabfilter.com/help/pro-ds/using/basiccontrols) | Nessun pulsante delta dedicato citato nelle pagine consultate | Display scorrevole del livello, meter GR — [FF Metering](https://www.fabfilter.com/help/pro-ds/using/metering) |
| Sibilance | Monitor — [User Guide](https://assets.wavescdn.com/pdf/plugins/sibilance.pdf) | Sì: anteprima dei soli suoni sibilanti rilevati/rimossi | Forma d'onda con sibilanti in giallo, soglia, riduzione |
| R-DeEsser | Side Chain Listen — [User Guide](https://assets.wavescdn.com/pdf/plugins/renaissance-deesser.pdf) | No: si sente il side-chain filtrato, non l'effetto del compressore | Grafico frequenza/guadagno, peak hold |
| FG-DS 902 | Listen, Touch — [Slate docs](https://docs.slatedigital.com/VMR/FG-DS_902.html) | Sì: sibilanti rimosse | Meter LED di GR |
| E2Deesser | Voiced Listen, Sibilants Listen, Sibilants Focus — [Slate E2 docs](https://docs.slatedigital.com/E2Deesser/E2Deesser.html) | Ascolto separato dei due path; un delta esplicito non è documentato nelle note | Spettrogramma con detection, fino a 10 s |
| SSL DeEss | FILTERS, COMPRESSOR, AUTO LISTEN — [SSL guide](https://www.solidstatelogic.com/assets/uploads/downloads/Brochures/DeEss%20User%20Guide.pdf) | Sì: COMPRESSOR = differenza pre/post | Storico GR a tre tonalità, FFT del side-chain |
| RX De-ess | Non trovato nelle pagine RX 8/9 | Non trovato | — |
| SuprEsser | MIX, INSIDE, OUTSIDE — [SuprEsser guide](https://www.hhb.co.uk/wp-content/uploads/user_manual_20141103153642_61688.pdf) | INSIDE = banda processata; OUTSIDE = segnale senza la banda; un delta esplicito non è documentato nelle note | FFT con peak frequency cliccabile, linea di soglia |
| TDR Nova | Band solo, GR DELTA — [Nova manual](https://docs.tokyodawn.net/nova-manual/) | Sì: GR DELTA | Analizzatore che può seguire il side-chain |
| soothe2 / soothe3 | Delta, band listen (in soothe3 in delta di default) — [soothe2 manual](https://oeksound.com/manuals/soothe2/); [soothe3 manual](https://oeksound.com/manuals/soothe3/) | Sì: Delta | Grafico di riduzione (tabella riassuntiva delle note) |
| Kilohearts | Solo/Mute per lane — [docs Multipass](https://kilohearts.com/docs/multipass) | Non trovato | — |

### 2.4 Stereo e multicanale

| Prodotto | Opzioni documentate |
|---|---|
| Pro-DS | Stereo Link 0–100%, mid-only, side-only — [FF Advanced controls](https://www.fabfilter.com/help/pro-ds/using/advancedcontrols) |
| Sibilance | Solo componenti mono e stereo; nessun link né M/S — [Waves Sibilance](https://www.waves.com/plugins/sibilance) |
| R-DeEsser | Mono e stereo; M/S e multicanale non supportati — [Waves R-DeEsser](https://www.waves.com/plugins/renaissance-deesser) |
| FG-DS 902 | Nessun link né M/S documentati — [Slate docs](https://docs.slatedigital.com/VMR/FG-DS_902.html) |
| E2Deesser | Per Mode: detection collegata (Solo Vocal), indipendente per canale (Background Vocals), solo Mid, Mid e Side indipendenti — [Slate E2 docs](https://docs.slatedigital.com/E2Deesser/E2Deesser.html) |
| SSL DeEss | Stereo, solo MID, solo SIDE; link L/R non trovato — [SSL guide](https://www.solidstatelogic.com/assets/uploads/downloads/Brochures/DeEss%20User%20Guide.pdf) |
| RX De-ess | Non trovato nelle pagine consultate |
| SuprEsser | Non trovato nel manuale |
| TDR Nova | Stereo, Mono, Left, Right, Sum (Mid), Diff (Side), globale; Dual Mono — [Nova manual](https://docs.tokyodawn.net/nova-manual/) |
| soothe2 / soothe3 | L/R o M/S, Link 0–100%, Balance (s2) / Stereo focus (s3); soothe3 multicanale fino a 9.1.6 — [soothe2 manual](https://oeksound.com/manuals/soothe2/); [soothe3 manual](https://oeksound.com/manuals/soothe3/) |
| Kilohearts | Stereo link e M/S del Compressor non trovati |

### 2.5 Claim di preservazione e problemi noti

- Claim di trasparenza o naturalezza compaiono per Pro-DS, Sibilance, R-DeEsser e FG-DS 902 (vedi le schede); le note
  non hanno trovato test indipendenti che li verifichino, e per Sibilance e FG-DS 902 nemmeno recensioni tecniche
  indipendenti.
- Problemi documentati dei de-esser convenzionali spinti: suono bleso e innaturale — [SOS, recensione E2, 2008](https://www.soundonsound.com/reviews/eiosis-e2-de-esser);
  voce spenta e perdita di dettaglio HF se si esagera — [R-DeEsser User Guide](https://assets.wavescdn.com/pdf/plugins/renaissance-deesser.pdf);
  perdita di "aria" con riduzioni forti — [SOS, recensione Pro-DS](https://www.soundonsound.com/reviews/fabfilter-pro-ds).
- Anche i prodotti spettrali hanno limiti dichiarati dai produttori: artefatti con sharpness/detail alti e sorgente
  stravolta con depth estrema (soothe) — [soothe2 manual](https://oeksound.com/manuals/soothe2/); [soothe3 manual](https://oeksound.com/manuals/soothe3/);
  suono molto bleso con troppo Auto in E2Deesser — [SOS 2016](https://www.soundonsound.com/reviews/eiosis-e2-de-esser-1216).
- Nessun confronto cieco o misura oggettiva indipendente tra questi prodotti è stato trovato: nessuna affermazione di
  superiorità di un prodotto sull'altro è sostenuta dalle fonti raccolte.

---

## 3. Cosa replica e cosa non replica una catena di processori generici

### 3.1 Equivalenze dichiarate dai produttori

- SuprEsser: il modo Band-Wide equivale a un compressore con side-chain EQ; Wide-Wide a un compressore senza side-chain
  EQ; il modo HF-Cut è il funzionamento di alcuni de-esser più primitivi — [SuprEsser User Guide](https://www.hhb.co.uk/wp-content/uploads/user_manual_20141103153642_61688.pdf).
- SSL descrive SPLIT e BROADBAND come le due modalità di side-chain che i de-esser espongono tipicamente, e fissa range
  massimi diversi per ciascuna per trasparenza — [SSL DeEss User Guide](https://www.solidstatelogic.com/assets/uploads/downloads/Brochures/DeEss%20User%20Guide.pdf).
- Un compressore generico con side-chain esterno calcola l'attenuazione dal secondo ingresso e la applica all'ingresso
  principale (esempio: Compressor Kilohearts, detection Peak/RMS) — [Kilohearts Compressor](https://kilohearts.com/products/compressor).
- Il crossover Linkwitz–Riley di Multipass introduce distorsione di fase (il manuale consiglia di disattivare le lane
  inutili), mentre SuprEsser usa filtri complementari lineari in fase che, risommati, ridanno il segnale originale —
  [Kilohearts docs](https://kilohearts.com/docs/multipass); [SuprEsser guide](https://www.hhb.co.uk/wp-content/uploads/user_manual_20141103153642_61688.pdf).

### 3.2 Funzione per funzione (valutazione delle note, basata sulle fonti citate)

| Funzione di de-essing | Catena generica equivalente | Replicabile? | Cosa aggiunge un prodotto dedicato (documentato) |
|---|---|---|---|
| Broadband (ducking dell'intero segnale sulla S) | Compressore + side-chain HP/BP | Sì | Range massimo calibrato per modo (SSL), workflow |
| Split-band (solo la banda) | Multibanda + compressore sulla banda alta | Sì, con fase non lineare | Split lineare e complementare (SuprEsser), nessuna colorazione al crossover |
| Dynamic EQ a campana | Dynamic EQ (per esempio TDR Nova) | Sì | Notch High-Q automatico, peak frequency cliccabile (SuprEsser) |
| Soglia relativa / tracking del livello | Envelope follower che modula la soglia (solo in host modulari, non documentato) | Parziale, grezzo | Finestra di 24 dB, asimmetria salita/discesa, start level dopo il silenzio (SuprEsser); indipendenza dal livello (SSL, RX, soothe3 Soft) |
| Classificazione sibilante / voiced | Nessuna (un gate su banda decide solo sul livello) | No | E2Deesser: classificatore con path separati Voiced/Sibilants ed EQ diversi |
| Rimodellamento spettrale verso un target | Decine di bande con link fra le adiacenti | No, in pratica | RX Spectral Flattening/Tilt/Shaping |
| Soppressione adattiva di molte risonanze | Molte bande statiche di dynamic EQ | No | soothe: notch adattivi su tutto lo spettro, soglia adattiva |
| Lookahead | Compressore con lookahead (non tutti lo hanno) | Dipende dal modulo | Lookahead integrato e dichiarato (E2Deesser: 0/5/15 ms) |
| Ascolto di ciò che si toglie | Routing con inversione di fase e allineamento | Parziale | Delta / Inside-Outside / AUTO LISTEN con un click (soothe, SuprEsser, SSL) |
| Recupero di brillantezza dopo il de-essing | Transient processor in banda + shelf | Parziale | SSL BRIGHTEN, integrato e coordinato con la detection |
| Esclusione di respiri e room tone | Gate sul side-chain | Parziale | E2Deesser Idle Auto/Manual |
| Ratio negativo (eliminare la S invece di contenerla) | Raro nei compressori generici | Raro | SuprEsser, ratio fino a -2,5:1 |

Fonti delle righe: [SSL guide](https://www.solidstatelogic.com/assets/uploads/downloads/Brochures/DeEss%20User%20Guide.pdf);
[SuprEsser guide](https://www.hhb.co.uk/wp-content/uploads/user_manual_20141103153642_61688.pdf);
[Nova manual](https://docs.tokyodawn.net/nova-manual/); [RX 9 Help](https://s3.amazonaws.com/izotopedownloads/docs/rx9/en/de-ess/index.html);
[Slate E2 docs](https://docs.slatedigital.com/E2Deesser/E2Deesser.html); [SOS 2016](https://www.soundonsound.com/reviews/eiosis-e2-de-esser-1216);
[SOS soothe3](https://www.soundonsound.com/news/oeksound-introduce-soothe3); [soothe3 manual](https://oeksound.com/manuals/soothe3/);
[Kilohearts Compressor](https://kilohearts.com/products/compressor); [Kilohearts docs](https://kilohearts.com/docs/multipass).

### 3.3 EQ statico e catene usate dai fonici (da `user_pain_points.md`)

- Un taglio EQ statico rende la voce opaca e può ridurre l'intelligibilità — [SOS, M. Houghton, set 2020](https://www.soundonsound.com/techniques/managing-sibilance);
  su un audiolibro, però, la soluzione accettata nel thread è stata proprio un EQ parametrico statico — [Adobe Community, 2017](https://community.adobe.com/t5/audition-discussions/getting-rid-of-harsh-ess-sounds-in-speech/m-p/9228774).
- Dynamic EQ o multibanda vengono usati per l'asprezza sostenuta che non fa scattare il de-esser, anche intorno a
  3 kHz — [KVR 2021](https://www.kvraudio.com/forum/viewtopic.php?p=8188691); [KVR 2024–2026](https://www.kvraudio.com/forum/viewtopic.php?p=9223653);
  [KVR 2019](https://www.kvraudio.com/forum/viewtopic.php?p=7464527).
- Nessuna fonte pubblica trovata documenta catene di de-essing modulari specifiche (Kilohearts) usate dalla community.

### 3.4 Inferenze delle note (non fatti)

- (Inferenza) Il valore difendibile di un de-esser dedicato sta nella decisione (cosa è sibilante, quanto ridurre,
  quando fermarsi) e nella misura del contesto (riferimento di livello della voce, bilanciamento tonale), non nel blocco
  di gain reduction, che ogni catena generica replica.
- (Inferenza) Con una catena generica l'unica decisione disponibile è "livello sopra soglia" in una banda fissa, che non
  segue la frequenza della sibilante (variabile per cantante e per fonema).

---

## 4. Implicazioni per ZYGOTE DEESS

Premessa: le voci seguenti sono requisiti e domande di verifica che discendono dai fatti raccolti. Non affermano che
ZYGOTE DEESS sia o sarà migliore di alcun prodotto: qualsiasi confronto richiede misure proprie, fatte a riduzione
sibilante equivalente (criterio proposto in `user_pain_points.md`).

### 4.1 Funzioni già presenti nei prodotti esistenti (non sono innovazioni)

| Funzione | Già documentata in (fonti nelle schede 1.x) | Conseguenza |
|---|---|---|
| Soglia relativa o adattiva, detection indipendente dal livello | R-DeEsser, FG-DS 902, SSL DeEss, RX De-ess (default), SuprEsser (default), soothe3 Soft, Logic DeEsser 2 (default, [Apple](https://support.apple.com/en-in/102006)) | Requisito di base, non differenziatore. (Inferenza delle note: la convergenza di più produttori la rende un requisito, non una feature.) |
| Lookahead | Pro-DS (0–15 ms), Sibilance (12 ms), E2Deesser (5/15 ms), SSL DeEss (on/off), SuprEsser (20 campioni interni), soothe3 (modi regolari) | Non è un'innovazione; conta come viene dichiarato e salvato |
| Modalità a latenza zero | Pro-DS, Sibilance-Live, E2Deesser "Zero Delay", soothe3 low latency (0 campioni solo a 44,1/48 kHz) | Non è un'innovazione; va misurata e dichiarata |
| Ascolto di ciò che viene rimosso | Sibilance Monitor, FG-DS Listen, SSL COMPRESSOR, TDR Nova GR DELTA, soothe Delta | Non è un'innovazione |
| Split band, wideband e blend continuo tra i due | Pro-DS, Sibilance (Mode continuo), R-DeEsser, FG-DS HF ONLY, SSL BLEND, SuprEsser, RX Classic/Spectral | Non è un'innovazione |
| Fase lineare | Pro-DS (split band, oversampling), SuprEsser (crossover), soothe3 (modo linear-phase) | Non è un'innovazione; ha un costo di latenza documentato (fino a 12308 campioni in SuprEsser HR, 3456 in soothe3 linear-phase a 44,1/48 kHz) |
| Oversampling | Pro-DS 2x/4x, SSL DeEss 4x automatico | Non è un'innovazione |
| Link stereo, Mid/Side | Pro-DS, E2Deesser, SSL DeEss, TDR Nova, soothe | Non è un'innovazione |
| Side-chain esterno | Pro-DS, TDR Nova, soothe2, Compressor Kilohearts | Non è un'innovazione |
| Classificatore sibilante / non sibilante | Pro-DS Single Vocal, E2Deesser | Idea non nuova; gli algoritmi non sono pubblici, quindi l'unico confronto possibile è per misure |
| Rimodellamento spettrale verso un target | RX Spectral Flattening/Tilt/Shaping | Idea non nuova |
| Soppressione adattiva di risonanze | soothe2, soothe3 | Idea non nuova |
| Compensazione della brillantezza persa | SSL BRIGHTEN | Idea non nuova |
| Pausa del processing su respiri e room tone | E2Deesser Idle | Idea non nuova |
| Ratio negativo | SuprEsser (fino a -2,5:1) | Idea non nuova |
| Dry/Wet | FG-DS 902 Mix, E2Deesser, SuprEsser, soothe | Non è un'innovazione; il dry/wet limita la profondità massima (inferenza-calcolo delle note, scheda 1.4) |

### 4.2 Requisiti che seguono dai fatti

1. **Latenza misurata, dichiarata e costante per ogni modalità** (lookahead, split band, oversampling, eventuale fase
   lineare). Fatti: valori assenti o qualitativi in diversi prodotti, tabelle ufficiali di Sibilance incoerenti, latenza
   di SuprEsser dipendente dal buffer (sezione 2.1). (Inferenza delle note su Pro-DS: una latenza dimensionata sul massimo
   evita che la compensazione del DAW cambi muovendo un controllo.)
2. **Tutto ciò che altera il suono va salvato nel preset e nella sessione**, lookahead incluso. Fatto: E2Deesser salva il
   lookahead in un file globale — [Slate E2 docs](https://docs.slatedigital.com/E2Deesser/E2Deesser.html). (Inferenza delle note.)
3. **Riferimento di livello robusto alle pause.** Fatto: SuprEsser esclude i campioni fuori da una finestra di 24 dB,
   segue più in fretta le salite e ha uno start level dopo il silenzio — [SuprEsser guide](https://www.hhb.co.uk/wp-content/uploads/user_manual_20141103153642_61688.pdf).
   (Inferenza delle note: requisito diretto per ZYDA.)
4. **Costanti di tempo adattive di default ma esponibili.** Fatti: nessuno dei quattro concorrenti primari espone
   attack/release, critica di Tape Op a Pro-DS — [Tape Op #94](https://tapeop.com/reviews/gear/94/pro-ds-plug-in); RX
   documenta il compromesso Fast/Slow (transienti smussati contro pumping) — [RX 8 Help](https://s3.amazonaws.com/izotopedownloads/docs/rx8/en/de-ess/index.html);
   SuprEsser avverte che un attack lento non cattura i fronti delle T — [SuprEsser guide](https://www.hhb.co.uk/wp-content/uploads/user_manual_20141103153642_61688.pdf).
   (Inferenza delle note.)
5. **Ascolto delta coerente in tutte le modalità** (inferenza delle note): le soluzioni esistenti sono eterogenee
   (sezione 2.3) e R-DeEsser, per esempio, offre solo l'ascolto del side-chain.
6. **Detection relativa combinata con la discriminazione S/SH rispetto ad altri suoni brillanti e con una riduzione che
   preservi il transiente iniziale.** Fatti di partenza: rapporto HF/banda piena del dbx 902, classificatori di Pro-DS
   Single Vocal ed E2Deesser, consiglio del manuale FabFilter sul transiente iniziale. (Inferenza delle note: la
   combinazione è uno spazio aperto; nessun dato dice che sia superiore.)
7. **Misurare la perdita di brillantezza invece di compensarla a valle** (inferenza delle note su SSL BRIGHTEN), e
   **rendere misurabile quanto la S resta una S** (inferenza delle note su RX Spectral Flattening: distanza spettrale
   dalla forma originale).
8. **Benchmark ampio**: voci maschili e femminili, voci già compresse o schiarite con EQ, materiale stereo e sorgenti non
   vocali, perché i produttori stessi limitano gli usi (Sibilance su singole voci o strumenti) o li estendono (Pro-DS
   Allround su batteria e mix) (inferenza delle note).
9. **Cifre di CPU e di latenza pubblicate**: le note non ne hanno trovate da nessun produttore per la CPU; pubblicarle
   è una lacuna aperta nel mercato documentato, non una prova di qualità.
10. **Nessuna affermazione di superiorità prima dei test**: le note non hanno trovato misure indipendenti tra i prodotti;
    se un concorrente risulta migliore in una condizione, va documentato e studiato.

---

## 5. Lacune aperte

- Nessun confronto cieco né misura oggettiva indipendente (falsi positivi, lisping, perdita di brillantezza) tra questi
  prodotti; tutte le valutazioni di qualità sono di recensori o produttori.
- Nessuna cifra di consumo CPU pubblicata da alcun produttore.
- Latenze non trovate: FG-DS 902, SSL DeEss (lookahead e oversampling), RX De-ess, TDR Nova (per modo di qualità),
  Kilohearts, soothe2; quota extra di Pro-DS non quantificata; tabelle di Sibilance incoerenti.
- Algoritmi non pubblici: Pro-DS Single Vocal, classificatore di E2Deesser, Organic ReSynthesis / "Formant Weight" di
  Sibilance.
- Versioni correnti non trovate: build di Sibilance e R-DeEsser, FG-DS 902, E2Deesser, SSL DeEss, SuprEsser.
- Fonti non lette per intero: changelog Softpedia e manuale dbx 902 (HTTP 403), pagina Quick start di Pro-DS (timeout),
  manuale RX 11 in PDF (oltre 10 MB), post del forum FabFilter (solo snippet).
- Nessun lamento specifico degli utenti trovato per FG-DS 902, soothe3, SuprEsser, SSL DeEss e TDR Nova
  (`user_pain_points.md`, D2).
