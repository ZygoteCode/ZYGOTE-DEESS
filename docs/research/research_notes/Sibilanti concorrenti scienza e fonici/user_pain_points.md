# Pain point degli utenti con i de-esser: inventario da forum, community e recensioni tecniche

Ricerca svolta il 2026-12-20 per ZYGOTE DEESS (budget ~25 min). Note in italiano; citazioni brevi (<15 parole) in lingua originale, tutto il resto parafrasato.

Legenda:
- [TECNICO] = problema tecnico verificabile/misurabile (causa fisica o DSP nota, riproducibile con un test).
- [OPINIONE] = giudizio soggettivo o preferenza di un singolo utente, non verificato.
- Frequenza = conteggio approssimativo di thread/post/articoli indipendenti trovati IN QUESTA ricerca (non una stima della popolazione).
- Gravità: Alta = degrado evidente che rende la take innaturale o inutilizzabile; Media = degrado udibile che richiede correzione manuale; Bassa = fastidio o limite di flusso di lavoro.

## D1. Quali problemi reali riportano i fonici con i de-esser? (inventario per problema)

### Takeaway
Ho trovato 13 problemi distinti (P1-P13). I più riportati sono la "lisca" (la S diventa TH), il rilevamento incoerente con il dilemma della soglia (o lisca o sibilanti) e la perdita di brillantezza, tutti problemi tecnici verificabili e misurabili. Seguono le sibilanti che riemergono a valle (compressione/saturazione), il costo dell'editing manuale, gli artefatti spettrali/di fase, i falsi positivi su T/K/F/SH, le S fischianti e il pumping; latenza del lookahead, stereo e cori sono meno frequenti. Fonti principali: KVR Audio (6 thread letti), Adobe Community (3), Steinberg Forums (1), Sound On Sound (2 articoli + 1 recensione letti, altri da snippet), documentazione di produttori. Reddit e Gearspace hanno risposto HTTP 403.

### Cited Findings
#### P1. Effetto "lisp": la S diventa simile a "TH"/"F" (blesità artificiale) — [TECNICO]
1. **Descrizione:** dopo il de-esser la S perde il suo carattere sibilante e suona come /θ/ ("th") o una S blesa; il cantante "sembra avere la lisca". È il lamento più citato in assoluto nei thread trovati.
2. **Fonti:**
   - KVR Audio, thread "Lispy de-esser" (18-19 ago 2021, 7 utenti): l'OP usa Waves Renaissance DeEsser su una cantante; la maggioranza diagnostica eccesso di riduzione; un utente (Ploki) sostiene che lo split-band su una singola voce suona "artificial and lispy" più in fretta del wideband — [KVR](https://www.kvraudio.com/forum/viewtopic.php?p=8188691)
   - KVR Audio, thread "Lispy de esser" (5 giu - 8 lug 2020, 3 utenti): Waves DeEsser su voce femminile la fa sembrare blesa; risposta [OPINIONE]: "not the cleanest algorithm", consigliati Pro-DS, clip gain o automazione — [KVR](https://www.kvraudio.com/forum/viewtopic.php?p=7819453)
   - KVR Audio, thread "ssssssssssssss n de-esser" (17-18 lug 2019, 8 utenti): il de-esser fa sembrare il cantante bleso; consigli: impostazioni moderate, de-esser prima del compressore, due passaggi leggeri — [KVR](https://www.kvraudio.com/forum/viewtopic.php?p=7464527)
   - Sound On Sound, M. Houghton, "Managing Sibilance" (set 2020): troppo trattamento lascia la parte "sounding somewhat dark and lispy" — [SOS](https://www.soundonsound.com/techniques/managing-sibilance)
   - Guida audio.com (da snippet di ricerca, non letta per intero): il limite è quando la S inizia a suonare come TH; 3-6 dB sulle S più forti bastano per la maggior parte delle voci — [audio.com](https://audio.com/blog/de-essing)
   - Waves, articolo tecnico (da snippet): senza abbastanza "Ess" la voce assume una qualità blesa — [Waves](https://www.waves.com/how-to-de-ess-vocals)
3. **Frequenza:** alta; 3 thread forum indipendenti + 3 articoli tecnici in questa ricerca (più altri citati sotto in P2/P8).
4. **Causa tecnica probabile:** riduzione eccessiva (soglia troppo bassa, ratio alto, range illimitato) dell'energia di frizione 4-10 kHz che distingue /s/ da /θ/ e /f/; con split-band a shelf viene tolta tutta la banda alta, non solo il picco; release lunga che prolunga il taglio. [Inferenza fonetica da verificare con la ricerca scientifica parallela: /s/ si distingue da /θ/ soprattutto per intensità e picco spettrale della frizione.]
5. **Soluzioni DSP/prodotto:** range massimo per evento (es. 3-6 dB come default sicuro); target relativo ("porta la S a X dB sopra il livello HF della vocale adiacente") invece di soglia assoluta; riduzione solo dell'eccesso sopra un inviluppo spettrale target (non shelving cieco); "lisp guard" che misura in tempo reale centroide/picco della S trattata e limita la riduzione se scende sotto valori tipici di /θ/.
6. **Test di verifica:** coppie minime /s/-/θ/ ("sink/think", "sin/thin", "pass/path") in italiano e inglese; processare a riduzione equivalente (stesso calo di picco 5-9 kHz sulle S più forti) con ZYGOTE DEESS e concorrenti; misurare centroide spettrale e livello S/vocale dopo il trattamento + test ABX/MUSHRA di identificazione del fonema (tasso di confusione s→θ).

#### P2. Voce spenta/opaca, perdita di brillantezza e "aria" — [TECNICO] (la valutazione estetica del singolo caso è [OPINIONE])
1. **Descrizione:** il de-esser abbassa anche contenuto alto non sibilante (aria, respiro, vocali brillanti), la voce diventa scura, ovattata, meno intelligibile.
2. **Fonti:**
   - SOS "Managing Sibilance" (set 2020): un taglio EQ statico rende la voce opaca e può ridurre l'intelligibilità; trattamento eccessivo = "dark and lispy" — [SOS](https://www.soundonsound.com/techniques/managing-sibilance)
   - KVR "What is your de-essing strategy?" (OP 12 mag 2024): i de-esser hardware da channel strip a volte "clamped down too hard and would ruin a take" — [KVR](https://www.kvraudio.com/forum/viewtopic.php?p=9223653)
   - Waves, articolo il cui titolo stesso è "How to De-Ess Vocals without Dulling the Mix" (snippet) — [Waves](https://www.waves.com/how-to-de-ess-vocals)
   - Mastering The Mix, "How To De-Ess Vocals Without Killing The Top End" (snippet): si finisce a "inseguire" la soglia; approcci dinamici/a risonanza preservano l'alto — [MTM](https://www.masteringthemix.com/blogs/learn/how-to-de-ess-vocals-without-killing-the-top-end)
   - Boris FX/Samplitude (snippet): soglia bassa = reazione a contenuto HF ordinario, perdita di brillantezza e dizione — [Boris FX](https://borisfx.com/blog/best-ways-to-de-ess-in-samplitude/)
   - Synchro Arts (snippet): uso eccessivo = suono "dull, muffled" — [Synchro Arts](https://www.synchroarts.com/posts/what-is-de-essing)
3. **Frequenza:** alta; 1 thread forum + 5 articoli/guide che lo trattano come errore principale.
4. **Causa tecnica probabile:** detector basato solo su energia in banda (non distingue S da aria/respiro/vocali chiare); modalità wideband che abbassa tutta la voce; riduzione a shelf; release lunga che sconfina nella vocale successiva; uso di EQ statico al posto di dinamico.
5. **Soluzioni DSP/prodotto:** riduzione gated solo durante eventi classificati come sibilanti; release adattiva che termina al confine fonetico; banda di protezione "air" (>12 kHz) separata; metro "brightness preserved" visibile all'utente.
6. **Test:** LTAS e centroide spettrale calcolati SOLO sui frame vocalici/non sibilanti prima e dopo: target variazione HF 8-16 kHz vicina a 0 dB a parità di riduzione sulle S; confronto con concorrenti a riduzione equivalente.

#### P3. Rilevamento incoerente: S deboli non trattate, S forti schiacciate, dilemma della soglia — [TECNICO]
1. **Descrizione:** con una soglia unica alcune S passano intatte e altre vengono schiacciate; abbassando la soglia arriva la "lisca", alzandola tornano le sibilanti. I fonici finiscono per automatizzare a mano le S peggiori.
2. **Fonti:**
   - Adobe Community, "Correcting Harsh Sibilance in Premiere or Audition" (18-21 ott 2019, 2 utenti, irrisolto): DeEsser di Audition su voce femminile; a soglia -70 dB sibilanti sparite ma "she has a lisp", a -20 dB "the sibilance comes back" — [Adobe](https://community.adobe.com/questions-729/correcting-harsh-sibilance-in-premiere-or-audition-1355627)
   - Sound On Sound, M. Senior, "Techniques For Vocal De-essing" (mag 2009): l'automazione manuale serve per i casi peggiori che il processamento automatico manca, presentata come necessaria nella maggior parte delle registrazioni reali; anche suoni "F" e "T" possono sfuggire al detector — [SOS](https://www.soundonsound.com/techniques/techniques-vocal-de-essing)
   - SOS, M. Houghton (set 2020): spostare le S su una traccia separata evita che cambino comportamento quando si aggiunge processamento a monte dei processori a soglia — [SOS](https://www.soundonsound.com/techniques/managing-sibilance)
   - KVR "What is your de-essing strategy?" (kernaudioio, 2 apr 2026): l'asprezza sostenuta/risonante "doesn't always fire a de-esser" — [KVR](https://www.kvraudio.com/forum/viewtopic.php?p=9223653)
   - KVR "ssssssssssssss n de-esser" (sjm, 17 lug 2019): "never got the results I wanted using just a de-esser on its own" — [KVR](https://www.kvraudio.com/forum/viewtopic.php?p=7464527)
   - Riconoscimento del problema da parte dei produttori: iZotope RX De-ess offre soglia "Relative" al livello del parlato (default) oltre ad "Absolute" in dBFS — [iZotope RX 8 docs](https://s3.amazonaws.com/izotopedownloads/docs/rx8/en/de-ess/index.html); FabFilter Pro-DS distingue modo "Single Vocal" (detection che separa sibilanti da non sibilanti) da "Allround" (solo banda + soglia), da snippet della help — [FabFilter help](https://www.fabfilter.com/help/pro-ds/using/basiccontrols)
3. **Frequenza:** alta; 3 thread forum + 2 articoli SOS + 2 documentazioni di produttori che introducono contromisure.
4. **Causa tecnica probabile:** soglia assoluta su un livello di banda: il livello delle S varia con distanza dal microfono, dinamica della frase, contesto vocalico e compressione a monte; banda di detection fissa mentre il picco spettrale della S varia per persona e per evento; l'asprezza sostenuta non produce il salto di livello che fa scattare un detector a soglia.
5. **Soluzioni DSP/prodotto:** detection relativa (energia sibilante rispetto a banda larga/vocale adiacente) + feature di classificazione per frame (flatness spettrale, centroide, zero-crossing rate, assenza di periodicità); target per evento ("S a X dB rispetto alla vocale") invece di soglia fissa; tracking automatico del picco sibilante; modalità separate per "evento sibilante" e "asprezza sostenuta".
6. **Test:** (a) test di invarianza al guadagno: stesso file a -18/-12/-6/0 dBFS, l'uscita normalizzata deve essere identica; (b) S inserite a livelli diversi su 20 dB di escursione: recall/precision della detection rispetto a etichette; (c) varianza del rapporto S/vocale dopo il trattamento (consistenza).

#### P4. Falsi positivi su consonanti non sibilanti (T, K, D, F, TH, CH/SH) e, all'opposto, T/F aspre non gestite — [TECNICO]
1. **Descrizione:** il detector reagisce a burst occlusivi e fricative non sibilanti, ammorbidendo o "indurendo" consonanti e articolazione; viceversa T e F aspre possono sfuggire al detector tarato sulle S.
2. **Fonti:**
   - SOS, M. Senior (mag 2009): suoni "F" e "T" possono sfuggire alla detection delle sibilanti e restare problematici — [SOS](https://www.soundonsound.com/techniques/techniques-vocal-de-essing)
   - Manuale TAP DeEsser (LADSPA, da snippet): le impostazioni per "shh" valgono anche per "ch", "th" e consonanti dure t, d, k, cioè condividono la banda del detector — [TAP docs](https://sources.debian.org/data/main/t/tap-plugins-doc/20140526-4/ladspa/deesser.html)
   - Wikipedia "De-essing" (da snippet): l'eccesso di de-essing può manipolare i transienti, ammorbidendo o indurendo alcune consonanti — [Wikipedia](https://en.wikipedia.org/wiki/De-essing)
   - Deposito brevettuale USPTO 12682912 (da snippet): i de-esser convenzionali dipendono solo dalla frequenza, ignorano il contesto e comprimono anche suoni non sibilanti — [USPTO](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/12682912)
   - iZotope RX 8 docs: tempi troppo veloci riducono troppo l'alto sul transiente iniziale e cancellano definizione utile — [iZotope](https://s3.amazonaws.com/izotopedownloads/docs/rx8/en/de-ess/index.html)
3. **Frequenza:** media; soprattutto documentazione e articoli; nei forum accessibili il sintomo compare come "lisp"/"unnatural", raramente come "catches T". Reddit/Gearspace non leggibili (HTTP 403), quindi probabilmente sottostimato.
4. **Causa tecnica probabile:** burst di /t/ /k/ e fricative /f/ /θ/ /ʃ/ hanno energia nella stessa regione 2-10 kHz della /s/; un detector a livello di banda non le distingue; attacco rapido taglia il burst; lookahead/attacco lungo lo spalma.
5. **Soluzioni DSP/prodotto:** discriminazione per classe fonetica: durata (burst breve vs frizione sostenuta), posizione del picco spettrale (/ʃ/ più basso di /s/, da verificare con la ricerca scientifica), pendenza spettrale, nitidezza dell'onset; protezione transienti dei primi ms; profondità di riduzione per classe (controllo "consonant protection").
6. **Test:** corpus parlato/cantato con allineamento fonetico (forced alignment); riduzione media per classe fonetica: grande solo sull'eccesso di /s z/, sotto 1 dB su /t k p f θ/; misura di picco e durata del burst di /t/ prima e dopo.

#### P5. Pumping, "level lurches" e riduzione che sconfina nelle vocali (soprattutto wideband) — [TECNICO]
1. **Descrizione:** l'intera voce si abbassa e risale udibilmente a ogni S; con release lunga la riduzione continua sulla vocale successiva; con release troppo corta il rumore di fondo "pompa".
2. **Fonti:**
   - SOS, M. Senior (mag 2009): release più lunghe causano "unmusical level lurches"; release consigliata circa 10 ms, attacco sotto 1 ms ove possibile — [SOS](https://www.soundonsound.com/techniques/techniques-vocal-de-essing)
   - iZotope RX 8 docs: impostazioni troppo lente = recupero lento e troppa attenuazione dell'alto (rimedio "Fast"); troppo veloci = transiente impoverito (rimedio "Slow") — [iZotope](https://s3.amazonaws.com/izotopedownloads/docs/rx8/en/de-ess/index.html). Nota: un riassunto di ricerca indica che la doc RX 6 associa il pumping a "Slow"; non verificato, possibile contraddizione tra versioni.
   - Wikipedia "De-esser" (snippet): nel wideband tutto il segnale viene compresso; attacco e release decisivi contro pumping innaturale — [Wikipedia](https://en.wikipedia.org/wiki/De-esser)
   - Sweetwater inSync (snippet): il wideband può produrre artefatti tonali anche fuori dall'alto — [Sweetwater](https://www.sweetwater.com/insync/what-is-a-split-band-de-esser/)
3. **Frequenza:** media; 4 fonti tecniche, pochi lamenti forum espliciti con la parola "pumping" (sintomo spesso descritto come "unnatural").
4. **Causa tecnica probabile:** il wideband modula anche corpo e vocali; costanti di tempo fisse contro velocità sillabica variabile; release a decadimento RC che non termina al confine fonetico; variazioni di guadagno rapide e profonde = distorsione di modulazione.
5. **Soluzioni DSP/prodotto:** split-band/spettrale come default; inviluppo di guadagno guidato dall'evento (fine riduzione all'offset della sibilante rilevato con lookahead); finestre di guadagno raised-cosine simmetriche; limite di slew; consapevolezza del noise floor.
6. **Test:** ms di riduzione >0,5 dB oltre l'offset etichettato della sibilante; fluttuazione RMS della vocale successiva; THD/IMD con toni stazionari + burst di rumore sibilante.

#### P6. Artefatti spettrali/di fase: suono "phasey", metallico, "life-sucking", perdita di carattere — [TECNICO] per il meccanismo, [OPINIONE] per i giudizi estetici
1. **Descrizione:** con de-esser spettrali, dinamici multi-notch o split-band spinti la voce diventa fasata, impastata o senza vita; le risonanze tolte fanno parte del timbro.
2. **Fonti:**
   - Manuale oeksound soothe2: filtri adattivi che si muovono velocemente possono creare "audible phase distortion when doing drastic cuts"; sharpness troppo alta = artefatti/distorsione; modo hard più facile da abusare — [oeksound](https://oeksound.com/manuals/soothe2/)
   - KVR "Vocal Chain: Where Soothe2/RVox?" (18-21 ott 2024, 4 utenti): sulle voci "it does have that life-sucking quality"; 6 dB di riduzione "way too much"; le risonanze sono parte del carattere; parole diventate sbilanciate di livello — [KVR](https://www.kvraudio.com/forum/viewtopic.php?p=8982359)
   - KVR "Toneboosters Sibalance vs. Oeksound Soothe" (30 giu - 17 lug 2018, 11 utenti): un utente [OPINIONE non dimostrata] dice che soothe "seems to think everything is a resonance"; altri lo trovano trasparente — [KVR](https://www.kvraudio.com/forum/viewtopic.php?p=7123985)
   - SOS, recensione SPL Auto Dynamic De-esser (1997, da snippet): lo split in bande può introdurre errori di fase e di livello, evitati confinando la riduzione a una banda stretta — [SOS](https://www.soundonsound.com/reviews/spl-auto-dynamic-de-esser)
3. **Frequenza:** media; 2 thread forum + manuale del produttore + 1 recensione.
4. **Causa tecnica probabile:** filtri tempo-varianti con molte notch strette = modulazione di fase e smearing; crossover IIR con guadagni diversi per banda = somma non piatta (errori di fase/livello); rimozione di risonanze stabili (formanti) che definiscono il timbro.
5. **Soluzioni DSP/prodotto:** split complementare a ricostruzione perfetta (es. alto = ingresso meno basso, oppure crossover a fase lineare/compensata con allpass); traiettorie di guadagno lisce; protezione delle formanti vocaliche stabili; attivazione dei filtri dinamici solo durante eventi sibilanti.
6. **Test:** null test a 0 dB di riduzione (residuo sotto -100 dB); risposta in ampiezza/fase a riduzioni statiche (somma piatta, nessun comb); ritardo di gruppo; deviazione formantica (LPC) sulle vocali; MUSHRA per "phasiness".

#### P7. S "fischianti" (whistling S) e picchi sibilanti molto stretti — [TECNICO]
1. **Descrizione:** alcune voci producono una S con componente quasi tonale e stretta (fischio); de-esser a banda larga, noise reduction e simili non la tolgono senza scurire tutto.
2. **Fonti:**
   - Adobe Community, "Double Whammy - Whistling and Sibilance" (29-31 mag 2025, 2 utenti, 207 visualizzazioni): narratore con sibilanti e fischio occasionale; De-Esser, Noise Reduction e Sound Remover di Audition "to no avail"; editing manuale impraticabile su 7 file; consigliati iZotope Velvet e sonible smart:deess, esito non riportato — [Adobe](https://community.adobe.com/questions-544/double-whammy-whistling-and-sibilance-164162)
   - SOS, M. Houghton (set 2020): fischi, lisp e "sh" attirano più attenzione delle S lisce; analizzatore e forse due o tre tagli stretti — [SOS](https://www.soundonsound.com/techniques/managing-sibilance)
   - Manuale soothe2: per S "whistling or lisping" serve selectivity più alta, per S rumorose a banda larga più bassa — [oeksound](https://oeksound.com/manuals/soothe2/)
   - KVR "ssssssssssssss n de-esser" (Unaspected, 17 lug 2019): alcuni segnali richiedono più de-esser a banda molto stretta o EQ in sidechain con filtri a picco — [KVR](https://www.kvraudio.com/forum/viewtopic.php?p=7464527)
   - Forum Audacity, thread sul fischio della S (trovato in ricerca, non letto) — [Audacity forum](https://forum.audacityteam.org/t/audio-remove-that-s-whistle-sound/51973/2)
3. **Frequenza:** bassa-media; 2 thread forum letti + 2 fonti tecniche.
4. **Causa tecnica probabile:** risonanza stretta (spazi tra i denti, protesi; SOS cita la cera dentale come rimedio in ripresa) sovrapposta al rumore di frizione; un detector a livello di banda la manca o, per toglierla, deve abbassare tutta la banda.
5. **Soluzioni DSP/prodotto:** misura di tonalità/prominenza di picco dentro gli eventi sibilanti; notch adattiva stretta che segue la frequenza del fischio solo durante la S; controllo dedicato "whistle".
6. **Test:** burst di rumore + componente sinusoidale/stretta 6-10 kHz a livello noto: attenuazione della componente tonale (target alto) contro conservazione della frizione a banda larga (entro 1-2 dB); verifica su registrazioni reali con S fischianti.

#### P8. Sibilanti che riemergono a valle: compressione, saturazione, EQ, bus/master, mandate di riverbero — [TECNICO]
1. **Descrizione:** dopo il de-esser la catena a valle riporta o accentua le S; le impostazioni vanno ritoccate ogni volta che cambia la catena; grande confusione sull'ordine dei processori.
2. **Fonti:**
   - SOS, M. Senior (mag 2009): la maggior parte dei compressori "won't react a great deal" all'energia HF delle sibilanti, che quindi salgono rispetto al resto; gli enhancer a saturazione rendono le S aspre, de-esser prima dell'enhancer — [SOS](https://www.soundonsound.com/techniques/techniques-vocal-de-essing)
   - SOS, M. Houghton (set 2020): impostazioni da ritarare dopo EQ, compressione, distorsione, saturazione; boost HF sul master bus alzano le S; de-essare o filtrare le mandate di riverbero/delay — [SOS](https://www.soundonsound.com/techniques/managing-sibilance)
   - KVR "ssssssssssssss n de-esser" (sjm, 17 lug 2019): dopo la compressione le S emergono; automazione di volume prima del compressore — [KVR](https://www.kvraudio.com/forum/viewtopic.php?p=7464527)
   - Steinberg Forums, "DeEsser before or after normal compressor?" (2-3 mar 2016, 6 utenti): comprimendo forte le sibilanti "come sneaking in"; opinioni divise prima/dopo/entrambi; "I have not had much success using deesser"; S a metà parola problematiche — [Steinberg](https://forums.steinberg.net/t/deesser-before-or-after-normal-compressor/659854)
   - Consigli contraddittori nelle guide (da snippet): Waves mette il de-esser tardi, dopo EQ e compressione — [Waves](https://www.waves.com/how-to-de-ess-vocals); Splice prima del compressore e dopo l'EQ — [Splice](https://splice.com/blog/what-is-a-de-esser/); un blog Antares sostiene che de-essare prima del compressore reintroduce sibilanti nascoste (pagina esatta non verificata) — [Antares](https://www.antarestech.com/blog/the-basics-of-de-essing-vocals-in-your-mix)
   - audio.com (snippet): secondo de-esser prima di un riverbero brillante, perché una S "splashy" nella coda disturba più della S stessa — [audio.com](https://audio.com/blog/de-essing)
3. **Frequenza:** alta; 2 thread forum + 2 articoli SOS + 4 guide; è il tema di workflow più discusso.
4. **Causa tecnica probabile:** compressori con detection dominata dalle basse/medie e attacco più lento dell'onset sibilante, poi make-up gain; saturazione che genera armoniche e intermodulazione in 4-10 kHz e clippa prima i picchi sibilanti; boost HF; riverbero che prolunga e spalma l'energia della S.
5. **Soluzioni DSP/prodotto:** detection relativa (non serve ritarare se cambia il livello a monte); stadio interno pre/post o due istanze collegate; uscita/modalità "FX send" de-essata per le mandate; opzione "sibilance safety" a target di rapporto S/vocale in uscita.
6. **Test:** catena simulata de-esser → compressore (vari attacchi/ratio) → saturatore → shelf HF: rapporto S/vocale a fine catena contro uscita del de-esser; confronto stadio singolo, pre+post e target relativo; energia sibilante nella coda di un riverbero.

#### P9. Latenza del lookahead (tracking, live, monitoraggio) e compromesso con la trasparenza — [TECNICO]
1. **Descrizione:** il lookahead cattura meglio l'onset ma aggiunge ritardo; in tracking/live va spento, e la qualità peggiora; split-band e oversampling aggiungono latenza extra non sempre evidente.
2. **Fonti:**
   - FabFilter Pro-DS help: lookahead fino a 15 ms (circa 10 ms indicato come ottimale per voce); senza lookahead, Wide Band e oversampling off = nessuna latenza; con lookahead 15 ms più extra per oversampling o split-band — [FabFilter](https://www.fabfilter.com/help/pro-ds/using/advancedcontrols)
   - Steinberg, reference plug-in Nuendo (DeEsser): il pulsante Live disattiva il lookahead, che è più preciso ma aggiunge latenza — [Steinberg](https://steinberg.help/nuendo_plugin_reference/v12/en/_shared/topics/plug_ref/deesser_r.html)
   - iZotope Nectar 2 (snippet): in Tracking Mode poca latenza ma meno trasparenza — [iZotope](https://help.izotope.com/nectar2/content/nectar%202%20help%20documentation/de%20esser%20module.htm)
   - Softube DeEsser manual (snippet): in tracking conviene disattivare il lookahead — [Softube](https://www.softube.com/user-manuals/deesser); Slate support (snippet): e2deesser con lookahead 5/15 ms compensato dalla DAW — [Slate](https://support.slatedigital.com/hc/en-us/articles/20097919478291-Lookahead-Option)
   - Waves Sibilance-Live senza lookahead e a latenza zero (snippet, fonte esatta non verificata) — [josephnilo.com](https://josephnilo.com/blog/waves-sibilance-explained/)
3. **Frequenza:** media nella documentazione (almeno 5 produttori), bassa come lamento esplicito nei forum accessibili.
4. **Causa tecnica probabile:** per ridurre l'onset senza un attacco istantaneo distorcente il guadagno deve partire prima dell'evento, quindi serve ritardare il segnale; crossover a fase lineare e oversampling aggiungono ritardo.
5. **Soluzioni DSP/prodotto:** modalità zero-latency dichiarata e misurata; latenza esatta riportata all'host e mostrata in GUI; lookahead regolabile con default documentato; differenza di qualità tracking/mix misurata e pubblicata.
6. **Test:** latenza reale contro riportata (impulso + null test con PDC); riduzione sui primi 5 ms della S con lookahead 0/2/5/10 ms; THD della modulazione di guadagno in zero-latency.

#### P10. Problemi stereo: immagine che si sposta, link L/R, riverbero stereo che attiva i canali in modo diverso — [TECNICO]
1. **Descrizione:** su sorgenti stereo un de-esser non linkato riduce un canale più dell'altro; linkato, una voce panpottata abbassa anche l'altro lato.
2. **Fonti:**
   - FabFilter Pro-DS help: stereo link da indipendente a totalmente linkato; mid-only per la voce centrale in mastering, side-only per backing vocals panpottati — [FabFilter](https://www.fabfilter.com/help/pro-ds/using/advancedcontrols)
   - FabFilter User Forum (snippet, non letto): il link di Pro-DS punta solo a mid o side, non a L o R — [FabFilter forum](https://prod.fabfilter.com/forum/add-comment/6331)
   - Docs e2deesser (snippet): con voci a riverbero stereo il riverbero può attivare la detection diversamente su L e R — [Slate docs](https://docs.slatedigital.com/E2Deesser/E2Deesser.html)
   - SOS, M. Senior (mag 2009): sibilanti che "rimbalzano" tra parti panpottate; M/S per isolare la voce centrale in mastering — [SOS](https://www.soundonsound.com/techniques/techniques-vocal-de-essing)
3. **Frequenza:** bassa; documentazione + 1 post forum non letto.
4. **Causa tecnica probabile:** guadagni diversi per canale spostano il baricentro dell'immagine (inferenza, non dichiarata dalle fonti); riverbero decorrelato con energia HF diversa su L/R.
5. **Soluzioni DSP/prodotto:** link continuo + modalità L/R/M/S; detection sul mid con riduzione coerente; opzione link per massimo/media.
6. **Test:** voce panpottata al 30% + riverbero stereo: spostamento della differenza di livello interaurale durante le S; correlazione L/R prima/dopo.

#### P11. Voci raddoppiate e cori: sibilanti sommate e non allineate — [TECNICO]
1. **Descrizione:** con più take sovrapposte le S si sommano e, se non allineate, si sentono doppie e "sloppy"; serve più de-essing sui cori.
2. **Fonti:**
   - SOS, M. Senior (mag 2009): sui backing vocals de-essing più pesante, bus verso un solo de-esser, timing delle sibilanti da stringere per l'intelligibilità — [SOS](https://www.soundonsound.com/techniques/techniques-vocal-de-essing)
   - SOS (da snippet, pagina node 4922187): se le S delle parti non sono allineate il risultato "can start sounding sloppy" — [SOS](https://www.soundonsound.com/node/4922187)
3. **Frequenza:** bassa-media; 2 fonti SOS.
4. **Causa tecnica probabile:** somma di energia di N tracce (circa +3 dB per raddoppio se incoerenti) e onset multipli sfasati.
5. **Soluzioni DSP/prodotto:** detector condiviso tra istanze (bus/link), indicatore degli offset degli onset sibilanti tra tracce, preset per cori.
6. **Test:** 4 doppie con offset 0-40 ms: energia sibilante totale e numero di onset; confronto istanza per traccia, bus e detector condiviso.

#### P12. Taratura difficile, affaticamento d'ascolto e costo del lavoro manuale — [TECNICO/usabilità] con forte componente [OPINIONE]
1. **Descrizione:** frequenza e soglia sono difficili da trovare, l'orecchio si abitua alle S, l'alternativa affidabile (clip gain manuale per ogni S) costa molto tempo.
2. **Fonti:**
   - SOS, M. Houghton (set 2020): l'affaticamento porta ad adattarsi alla sibilanza (trattamento troppo leggero), la concentrazione intensa a eccedere; ascolto delta e traccia di riferimento — [SOS](https://www.soundonsound.com/techniques/managing-sibilance)
   - SOS, S. Inglis, recensione Pro-DS (gen 2013): contro principale "drawing in automation gives better results" — [SOS](https://www.soundonsound.com/reviews/fabfilter-pro-ds)
   - Adobe Community, "Getting rid of harsh ess sounds in speech" (1-6 ago 2017, ~14.900 visualizzazioni): audiolibro, il De-Esser di Audition "doesn't seem to do a lot", la riduzione manuale funziona ma è lenta; risposta accettata: EQ parametrico statico — [Adobe](https://community.adobe.com/t5/audition-discussions/getting-rid-of-harsh-ess-sounds-in-speech/m-p/9228774)
   - Adobe "Double Whammy" (mag 2025): editing manuale impraticabile su 7 file — [Adobe](https://community.adobe.com/questions-544/double-whammy-whistling-and-sibilance-164162)
   - KVR "ssssssssssssss n de-esser" (imrae, 17 lug 2019): chi ascolta e chi canta possono non concordare su quanta S c'è; diverso ambiente d'ascolto — [KVR](https://www.kvraudio.com/forum/viewtopic.php?p=7464527)
3. **Frequenza:** alta; implicita in quasi tutti i thread letti.
4. **Causa tecnica probabile:** parametri astratti (soglia assoluta), poco feedback per evento, adattamento percettivo, sistemi d'ascolto diversi.
5. **Soluzioni DSP/prodotto:** auto-calibrazione sul materiale; vista per evento (forma d'onda con S evidenziate e riduzione applicata); ascolto delta e "solo sibilanti"; target espresso in dB sopra la vocale; editing per evento offline; A/B a loudness compensata.
6. **Test:** test di usabilità: tempo per arrivare a un risultato giudicato pulito e naturale da esperti, parametri toccati, consistenza tra utenti; confronto con concorrenti.

#### P13. De-essing su bus, mix o master: piatti e hi-hat attivano il detector — [TECNICO]
1. **Descrizione:** su materiale denso il detector non distingue la S della voce da piatti e strumenti brillanti.
2. **Fonti:**
   - SOS, M. Senior (mag 2009): altri strumenti con energia nella banda sibilante peggiorano le S; M/S in mastering per isolare la voce centrale — [SOS](https://www.soundonsound.com/techniques/techniques-vocal-de-essing)
   - FabFilter Pro-DS help: mid-only consigliato per una voce centrale in mastering — [FabFilter](https://www.fabfilter.com/help/pro-ds/using/advancedcontrols)
   - Manuale Waves Sibilance (da snippet): consigliato su singole voci o strumenti — [Waves manual](https://images.equipboard.com/uploads/item/manual/71554/waves-sibilance-manual.pdf)
   - KVR "Toneboosters Sibalance vs. Soothe" (2018): diversi utenti lo usano comunque sul master bus [OPINIONE positiva] — [KVR](https://www.kvraudio.com/forum/viewtopic.php?p=7123985)
3. **Frequenza:** bassa.
4. **Causa tecnica probabile:** sovrapposizione spettrale voce/piatti; nessuna informazione sulla sorgente.
5. **Soluzioni DSP/prodotto:** detection consapevole della sorgente (probabilità di voce, M/S), modalità mix con separazione armonico/percussivo.
6. **Test:** mix voce + pattern di hi-hat: riduzione durante i segmenti solo hi-hat (target circa 0 dB) contro riduzione sulle S.

### Inferences
- Quasi tutti i lamenti concreti (P1, P2, P3) hanno una radice comune: detection a soglia assoluta su energia di banda + riduzione non vincolata. Il thread Adobe del 2019 lo mostra in modo esemplare: o lisca o sibilanti, nessuna soglia funziona per tutte le S — [Adobe](https://community.adobe.com/questions-729/correcting-harsh-sibilance-in-premiere-or-audition-1355627).
- Conflitto aperto split-band contro wideband: per un utente KVR lo split-band rende la voce blesa prima del wideband — [KVR](https://www.kvraudio.com/forum/viewtopic.php?p=8188691); SOS 2009 attribuisce la lisca al full-band spinto — [SOS](https://www.soundonsound.com/techniques/techniques-vocal-de-essing); Splice e B&H (snippet) giudicano lo split-band più trasparente — [Splice](https://splice.com/blog/what-is-a-de-esser/). Probabilmente dipende dall'implementazione (shelf contro banda, frequenza di crossover, range): da misurare nei benchmark, non da presumere.
- I produttori convergono su detection relativa o "intelligente" (iZotope RX soglia Relative, Logic DeEsser 2 in modo Relative di default, Pro-DS Single Vocal), segno che il problema P3 è riconosciuto — [iZotope](https://s3.amazonaws.com/izotopedownloads/docs/rx8/en/de-ess/index.html), [Apple](https://support.apple.com/en-in/102006), [FabFilter](https://www.fabfilter.com/help/pro-ds/using/basiccontrols).
- Nella pratica il riferimento di qualità resta l'editing manuale per evento; un de-esser che prenda decisioni per singola S, con lookahead e target relativo, attacca direttamente il punto più doloroso.
- Il valore "3-6 dB" (o 3-4 dB) di riduzione massima ricorre come soglia oltre cui compare la lisca (audio.com, KVR 2021, Nail The Mix da snippet): utile come default sicuro e come punto di confronto nei test — [Nail The Mix](https://nailthemix.com/sibilance).
- I conteggi sono limiti inferiori: le community più grandi (Reddit, Gearspace) non erano leggibili.

### Gaps
- Reddit (r/audioengineering, r/mixingmastering, anche via mirror) e Gearspace hanno restituito HTTP 403: nessun thread letto per intero, quindi frequenze sottostimate e nessuna citazione da lì.
- VI-Control e i forum SOS non sono stati esplorati per limiti di tempo.
- Pochi thread accessibili che descrivono esplicitamente "catches T/F" o "metallic": il sintomo è probabilmente riportato come "lisp"/"unnatural", ma non è dimostrato.
- Nessuna misura indipendente di laboratorio sui de-esser (lisca, perdita di brillantezza) trovata in questa ricerca: da coprire con la ricerca scientifica parallela o con benchmark propri.
- Nessun sondaggio quantitativo sui lamenti degli utenti: i conteggi qui sono solo thread/articoli trovati.

## D2. Quali problemi emergono per prodotti specifici (Pro-DS, Waves Sibilance/RDeEsser, soothe2, RX De-ess, FG-DS 902, de-esser stock delle DAW)?

### Takeaway
Nei forum accessibili Waves Renaissance DeEsser/DeEsser e i de-esser stock (soprattutto Audition) compaiono come "colpevoli" nei casi di lisca o di efficacia scarsa, mentre FabFilter Pro-DS, Waves Sibilance e soothe2 vengono consigliati come rimedio; però anche la recensione SOS di Pro-DS ammette che l'automazione manuale dà risultati migliori, e soothe2 viene accusato di togliere vita alla voce. Per Slate FG-DS 902 non è emerso alcun lamento indipendente. Le prove sono aneddotiche: nessun difetto specifico di prodotto è supportato da misure.

### Cited Findings
- **FabFilter Pro-DS**
  - Consigliato come alternativa nei thread sulla lisca (KVR 2020, KVR 2021) — [KVR 2020](https://www.kvraudio.com/forum/viewtopic.php?p=7819453), [KVR 2021](https://www.kvraudio.com/forum/viewtopic.php?p=8188691)
  - SOS, S. Inglis (gen 2013): contro "drawing in automation gives better results"; su una registrazione difficile con due cantanti maschi molto sibilanti, nessun risultato udibilmente migliore di Eiosis E2 + automazione (più facile da impostare però); perdita di "air" udibile duckando 8-10 dB di rientri di batteria su un sax; sulla voce femminile il risultato più naturale tra i plug-in provati — [SOS](https://www.soundonsound.com/reviews/fabfilter-pro-ds)
  - Latenza: 15 ms con lookahead più extra per oversampling/split-band, zero solo in Wide Band senza lookahead né oversampling — [FabFilter help](https://www.fabfilter.com/help/pro-ds/using/advancedcontrols)
  - Link stereo solo mid o side, non L/R (post del forum FabFilter, da snippet) — [FabFilter forum](https://prod.fabfilter.com/forum/add-comment/6331)
  - Nota di seconda mano non verificabile (bassa affidabilità): alcuni utenti lo trovano capace di scurire gli alti senza domare l'asprezza — [Equipboard](https://equipboard.com/items/fabfilter-pro-ds-de-esser-plugin)
- **Waves Renaissance DeEsser / DeEsser**
  - KVR 2021: l'OP ottiene S blese con Renaissance DeEsser su una cantante; un altro utente riporta a sua volta risultati scarsi — [KVR](https://www.kvraudio.com/forum/viewtopic.php?p=8188691)
  - KVR 2020: Waves DeEsser fa sembrare blesa una voce femminile; [OPINIONE] "not the cleanest algorithm" — [KVR](https://www.kvraudio.com/forum/viewtopic.php?p=7819453)
  - FAQ aggregatore (bassa affidabilità): alcuni preferiscono DeEsser dal vivo per l'attacco più rapido, mentre Sibilance faticherebbe sulle sibilanti rapide — [Equipboard](https://equipboard.com/items/waves-deesser-plugin)
- **Waves Sibilance**
  - Commento cliente in tedesco (da snippet): risultati non soddisfacenti, molto da ritoccare prima di accettare un compromesso — [Thomann](https://thomannmusic.com/waves_sibilance.htm)
  - Manuale (da snippet): consigliato su singole voci/strumenti — [Waves manual](https://images.equipboard.com/uploads/item/manual/71554/waves-sibilance-manual.pdf)
  - Giudizi positivi: "works in a slightly different way than regular de-essers" (KVR 2020) — [KVR](https://www.kvraudio.com/forum/viewtopic.php?p=7819453)
- **oeksound soothe2**
  - Sulle voci "life-sucking quality", 6 dB di riduzione "way too much", parole sbilanciate di livello (KVR, ott 2024) — [KVR](https://www.kvraudio.com/forum/viewtopic.php?p=8982359)
  - Il manuale stesso avverte di distorsione di fase con tagli drastici e filtri veloci, e di artefatti con sharpness alta — [oeksound](https://oeksound.com/manuals/soothe2/)
  - Opinioni divise: "seems to think everything is a resonance" contro chi lo trova trasparente (KVR 2018) — [KVR](https://www.kvraudio.com/forum/viewtopic.php?p=7123985)
- **iZotope RX De-ess**
  - Documentazione: Classic (inviluppo a banda larga, meno mirato) contro Spectral (decine di bande, non modula il rumore ambientale); soglia Relative di default; Fast/Slow per transienti contro pumping — [iZotope RX 8](https://s3.amazonaws.com/izotopedownloads/docs/rx8/en/de-ess/index.html)
  - SOS 2020: gli strumenti offline (RX, Melodyne 5, Revoice Pro) sono molto accurati ma inserire l'editing ARA a mix avviato è più scomodo — [SOS](https://www.soundonsound.com/techniques/managing-sibilance)
  - Uso tipico: clip gain prima, poi soothe o RX nei lavori pagati (KVR 2021) — [KVR](https://www.kvraudio.com/forum/viewtopic.php?p=8188691)
- **Slate Digital FG-DS 902**
  - Secondo il riassunto della ricerca, due pagine di rivenditori risultavano senza recensioni utente (non verificato pagina per pagina); GearNews rileva solo che costa più dell'emulazione Lindell del dbx 902 — [GearNews](https://www.gearnews.com/slate-digital-fg-ds-902-de-esser-plugin). Le affermazioni di marketing sull'assenza di artefatti non risultano verificate in modo indipendente.
- **De-esser stock delle DAW**
  - Adobe Audition: 3 thread (2017 audiolibro, effetto scarso; 2019 dilemma lisca/sibilanti; 2025 fischio non rimosso) — [2017](https://community.adobe.com/t5/audition-discussions/getting-rid-of-harsh-ess-sounds-in-speech/m-p/9228774), [2019](https://community.adobe.com/questions-729/correcting-harsh-sibilance-in-premiere-or-audition-1355627), [2025](https://community.adobe.com/questions-544/double-whammy-whistling-and-sibilance-164162)
  - Cubase: "I have not had much success using deesser"; per usarne due in serie un utente lamenta gli slot insert limitati (problema dell'host) — [Steinberg](https://forums.steinberg.net/t/deesser-before-or-after-normal-compressor/659854)
  - Logic: DeEsser 2 ha Max Reduction e modo Relative di default — [Apple](https://support.apple.com/en-in/102006); thread Apple Discussions 2008 sul vecchio DeEsser: evitare i preset, 3-5 dB di automazione di volume suonano più naturali (da snippet) — [Apple Discussions](https://discussions.apple.com/thread/1655940)
  - Nuendo: modo Live che disattiva il lookahead — [Steinberg](https://steinberg.help/nuendo_plugin_reference/v12/en/_shared/topics/plug_ref/deesser_r.html)
  - DaVinci Resolve: guida dedicata proprio a "de-esser sounds lispy" (aggiornata ott 2026, da snippet): se la lisca resta col bypass la causa è altrove nella catena o nella sorgente — [tryuncle](https://tryuncle.com/learn/davinci-resolve/davinci-resolve-de-esser-sounds-lispy)

### Inferences
- Schema ricorrente: i de-esser "classici" (compressore con sidechain filtrato, wideband, stock) sono associati alla lisca; quelli con detection evoluta sono il rimedio consigliato, ma nemmeno questi battono l'editing manuale secondo la recensione SOS. Lo spazio competitivo per ZYGOTE DEESS è "qualità da editing manuale in automatico".
- Le critiche a soothe2 (vita tolta, fase) e quelle allo split-band indicano che anche gli approcci spettrali avanzati hanno un costo timbrico: va misurato, non solo ascoltato.
- Nessun confronto prodotto contro prodotto qui è basato su misure: non usare queste fonti per affermare la superiorità di nessuno.

### Gaps
- Nessun thread Reddit/Gearspace leggibile sui singoli prodotti (403).
- FG-DS 902, soothe3, Sonnox SuprEsser, SSL DeEss, TDR Nova: nessun lamento specifico trovato nel tempo disponibile.
- Il forum utenti FabFilter e le recensioni clienti Lindell 902 non sono stati letti per intero.

## D3. Quali workflow usano i fonici per evitare questi problemi, e perché?

### Takeaway
Il workflow dominante è a strati: prevenzione in ripresa, clip gain/automazione manuale sulle S peggiori, poi de-essing automatico leggero (spesso due istanze da pochi dB, prima e dopo la compressione), de-essing delle mandate di riverbero, dynamic EQ o soothe per l'asprezza sostenuta, strumenti offline (RX, Melodyne, Revoice) per la preparazione. Motivo dichiarato: nessun de-esser da solo tratta tutte le S in modo coerente senza lisca.

### Cited Findings
- **Clip gain / automazione manuale prima del plug-in** (il consiglio più ripetuto):
  - KVR 2020 (telepathy): ridurre il guadagno delle S per clip o automazione così il de-esser lavora meno — [KVR](https://www.kvraudio.com/forum/viewtopic.php?p=7819453)
  - KVR 2021 (fese, Funkybot's Evil Twin, Mathematics): clip gain o automazione, poi plug-in più leggeri; per lavori pagati prima clip gain poi soothe o RX — [KVR](https://www.kvraudio.com/forum/viewtopic.php?p=8188691)
  - KVR "What is your de-essing strategy?" (cryophonik 2024; DCrown mar 2026): automazione delle S peggiori, poi Pro-DS/E2/Melodyne — [KVR](https://www.kvraudio.com/forum/viewtopic.php?p=9223653)
  - Steinberg 2016 (RickerHart): riduzione selettiva 2-10 dB su traccia duplicata — [Steinberg](https://forums.steinberg.net/t/deesser-before-or-after-normal-compressor/659854)
  - SOS 2009: automazione di fader/EQ necessaria per i casi peggiori; SOS 2020: S spostate su traccia separata — [SOS 2009](https://www.soundonsound.com/techniques/techniques-vocal-de-essing), [SOS 2020](https://www.soundonsound.com/techniques/managing-sibilance)
  - Perché: più naturale (Apple Discussions 2008, da snippet: 3-5 dB di automazione) e non dipende da soglie che cambiano con la catena — [Apple Discussions](https://discussions.apple.com/thread/1655940)
- **Due de-esser leggeri invece di uno pesante:**
  - "not killing it with one" (sfoster, feb 2026) — [KVR](https://www.kvraudio.com/forum/viewtopic.php?p=9223653)
  - Prima e dopo il compressore, entrambi delicati (jochicago, donkey tugger, 2019) — [KVR](https://www.kvraudio.com/forum/viewtopic.php?p=7464527)
  - "much kinder and more natural sounding" di uno solo (matjones, Steinberg 2016) — [Steinberg](https://forums.steinberg.net/t/deesser-before-or-after-normal-compressor/659854)
  - iZotope (da snippet): non è sbagliato uno dopo l'EQ e uno dopo il compressore — [iZotope](https://izotope.com/en/learn/the-dos-and-donts-of-de-essing.html)
- **Ordine nella catena:** nessun consenso (prima, dopo o entrambi rispetto alla compressione); il consenso è solo su de-esser prima di enhancer/saturazione e sul ritocco dopo ogni modifica a monte — vedi P8 — [SOS 2009](https://www.soundonsound.com/techniques/techniques-vocal-de-essing), [SOS 2020](https://www.soundonsound.com/techniques/managing-sibilance)
- **Dynamic EQ / multibanda per l'asprezza sostenuta:** l'asprezza può stare intorno a 3 kHz, sotto il range tipico dei de-esser; usare dynamic EQ a campana invece di shelf, 3-4 dB (trmupstage, KVR 2021) — [KVR](https://www.kvraudio.com/forum/viewtopic.php?p=8188691); separare S transienti (de-esser) da asprezza risonante sostenuta (dynamic EQ) (kernaudioio, apr 2026) — [KVR](https://www.kvraudio.com/forum/viewtopic.php?p=9223653); multibanda o dynamic EQ (sjm 2019) — [KVR](https://www.kvraudio.com/forum/viewtopic.php?p=7464527)
- **soothe con parsimonia:** solo su frequenze problematiche che l'EQ statico non risolve, a bassa riduzione (KVR ott 2024) — [KVR](https://www.kvraudio.com/forum/viewtopic.php?p=8982359)
- **Prevenzione in ripresa:** cantare fuori asse, cambiare microfono (cryophonik) — [KVR](https://www.kvraudio.com/forum/viewtopic.php?p=9223653); pop shield, distanza, livello del foldback (KVR 2019) — [KVR](https://www.kvraudio.com/forum/viewtopic.php?p=7464527); matita sul microfono, microfono capovolto, cera dentale (SOS 2020) — [SOS](https://www.soundonsound.com/techniques/managing-sibilance); microfoni brillanti/condensatori economici con risonanze della capsula (SOS 2009; KVR 2021) — [SOS](https://www.soundonsound.com/techniques/techniques-vocal-de-essing)
- **Mandate FX:** de-essare o filtrare la mandata prima di riverbero/delay (SOS 2020; BM-TSR su Steinberg 2016) — [SOS](https://www.soundonsound.com/techniques/managing-sibilance), [Steinberg](https://forums.steinberg.net/t/deesser-before-or-after-normal-compressor/659854)
- **Strumenti offline/ARA:** RX, Melodyne 5, Revoice Pro molto accurati per la preparazione, meno comodi a mix avviato (SOS 2020) — [SOS](https://www.soundonsound.com/techniques/managing-sibilance); tool sibilanti di Melodyne (cryophonik; matjones) — [KVR](https://www.kvraudio.com/forum/viewtopic.php?p=9223653)
- **Monitoraggio:** ascolto del detector (SOS 2009), ascolto delta e traccia di riferimento (SOS 2020) — [SOS 2009](https://www.soundonsound.com/techniques/techniques-vocal-de-essing), [SOS 2020](https://www.soundonsound.com/techniques/managing-sibilance)
- **Parlato:** EQ parametrico statico come soluzione accettata su un audiolibro (Adobe 2017) — [Adobe](https://community.adobe.com/t5/audition-discussions/getting-rid-of-harsh-ess-sounds-in-speech/m-p/9228774)

### Inferences
- Ogni workflow compensa un limite del de-esser: clip gain = decisione per evento; due istanze = riduzione distribuita e meno lisca; dynamic EQ = asprezza sostenuta che non fa scattare il detector; mandate de-essate = code di riverbero. Un prodotto che integri questi pezzi (riduzione per evento con lookahead, stadio pre/post interno, modulo separato per asprezza sostenuta, uscita per le mandate, ascolto delta) risponde a pratiche reali, non a ipotesi.
- Il default "leggero" (pochi dB per stadio) è il consenso della community e va rispettato nei preset.

### Gaps
- Nessun dato quantitativo su quanti fonici usino ciascun workflow.
- Le motivazioni del "prima o dopo la compressione" restano opinioni contrastanti; nessuna fonte con misure.

## D4. Cosa dicono su voci femminili vs maschili, rap/voci veloci, sussurri, voci molto compresse o saturate, podcast/dialogo?

### Takeaway
Le fonti concordano solo su due punti: le S femminili stanno più in alto in frequenza di quelle maschili, e compressione/saturazione accentuano le sibilanti. Per rap/voci veloci e per sussurri/ASMR non ho trovato fonti specifiche, solo principi generali. Nel parlato (audiolibri, narrazione, dialogo) i lamenti riguardano efficacia scarsa dei de-esser stock, S fischianti e il costo dell'editing manuale su molti file.

### Cited Findings
- **Voci femminili vs maschili**
  - Apple (Logic): sibilanti femminili circa 5-8 kHz, maschili circa 3-6 kHz — [Apple](https://support.apple.com/en-in/102006)
  - SOS 2020: "Female voices tend to have higher-frequency esses than male ones"; gran parte dell'energia 3-6 kHz, con voci che ne hanno molta più in alto — [SOS](https://www.soundonsound.com/techniques/managing-sibilance)
  - Wikipedia (snippet) indica 6-8 kHz per le voci femminili: discrepanza con Apple (5-8 kHz) — [Wikipedia](https://en.wikipedia.org/wiki/De-essing)
  - Osservazione aneddotica: 3 dei casi di lisca letti riguardano voci femminili (KVR 2020, KVR 2021, Adobe 2019; quest'ultimo con preset "Female Voice" centrato a 12 kHz) — [KVR 2020](https://www.kvraudio.com/forum/viewtopic.php?p=7819453), [KVR 2021](https://www.kvraudio.com/forum/viewtopic.php?p=8188691), [Adobe](https://community.adobe.com/questions-729/correcting-harsh-sibilance-in-premiere-or-audition-1355627). Il caso più difficile della recensione SOS di Pro-DS erano invece due cantanti maschi molto sibilanti — [SOS](https://www.soundonsound.com/reviews/fabfilter-pro-ds)
- **Rap / consegna veloce**
  - Nessuna fonte specifica trovata. Principi applicabili: release corta (circa 10 ms) per evitare "unmusical level lurches" (SOS 2009) — [SOS](https://www.soundonsound.com/techniques/techniques-vocal-de-essing); con sillabe rapide una release lenta spalma la riduzione sulle parole successive (Boris FX, da snippet) — [Boris FX](https://borisfx.com/blog/best-ways-to-de-ess-in-samplitude/)
- **Sussurri, voci ariose, ASMR**
  - Nessuna fonte specifica trovata. SOS 2009: il close-miking e la posizione sul piano della bocca esaltano le componenti di rumore — [SOS](https://www.soundonsound.com/techniques/techniques-vocal-de-essing); KVR 2019: per cantanti più morbidi e ariosi il rientro delle cuffie è un problema maggiore (contesto di ripresa) — [KVR](https://www.kvraudio.com/forum/viewtopic.php?p=7464527); una pagina commerciale cita l'ASMR come caso d'uso (affermazione di marketing) — [Notevibes](https://notevibes.com/de-esser)
- **Voci molto compresse o saturate**
  - I compressori reagiscono poco all'energia HF delle sibilanti, che quindi salgono; gli enhancer a saturazione rendono le S aspre, de-esser prima dell'enhancer (SOS 2009) — [SOS](https://www.soundonsound.com/techniques/techniques-vocal-de-essing)
  - Ritaratura necessaria dopo distorsione/saturazione (SOS 2020) — [SOS](https://www.soundonsound.com/techniques/managing-sibilance)
  - Con compressione forte le sibilanti "come sneaking in" (Steinberg 2016); le S emergono dopo la compressione (KVR 2019) — [Steinberg](https://forums.steinberg.net/t/deesser-before-or-after-normal-compressor/659854), [KVR](https://www.kvraudio.com/forum/viewtopic.php?p=7464527)
  - Saturazione multibanda sulle frequenze della S provata da un utente, "definitely not transparent" (da snippet) — [KVR](https://www.kvraudio.com/forum/viewtopic.php?p=9096887)
- **Podcast, dialogo, audiolibri, narrazione**
  - Audiolibro con speaker non professionista: De-Esser di Audition "doesn't seem to do a lot", editing manuale efficace ma lento, risolto con EQ statico (2017) — [Adobe](https://community.adobe.com/t5/audition-discussions/getting-rid-of-harsh-ess-sounds-in-speech/m-p/9228774)
  - Narratore con S fischianti su 7 file: strumenti di Audition falliti, editing manuale impraticabile (2025) — [Adobe](https://community.adobe.com/questions-544/double-whammy-whistling-and-sibilance-164162)
  - Voce femminile per video: dilemma lisca/sibilanti irrisolto (2019) — [Adobe](https://community.adobe.com/questions-729/correcting-harsh-sibilance-in-premiere-or-audition-1355627)
  - RX De-ess, pensato anche per il dialogo: soglia relativa al livello del parlato e modo Spectral che non modula il rumore ambientale — [iZotope](https://s3.amazonaws.com/izotopedownloads/docs/rx8/en/de-ess/index.html)
  - Guida DaVinci Resolve (da snippet): la lisca può venire da altri insert, artefatti di codec o della sorgente — [tryuncle](https://tryuncle.com/learn/davinci-resolve/davinci-resolve-de-esser-sounds-lispy)

### Inferences
- La banda di detection non può essere fissa: già la differenza femminile/maschile e le discrepanze tra fonti richiedono tracking automatico del picco sibilante per voce ed evento.
- Sussurro (inferenza, da verificare): nel parlato sussurrato anche le vocali sono non sonore e rumorose, quindi un detector basato su energia HF o su assenza di periodicità scatterebbe di continuo; servono feature diverse (forma spettrale, contrasto con il contesto) e un test dedicato.
- Rap (inferenza): l'alta densità di consonanti rende critici release adattiva e confini fonetici; un test con parlato veloce ad alta densità di /s t k/ è necessario.
- Parlato: chi lavora su dialogo e audiolibri chiede consistenza in batch, stabilità del rumore di fondo e velocità; chi mixa musica chiede naturalezza e integrazione in catena. Due profili di preset e di benchmark.

### Gaps
- Nessuna fonte specifica su rap/voci veloci, sussurri e ASMR: Reddit e Gearspace, dove queste discussioni sono probabili, non erano leggibili.
- Nessuna fonte affidabile dice che le voci femminili siano "più difficili" da de-essare: solo che le S stanno più in alto.
- Nessun thread podcast dedicato letto (es. ThePodcastHost su Velvet trovato ma non letto: [ThePodcastHost](https://www.thepodcasthost.com/recording-skills/how-to-fix-sibilance-with-velvet/)).

## D5. Classifica finale dei problemi per frequenza e gravità

### Takeaway
I tre problemi in cima (lisca, rilevamento incoerente, perdita di brillantezza) sono i più riportati e i più gravi, e hanno la stessa radice: soglia assoluta su energia di banda e riduzione non vincolata. Seguono i falsi positivi sulle consonanti non sibilanti, le interazioni con la catena e il costo della taratura/editing manuale.

### Cited Findings
Punteggio = Frequenza × Gravità (Alta=3, Media-Alta=2,5, Media=2, Bassa-Media=1,5, Bassa=1). A parità di punteggio decide il numero di fonti indipendenti. La classificazione è un mio giudizio basato sulle fonti citate in D1 (vedi i link nelle singole voci P1-P13).

| # | Problema | Tipo | Frequenza (fonti trovate) | Gravità | Punteggio | Fonti principali |
|---|---|---|---|---|---|---|
| 1 | P1 Lisca: S che diventa TH/F | TECNICO | Alta: 4 thread + 3 articoli | Alta | 9 | [KVR 2021](https://www.kvraudio.com/forum/viewtopic.php?p=8188691), [KVR 2020](https://www.kvraudio.com/forum/viewtopic.php?p=7819453), [KVR 2019](https://www.kvraudio.com/forum/viewtopic.php?p=7464527), [Adobe 2019](https://community.adobe.com/questions-729/correcting-harsh-sibilance-in-premiere-or-audition-1355627), [SOS 2020](https://www.soundonsound.com/techniques/managing-sibilance) |
| 2 | P3 Rilevamento incoerente, dilemma della soglia | TECNICO | Alta: 4 thread + 2 SOS + 2 doc produttori | Alta | 9 | [Adobe 2019](https://community.adobe.com/questions-729/correcting-harsh-sibilance-in-premiere-or-audition-1355627), [SOS 2009](https://www.soundonsound.com/techniques/techniques-vocal-de-essing), [KVR 2024-26](https://www.kvraudio.com/forum/viewtopic.php?p=9223653) |
| 3 | P2 Voce spenta, perdita di brillantezza/aria | TECNICO + OPINIONE | Alta: 1 thread + SOS + 5 guide | Alta | 9 | [SOS 2020](https://www.soundonsound.com/techniques/managing-sibilance), [KVR 2024](https://www.kvraudio.com/forum/viewtopic.php?p=9223653), [Waves](https://www.waves.com/how-to-de-ess-vocals) |
| 4 | P4 Falsi positivi su T/K/D/F/TH/SH | TECNICO | Media: 5 fonti documentali, nessun thread esplicito leggibile | Alta (articolazione) | 6 | [SOS 2009](https://www.soundonsound.com/techniques/techniques-vocal-de-essing), [iZotope](https://s3.amazonaws.com/izotopedownloads/docs/rx8/en/de-ess/index.html) |
| 5 | P8 Sibilanti che riemergono a valle, ordine in catena | TECNICO | Alta: 2 thread + 2 SOS + 4 guide | Media | 6 | [Steinberg 2016](https://forums.steinberg.net/t/deesser-before-or-after-normal-compressor/659854), [SOS 2009](https://www.soundonsound.com/techniques/techniques-vocal-de-essing) |
| 6 | P12 Taratura difficile, costo dell'editing manuale | Usabilità + OPINIONE | Alta (implicita): 5 fonti | Media | 6 | [SOS 2013](https://www.soundonsound.com/reviews/fabfilter-pro-ds), [Adobe 2017](https://community.adobe.com/t5/audition-discussions/getting-rid-of-harsh-ess-sounds-in-speech/m-p/9228774) |
| 7 | P6 Artefatti spettrali/di fase, voce "senza vita" | TECNICO + OPINIONE | Media: 2 thread + manuale + recensione | Media-Alta | 5 | [KVR 2024](https://www.kvraudio.com/forum/viewtopic.php?p=8982359), [oeksound](https://oeksound.com/manuals/soothe2/) |
| 8 | P7 S fischianti / picchi stretti | TECNICO | Bassa-Media: 2 thread + 2 fonti | Alta (gli strumenti falliscono) | 4,5 | [Adobe 2025](https://community.adobe.com/questions-544/double-whammy-whistling-and-sibilance-164162), [SOS 2020](https://www.soundonsound.com/techniques/managing-sibilance) |
| 9 | P5 Pumping, riduzione che sconfina nelle vocali | TECNICO | Media: 4 fonti tecniche | Media | 4 | [SOS 2009](https://www.soundonsound.com/techniques/techniques-vocal-de-essing), [iZotope](https://s3.amazonaws.com/izotopedownloads/docs/rx8/en/de-ess/index.html) |
| 10 | P11 Cori/doppie con S sommate e sfasate | TECNICO | Bassa-Media: 2 fonti SOS | Media | 3 | [SOS 2009](https://www.soundonsound.com/techniques/techniques-vocal-de-essing) |
| 11 | P9 Latenza del lookahead in tracking/live | TECNICO | Bassa-Media (molta doc, pochi lamenti) | Bassa-Media | 2,25 | [FabFilter](https://www.fabfilter.com/help/pro-ds/using/advancedcontrols), [Steinberg](https://steinberg.help/nuendo_plugin_reference/v12/en/_shared/topics/plug_ref/deesser_r.html) |
| 12 | P13 Bus/master: piatti che attivano il detector | TECNICO | Bassa | Media | 2 | [SOS 2009](https://www.soundonsound.com/techniques/techniques-vocal-de-essing) |
| 13 | P10 Stereo: immagine, link, riverbero L/R | TECNICO | Bassa | Media | 2 | [FabFilter](https://www.fabfilter.com/help/pro-ds/using/advancedcontrols), [Slate docs](https://docs.slatedigital.com/E2Deesser/E2Deesser.html) |

### Inferences
- Benchmark minimo derivato dai pain point (un test per ogni riga della tabella): coppie minime s/θ per la lisca; invarianza al guadagno e sweep di livello delle S; LTAS/centroide sui soli frame vocalici per la brillantezza; riduzione per classe fonetica su corpus allineato; catena compressore-saturatore-shelf; S fischiante sintetica; null test di ricostruzione e misura di fase; inviluppo di riduzione oltre l'offset; doppie sfasate; latenza reale contro riportata; mix con hi-hat; spostamento d'immagine stereo; test di usabilità.
- Coerente con la filosofia del progetto: il criterio di successo non è "quanta S tolgo" ma "quanta S tolgo a parità di lisca, brillantezza e articolazione conservate"; ogni confronto con i concorrenti va fatto a riduzione sibilante equivalente.

### Gaps
- Il punteggio è soggettivo e i conteggi sono limiti inferiori (Reddit/Gearspace non leggibili, ~25 minuti di ricerca).
- Per validare la classifica servirebbe una lettura sistematica di un campione più ampio di thread (es. lettura manuale di Reddit/Gearspace da parte dell'utente o un dataset di post).
