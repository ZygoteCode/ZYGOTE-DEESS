# Concorrenti secondari e alternative modulari per il de-essing (ZYGOTE DEESS)

Ricerca su fonti pubbliche (manuali ufficiali, pagine prodotto, recensioni di settore). Data: 2026-12-20.
Regola: i fatti documentati hanno una fonte inline; le deduzioni sono nella sezione "Inferences"; ciò che manca è in "Gaps" o scritto "not found".
Nessun tentativo di reverse engineering: si descrive solo ciò che i produttori e i recensori dichiarano pubblicamente.

Prodotti coperti (in ordine): Eiosis E2Deesser, SSL DeEss, iZotope RX De-ess, Sonnox Oxford SuprEsser, TDR Nova, oeksound soothe2/soothe3, Kilohearts (Snapin/Multipass/Snap Heap). In chiusura: analisi "catena generica vs de-esser dedicato".

Ogni prodotto ha una tabella: Detection, Processing, Temporal, Spectral, Preservation, Stereo, Monitoring, Performance, Limitations.

## 1. Eiosis E2Deesser (distribuito oggi da Slate Digital): cos'è la detection "intelligente" e come separa le sibilanti?

### Takeaway
E2Deesser non è un de-esser a soglia+banda: un "Sibilants Detection algorithm" decide istante per istante se il segnale è sibilante o "voiced" e il plug-in commuta (con crossfade) fra due catene di processing separate, ognuna con il proprio EQ a 4 bande. I controlli "S-Ratio", "Sibilance" o "Tame" NON esistono nella documentazione pubblica: i controlli reali sono Mode, Sensitivity, Amount, Auto, Smooth, Sibilant Wide Band Gain, Dry/Wet.

### Cited Findings
- Architettura dichiarata: l'ingresso alimenta tre unità, il "Sibilants Detection algorithm", il processing "Sibilants" e il processing "Voiced"; la detection è impostata con **Mode** e regolata con **Sensitivity** — [Slate Digital, E2Deesser docs](https://docs.slatedigital.com/E2Deesser/E2Deesser.html)
- Regola di commutazione documentata: quando non vengono rilevate sibilanti esce solo il path "Voiced" processato; quando vengono rilevate esce solo il path "Sibilants" processato — [manuale E2Deesser (Slate support, PDF)](https://support.slatedigital.com/hc/en-us/article_attachments/20097019150995); [Slate docs](https://docs.slatedigital.com/E2Deesser/E2Deesser.html)
- La recensione SOS (dic. 2016, Paul White) conferma che i due path sono equalizzati/processati in modo indipendente e che l'uscita commuta fra i due con crossfade — [Sound On Sound](https://www.soundonsound.com/reviews/eiosis-e2-de-esser-1216)
- Path Voiced: "Voiced EQ" fino a 4 bande (Bell, High Shelf, Air). Path Sibilants: "Sibilants EQ" fino a 4 bande (Bell, High Shelf, Low Pass), "Sibilant Wide Band Gain" (±18 dB), **Auto**, **Smooth** — [Slate docs](https://docs.slatedigital.com/E2Deesser/E2Deesser.html)
- **Amount** scala insieme Sibilant Wide Band Gain, Sibilants EQ, Auto e Smooth (default 50%). **Sensitivity**: 0% = detection disattivata, 100% = "very drastic" (default 50%) — [Slate docs](https://docs.slatedigital.com/E2Deesser/E2Deesser.html)
- **Auto**: riduce dinamicamente i picchi di frequenza che causano risonanze sgradevoli. **Smooth**: aggiunge saturazione per ridurre la "peakiness" e le ampiezze elevate delle sibilanti (SOS: "soft saturation") — [Slate docs](https://docs.slatedigital.com/E2Deesser/E2Deesser.html); [SOS](https://www.soundonsound.com/reviews/eiosis-e2-de-esser-1216)
- **Mode** (preset di detection con parametri nascosti): Solo Vocal, Background Vocals, Voice Over, Guitar Squeaks, Overheads, Stereo Mastering, M/S Mastering, Mid Mastering — [Slate docs](https://docs.slatedigital.com/E2Deesser/E2Deesser.html); [SOS](https://www.soundonsound.com/reviews/eiosis-e2-de-esser-1216)
- Lookahead: "Zero Delay" (nessuna latenza), 5 ms, 15 ms; 5 e 15 ms aggiungono latenza compensata dal DAW. Il lookahead NON è salvato in sessione/preset ma in un file globale condiviso da tutte le istanze — [Slate docs](https://docs.slatedigital.com/E2Deesser/E2Deesser.html)
- Idle: "Idle Auto" (default, soglia calcolata dal livello d'ingresso, processing in pausa sotto soglia), "Idle Off", "Idle Manual"; scopo dichiarato: ottimizzare la CPU (SOS: evita anche di processare respiri e room tone) — [Slate docs](https://docs.slatedigital.com/E2Deesser/E2Deesser.html); [SOS](https://www.soundonsound.com/reviews/eiosis-e2-de-esser-1216)
- Monitoring: "Voiced Listen", "Sibilants Listen" (senza Wide Band Gain), "Sibilants Focus" (abbassa il path Voiced); spettrogramma con colormap separate per input e detection, durata max 10 s, Transport/Loop Sync (MusicRadar, nov. 2016: path Voiced e Sibilants mostrati "in blue and brown respectively"; Sensitivity "sets the sibilance detection threshold"; contro: "No 'under-the-hood' control") — [Slate docs](https://docs.slatedigital.com/E2Deesser/E2Deesser.html); [MusicRadar](https://musicradar.com/reviews/tech/eiosis-e2deesser-642962)
- Stereo per Mode: Solo Vocal = detection uguale su L/R; Background Vocals = detection indipendente per canale (sconsigliato su voci soliste riverberate); Mid Mastering = solo Mid; M/S Mastering = Mid e Side indipendenti — [Slate docs](https://docs.slatedigital.com/E2Deesser/E2Deesser.html)
- Limiti documentati: Guitar Squeaks rileva solo squeak con corde smorzate, non mentre le note suonano; Voice Over più reattivo, può scattare su rumore/respiri (consigliato Idle Manual) — [Slate docs](https://docs.slatedigital.com/E2Deesser/E2Deesser.html)
- SOS: troppo Auto + notching dinamico profondo può dare un suono "extremely lispy"; ottenere il meglio "still requires a little more time" di un de-esser tipico; tra i pro "minimal artifacts"; può gestire problemi che "other de-essers simply give up on" — [SOS](https://www.soundonsound.com/reviews/eiosis-e2-de-esser-1216)
- Storia/distribuzione: originale Eiosis del 2008, rimasto fuori catalogo, rilanciato ~2016 (AAX, iLok 2ª gen., 149 $); oggi documentato e venduto come "Slate Digital Eiosis E2Deesser" — [SOS](https://www.soundonsound.com/reviews/eiosis-e2-de-esser-1216); [Thomann](https://www.thomann.co.uk/slate_digital_eiosis_e2deesser.htm)

| Asse | E2Deesser (fatti documentati) |
|---|---|
| Detection | Classificatore sibilante/voiced proprietario ("Sibilants Detection algorithm"), tarato da Mode (8 contesti) + Sensitivity; algoritmo interno non descritto pubblicamente |
| Processing | Commutazione con crossfade fra due catene: Voiced (EQ 4 bande) e Sibilants (EQ 4 bande, Wide Band Gain ±18 dB, Auto anti-risonanze, Smooth saturazione); Amount macro; Dry/Wet |
| Temporal | Lookahead Zero Delay / 5 ms / 15 ms (globale, non per preset); attack/release espliciti esposti all'utente: not found (un controllo "Response" compare solo in un riassunto di ricerca della v.2008, non verificato su fonte primaria) |
| Spectral | EQ statici diversi per sibilanti e voce + "Auto" che riduce picchi risonanti in modo dinamico |
| Preservation | La voce non-sibilante passa per un path separato e non viene compressa; rischio "lispy" se Auto/notch eccessivi (SOS) |
| Stereo | Linked (Solo Vocal), unlinked (Background Vocals), Mid-only, M/S indipendente |
| Monitoring | Voiced Listen, Sibilants Listen, Sibilants Focus; spettrogramma con evidenziazione delle sibilanti rilevate |
| Performance | Idle Auto/Manual per risparmiare CPU; misure CPU pubblicate: not found; latenza 0 / 5 / 15 ms |
| Limitations | Curva di apprendimento più lunga; Voice Over sensibile a respiri/rumore; Guitar Squeaks limitato; lookahead non salvato nel preset |

### Inferences
- La logica "switch tra due path" è concettualmente un gate/crossfade guidato da un classificatore: il valore sta interamente nella qualità del classificatore, non nella catena di processing (che è replicabile con EQ e gain). Questo è un punto di riferimento diretto per ZYDA: la detection è il prodotto.
- Mettere il lookahead fuori dal preset è una scelta di workflow discutibile (un preset non riproduce esattamente il risultato su un'altra macchina/sessione): ZYGOTE DEESS dovrebbe salvare tutto ciò che altera il suono.

### Gaps
- Nessuna descrizione pubblica delle feature usate dal classificatore (spettrali, temporali, ML?): not found.
- Numero di versione corrente (dic. 2026), attack/release interni, carico CPU misurato: not found.
- "S-Ratio", "Sibilance", "Tame" richiesti nella consegna: nessuna fonte li associa a E2Deesser (probabilmente nomi di altri prodotti).

## 2. SSL DeEss (Solid State Logic, plug-in software): controlli, detection, Split/Broadband, latenza

### Takeaway
SSL DeEss è un de-esser "classico evoluto": sidechain filtrato (HP/LP Butterworth 3° ordine) che pilota un compressore a **soglia relativa** (indipendente dal livello d'ingresso), con blend continuo fra SPLIT e BROADBAND, target Mid/Side, lookahead e oversampling opzionali, e un controllo BRIGHTEN per compensare l'opacità. Il manuale non pubblica nessun valore di latenza.

### Cited Findings
- Posizionamento: "workflow-oriented correctional tool for classic precision sibilance reduction and high-frequency control" — [SSL DeEss User Guide (PDF, 2022)](https://www.solidstatelogic.com/assets/uploads/downloads/Brochures/DeEss%20User%20Guide.pdf)
- Soglia **relativa**: impostata rispetto alla loudness del segnale e non come valore assoluto; il de-essing avviene "no matter how loud or quiet the signal is"; alzare il gain prima di DeEss lascia invariata la risposta; per questo la soglia non è disegnata come linea nel grafico — [SSL DeEss User Guide](https://www.solidstatelogic.com/assets/uploads/downloads/Brochures/DeEss%20User%20Guide.pdf)
- Detector: filtri sidechain HP e LP attivabili separatamente, "3rd order Butterworth filters that are chosen to be sharp but allow for transparent de-essing"; grafico FFT del sidechain con maniglie trascinabili; ascolto del sidechain filtrato con l'etichetta "FILTERS" — [SSL DeEss User Guide](https://www.solidstatelogic.com/assets/uploads/downloads/Brochures/DeEss%20User%20Guide.pdf)
- Controlli compressore: **THRESHOLD** (relativa) e **AMOUNT** (intensità, incluso il massimo gain reduction) — [SSL DeEss User Guide](https://www.solidstatelogic.com/assets/uploads/downloads/Brochures/DeEss%20User%20Guide.pdf)
- **BLEND** fra SPLIT (attenuazione solo sulla banda definita nella sezione FILTERS) e BROADBAND (attenuazione uguale su tutte le frequenze), con posizioni intermedie (es. 50/50). Il range massimo di gain reduction di ciascun modo è fisso; quello BROADBAND è meno estremo perché il ducking dell'intero segnale è più evidente — [SSL DeEss User Guide](https://www.solidstatelogic.com/assets/uploads/downloads/Brochures/DeEss%20User%20Guide.pdf)
- **BRIGHTEN**: "essentially limits the transients of the signal in the filtered range, and then boosts the entire signal above the high-pass frequency cut-off" — pensato per "rejuvenate" un segnale dopo de-essing pesante — [SSL DeEss User Guide](https://www.solidstatelogic.com/assets/uploads/downloads/Brochures/DeEss%20User%20Guide.pdf)
- **LOOKAHEAD**: permette di reagire leggermente prima dell'evento sibilante; "Turning the LOOKAHEAD on will introduce latency to the plug-in!" (nessun valore in ms) — [SSL DeEss User Guide](https://www.solidstatelogic.com/assets/uploads/downloads/Brochures/DeEss%20User%20Guide.pdf)
- **OVERSAMPLING** automatico per ridurre l'aliasing introdotto dalla compressione: sotto 88,2 kHz si applica 4x (48 kHz → 192 kHz) — [SSL DeEss User Guide](https://www.solidstatelogic.com/assets/uploads/downloads/Brochures/DeEss%20User%20Guide.pdf)
- Mid/Side: si può processare solo MID o solo SIDE — [SSL DeEss User Guide](https://www.solidstatelogic.com/assets/uploads/downloads/Brochures/DeEss%20User%20Guide.pdf)
- Monitoring: grafico storico della compressione sul segnale d'ingresso pre-filtro con tre tonalità (giallo brillante ≥ 6 dB di GR, giallo tenue < 6 dB, grigio = intatto); audition "COMPRESSOR" = differenza pre/post; **AUTO LISTEN** attiva automaticamente l'ascolto FILTERS mentre si toccano HP/LP e COMPRESSOR mentre si toccano AMOUNT/THRESHOLD; meter d'uscita con avviso clipping; GR istantanea — [SSL DeEss User Guide](https://www.solidstatelogic.com/assets/uploads/downloads/Brochures/DeEss%20User%20Guide.pdf)
- Preset per tipo di voce (Tenor, Alto, Soprano) e per strumenti; formati VST, VST3, AU, AAX; al momento della guida non nativo Apple Silicon (testato in Rosetta 2) — [SSL DeEss User Guide](https://www.solidstatelogic.com/assets/uploads/downloads/Brochures/DeEss%20User%20Guide.pdf)
- Parente SSL: nel manuale di Vocalstrip 2 (de-esser integrato) si raccomanda di disattivare il Lookahead quando si monitorano ingressi live (dato da snippet di ricerca del manuale ufficiale, non letto per intero) — [SSL Vocalstrip 2 User Guide (PDF)](https://www.solidstatelogic.com/assets/uploads/downloads/Brochures/Vocalstrip%202%20User%20Guide.pdf)

| Asse | SSL DeEss (fatti documentati) |
|---|---|
| Detection | Sidechain filtrato HP/LP (Butterworth 3° ordine) + compressore con soglia relativa alla loudness del segnale (level-independent) |
| Processing | Riduzione di gain SPLIT (banda) ↔ BROADBAND (tutto), blend continuo; range max fisso per modo; AMOUNT; BRIGHTEN (limitazione transienti in banda + boost sopra l'HP) |
| Temporal | Attack/release non esposti (ballistica interna); LOOKAHEAD on/off con latenza non quantificata |
| Spectral | Banda definita solo dai filtri sidechain; nessun EQ dinamico multi-banda |
| Preservation | Soglia relativa = de-essing anche delle sibilanti deboli; BRIGHTEN compensa la perdita di brillantezza; nessuna logica esplicita per consonanti non sibilanti |
| Stereo | Stereo o solo MID o solo SIDE; controllo link L/R: not found |
| Monitoring | Ascolto sidechain (FILTERS), differenza (COMPRESSOR), AUTO LISTEN, storico GR a tre livelli, FFT del sidechain |
| Performance | Oversampling 4x automatico sotto 88,2 kHz; latenza e CPU numeriche: not found |
| Limitations | Soglia relativa non visualizzabile come linea; nessun dato di latenza; supporto ARM nativo assente all'epoca del manuale (2022) |

### Inferences
- La soglia relativa risolve un lamento classico (il de-esser che smette di lavorare quando il cantante si allontana o canta piano), ma può aumentare i falsi positivi su passaggi molto quieti: la guida stessa la presenta come vantaggio, senza discutere il rischio.
- BRIGHTEN è un'ammissione esplicita che il de-essing standard opacizza la voce: ZYGOTE DEESS dovrebbe misurare la perdita di brillantezza invece di compensarla a valle.

### Gaps
- Latenza del LOOKAHEAD e dell'OVERSAMPLING in campioni/ms: not found. Versione corrente (dic. 2026) e stato del supporto Apple Silicon oggi: not found.
- "SSL Native De-Esser" come prodotto separato: non trovato un manuale dedicato; esiste il de-esser dentro Vocalstrip 2 (non approfondito).

## 3. iZotope RX De-ess (RX 8–11, oggi RX 12): Classic vs Spectral, Spectral Shaping/Flattening, speech/music, offline vs real-time, latenza

### Takeaway
RX De-ess offre due algoritmi: **Classic** (envelope di gain broadband, "less targeted") e **Spectral** (compressore multibanda "with dozens of bands" che attenua solo le alte frequenze dove la sibilante è attiva e può rimodellarne lo spettro verso un profilo di rumore target). La soglia di default è **relativa al livello del parlato**. La documentazione pubblica consultata (RX 8–9) non pubblica latenza né opzioni esplicite "speech vs music"; per RX 11/12 non risultano novità documentate sul De-ess.

### Cited Findings
- Scopo: attenua la sibilanza, "the harsh high-frequency sounds" di S, F, X, SH e C dolce — [RX 8 Help, De-ess](https://s3.amazonaws.com/izotopedownloads/docs/rx8/en/de-ess/index.html)
- **Classic**: "Detects sibilants and attenuates them with a broadband gain envelope"; poiché attenua tutte le frequenze è "less targeted" dello Spectral. Le note di RX 6 descrivevano il lato classico come modello VCA (da snippet di ricerca della documentazione RX 6) — [RX 9 Help (v9.3.0), De-ess](https://s3.amazonaws.com/izotopedownloads/docs/rx9/en/de-ess/index.html); [RX 6 Help](https://s3.amazonaws.com/izotopedownloads/docs/rx6/24-de-ess/index.html)
- **Spectral**: "more transparent, intelligent, and frequency-specific"; "only attenuates the high frequencies where sibilance is most active, leaving the lower frequencies untouched"; è un "multiband compressor with dozens of bands" capace di comprimere il livello delle sibilanti, modellarne lo spettro e "avoid modulation of ambient noise" — [RX 9 Help](https://s3.amazonaws.com/izotopedownloads/docs/rx9/en/de-ess/index.html); [RX 8 Help](https://s3.amazonaws.com/izotopedownloads/docs/rx8/en/de-ess/index.html)
- **Threshold**: *Relative* (default) in dB rispetto al livello del parlato; *Absolute* (checkbox) in dBFS — [RX 9 Help](https://s3.amazonaws.com/izotopedownloads/docs/rx9/en/de-ess/index.html)
- **Cutoff Frequency**: crossover fra parlato da preservare e sibilanza da ridurre; limite inferiore della detection — [RX 9 Help](https://s3.amazonaws.com/izotopedownloads/docs/rx9/en/de-ess/index.html)
- **Spectral Flattening**: 0% = compressione uniforme su tutte le bande, forma naturale della sibilante preservata; 100% = forma appiattita verso il profilo di rumore di **Spectral Tilt**; "the flatter you go, the more the sibilant is reduced" — [RX 9 Help](https://s3.amazonaws.com/izotopedownloads/docs/rx9/en/de-ess/index.html)
- **Spectral Tilt**: profilo target; 0 ≈ decadimento tipo rumore rosa, negativo = più basso (tipo marrone), positivo = più acuto (tipo bianco); "most effective when the Spectral Shaping control is set to a non-zero value" — [RX 9 Help](https://s3.amazonaws.com/izotopedownloads/docs/rx9/en/de-ess/index.html)
- **Spectral Shaping**: determina se le bande lavorano in modo indipendente o collegate alle bande adiacenti (range non documentato) — [RX 8 Help](https://s3.amazonaws.com/izotopedownloads/docs/rx8/en/de-ess/index.html); [RX 9 Help](https://s3.amazonaws.com/izotopedownloads/docs/rx9/en/de-ess/index.html)
- **Speed** Fast/Slow: attack e release "program-dependent" in entrambi i modi. Troubleshooting ufficiale: troppo veloce = transienti smussati e perdita di definizione HF nel transiente iniziale (usare Slow); troppo lento = "pumping" in alto e troppa attenuazione HF (usare Fast) — [RX 8 Help](https://s3.amazonaws.com/izotopedownloads/docs/rx8/en/de-ess/index.html); [RX 9 Help](https://s3.amazonaws.com/izotopedownloads/docs/rx9/en/de-ess/index.html)
- Edizioni: De-ess è nelle edizioni Standard e Advanced (doc RX 9) — [RX 9 Help, print](https://s3.amazonaws.com/izotopedownloads/docs/rx9/en/print/index.html)
- RX 12 (versione corrente promossa da iZotope): le novità annunciate riguardano Scene Rebalance, Stems View, Music Rebalance/Dialogue Isolate e reti neurali ricostruite; nessuna novità specifica sul De-ess trovata — [SOS news RX 12](https://www.soundonsound.com/news/izotope-rx-12-here); [iZotope RX 12 features](https://www.izotope.com/en/products/audio-repair/rx/features/)
- Nota di contesto: iZotope ha anche un prodotto separato, **Velvet**, "smart de-esser" che divide l'ingresso in canali Sibilance e Tonal (da snippet SOS; non approfondito, fuori scope) — [SOS news Velvet](https://www.soundonsound.com/news/izotope-unveil-velvet-smart-de-esser)

| Asse | iZotope RX De-ess (fatti documentati) |
|---|---|
| Detection | Livello sopra Cutoff Frequency vs soglia relativa al livello del parlato (default) o assoluta in dBFS; dettagli del detector non pubblicati |
| Processing | Classic = gain broadband (VCA-like); Spectral = compressione multibanda a decine di bande solo sopra il cutoff |
| Temporal | Speed Fast/Slow con attack/release program-dependent; lookahead e latenza: not found |
| Spectral | Spectral Flattening + Spectral Tilt (rimodellamento verso profilo rosa/marrone/bianco); Spectral Shaping = linking fra bande adiacenti |
| Preservation | Sotto il cutoff nulla viene toccato (Spectral); Flattening 0% conserva la forma naturale della sibilante; Spectral evita di modulare il rumore ambiente |
| Stereo | Gestione L/R o link: not found nelle pagine consultate |
| Monitoring | Opzione di ascolto solo-sibilanti: non trovata nelle pagine RX 8/9 consultate (not found) |
| Performance | CPU e latenza del plug-in: not found; il modulo esiste sia nell'Audio Editor (offline) sia come plug-in (per edizione) |
| Limitations | Fast = transienti smussati; Slow = pumping HF; nessuna opzione speech/music documentata nella pagina del modulo |

### Inferences
- "Spectral Flattening/Tilt" è il concetto più interessante per ZYGOTE DEESS: invece di abbassare uniformemente la banda, rimodella lo spettro della sibilante verso un target (forma del rumore). È una misura diretta di "quanto la S resta una S": a 0% si preserva il timbro, a 100% si massimizza la riduzione. Va tradotto in un parametro misurabile (distanza spettrale dalla forma originale).
- La soglia relativa al livello del parlato è la stessa idea di SSL (soglia relativa) e Sonnox (Auto Level Tracking): tre concorrenti convergono, quindi per ZYDA un riferimento di livello "voiced" è un requisito, non una feature.

### Gaps
- Latenza del plug-in RX De-ess (RX 11/12), lookahead, opzione "Output sibilance only" e preset speech vs music: not found (il manuale RX 11 PDF supera 10 MB e non è stato letto; la pagina RX 11/12 non è stata trovata).
- Differenze di De-ess fra RX 11 e RX 12: nessuna fonte trovata.

## 4. Sonnox Oxford SuprEsser: processing "Inside/Outside", Auto Level Tracking, listen modes, latenza

### Takeaway
SuprEsser è un dynamic EQ lineare in fase costruito attorno a una coppia complementare di filtri passa-banda/elimina-banda: per default comprime solo il contenuto "Inside" della banda e lo rimescola con il contenuto "Outside" non toccato. L'Auto Level Tracking fa seguire alla soglia il livello generale del segnale (finestra di 24 dB, risposta asimmetrica). È il concorrente con la documentazione tecnica più completa, incluse le latenze esatte (da 93 campioni a oltre 12000 a seconda della versione e del buffer).

### Cited Findings
- Concetto: "a simple and intuitive De-Esser, plus access to a much more sophisticated frequency-specific compressor" — un "full-blown dynamic EQ"; de-essa solo la banda scelta, "so you won't end up with an over-de-essed lisp-like voice with all the high frequencies gone!" — [Sonnox Oxford SuprEsser User Guide (PDF)](https://www.hhb.co.uk/wp-content/uploads/user_manual_20141103153642_61688.pdf)
- Architettura: coppia di filtri "mutually opposing" (passa-banda stretto + elimina-banda complementare): un path contiene solo la banda, l'altro l'ingresso senza la banda; rimescolati in rapporto uguale ridanno l'originale. Il segnale passa-banda va sia al sidechain sia al path principale del compressore — [SuprEsser User Guide](https://www.hhb.co.uk/wp-content/uploads/user_manual_20141103153642_61688.pdf)
- Il cuore è una versione potenziata del compressore di Oxford Dynamics; i crossover sono lineari in fase, modellati sui filtri Oxford EQ; in Bandpass Mode coppie di filtri Oxford R3 fino a 72 dB/ottava di separazione — [SuprEsser User Guide](https://www.hhb.co.uk/wp-content/uploads/user_manual_20141103153642_61688.pdf)
- Tipi di filtro automatici: WIDTH al minimo (0,2 ottave) → "High-Q Notch" con quattro filtri Oxford EQ Type-2 (fino a 80 dB di GR al centro); bordo a 20 Hz → LF-Cut; bordo a 20 kHz → HF-Cut ("This is how some more primitive De-Essers work") — [SuprEsser User Guide](https://www.hhb.co.uk/wp-content/uploads/user_manual_20141103153642_61688.pdf)
- Modi TRIGGER/AUDIO: Band-Band (default: ducking solo nella banda, innescato dalla banda), Band-Wide (ducking dell'intero segnale innescato dalla banda = compressore con sidechain EQ), Wide-Band (banda ridotta, innescata dal segnale intero), Wide-Wide (compressore normale) — [SuprEsser User Guide](https://www.hhb.co.uk/wp-content/uploads/user_manual_20141103153642_61688.pdf)
- **Auto Level Tracking** (LEVEL TRACKING/AUTO IN, ON di default): la soglia segue il livello generale dell'ingresso wide e THRESHOLD imposta l'offset; consiglio: THRESHOLD 6 dB sotto i picchi per 6 dB di GR relativa. In Band-Band la soglia segue il livello post elimina-banda ("everything except the troublesome frequencies") — [SuprEsser User Guide](https://www.hhb.co.uk/wp-content/uploads/user_manual_20141103153642_61688.pdf)
- Dettagli del tracking: finestra di lavoro di 24 dB (i campioni fuori finestra sono esclusi, così le pause non fanno crollare la soglia e la consonante dopo una pausa non viene sovra-ridotta); con un fade lento la soglia segue fino a 36 dB; risponde più in fretta alle salite e più lentamente alle discese; **DAMPING** = costante di tempo del tracking (0,1–10 s); "After-Silence Start Level" impostabile muovendo la soglia in silenzio (linea fantasma) — [SuprEsser User Guide](https://www.hhb.co.uk/wp-content/uploads/user_manual_20141103153642_61688.pdf)
- Listen: **MIX** (crossfade 50%: elimina-banda + passa-banda compresso), **INSIDE** (solo passa-banda processato, per trovare il problema sweepando), **OUTSIDE** (solo elimina-banda: il problema sparisce quando la banda è centrata). Il Wet/Dry è dentro il modulo dinamico e funziona come atteso solo in Mix o Inside — [SuprEsser User Guide](https://www.hhb.co.uk/wp-content/uploads/user_manual_20141103153642_61688.pdf)
- Controlli e range: Threshold 0 a −84 dBFS; Attack 0,01–52 ms; Hold 0,01–30 s; Release 0,01–3,11 s; Ratio da 1:1 a ∞:1 fino a −2,5:1 (ratio negativo per "eliminate 'esses' when they occur, rather than simply keeping them below a threshold"); Soft Knee 0/5/10/15/20 dB; Makeup 0–24 dB; Width 0,2–10 ottave; Slope 12–72 dB/ott; Frequency 20 Hz–20 kHz — [SuprEsser User Guide](https://www.hhb.co.uk/wp-content/uploads/user_manual_20141103153642_61688.pdf)
- Guida temporale del manuale: attack troppo lento non cattura "the hard front edges of consonants like T's"; per de-essing attack "as fast as possible without distortion", hold minimo; release troppo veloce fa seguire al gain la forma d'onda causando distorsione. Il motore dinamico usa internamente 20 campioni di look-ahead — [SuprEsser User Guide](https://www.hhb.co.uk/wp-content/uploads/user_manual_20141103153642_61688.pdf)
- Latenza (convoluzione con kernel fisso): **Standard** kernel 2048 → 1044–3092 campioni; **HR** kernel 8192 → 4116–12308 campioni (può superare la compensazione di Pro Tools HD); **LL** kernel 512 → 276–3072 campioni, non usabile molto sotto 400 Hz; **DS (AAX DSP)** kernel 128, filtri da 1 kHz: DSP 93 campioni (1,9 ms a 48 kHz), Native 180 campioni, costante. Con buffer più piccolo del kernel la latenza sale (LL con buffer 256 = 532 campioni) — [SuprEsser User Guide](https://www.hhb.co.uk/wp-content/uploads/user_manual_20141103153642_61688.pdf)
- CPU: la convoluzione "is expensive on CPU resources"; kernel grandi + buffer piccoli possono causare click in monitoraggio (non nel bounce); avviso rosso nella GUI — [SuprEsser User Guide](https://www.hhb.co.uk/wp-content/uploads/user_manual_20141103153642_61688.pdf)
- Display: FFT dell'ingresso con regione rosa di GR, linea di picco della frequenza più energetica nella banda (click = centra la banda), picco time-domain della banda e linea di soglia (distanza = GR attesa; con ratio 2:1 di default, soglia 12 dB sotto il picco ≈ 6 dB di GR) — [SuprEsser User Guide](https://www.hhb.co.uk/wp-content/uploads/user_manual_20141103153642_61688.pdf)

| Asse | Sonnox Oxford SuprEsser (fatti documentati) |
|---|---|
| Detection | Livello della banda passa-banda (o wide) vs soglia assoluta o con Auto Level Tracking (finestra 24 dB, asimmetrico, DAMPING 0,1–10 s) |
| Processing | Compressione della sola banda (Band-Band) rimescolata con l'Outside intatto; oppure broadband (Band-Wide); ratio negativi fino a −2,5:1 |
| Temporal | Attack 0,01–52 ms, Hold, Release 0,01–3,11 s; look-ahead interno di 20 campioni; latenza da 93 campioni (DS) a 12308 (HR) |
| Spectral | Banda definita da Frequency/Width/Slope (fino a 72 dB/ott), notch High-Q automatico, LF-Cut/HF-Cut |
| Preservation | Ciò che sta fuori banda non viene toccato; lineare in fase, nessuna rotazione di fase al crossover |
| Stereo | Gestione L/R/link/M-S: not found nel manuale |
| Monitoring | Mix / Inside / Outside; FFT con peak frequency cliccabile; picco banda vs linea di soglia |
| Performance | Convoluzione costosa; tre build native a kernel fisso (LL/Standard/HR) + DS per HDX/S3L (3 istanze mono per chip a 48 kHz) |
| Limitations | Latenza alta e dipendente dal buffer; LL inutilizzabile sotto ~400 Hz; DS solo 44,1/48 kHz e filtri ≥ 1 kHz; una sola banda |

### Inferences
- Il tracking asimmetrico con finestra di 24 dB è la soluzione documentata più esplicita al problema "consonante dopo una pausa sovra-ridotta": è un requisito diretto per ZYDA (stato del riferimento di livello durante le pause).
- Il prezzo della fase lineare è una latenza grande e variabile: ZYGOTE DEESS dovrebbe offrire una modalità a latenza fissa e dichiarata, misurata.

### Gaps
- Versione corrente nel 2026 (il manuale letto è del 2014 circa) e gestione stereo/link: not found.

## 5. Tokyo Dawn Records TDR Nova: uso come de-esser, comportamento delle bande dinamiche, latenza/fase

### Takeaway
TDR Nova (free; versione GE a pagamento) è un "parallel dynamic equalizer" a 4 bande dinamiche + HP/LP: si de-essa mettendo una banda bell o shelf sulla zona sibilante con threshold/ratio/attack/release propri. Non ha detection sibilante dedicata, lookahead documentato né modalità lineare in fase documentata; la latenza è visibile nelle impostazioni ma il manuale non ne pubblica il valore.

### Cited Findings
- La pagina prodotto cita esplicitamente "a sibilance problem in your perfect take" e la "Frequency selective compression"; versione più recente 2.2.3 ("Maintenance update", aggiunto Linux); formati VST2/VST3/AU/AAX — [TDR Nova, pagina prodotto](https://www.tokyodawn.net/tdr-nova/)
- "NOVA's equalizer bands can dynamically adjust GAIN in dependence of a sidechain signal"; esempio d'uso: "reduce excessive sibilance in a vocal part" (nessun preset di de-essing nominato) — [TDR Nova manual](https://docs.tokyodawn.net/nova-manual/)
- Topologia: "NOVA is a parallel dynamic equalizer"; a parte i filtri HP/LP d'ingresso, il processing è completamente parallelo; ogni banda ha un proprio processore dinamico che ascolta il proprio ingresso di banda; bande da 10 Hz a 40 kHz, bell o shelf con Q continuo — [TDR Nova manual](https://docs.tokyodawn.net/nova-manual/)
- Controlli di banda: Threshold (meter blu = livello sidechain), Ratio (knee implicito dipendente dal ratio, "particularly smooth at low ratio"), Attack, Release, Gain ±12 dB ("Gain is applied after (dynamics) detection"), meter giallo di GR; controllo "Range" non documentato — [TDR Nova manual](https://docs.tokyodawn.net/nova-manual/)
- SPLIT on = processore indipendente per banda; SPLIT off = la banda segue il detector della W-Band (wideband) con i suoi RATIO/ATTACK/RELEASE; STICKY = la banda ignora la compressione W-Band — [TDR Nova manual](https://docs.tokyodawn.net/nova-manual/)
- Sidechain: INT SC (ingresso stesso), EXT SC, "INT SC (flat)" = sidechain interno senza filtro (dal changelog 2.0.0: disattiva i filtri sidechain interni a 3 dB/ott); "AAX sidechains are always mono"; il comportamento del sidechain varia molto fra formati e host — [TDR Nova manual](https://docs.tokyodawn.net/nova-manual/); [pagina prodotto/changelog](https://www.tokyodawn.net/tdr-nova/)
- Monitoring: Band solo (CTRL/CMD+SHIFT), **GR DELTA** che mette in solo le modifiche fatte da tutti i processori dinamici, analizzatore che può seguire il sidechain — [TDR Nova manual](https://docs.tokyodawn.net/nova-manual/)
- Qualità: Eco ("internal bandwidth ~100kHz"), Precise (default, "~200kHz"), Precise+ ("with internal nonlinearity"), opzione "Highest quality rendering"; latenza e sample rate visibili in Settings > Processing, nessun valore numerico nel manuale — [TDR Nova manual](https://docs.tokyodawn.net/nova-manual/)
- Fase: il manuale non dice se i filtri siano a fase minima o lineare; il Dry Mix è ritardato con "a distorted phase response" diversa dal wet — [TDR Nova manual](https://docs.tokyodawn.net/nova-manual/)
- Stereo: Process-Target Stereo, Mono, Left, Right, Sum, Diff (Sum/Diff = solo Mid o solo Side), impostazione globale del plug-in; **Dual Mono** scollega tutti i processori dinamici — [TDR Nova manual](https://docs.tokyodawn.net/nova-manual/)
- Limiti documentati: 4 bande dinamiche + W-Band; max 20 preset utente; la compensazione di gain EQ vale solo per i cambi statici — [TDR Nova manual](https://docs.tokyodawn.net/nova-manual/)

| Asse | TDR Nova (fatti documentati) |
|---|---|
| Detection | Livello della banda (sidechain interno filtrato a 3 dB/ott, flat o esterno) vs Threshold; nessuna detection sibilante |
| Processing | Dynamic EQ parallelo: la banda bell/shelf riduce (o espande) il gain sopra soglia; Gain ±12 dB statico |
| Temporal | Attack/Release per banda (range numerici: not found); lookahead: not found; latenza visibile solo nel plug-in (valore: not found) |
| Spectral | 4 bande 10 Hz–40 kHz, Q continuo, HP/LP fino a 72 dB/ott (changelog 1.0.7) |
| Preservation | Agisce solo nella regione della banda; nessuna logica per consonanti/transienti |
| Stereo | Stereo, Mono, L, R, Sum (Mid), Diff (Side) globale; Dual Mono per scollegare la dinamica |
| Monitoring | Band solo, GR DELTA, analizzatore sul sidechain |
| Performance | Qualità Eco/Precise/Precise+; CPU numerica: not found |
| Limitations | 4 bande, niente lookahead/fase lineare documentati, preset utente limitati a 20, sidechain AAX mono |

### Inferences
- Nova come de-esser equivale a un "split-band dynamic EQ" generico: lavora bene su sibilanti con frequenza stabile, ma non distingue una S da un piatto, da una "t" o da un respiro brillante: tutto ciò che supera la soglia nella banda viene ridotto.

### Gaps
- Latenza in campioni per modalità di qualità, range di attack/release, tipo di fase dei filtri: not found nelle fonti pubbliche consultate.

## 6. oeksound soothe2 e soothe3: soppressione delle risonanze vs de-essing, controlli, novità di soothe3

### Takeaway
soothe è un "dynamic resonance suppressor": analizza continuamente lo spettro, trova le risonanze e applica in automatico molte attenuazioni dinamiche strette (fino a 60 dB in soothe2, fino a 40 dB in soothe3). Non classifica fonemi: un de-esser reagisce a un evento (la sibilante) in una banda, soothe reagisce alla "sporgenza" spettrale rispetto al contesto. soothe3 (19 maggio 2026) fonde Sharpness e Selectivity in **Detail**, introduce un Soft mode con soglia adattiva quasi indipendente dal livello, una modalità low-latency (0 campioni a 44,1/48 kHz) e il multicanale fino a 9.1.6.

### Cited Findings
- soothe2: "dynamic resonance suppressor" che analizza il segnale per trovare risonanze e applica la riduzione automaticamente; utilizzabile su canali, bus e mastering — [soothe2 manual](https://oeksound.com/manuals/soothe2/)
- soothe2, Mode: **soft** (default, "more transparent, preserves transients better", meno dipendente dal livello) vs **hard** (più dipendente dal livello, più potente); i valori di Depth non sono confrontabili fra modi — [soothe2 manual](https://oeksound.com/manuals/soothe2/)
- soothe2, **Depth** = quantità/sensibilità (non dB assoluti; notch fino a 60 dB al massimo); **Sharpness** = profondità/strettezza dei tagli (valori eccessivi = artefatti); **Selectivity** = soglia di prominenza (alta = solo le risonanze più evidenti); guida de-essing del manuale: Selectivity più bassa per S broadband, più alta per S fischianti o "lisping" — [soothe2 manual](https://oeksound.com/manuals/soothe2/)
- soothe2, **Attack/Release**: valori costanti ma tempi reali dipendenti dalla frequenza (più veloci in alto); release più alti riducono la distorsione di fase dei filtri in movimento rapido — [soothe2 manual](https://oeksound.com/manuals/soothe2/)
- soothe2, qualità: Oversample (risoluzione in frequenza del filtro di riduzione), Resolution (refresh della detection; "eco" "roughly halves the CPU usage" ma può dare artefatti), impostazione separata per il rendering offline; oversampling/resolution alti "extremely demanding on the CPU!" — [soothe2 manual](https://oeksound.com/manuals/soothe2/)
- soothe2, stereo/sidechain/output: M/S o L/R, Link (100% = analisi sommata, 0% = dual mono), Balance; sidechain esterno (richiede allineamento temporale); Mix, Trim, **Delta** (ascolto di ciò che viene rimosso); il bypass interno non risparmia CPU — [soothe2 manual](https://oeksound.com/manuals/soothe2/)
- soothe2, curva di sensibilità: filtri low cut/high cut + 4 bande general purpose (peaking, shelf, band shelf, band reject, tilt) con band listen; la curva "acts like an inverse or sidechain EQ rather than a strict target" (parafrasi del manuale) — [soothe2 manual](https://oeksound.com/manuals/soothe2/)
- soothe2 latenza: nessun valore nel manuale (not found) — [soothe2 manual](https://oeksound.com/manuals/soothe2/)
- soothe3 (annuncio 19/5/2026): "rebuilt from the ground up"; "The Sharpness and Selectivity parameters have been merged into a single Detail control"; Soft mode "our most transparent resonance suppression, with an adaptive threshold", "almost completely level-independent"; Hard = soglia fissa stile soothe2; più consapevole del "overall tonal balance of the source"; nuovi Tilt e Max Cut; nodi con 8 forme; linear-phase; low-latency; multicanale fino a 9.1.6; VST3/AU/AAX; 259 $ / upgrade 55 $ — [SOS news](https://www.soundonsound.com/news/oeksound-introduce-soothe3)
- soothe3 manuale (ultima modifica 7 dic. 2026): **Depth** fino a "up to 40 dB notches"; **Detail** "Higher detail results in deeper and narrower cuts" (in Soft, detail alto = costanti di detection un po' più lente); Attack/Release dipendenti dalla frequenza con "attack tilt"; Tilt separa basso (< ~500 Hz) e alto (> ~2 kHz); **Max cut** limita la riduzione massima; fino a 8 bande della curva (boost = più soppressione); band listen in delta di default — [soothe3 manual](https://oeksound.com/manuals/soothe3/)
- soothe3 latenza documentata (campioni): modi regolari 2304 (44,1/48 kHz) / 4704 (88,2/96) / 9408 (176,4/192); low latency 0 / 96 / 192 (perdendo il lookahead, qualità forzata "normal" e fase minima); linear-phase 3456 / 7008 / 14016. Qualità "normal", "high", "ultra" (risoluzione temporale); filtri a fase minima di default — [soothe3 manual](https://oeksound.com/manuals/soothe3/)
- soothe3 stereo/multicanale: L/R o M/S, Link, Stereo focus; set di canali LR, C, LFE, Surround, Ceiling con link all/group link; sidechain con pulsante SC — [soothe3 manual](https://oeksound.com/manuals/soothe3/)
- Limiti soothe3: Hard + detail molto alto "can introduce unwanted artifacts"; depth estrema può "mangle the sound source beyond recognition"; low latency rinuncia al lookahead — [soothe3 manual](https://oeksound.com/manuals/soothe3/)
- soothe2 è ora elencato come prodotto legacy — [Music Manta](https://www.musicmanta.com/news/oeksound-soothe3)

| Asse | soothe2 / soothe3 (fatti documentati) |
|---|---|
| Detection | Analisi continua delle risonanze rispetto al contesto spettrale; s2: Selectivity come soglia di prominenza; s3: Soft con soglia adattiva, consapevole del bilanciamento tonale |
| Processing | Molti notch dinamici stretti (s2 fino a 60 dB, s3 fino a 40 dB, Max cut in s3); curva di sensibilità a bande |
| Temporal | Attack/Release dipendenti dalla frequenza; s3 latenza 2304 campioni a 48 kHz (≈ 48 ms, calcolato) in modo regolare, 0 in low-latency; s2: not found |
| Spectral | Tutto lo spettro, concentrabile con la curva (s2: low/high cut + 4 bande; s3: fino a 8 bande, 8 forme) |
| Preservation | s2 soft "preserves transients better"; release alti riducono la distorsione di fase; nessuna nozione di fonema o consonante |
| Stereo | L/R o M/S, Link 0–100%, Balance/Stereo focus; s3 multicanale fino a 9.1.6 |
| Monitoring | Delta, band listen (delta), grafico di riduzione |
| Performance | Qualità/oversampling molto pesanti; eco (s2) dimezza circa la CPU; bypass interno non riduce la CPU |
| Limitations | Artefatti a sharpness/detail alti; depth estrema distrugge il timbro; latenza alta nei modi regolari di s3 |

### Inferences
- Differenza concettuale (dedotta dalle fonti): un de-esser decide "c'è una sibilante adesso?" e attenua una banda; soothe decide "quale frequenza sporge rispetto alle vicine adesso?" e attenua solo quelle. Su una S a larga banda, soothe con Selectivity alta può lasciarla quasi intatta (il manuale stesso consiglia Selectivity bassa per S broadband); su una S fischiante e stretta può essere più chirurgico di un de-esser a banda.
- La latenza di 2304 campioni nei modi regolari di soothe3 suggerisce un'analisi a blocchi FFT con lookahead lungo: non adatto al tracking se non in low-latency, che rinuncia al lookahead (trade-off documentato).

### Gaps
- Latenza di soothe2 in campioni, valori numerici di Attack/Release, misure CPU comparative: not found.

## 7. Kilohearts (Snapin, Multipass, Snap Heap): costruire un de-esser con moduli generici, e i suoi limiti

### Takeaway
Kilohearts non vende un de-esser: offre moduli gratuiti (Compressor con sidechain e detection Peak/RMS, Dynamics, Compactor) e host modulari (Multipass, venduto separatamente come prodotto, con band splitter Linkwitz-Riley fino a 5 bande — [Plugin Boutique](https://www.pluginboutique.com/products/2313-Multipass); Snap Heap, 29 $, con fino a 7 catene). Con questi si possono ricostruire un de-esser broadband con sidechain o uno split-band; nessuna fonte pubblica trovata documenta catene di de-essing specifiche usate dalla community o preset di de-essing.

### Cited Findings
- **Multipass**: "splits the audio signal into up to five different frequency bands", ogni banda con la propria lane di Snapin; crossover Linkwitz–Riley per una risposta piatta quando le bande vengono risommate; il manuale consiglia di disattivare le lane inutili per evitare "unnecessary phase distortion from the filters in the band splitter"; Enable/Mute/Solo per lane, Mix per lane (0% non processato, 100% processato), 8 macro, ingresso sidechain esterno mappabile in modalità Snapin — [Kilohearts docs, Multipass](https://kilohearts.com/docs/multipass)
- Pendenza del crossover e latenza di Multipass: non documentate nella pagina ufficiale (not found) — [Kilohearts docs, Multipass](https://kilohearts.com/docs/multipass)
- Il blog ufficiale indica che l'audio di una qualsiasi delle cinque bande (pre-effetti) può essere usato come sorgente di controllo, ad esempio per guidare un envelope follower che modula un parametro; gli envelope follower "generate envelopes based on the amplitude of the incoming signal"; avverte che processare le bande esternamente può dare risultati strani "if latency isn't correctly managed" — [Kilohearts blog, Five Things… Multipass](https://kilohearts.com/blog/five_things_you_might_not_know_about_multipass)
- Una sintesi di ricerca riporta che il marketing Kilohearts presenta lo split "without added latency" accettando una certa distorsione di fase, e che una recensione descrive i crossover come trasparenti con fase modificata solo leggermente (snippet non verificati sulla pagina originale) — [Bedroom Producers Blog, review Multipass](https://bedroomproducersblog.com/2016/03/15/kilohearts-multipass-review/)
- **Compressor** (gratis con account, Kilohearts Essentials): Threshold, Ratio, Attack, Release, Makeup, VU; sidechain: "When enabled attenuation is calculated based on a secondary input, but the effect is applied to the main input"; detection **RMS** o **Peak** ("will follow the peaks in the audio waveform"); knee, lookahead, stereo link, latenza e filtro sidechain non documentati; utilizzabile come plug-in o come Snapin in Phase Plant, Multipass e Snap Heap — [Kilohearts Compressor](https://kilohearts.com/products/compressor)
- **Dynamics** (gratis): compressione/espansione upward e downward con Low/High Threshold e Ratio, Attack, Release, Knee, In/Out Gain, Mix; sidechain non menzionato — [Kilohearts Dynamics](https://kilohearts.com/products/dynamics)
- **Compactor** (gratis, Essentials): limiter/ducker con sidechain, Attack, Hold, Release, Threshold, Range (da sintesi di ricerca della pagina ufficiale) — [Kilohearts, Introducing Compactor](https://kilohearts.com/blog/introducing_kilohearts_compactor)
- **Snap Heap**: "up to seven serial or parallel effects chains", Snapin utilizzabili "in any of up to five frequency ranges", sistema di modulazione modulare (envelopes, LFO); oggi NON è gratuito: "Regular price $29" con trial di 10 giorni (alcune fonti di terze parti lo descrivono ancora come gratuito: informazione superata); sidechain e latenza non menzionati — [Kilohearts, Snap Heap](https://kilohearts.com/products/snap_heap)

| Asse | Catena modulare Kilohearts (fatti + limiti documentati) |
|---|---|
| Detection | Livello Peak/RMS del Compressor, eventualmente su sidechain esterno o su banda di Multipass usata come sorgente di modulazione; nessuna detection di fonemi |
| Processing | Split-band (Compressor nella lane alta di Multipass) o broadband (Compressor in sidechain); Dynamics per espansione/compressione |
| Temporal | Attack/Release del Compressor; Hold in Compactor; lookahead e latenza: not found |
| Spectral | Fino a 5 bande Linkwitz-Riley (pendenza non documentata) |
| Preservation | Nessuna logica dedicata; distorsione di fase del band splitter ammessa dal manuale |
| Stereo | Stereo link e M/S del Compressor: not found |
| Monitoring | Solo/Mute per lane; ascolto sidechain dedicato: not found |
| Performance | CPU e latenza non pubblicate; moduli gratuiti |
| Limitations | Nessun filtro sidechain documentato nel Compressor; nessun lookahead documentato; max 5 bande; fase non lineare |

### Inferences
- Catena plausibile (dedotta, non documentata da Kilohearts): Multipass con crossover attorno a 5–6 kHz → Compressor in modalità Peak, attack minimo, ratio alto nella lane alta = de-esser split-band; oppure envelope follower sulla banda alta che modula un Gain/Filter nella lane alta = dynamic EQ grezzo. È equivalente al modo "Band-Band" di SuprEsser ma senza fase lineare, senza soglia relativa e senza ascolto Inside/Outside.
- Limite strutturale: il crossover fisso non segue la frequenza della sibilante (che varia per cantante e per fonema: "s" vs "sh"), e l'unica decisione disponibile è "livello sopra soglia".

### Gaps
- Catene di de-essing Kilohearts realmente usate e discusse dagli utenti, pendenza del crossover e latenza di Multipass: not found.

## 8. Analisi: quali funzioni di de-essing si replicano con una catena di processori generici, e dove un de-esser dedicato dà un vantaggio concreto

### Takeaway
Con EQ, compressore con filtro sidechain, multibanda e dynamic EQ si replicano bene il de-essing broadband, lo split-band e il dynamic EQ a banda fissa (Sonnox stesso definisce il suo modo Band-Wide "Equivalent to compressor in side chain EQ mode"). Non si replicano, o solo in modo grezzo: la classificazione sibilante/voiced con commutazione dei path (E2Deesser), la soglia relativa con tracking robusto alle pause (SSL, RX, SuprEsser), il rimodellamento spettrale verso un target (RX Spectral Flattening/Tilt), la soppressione adattiva di decine di risonanze (soothe), lo split lineare in fase e complementare con ascolto Inside/Outside (SuprEsser) e il monitoraggio integrato del "solo rimosso".

### Cited Findings
- Equivalenze dichiarate dai produttori: SuprEsser Band-Wide = "Equivalent to compressor in side chain EQ mode"; Wide-Wide = "Equivalent to compressor with no side chain EQ"; HF-Cut mode = "how some more primitive De-Essers work" — [SuprEsser User Guide](https://www.hhb.co.uk/wp-content/uploads/user_manual_20141103153642_61688.pdf)
- SSL descrive SPLIT e BROADBAND come le due modalità di sidechain che i de-esser espongono tipicamente, e fissa range massimi diversi per ciascuna per trasparenza — [SSL DeEss User Guide](https://www.solidstatelogic.com/assets/uploads/downloads/Brochures/DeEss%20User%20Guide.pdf)
- Un compressore generico con sidechain esterno calcola l'attenuazione dal secondo ingresso e la applica all'ingresso principale (esempio Kilohearts Compressor, con detection Peak/RMS) — [Kilohearts Compressor](https://kilohearts.com/products/compressor)
- Funzioni specifiche documentate nei dedicati: soglia relativa (SSL; RX "Relative" di default; SuprEsser Auto Level Tracking con finestra di 24 dB, asimmetria salita/discesa, After-Silence Start Level) — [SSL guide](https://www.solidstatelogic.com/assets/uploads/downloads/Brochures/DeEss%20User%20Guide.pdf); [RX 9 Help](https://s3.amazonaws.com/izotopedownloads/docs/rx9/en/de-ess/index.html); [SuprEsser guide](https://www.hhb.co.uk/wp-content/uploads/user_manual_20141103153642_61688.pdf)
- Classificatore con path separati Voiced/Sibilants e Idle per non processare respiri/room tone — [Slate E2Deesser docs](https://docs.slatedigital.com/E2Deesser/E2Deesser.html); [SOS](https://www.soundonsound.com/reviews/eiosis-e2-de-esser-1216)
- Rimodellamento spettrale della sibilante (Spectral Flattening/Tilt/Shaping) e Spectral mode che evita di modulare il rumore ambiente — [RX 9 Help](https://s3.amazonaws.com/izotopedownloads/docs/rx9/en/de-ess/index.html)
- Soppressione adattiva di risonanze con soglia adattiva e consapevolezza del bilanciamento tonale — [SOS soothe3](https://www.soundonsound.com/news/oeksound-introduce-soothe3); [soothe3 manual](https://oeksound.com/manuals/soothe3/)
- Il crossover Linkwitz-Riley di Multipass introduce distorsione di fase (il manuale consiglia di disattivare le lane inutili), mentre SuprEsser usa filtri complementari lineari in fase che risommati "you get the original signal" — [Kilohearts docs](https://kilohearts.com/docs/multipass); [SuprEsser guide](https://www.hhb.co.uk/wp-content/uploads/user_manual_20141103153642_61688.pdf)
- Latenze documentate (riassunto): E2Deesser 0 / 5 / 15 ms; SuprEsser DS 93 campioni (1,9 ms @48 kHz) DSP, 180 Native; SuprEsser LL ≥ 276, Standard ≥ 1044, HR ≥ 4116 campioni (dipende dal buffer); soothe3 2304 / 0 (low latency) / 3456 (linear) campioni @44,1–48 kHz; SSL DeEss "will introduce latency" con LOOKAHEAD (valore non pubblicato); RX De-ess, TDR Nova, Kilohearts: valori non pubblicati — [Slate docs](https://docs.slatedigital.com/E2Deesser/E2Deesser.html); [SuprEsser guide](https://www.hhb.co.uk/wp-content/uploads/user_manual_20141103153642_61688.pdf); [soothe3 manual](https://oeksound.com/manuals/soothe3/); [SSL guide](https://www.solidstatelogic.com/assets/uploads/downloads/Brochures/DeEss%20User%20Guide.pdf)

| Funzione di de-essing | Catena generica equivalente | Replicabile? | Vantaggio concreto del dedicato |
|---|---|---|---|
| Broadband (duck dell'intero segnale su S) | Compressore + sidechain HP/BP | Sì | Range max calibrato (SSL), workflow |
| Split-band (solo la banda) | Multibanda + compressore sulla banda alta | Sì, con fase non lineare | Split lineare e complementare (SuprEsser), niente colorazione al crossover |
| Dynamic EQ a campana | Dynamic EQ (TDR Nova) | Sì | Notch High-Q automatico, peak frequency cliccabile (SuprEsser) |
| Soglia relativa / tracking del livello | Envelope follower che modula la soglia (solo in host modulari, non documentato) | Parziale, grezzo | Finestra 24 dB, asimmetria, start level dopo silenzio (SuprEsser); level-independence (SSL, RX, soothe3 Soft) |
| Classificazione sibilante vs voiced | Nessuna (gate su banda = solo livello) | No | E2Deesser: path separati con EQ diversi; distinzione S / piatto / "t" / respiro |
| Rimodellamento spettrale verso un target | Decine di bande con link fra adiacenti | No (in pratica) | RX Spectral Flattening/Tilt/Shaping |
| Soppressione adattiva di molte risonanze | Molte bande di dynamic EQ statiche | No | soothe: notch adattivi su tutto lo spettro, soglia adattiva |
| Lookahead | Compressore con lookahead (non tutti lo hanno) | Dipende dal modulo | Lookahead integrato e dichiarato (E2: 0/5/15 ms) |
| Ascolto "solo ciò che si toglie" | Routing con inversione di fase e allineamento | Parziale | Delta/Inside/Outside/AUTO LISTEN con un click (soothe, SuprEsser, SSL) |
| Recupero brillantezza dopo de-essing | Transient processor in banda + shelf | Parziale | SSL BRIGHTEN integrato e coordinato con la detection |
| Esclusione di respiri/room tone | Gate sul sidechain | Parziale | E2 Idle Auto/Manual |
| Ratio negativo ("eliminare" la S) | Rari nei compressori generici | Raro | SuprEsser ratio fino a −2,5:1 |

### Inferences
- Il valore difendibile di un de-esser dedicato sta nella **decisione** (cosa è sibilante, quanto ridurre, quando fermarsi) e nella **misura del contesto** (riferimento di livello della voce, bilanciamento tonale), non nel blocco di gain reduction, che ogni catena generica replica.
- Tre concorrenti (SSL, RX, SuprEsser) e soothe3 Soft convergono sulla soglia relativa/adattiva: per ZYGOTE DEESS è un requisito di base. Il differenziatore possibile è combinarla con una classificazione sibilante/voiced esplicita (come E2Deesser) e con una riduzione che preservi la forma spettrale (come RX Flattening a 0%), misurando entrambe.
- Le latenze pubblicate variano da 0 a oltre 12000 campioni: dichiarare latenza misurata per ogni modalità è già un vantaggio competitivo, dato che RX, SSL, Nova e Kilohearts non la pubblicano.

### Gaps
- Nessun test comparativo indipendente pubblico trovato che misuri falsi positivi o lisping fra questi prodotti; tutte le valutazioni di qualità sono di recensori o del produttore.

