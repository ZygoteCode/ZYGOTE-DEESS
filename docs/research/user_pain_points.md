# ZYGOTE DEESS — Problemi riportati dagli utenti dei de-esser

Documento di ricerca. Sintesi della nota `research_notes/Sibilanti concorrenti scienza e fonici/user_pain_points.md`
(ricerca del 20 dicembre 2026, circa 25 minuti), con rimandi alla letteratura raccolta in
`fricative_acoustics_perception.md` e `dsp_methods.md` dove indicato. Nessun fatto, numero o riferimento è stato
aggiunto rispetto alle note; le frasi degli utenti sono parafrasate in italiano.

## Metodo e limiti

- **Fonti lette:** KVR Audio (6 thread), Adobe Community (3 thread), Steinberg Forums (1 thread), Sound On Sound
  (2 articoli tecnici e 1 recensione letti, altri visti da snippet), documentazione dei produttori.
- **Fonti non leggibili:** Reddit (r/audioengineering, r/mixingmastering, anche tramite mirror) e Gearspace hanno
  risposto HTTP 403: nessun thread letto per intero, nessuna citazione da lì. VI-Control e i forum di SOS non sono stati
  esplorati per limiti di tempo.
- **Conteggi:** la frequenza indicata è il numero approssimativo di thread, post o articoli indipendenti trovati in
  questa ricerca. Non è una stima della popolazione: è un limite inferiore, verosimilmente sottostimato perché le
  community più grandi non erano leggibili. Non esiste un sondaggio quantitativo.
- **Snippet:** alcune fonti sono state viste solo come estratto di un motore di ricerca; sono marcate "(snippet)".
- **Nessuna misura di laboratorio:** la ricerca non ha trovato misure indipendenti sui de-esser (lisca, perdita di
  brillantezza). Le cause indicate sono ipotesi tecniche da verificare con i test proposti.

## Etichette

- **[TECNICO]**: problema verificabile o misurabile, con una causa fisica o DSP nota e riproducibile con un test.
- **[OPINIONE]**: giudizio soggettivo o preferenza di un singolo utente, non verificato.
- **Gravità:** Alta = degrado evidente che rende la take innaturale o inutilizzabile; Media = degrado udibile che
  richiede correzione manuale; Bassa = fastidio o limite di flusso di lavoro.
- **Punteggio della classifica:** Frequenza × Gravità, con Alta = 3, Media-Alta = 2,5, Media = 2, Bassa-Media = 1,5,
  Bassa = 1; a parità decide il numero di fonti indipendenti. La classificazione è un giudizio della nota di ricerca.
- **(Inferenza)**: deduzione della nota, non verificata. **Collegamento con la letteratura**: rimando a dati raccolti
  in un'altra nota; il collegamento non è una verifica diretta su un de-esser.

## Indice

1. Problemi P1–P13 (descrizione, fonti, frequenza, causa ipotizzata, soluzione possibile, test)
2. Classifica per frequenza e gravità
3. Segnalazioni per prodotto (aneddotiche)
4. Workflow con cui i fonici compensano i limiti
5. Tipi di voce e contesti d'uso
6. Benchmark minimo derivato e lacune

---

## 1. Problemi riportati

### P1. Effetto "lisp": la S diventa simile a "TH" o "F" — [TECNICO]

1. **Descrizione:** dopo il de-esser la S perde il carattere sibilante e suona come /θ/ o come una S blesa; il cantante
   sembra avere la lisca. È il lamento più citato nei thread trovati.
2. **Fonti:**
   - KVR, thread "Lispy de-esser" (18–19 agosto 2021, 7 utenti): l'autore usa Waves Renaissance DeEsser su una cantante;
     la maggioranza diagnostica un eccesso di riduzione; un utente sostiene [OPINIONE] che su una singola voce lo
     split-band suoni artificiale e bleso prima del wideband — [KVR](https://www.kvraudio.com/forum/viewtopic.php?p=8188691).
   - KVR, thread "Lispy de esser" (5 giugno – 8 luglio 2020, 3 utenti): Waves DeEsser fa sembrare blesa una voce
     femminile; una risposta lo giudica [OPINIONE] un algoritmo poco pulito e consiglia Pro-DS, clip gain o automazione —
     [KVR](https://www.kvraudio.com/forum/viewtopic.php?p=7819453).
   - KVR, thread "ssssssssssssss n de-esser" (17–18 luglio 2019, 8 utenti): il de-esser fa sembrare bleso il cantante;
     consigli: impostazioni moderate, de-esser prima del compressore, due passaggi leggeri — [KVR](https://www.kvraudio.com/forum/viewtopic.php?p=7464527).
   - Sound On Sound, M. Houghton, "Managing Sibilance" (settembre 2020): un trattamento eccessivo lascia la parte scura
     e blesa — [SOS](https://www.soundonsound.com/techniques/managing-sibilance).
   - Guida audio.com (snippet): il limite è quando la S comincia a suonare come TH; 3–6 dB sulle S più forti bastano per
     la maggior parte delle voci — [audio.com](https://audio.com/blog/de-essing).
   - Articolo tecnico Waves (snippet): senza abbastanza "Ess" la voce assume una qualità blesa — [Waves](https://www.waves.com/how-to-de-ess-vocals).
3. **Frequenza:** alta; 3 thread indipendenti e 3 articoli tecnici in questa voce (altri citati in P2 e P8); la
   classifica finale conta 4 thread includendo il thread Adobe 2019 descritto in P3.
4. **Causa tecnica ipotizzata:** riduzione eccessiva (soglia troppo bassa, ratio alto, range illimitato) dell'energia
   di frizione a 4–10 kHz che distingue /s/ da /θ/ e /f/; con uno split-band a shelf si toglie tutta la banda alta e non
   solo il picco; un release lungo prolunga il taglio. La nota di ricerca la marca come inferenza fonetica da verificare.
   **Collegamento con la letteratura:** l'intensità del rumore è un indice primario che separa /s ʃ/ da /f θ/
   (cross-splicing, McCasland 1979, via [Jongman et al. 1998](https://zenodo.org/records/3733338)); /s z/ stanno a circa
   -10 dB dalla vocale contro -17/-18 dB di /f v θ ð/ ([Jongman et al. 1998](https://zenodo.org/records/3733338)); nelle
   valutazioni continue s/θ conta soprattutto M2 (Schellinger et al. 2017, via [Wong & Munson 2025](https://pmc.ncbi.nlm.nih.gov/articles/PMC12499953/)).
   La nota fonetica ne deduce (inferenza, non testata su de-esser) che un'attenuazione forte e larga della /s/ sposta il
   percetto verso [θ]/[f].
5. **Soluzione possibile:** range massimo per evento (3–6 dB come default prudente); target relativo (portare la S a
   X dB sopra il livello HF della vocale adiacente) invece di una soglia assoluta; riduzione del solo eccesso sopra un
   inviluppo spettrale target, non uno shelving cieco; una "lisp guard" che misuri in tempo reale centroide e picco della
   S trattata e limiti la riduzione se scendono verso valori tipici di /θ/.
6. **Test:** coppie minime /s/–/θ/ ("sink/think", "sin/thin", "pass/path") in italiano e in inglese; elaborazione a
   riduzione equivalente (stesso calo del picco 5–9 kHz sulle S più forti) con ZYGOTE DEESS e con i concorrenti; misura
   di centroide spettrale e livello S/vocale dopo il trattamento; test ABX o MUSHRA di identificazione del fonema (tasso
   di confusione s→θ).

### P2. Voce spenta o opaca, perdita di brillantezza e di "aria" — [TECNICO] (il giudizio estetico sul singolo caso è [OPINIONE])

1. **Descrizione:** il de-esser abbassa anche contenuto alto non sibilante (aria, respiro, vocali brillanti); la voce
   diventa scura, ovattata, meno intelligibile.
2. **Fonti:**
   - SOS, M. Houghton (settembre 2020): un taglio EQ statico rende la voce opaca e può ridurre l'intelligibilità; un
     trattamento eccessivo la rende scura e blesa — [SOS](https://www.soundonsound.com/techniques/managing-sibilance).
   - KVR, "What is your de-essing strategy?" (apertura 12 maggio 2024): i de-esser hardware da channel strip a volte
     schiacciavano troppo e rovinavano una take — [KVR](https://www.kvraudio.com/forum/viewtopic.php?p=9223653).
   - Waves, articolo intitolato "How to De-Ess Vocals without Dulling the Mix" (snippet) — [Waves](https://www.waves.com/how-to-de-ess-vocals).
   - Mastering The Mix, "How To De-Ess Vocals Without Killing The Top End" (snippet): si finisce a inseguire la soglia;
     gli approcci dinamici o a risonanza preservano l'alto — [MTM](https://www.masteringthemix.com/blogs/learn/how-to-de-ess-vocals-without-killing-the-top-end).
   - Boris FX / Samplitude (snippet): con una soglia bassa il de-esser reagisce al normale contenuto HF, con perdita di
     brillantezza e dizione — [Boris FX](https://borisfx.com/blog/best-ways-to-de-ess-in-samplitude/).
   - Synchro Arts (snippet): l'uso eccessivo rende il suono spento e ovattato — [Synchro Arts](https://www.synchroarts.com/posts/what-is-de-essing).
3. **Frequenza:** alta; 1 thread e 5 articoli o guide che lo trattano come errore principale.
4. **Causa tecnica ipotizzata:** detector basato solo sull'energia in banda (non distingue la S da aria, respiro o vocali
   chiare); modalità wideband che abbassa tutta la voce; riduzione a shelf; release lungo che sconfina nella vocale
   successiva; uso di EQ statico al posto di quello dinamico.
   **Collegamento con la letteratura:** le soglie di discriminazione del livello nell'ottava di 8 kHz sono di 1–6 dB
   (Monson et al. 2011, 2014, via [Monson et al. 2014](https://pmc.ncbi.nlm.nih.gov/articles/PMC4059169/)); la nota
   fonetica ne deduce (inferenza) che un de-esser deve essere trasparente già a riduzioni di 2–3 dB.
5. **Soluzione possibile:** riduzione attiva solo durante eventi classificati come sibilanti; release adattivo che
   termina al confine fonetico; banda di protezione dell'"aria" (sopra 12 kHz) separata; un indicatore visibile della
   brillantezza preservata.
6. **Test:** LTAS e centroide spettrale calcolati solo sui frame vocalici e non sibilanti prima e dopo; obiettivo:
   variazione HF 8–16 kHz vicina a 0 dB a parità di riduzione sulle S; confronto con i concorrenti a riduzione
   equivalente.

### P3. Rilevamento incoerente: S deboli non trattate, S forti schiacciate, dilemma della soglia — [TECNICO]

1. **Descrizione:** con una soglia unica alcune S passano intatte e altre vengono schiacciate; abbassando la soglia
   arriva la lisca, alzandola tornano le sibilanti. I fonici finiscono per automatizzare a mano le S peggiori.
2. **Fonti:**
   - Adobe Community, "Correcting Harsh Sibilance in Premiere or Audition" (18–21 ottobre 2019, 2 utenti, irrisolto):
     DeEsser di Audition su una voce femminile; con soglia a -70 dB le sibilanti spariscono ma la voce suona blesa, a
     -20 dB le sibilanti tornano — [Adobe](https://community.adobe.com/questions-729/correcting-harsh-sibilance-in-premiere-or-audition-1355627).
   - SOS, M. Senior, "Techniques For Vocal De-essing" (maggio 2009): l'automazione manuale serve per i casi peggiori che
     il processamento automatico manca, ed è presentata come necessaria nella maggior parte delle registrazioni reali;
     anche suoni "F" e "T" possono sfuggire al detector — [SOS](https://www.soundonsound.com/techniques/techniques-vocal-de-essing).
   - SOS, M. Houghton (settembre 2020): spostare le S su una traccia separata evita che cambino comportamento quando si
     aggiunge processamento a monte dei processori a soglia — [SOS](https://www.soundonsound.com/techniques/managing-sibilance).
   - KVR, "What is your de-essing strategy?" (utente kernaudioio, 2 aprile 2026): l'asprezza sostenuta o risonante non
     sempre fa scattare un de-esser — [KVR](https://www.kvraudio.com/forum/viewtopic.php?p=9223653).
   - KVR, "ssssssssssssss n de-esser" (utente sjm, 17 luglio 2019): con il solo de-esser non ha mai ottenuto il risultato
     voluto — [KVR](https://www.kvraudio.com/forum/viewtopic.php?p=7464527).
   - Riconoscimento del problema da parte dei produttori: iZotope RX De-ess offre la soglia "Relative" al livello del
     parlato (default) oltre ad "Absolute" in dBFS — [iZotope RX 8 docs](https://s3.amazonaws.com/izotopedownloads/docs/rx8/en/de-ess/index.html);
     FabFilter Pro-DS distingue il modo "Single Vocal" (detection che separa sibilanti e non sibilanti) da "Allround"
     (solo banda e soglia), da snippet dell'help — [FabFilter help](https://www.fabfilter.com/help/pro-ds/using/basiccontrols).
3. **Frequenza:** alta; 3 thread, 2 articoli SOS e 2 documentazioni di produttori che introducono contromisure (la
   tabella finale della nota indica 4 thread).
4. **Causa tecnica ipotizzata:** soglia assoluta su un livello di banda, mentre il livello delle S varia con la distanza
   dal microfono, la dinamica della frase, il contesto vocalico e la compressione a monte; banda di detection fissa
   mentre il picco spettrale della S varia per persona e per evento; l'asprezza sostenuta non produce il salto di livello
   che fa scattare un detector a soglia.
   **Collegamento con la letteratura:** il picco di /s/ a metà fricativa negli adolescenti è circa 6,3 kHz (F) contro
   4,8 kHz (M) e scende di circa 0,4–0,5 kHz verso la fine in contesto labiale ([Koenig et al. 2013](https://pmc.ncbi.nlm.nih.gov/articles/PMC4457315/));
   i rise time assoluti dipendono dal materiale ([Howell & Rosen 1983](https://pubmed.ncbi.nlm.nih.gov/6841824/)), da cui
   la nota fonetica deduce (inferenza) soglie relative al contesto.
5. **Soluzione possibile:** detection relativa (energia sibilante rispetto alla banda larga o alla vocale adiacente) con
   feature di classificazione per frame (flatness spettrale, centroide, zero-crossing rate, assenza di periodicità; la
   nota fonetica avverte però che richiedere l'assenza di periodicità farebbe mancare /z/, vedi
   `phonetic_acoustic_analysis.md`); target per evento ("S a X dB rispetto alla vocale") invece di una soglia fissa;
   tracking automatico del picco sibilante; modalità separate per "evento sibilante" e "asprezza sostenuta".
6. **Test:** (a) invarianza al guadagno: stesso file a -18/-12/-6/0 dBFS, l'uscita normalizzata deve essere identica;
   (b) S inserite a livelli diversi su 20 dB di escursione: recall e precision della detection rispetto a etichette;
   (c) varianza del rapporto S/vocale dopo il trattamento (consistenza).

### P4. Falsi positivi su consonanti non sibilanti (T, K, D, F, TH, CH/SH) e, all'opposto, T/F aspre non gestite — [TECNICO]

1. **Descrizione:** il detector reagisce ai burst delle occlusive e alle fricative non sibilanti, ammorbidendo o
   indurendo consonanti e articolazione; viceversa T e F aspre possono sfuggire a un detector tarato sulle S.
2. **Fonti:**
   - SOS, M. Senior (maggio 2009): suoni "F" e "T" possono sfuggire alla detection delle sibilanti e restare
     problematici — [SOS](https://www.soundonsound.com/techniques/techniques-vocal-de-essing).
   - Manuale TAP DeEsser (LADSPA, snippet): le impostazioni per "shh" valgono anche per "ch", "th" e per le consonanti
     dure t, d, k, cioè condividono la banda del detector — [TAP docs](https://sources.debian.org/data/main/t/tap-plugins-doc/20140526-4/ladspa/deesser.html).
   - Wikipedia "De-essing" (snippet): l'eccesso di de-essing può manipolare i transienti, ammorbidendo o indurendo alcune
     consonanti — [Wikipedia](https://en.wikipedia.org/wiki/De-essing).
   - Deposito USPTO 12682912 (snippet), citato dalla nota come ulteriore fonte che descrive i de-esser convenzionali come
     dipendenti solo dalla frequenza e ciechi al contesto — [USPTO](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/12682912).
   - iZotope RX 8 docs: tempi troppo veloci riducono troppo l'alto sul transiente iniziale e cancellano definizione
     utile — [iZotope](https://s3.amazonaws.com/izotopedownloads/docs/rx8/en/de-ess/index.html).
3. **Frequenza:** media; soprattutto documentazione e articoli. Nei forum accessibili il sintomo compare come "lisp" o
   "innaturale", raramente come "prende le T"; con Reddit e Gearspace non leggibili è probabilmente sottostimato.
4. **Causa tecnica ipotizzata:** i burst di /t/ /k/ e le fricative /f/ /θ/ /ʃ/ hanno energia nella stessa regione
   2–10 kHz della /s/; un detector a livello di banda non le distingue; un attacco rapido taglia il burst, un lookahead o
   un attacco lungo lo spalmano.
   **Collegamento con la letteratura:** picchi medi /f v/ 7678 Hz e /θ ð/ 7503 Hz contro /s z/ 6882 Hz e /ʃ ʒ/ 3712 Hz
   ([Jongman et al. 1998](https://zenodo.org/records/3733338)), il che conferma il punto che la nota marcava "da
   verificare" (/ʃ/ più basso di /s/); ROR, log RMS e zero-crossing separano occlusive e affricate dalle fricative nel
   96,8% dei token ([Weigelt et al. 1990](https://pubmed.ncbi.nlm.nih.gov/2373806/)); il manuale SuprEsser avverte che un
   attack lento non cattura i fronti duri delle T ([SuprEsser guide](https://www.hhb.co.uk/wp-content/uploads/user_manual_20141103153642_61688.pdf)).
   Le durate tipiche dei burst di /t k/ non sono state recuperate dalle note.
5. **Soluzione possibile:** discriminazione per classe fonetica: durata (burst breve contro frizione sostenuta),
   posizione del picco spettrale (/ʃ/ più basso di /s/), pendenza spettrale, nitidezza dell'onset; protezione dei
   transienti nei primi ms; profondità di riduzione per classe (controllo "consonant protection").
6. **Test:** corpus parlato e cantato con allineamento fonetico forzato; riduzione media per classe fonetica: grande solo
   sull'eccesso di /s z/, sotto 1 dB su /t k p f θ/; misura di picco e durata del burst di /t/ prima e dopo.

### P5. Pumping, sbalzi di livello e riduzione che sconfina nelle vocali (soprattutto in wideband) — [TECNICO]

1. **Descrizione:** l'intera voce si abbassa e risale in modo udibile a ogni S; con un release lungo la riduzione
   continua sulla vocale successiva; con un release troppo corto il rumore di fondo "pompa".
2. **Fonti:**
   - SOS, M. Senior (maggio 2009): release più lunghi causano sbalzi di livello poco musicali; release consigliato di
     circa 10 ms, attacco sotto 1 ms ove possibile — [SOS](https://www.soundonsound.com/techniques/techniques-vocal-de-essing).
   - iZotope RX 8 docs: impostazioni troppo lente = recupero lento e troppa attenuazione dell'alto (rimedio "Fast");
     troppo veloci = transiente impoverito (rimedio "Slow") — [iZotope](https://s3.amazonaws.com/izotopedownloads/docs/rx8/en/de-ess/index.html).
     Un riassunto di ricerca indica che la documentazione RX 6 associa il pumping a "Slow": non verificato, possibile
     contraddizione tra versioni.
   - Wikipedia "De-esser" (snippet): in wideband tutto il segnale viene compresso; attacco e release sono decisivi contro
     un pumping innaturale — [Wikipedia](https://en.wikipedia.org/wiki/De-esser).
   - Sweetwater inSync (snippet): il wideband può produrre artefatti tonali anche fuori dall'alto — [Sweetwater](https://www.sweetwater.com/insync/what-is-a-split-band-de-esser/).
3. **Frequenza:** media; 4 fonti tecniche, pochi lamenti espliciti nei forum con la parola "pumping" (il sintomo è
   spesso descritto come "innaturale").
4. **Causa tecnica ipotizzata:** il wideband modula anche corpo e vocali; costanti di tempo fisse contro una velocità
   sillabica variabile; un release a decadimento RC che non termina al confine fonetico; variazioni di guadagno rapide e
   profonde producono distorsione di modulazione.
   **Collegamento con la letteratura:** la nota DSP deduce (inferenza, non da fonte) che un cambio di guadagno in circa
   1 ms sparge energia su circa 1 kHz, mentre in 5–10 ms resta entro circa 100–200 Hz; il forward masking dura più del
   backward (esempio misurato: 27,9 ms contro 3,1 ms, [Ries et al., PMC2676627](https://pmc.ncbi.nlm.nih.gov/articles/PMC2676627)).
5. **Soluzione possibile:** split-band o spettrale come default; inviluppo di guadagno guidato dall'evento (fine della
   riduzione all'offset della sibilante rilevato con lookahead); finestre di guadagno raised-cosine simmetriche; limite
   di slew; consapevolezza del rumore di fondo.
6. **Test:** ms di riduzione superiore a 0,5 dB oltre l'offset etichettato della sibilante; fluttuazione RMS della
   vocale successiva; THD/IMD con toni stazionari più burst di rumore sibilante.

### P6. Artefatti spettrali o di fase: suono "phasey", metallico, senza vita, perdita di carattere — [TECNICO] per il meccanismo, [OPINIONE] per i giudizi estetici

1. **Descrizione:** con de-esser spettrali, dinamici multi-notch o split-band spinti la voce diventa fasata, impastata o
   senza vita; le risonanze tolte fanno parte del timbro.
2. **Fonti:**
   - Manuale oeksound soothe2: filtri adattivi che si muovono velocemente possono creare distorsione di fase udibile con
     tagli drastici; sharpness troppo alta = artefatti o distorsione; il modo hard è più facile da abusare —
     [oeksound](https://oeksound.com/manuals/soothe2/).
   - KVR, "Vocal Chain: Where Soothe2/RVox?" (18–21 ottobre 2024, 4 utenti) [OPINIONE]: sulle voci soothe2 avrebbe una
     qualità che toglie vita; 6 dB di riduzione sono decisamente troppi; le risonanze fanno parte del carattere; alcune
     parole risultavano sbilanciate di livello — [KVR](https://www.kvraudio.com/forum/viewtopic.php?p=8982359).
   - KVR, "Toneboosters Sibalance vs. Oeksound Soothe" (30 giugno – 17 luglio 2018, 11 utenti): un utente [OPINIONE non
     dimostrata] dice che soothe sembra considerare tutto una risonanza; altri lo trovano trasparente —
     [KVR](https://www.kvraudio.com/forum/viewtopic.php?p=7123985).
   - SOS, recensione SPL Auto Dynamic De-esser (1997, snippet): la divisione in bande può introdurre errori di fase e di
     livello, evitati confinando la riduzione a una banda stretta — [SOS](https://www.soundonsound.com/reviews/spl-auto-dynamic-de-esser).
3. **Frequenza:** media; 2 thread, il manuale del produttore e 1 recensione.
4. **Causa tecnica ipotizzata:** filtri tempo-varianti con molte notch strette = modulazione di fase e smearing;
   crossover IIR con guadagni diversi per banda = somma non piatta (errori di fase e di livello); rimozione di risonanze
   stabili (formanti) che definiscono il timbro.
   **Collegamento con la letteratura:** la somma di un crossover resta piatta solo se nessuna banda viene modificata
   ([KVR forum](https://www.kvraudio.com/forum/viewtopic.php?p=3986581), fonte non accademica); la nota DSP propone
   (inferenza e calcolo) la sottrazione `y = x − (1 − g)·HP(x)`, con errore nullo a g = 1 per costruzione.
5. **Soluzione possibile:** split complementare a ricostruzione perfetta (per esempio alto = ingresso meno basso, oppure
   crossover a fase lineare o compensato con allpass); traiettorie di guadagno lisce; protezione delle formanti vocaliche
   stabili; attivazione dei filtri dinamici solo durante gli eventi sibilanti.
6. **Test:** null test a 0 dB di riduzione (residuo sotto -100 dB); risposta in ampiezza e fase a riduzioni statiche
   (somma piatta, nessun comb); ritardo di gruppo; deviazione delle formanti (LPC) sulle vocali; MUSHRA per la
   "phasiness".

### P7. S "fischianti" e picchi sibilanti molto stretti — [TECNICO]

1. **Descrizione:** alcune voci producono una S con una componente quasi tonale e stretta (fischio); de-esser a banda
   larga, riduzione del rumore e strumenti simili non la tolgono senza scurire tutto.
2. **Fonti:**
   - Adobe Community, "Double Whammy - Whistling and Sibilance" (29–31 maggio 2025, 2 utenti, 207 visualizzazioni):
     narratore con sibilanti e un fischio occasionale; De-Esser, Noise Reduction e Sound Remover di Audition senza
     successo; editing manuale impraticabile su 7 file; consigliati iZotope Velvet e sonible smart:deess, esito non
     riportato — [Adobe](https://community.adobe.com/questions-544/double-whammy-whistling-and-sibilance-164162).
   - SOS, M. Houghton (settembre 2020): fischi, lisca e "sh" attirano più attenzione delle S lisce; analizzatore e forse
     due o tre tagli stretti — [SOS](https://www.soundonsound.com/techniques/managing-sibilance).
   - Manuale soothe2: per S fischianti o blese serve una selectivity più alta, per S rumorose a banda larga più bassa —
     [oeksound](https://oeksound.com/manuals/soothe2/).
   - KVR, "ssssssssssssss n de-esser" (utente Unaspected, 17 luglio 2019): alcuni segnali richiedono più de-esser a banda
     molto stretta o un EQ in side-chain con filtri a picco — [KVR](https://www.kvraudio.com/forum/viewtopic.php?p=7464527).
   - Forum Audacity, thread sul fischio della S (trovato in ricerca, NON LETTO) — [Audacity forum](https://forum.audacityteam.org/t/audio-remove-that-s-whistle-sound/51973/2).
3. **Frequenza:** bassa-media; 2 thread letti e 2 fonti tecniche.
4. **Causa tecnica ipotizzata:** una risonanza stretta (spazi tra i denti, protesi; SOS cita la cera dentale come rimedio
   in ripresa) sovrapposta al rumore di frizione; un detector a livello di banda la manca oppure, per toglierla, deve
   abbassare tutta la banda.
   **Collegamento con la letteratura:** in un soggetto il picco di /s/ passava da circa 5,5 kHz a 7,5 kHz in /pusu/,
   spiegato da un fischio sovrapposto alla turbolenza (Shadle & Scully 1995, via [Monson et al. 2014](https://pmc.ncbi.nlm.nih.gov/articles/PMC4059169/));
   a metà /s/ in contesto u_u si osservano M2 più basso e L4 molto più alto (Shadle & Mair 1996, via [Koenig et al. 2013](https://pmc.ncbi.nlm.nih.gov/articles/PMC4457315/)).
5. **Soluzione possibile:** misura di tonalità o prominenza del picco dentro gli eventi sibilanti; notch adattiva stretta
   che segue la frequenza del fischio solo durante la S; controllo dedicato "whistle".
6. **Test:** burst di rumore con una componente sinusoidale o stretta a 6–10 kHz di livello noto: attenuazione della
   componente tonale (obiettivo alto) contro conservazione della frizione a banda larga (entro 1–2 dB); verifica su
   registrazioni reali con S fischianti.

### P8. Sibilanti che riemergono a valle: compressione, saturazione, EQ, bus e master, mandate di riverbero — [TECNICO]

1. **Descrizione:** dopo il de-esser la catena a valle riporta o accentua le S; le impostazioni vanno ritoccate ogni
   volta che cambia la catena; c'è grande confusione sull'ordine dei processori.
2. **Fonti:**
   - SOS, M. Senior (maggio 2009): la maggior parte dei compressori reagisce poco all'energia HF delle sibilanti, che
     quindi salgono rispetto al resto; gli enhancer a saturazione rendono le S aspre, quindi de-esser prima
     dell'enhancer — [SOS](https://www.soundonsound.com/techniques/techniques-vocal-de-essing).
   - SOS, M. Houghton (settembre 2020): impostazioni da ritarare dopo EQ, compressione, distorsione e saturazione; i boost
     HF sul master bus alzano le S; de-essare o filtrare le mandate di riverbero e delay — [SOS](https://www.soundonsound.com/techniques/managing-sibilance).
   - KVR, "ssssssssssssss n de-esser" (utente sjm, 17 luglio 2019): dopo la compressione le S emergono; automazione di
     volume prima del compressore — [KVR](https://www.kvraudio.com/forum/viewtopic.php?p=7464527).
   - Steinberg Forums, "DeEsser before or after normal compressor?" (2–3 marzo 2016, 6 utenti): comprimendo forte le
     sibilanti rientrano di soppiatto; opinioni divise tra prima, dopo o entrambi; un utente riferisce di aver avuto poco
     successo con il de-esser; le S a metà parola sono problematiche — [Steinberg](https://forums.steinberg.net/t/deesser-before-or-after-normal-compressor/659854).
   - Consigli contraddittori nelle guide (snippet): Waves mette il de-esser tardi, dopo EQ e compressione —
     [Waves](https://www.waves.com/how-to-de-ess-vocals); Splice prima del compressore e dopo l'EQ — [Splice](https://splice.com/blog/what-is-a-de-esser/);
     un blog Antares sostiene che de-essare prima del compressore reintroduce sibilanti nascoste (pagina esatta non
     verificata) — [Antares](https://www.antarestech.com/blog/the-basics-of-de-essing-vocals-in-your-mix).
   - audio.com (snippet): un secondo de-esser prima di un riverbero brillante, perché una S "splashy" nella coda disturba
     più della S stessa — [audio.com](https://audio.com/blog/de-essing).
3. **Frequenza:** alta; 2 thread, 2 articoli SOS e 4 guide; è il tema di workflow più discusso.
4. **Causa tecnica ipotizzata:** compressori con detection dominata da basse e medie e attacco più lento dell'onset
   sibilante, poi il make-up gain; saturazione che genera armoniche e intermodulazione a 4–10 kHz e clippa per primi i
   picchi sibilanti; boost HF; riverbero che prolunga e spalma l'energia della S.
5. **Soluzione possibile:** detection relativa (nessuna ritaratura se cambia il livello a monte); stadio interno pre/post
   oppure due istanze collegate; uscita o modalità "FX send" de-essata per le mandate; opzione "sibilance safety" con
   target di rapporto S/vocale in uscita.
6. **Test:** catena simulata de-esser → compressore (vari attacchi e ratio) → saturatore → shelf HF: rapporto S/vocale a
   fine catena contro uscita del de-esser; confronto tra stadio singolo, pre+post e target relativo; energia sibilante
   nella coda di un riverbero.

### P9. Latenza del lookahead (tracking, live, monitoraggio) e compromesso con la trasparenza — [TECNICO]

1. **Descrizione:** il lookahead cattura meglio l'onset ma aggiunge ritardo; in tracking o dal vivo va spento e la
   qualità peggiora; split-band e oversampling aggiungono latenza extra non sempre evidente.
2. **Fonti:**
   - FabFilter Pro-DS help: lookahead fino a 15 ms (circa 10 ms indicato come ottimale per la voce); senza lookahead, in
     Wide Band e senza oversampling nessuna latenza; con lookahead 15 ms più una quota extra per oversampling o
     split-band — [FabFilter](https://www.fabfilter.com/help/pro-ds/using/advancedcontrols).
   - Steinberg, reference dei plug-in di Nuendo (DeEsser): il pulsante Live disattiva il lookahead, più preciso ma con
     latenza — [Steinberg](https://steinberg.help/nuendo_plugin_reference/v12/en/_shared/topics/plug_ref/deesser_r.html).
   - iZotope Nectar 2 (snippet): in Tracking Mode poca latenza ma meno trasparenza — [iZotope](https://help.izotope.com/nectar2/content/nectar%202%20help%20documentation/de%20esser%20module.htm).
   - Manuale Softube DeEsser (snippet): in tracking conviene disattivare il lookahead — [Softube](https://www.softube.com/user-manuals/deesser);
     supporto Slate (snippet): lookahead di e2deesser a 5/15 ms compensato dalla DAW — [Slate](https://support.slatedigital.com/hc/en-us/articles/20097919478291-Lookahead-Option).
   - Waves Sibilance-Live senza lookahead e a latenza zero (snippet, fonte esatta non verificata) — [josephnilo.com](https://josephnilo.com/blog/waves-sibilance-explained/).
3. **Frequenza:** media nella documentazione (almeno 5 produttori), bassa come lamento esplicito nei forum accessibili.
4. **Causa tecnica ipotizzata:** per ridurre l'onset senza un attacco istantaneo che distorce, il guadagno deve partire
   prima dell'evento, quindi serve ritardare il segnale; crossover a fase lineare e oversampling aggiungono ritardo.
   **Collegamento con la letteratura:** la nota DSP stima (inferenza) che una decisione di onset online arrivi in circa
   6–12 ms a 48 kHz con N = 512, compatibile con un lookahead di 10–15 ms ma non con lo zero-latency
   ([Böck et al. 2012](https://archives.ismir.net/ismir2012/paper/000049.pdf)); il backward masking è breve (3,1 ms
   nell'esempio di [Ries et al.](https://pmc.ncbi.nlm.nih.gov/articles/PMC2676627)), da cui l'ipotesi di un lookahead di
   2–5 ms per iniziare la riduzione appena prima dell'onset.
5. **Soluzione possibile:** modalità zero-latency dichiarata e misurata; latenza esatta riportata all'host e mostrata
   nella GUI; lookahead regolabile con default documentato; differenza di qualità tra tracking e mix misurata e
   pubblicata.
6. **Test:** latenza reale contro latenza riportata (impulso e null test con compensazione attiva); riduzione sui primi
   5 ms della S con lookahead 0/2/5/10 ms; THD della modulazione di guadagno in zero-latency.

### P10. Problemi stereo: immagine che si sposta, link L/R, riverbero stereo che attiva i canali in modo diverso — [TECNICO]

1. **Descrizione:** su sorgenti stereo un de-esser non collegato riduce un canale più dell'altro; collegato, una voce
   panoramicata abbassa anche il lato opposto.
2. **Fonti:**
   - FabFilter Pro-DS help: stereo link da indipendente a totalmente collegato; mid-only per la voce centrale in
     mastering, side-only per i cori panoramicati — [FabFilter](https://www.fabfilter.com/help/pro-ds/using/advancedcontrols).
   - FabFilter User Forum (snippet, non letto): il link di Pro-DS punta solo a mid o side, non a L o R —
     [FabFilter forum](https://prod.fabfilter.com/forum/add-comment/6331).
   - Documentazione e2deesser (snippet): con voci a riverbero stereo il riverbero può attivare la detection in modo
     diverso su L e R — [Slate docs](https://docs.slatedigital.com/E2Deesser/E2Deesser.html).
   - SOS, M. Senior (maggio 2009): sibilanti che rimbalzano tra parti panoramicate; M/S per isolare la voce centrale in
     mastering — [SOS](https://www.soundonsound.com/techniques/techniques-vocal-de-essing).
3. **Frequenza:** bassa; documentazione e 1 post di forum non letto.
4. **Causa tecnica ipotizzata:** guadagni diversi per canale spostano il baricentro dell'immagine (inferenza, non
   dichiarata dalle fonti); riverbero decorrelato con energia HF diversa su L e R.
5. **Soluzione possibile:** link continuo con modalità L/R/M/S; detection sul mid con riduzione coerente; opzione di link
   sul massimo o sulla media.
6. **Test:** voce panoramicata al 30% con riverbero stereo: spostamento della differenza di livello interaurale durante
   le S; correlazione L/R prima e dopo.

### P11. Voci raddoppiate e cori: sibilanti sommate e non allineate — [TECNICO]

1. **Descrizione:** con più take sovrapposte le S si sommano e, se non allineate, si sentono doppie e disordinate; sui
   cori serve più de-essing.
2. **Fonti:**
   - SOS, M. Senior (maggio 2009): de-essing più pesante sui backing vocals, bus verso un solo de-esser, timing delle
     sibilanti da stringere per l'intelligibilità — [SOS](https://www.soundonsound.com/techniques/techniques-vocal-de-essing).
   - SOS (snippet, pagina node 4922187): se le S delle parti non sono allineate il risultato comincia a suonare
     disordinato — [SOS](https://www.soundonsound.com/node/4922187).
3. **Frequenza:** bassa-media; 2 fonti SOS.
4. **Causa tecnica ipotizzata:** somma dell'energia di N tracce (circa +3 dB per raddoppio se incoerenti) e onset
   multipli sfasati.
5. **Soluzione possibile:** detector condiviso tra istanze (bus o link), indicatore degli sfasamenti degli onset
   sibilanti tra tracce, preset per i cori.
6. **Test:** 4 doppie con sfasamenti di 0–40 ms: energia sibilante totale e numero di onset; confronto tra un'istanza per
   traccia, un'istanza sul bus e un detector condiviso.

### P12. Taratura difficile, affaticamento d'ascolto e costo del lavoro manuale — [TECNICO/usabilità] con forte componente [OPINIONE]

1. **Descrizione:** frequenza e soglia sono difficili da trovare, l'orecchio si abitua alle S, e l'alternativa
   affidabile (clip gain manuale per ogni S) costa molto tempo.
2. **Fonti:**
   - SOS, M. Houghton (settembre 2020): l'affaticamento porta ad adattarsi alla sibilanza (trattamento troppo leggero),
     la concentrazione intensa a eccedere; ascolto delta e traccia di riferimento — [SOS](https://www.soundonsound.com/techniques/managing-sibilance).
   - SOS, S. Inglis, recensione di Pro-DS (gennaio 2013): il contro principale è che disegnare l'automazione dà risultati
     migliori — [SOS](https://www.soundonsound.com/reviews/fabfilter-pro-ds).
   - Adobe Community, "Getting rid of harsh ess sounds in speech" (1–6 agosto 2017, circa 14 900 visualizzazioni):
     audiolibro; il De-Esser di Audition sembra fare poco, la riduzione manuale funziona ma è lenta; risposta accettata:
     EQ parametrico statico — [Adobe](https://community.adobe.com/t5/audition-discussions/getting-rid-of-harsh-ess-sounds-in-speech/m-p/9228774).
   - Adobe, "Double Whammy" (maggio 2025): editing manuale impraticabile su 7 file — [Adobe](https://community.adobe.com/questions-544/double-whammy-whistling-and-sibilance-164162).
   - KVR, "ssssssssssssss n de-esser" (utente imrae, 17 luglio 2019): chi ascolta e chi canta possono non concordare su
     quanta S c'è; ambienti d'ascolto diversi — [KVR](https://www.kvraudio.com/forum/viewtopic.php?p=7464527).
3. **Frequenza:** alta; implicita in quasi tutti i thread letti.
4. **Causa tecnica ipotizzata:** parametri astratti (soglia assoluta), poco feedback per evento, adattamento percettivo,
   sistemi d'ascolto diversi.
5. **Soluzione possibile:** auto-calibrazione sul materiale; vista per evento (forma d'onda con le S evidenziate e la
   riduzione applicata); ascolto delta e "solo sibilanti"; target espresso in dB sopra la vocale; editing per evento
   offline; A/B a loudness compensata.
6. **Test:** test di usabilità: tempo per arrivare a un risultato giudicato pulito e naturale da esperti, parametri
   toccati, consistenza tra utenti; confronto con i concorrenti.

### P13. De-essing su bus, mix o master: piatti e hi-hat attivano il detector — [TECNICO]

1. **Descrizione:** su materiale denso il detector non distingue la S della voce da piatti e strumenti brillanti.
2. **Fonti:**
   - SOS, M. Senior (maggio 2009): altri strumenti con energia nella banda sibilante peggiorano le S; M/S in mastering per
     isolare la voce centrale — [SOS](https://www.soundonsound.com/techniques/techniques-vocal-de-essing).
   - FabFilter Pro-DS help: mid-only consigliato per una voce centrale in mastering — [FabFilter](https://www.fabfilter.com/help/pro-ds/using/advancedcontrols).
   - Manuale Waves Sibilance (snippet): consigliato su singole voci o strumenti — [Waves manual](https://images.equipboard.com/uploads/item/manual/71554/waves-sibilance-manual.pdf).
   - KVR, "Toneboosters Sibalance vs. Soothe" (2018): diversi utenti lo usano comunque sul master bus [OPINIONE
     positiva] — [KVR](https://www.kvraudio.com/forum/viewtopic.php?p=7123985).
3. **Frequenza:** bassa.
4. **Causa tecnica ipotizzata:** sovrapposizione spettrale tra voce e piatti; nessuna informazione sulla sorgente.
5. **Soluzione possibile:** detection consapevole della sorgente (probabilità di voce, M/S); modalità mix con
   separazione armonico/percussivo. **Collegamento con la letteratura:** l'HPSS a filtri mediani "come pubblicata" ha una
   latenza stimata di circa 280 ms (inferenza della nota DSP su [FitzGerald 2010](https://www.audiolabs-erlangen.com/resources/aps-w23/papers/2010_FitzGerald_HarmonicPercussiveSep_DAFx.pdf)),
   quindi in tempo reale serve una variante causale o a blocchi.
6. **Test:** mix di voce con un pattern di hi-hat: riduzione durante i segmenti di solo hi-hat (obiettivo circa 0 dB)
   contro riduzione sulle S.

---

## 2. Classifica per frequenza e gravità

Punteggio = Frequenza × Gravità (Alta = 3, Media-Alta = 2,5, Media = 2, Bassa-Media = 1,5, Bassa = 1); a parità decide
il numero di fonti indipendenti. È un giudizio della nota di ricerca basato sulle fonti citate nella sezione 1.

| # | Problema | Tipo | Frequenza (fonti trovate) | Gravità | Punteggio | Fonti principali |
|---|---|---|---|---|---|---|
| 1 | P1 Lisca: la S diventa TH/F | TECNICO | Alta: 4 thread + 3 articoli | Alta | 9 | [KVR 2021](https://www.kvraudio.com/forum/viewtopic.php?p=8188691), [KVR 2020](https://www.kvraudio.com/forum/viewtopic.php?p=7819453), [KVR 2019](https://www.kvraudio.com/forum/viewtopic.php?p=7464527), [Adobe 2019](https://community.adobe.com/questions-729/correcting-harsh-sibilance-in-premiere-or-audition-1355627), [SOS 2020](https://www.soundonsound.com/techniques/managing-sibilance) |
| 2 | P3 Rilevamento incoerente, dilemma della soglia | TECNICO | Alta: 4 thread + 2 SOS + 2 documentazioni | Alta | 9 | [Adobe 2019](https://community.adobe.com/questions-729/correcting-harsh-sibilance-in-premiere-or-audition-1355627), [SOS 2009](https://www.soundonsound.com/techniques/techniques-vocal-de-essing), [KVR 2024–26](https://www.kvraudio.com/forum/viewtopic.php?p=9223653) |
| 3 | P2 Voce spenta, perdita di brillantezza e aria | TECNICO + OPINIONE | Alta: 1 thread + SOS + 5 guide | Alta | 9 | [SOS 2020](https://www.soundonsound.com/techniques/managing-sibilance), [KVR 2024](https://www.kvraudio.com/forum/viewtopic.php?p=9223653), [Waves](https://www.waves.com/how-to-de-ess-vocals) |
| 4 | P4 Falsi positivi su T/K/D/F/TH/SH | TECNICO | Media: 5 fonti documentali, nessun thread esplicito leggibile | Alta (articolazione) | 6 | [SOS 2009](https://www.soundonsound.com/techniques/techniques-vocal-de-essing), [iZotope](https://s3.amazonaws.com/izotopedownloads/docs/rx8/en/de-ess/index.html) |
| 5 | P8 Sibilanti che riemergono a valle, ordine in catena | TECNICO | Alta: 2 thread + 2 SOS + 4 guide | Media | 6 | [Steinberg 2016](https://forums.steinberg.net/t/deesser-before-or-after-normal-compressor/659854), [SOS 2009](https://www.soundonsound.com/techniques/techniques-vocal-de-essing) |
| 6 | P12 Taratura difficile, costo dell'editing manuale | Usabilità + OPINIONE | Alta (implicita): 5 fonti | Media | 6 | [SOS 2013](https://www.soundonsound.com/reviews/fabfilter-pro-ds), [Adobe 2017](https://community.adobe.com/t5/audition-discussions/getting-rid-of-harsh-ess-sounds-in-speech/m-p/9228774) |
| 7 | P6 Artefatti spettrali o di fase, voce "senza vita" | TECNICO + OPINIONE | Media: 2 thread + manuale + recensione | Media-Alta | 5 | [KVR 2024](https://www.kvraudio.com/forum/viewtopic.php?p=8982359), [oeksound](https://oeksound.com/manuals/soothe2/) |
| 8 | P7 S fischianti, picchi stretti | TECNICO | Bassa-Media: 2 thread + 2 fonti | Alta (gli strumenti falliscono) | 4,5 | [Adobe 2025](https://community.adobe.com/questions-544/double-whammy-whistling-and-sibilance-164162), [SOS 2020](https://www.soundonsound.com/techniques/managing-sibilance) |
| 9 | P5 Pumping, riduzione che sconfina nelle vocali | TECNICO | Media: 4 fonti tecniche | Media | 4 | [SOS 2009](https://www.soundonsound.com/techniques/techniques-vocal-de-essing), [iZotope](https://s3.amazonaws.com/izotopedownloads/docs/rx8/en/de-ess/index.html) |
| 10 | P11 Cori e doppie con S sommate e sfasate | TECNICO | Bassa-Media: 2 fonti SOS | Media | 3 | [SOS 2009](https://www.soundonsound.com/techniques/techniques-vocal-de-essing) |
| 11 | P9 Latenza del lookahead in tracking e live | TECNICO | Bassa-Media (molta documentazione, pochi lamenti) | Bassa-Media | 2,25 | [FabFilter](https://www.fabfilter.com/help/pro-ds/using/advancedcontrols), [Steinberg](https://steinberg.help/nuendo_plugin_reference/v12/en/_shared/topics/plug_ref/deesser_r.html) |
| 12 | P13 Bus e master: piatti che attivano il detector | TECNICO | Bassa | Media | 2 | [SOS 2009](https://www.soundonsound.com/techniques/techniques-vocal-de-essing) |
| 13 | P10 Stereo: immagine, link, riverbero L/R | TECNICO | Bassa | Media | 2 | [FabFilter](https://www.fabfilter.com/help/pro-ds/using/advancedcontrols), [Slate docs](https://docs.slatedigital.com/E2Deesser/E2Deesser.html) |

**Opinioni e problemi verificabili.** Tutti i problemi della tabella hanno un meccanismo tecnico verificabile con un
test (sezione 1, punto 6). Restano opinioni, e non vanno usati come prove: i giudizi estetici sul singolo caso (P2, P6),
le preferenze di workflow e di prodotto espresse nei forum (per esempio "algoritmo poco pulito", "considera tutto una
risonanza") e la componente soggettiva della taratura (P12).

**Lettura della classifica (inferenze della nota).**
- I tre problemi in cima hanno una radice comune: detection a soglia assoluta su energia di banda e riduzione non
  vincolata; il thread Adobe 2019 lo mostra in modo esemplare (o lisca o sibilanti, nessuna soglia va bene per tutte
  le S) — [Adobe](https://community.adobe.com/questions-729/correcting-harsh-sibilance-in-premiere-or-audition-1355627).
- Conflitto aperto split-band contro wideband: per un utente KVR lo split-band rende la voce blesa prima del wideband —
  [KVR](https://www.kvraudio.com/forum/viewtopic.php?p=8188691); SOS 2009 attribuisce la lisca al full-band spinto —
  [SOS](https://www.soundonsound.com/techniques/techniques-vocal-de-essing); Splice e B&H (snippet) giudicano lo
  split-band più trasparente — [Splice](https://splice.com/blog/what-is-a-de-esser/). Probabilmente dipende
  dall'implementazione (shelf contro banda, frequenza di crossover, range): da misurare nei benchmark, non da presumere.
- I produttori convergono su detection relativa o "intelligente" (iZotope RX soglia Relative, Logic DeEsser 2 in modo
  Relative di default, Pro-DS Single Vocal): il problema P3 è riconosciuto — [iZotope](https://s3.amazonaws.com/izotopedownloads/docs/rx8/en/de-ess/index.html),
  [Apple](https://support.apple.com/en-in/102006), [FabFilter](https://www.fabfilter.com/help/pro-ds/using/basiccontrols).
- Nella pratica il riferimento di qualità resta l'editing manuale per evento; un de-esser che decida per singola S, con
  lookahead e target relativo, affronterebbe direttamente il punto più doloroso.
- Il valore di 3–6 dB (o 3–4 dB) di riduzione massima ricorre come soglia oltre la quale compare la lisca (audio.com,
  KVR 2021, Nail The Mix da snippet): utile come default prudente e come punto di confronto nei test —
  [Nail The Mix](https://nailthemix.com/sibilance).
- Il punteggio è soggettivo e i conteggi sono limiti inferiori.

---

## 3. Segnalazioni per prodotto (aneddotiche, nessuna basata su misure)

- **FabFilter Pro-DS.** Consigliato come alternativa nei thread sulla lisca — [KVR 2020](https://www.kvraudio.com/forum/viewtopic.php?p=7819453),
  [KVR 2021](https://www.kvraudio.com/forum/viewtopic.php?p=8188691). SOS (S. Inglis, gennaio 2013): disegnare
  l'automazione dà risultati migliori; su una registrazione difficile con due cantanti maschi molto sibilanti nessun
  risultato udibilmente migliore di Eiosis E2 con automazione (ma più facile da impostare); perdita di "aria" udibile
  duckando di 8–10 dB i rientri di batteria su un sax; sulla voce femminile il risultato più naturale tra i plug-in
  provati — [SOS](https://www.soundonsound.com/reviews/fabfilter-pro-ds). Latenza: 15 ms con lookahead più una quota per
  oversampling o split band — [FabFilter help](https://www.fabfilter.com/help/pro-ds/using/advancedcontrols). Link stereo
  solo mid o side, non L/R (post del forum, snippet) — [FabFilter forum](https://prod.fabfilter.com/forum/add-comment/6331).
  Nota di seconda mano, bassa affidabilità: alcuni utenti lo troverebbero capace di scurire gli alti senza domare
  l'asprezza — [Equipboard](https://equipboard.com/items/fabfilter-pro-ds-de-esser-plugin).
- **Waves Renaissance DeEsser / DeEsser.** KVR 2021: S blese con Renaissance DeEsser su una cantante; un altro utente
  riporta risultati scarsi — [KVR](https://www.kvraudio.com/forum/viewtopic.php?p=8188691). KVR 2020: Waves DeEsser fa
  sembrare blesa una voce femminile; [OPINIONE] algoritmo poco pulito — [KVR](https://www.kvraudio.com/forum/viewtopic.php?p=7819453).
  FAQ di un aggregatore (bassa affidabilità): alcuni preferiscono DeEsser dal vivo per l'attacco più rapido, mentre
  Sibilance faticherebbe sulle sibilanti rapide — [Equipboard](https://equipboard.com/items/waves-deesser-plugin).
- **Waves Sibilance.** Commento di un cliente in tedesco (snippet): risultati non soddisfacenti, molto da ritoccare prima
  di accettare un compromesso — [Thomann](https://thomannmusic.com/waves_sibilance.htm); manuale (snippet): consigliato
  su singole voci o strumenti — [Waves manual](https://images.equipboard.com/uploads/item/manual/71554/waves-sibilance-manual.pdf);
  giudizio positivo: funziona in modo diverso dai de-esser normali (KVR 2020) — [KVR](https://www.kvraudio.com/forum/viewtopic.php?p=7819453).
- **oeksound soothe2.** Sulle voci toglierebbe vita, 6 dB di riduzione sono troppi, parole sbilanciate di livello
  (KVR, ottobre 2024) — [KVR](https://www.kvraudio.com/forum/viewtopic.php?p=8982359); il manuale avverte di distorsione
  di fase con tagli drastici e filtri veloci e di artefatti con sharpness alta — [oeksound](https://oeksound.com/manuals/soothe2/);
  opinioni divise nel 2018 — [KVR](https://www.kvraudio.com/forum/viewtopic.php?p=7123985).
- **iZotope RX De-ess.** Documentazione: Classic (inviluppo broadband, meno mirato) contro Spectral (decine di bande, non
  modula il rumore ambiente); soglia Relative di default; Fast/Slow tra transienti e pumping — [iZotope RX 8](https://s3.amazonaws.com/izotopedownloads/docs/rx8/en/de-ess/index.html).
  SOS 2020: gli strumenti offline (RX, Melodyne 5, Revoice Pro) sono molto accurati ma inserire l'editing ARA a mix
  avviato è più scomodo — [SOS](https://www.soundonsound.com/techniques/managing-sibilance). Uso tipico nei lavori pagati:
  prima clip gain, poi soothe o RX (KVR 2021) — [KVR](https://www.kvraudio.com/forum/viewtopic.php?p=8188691).
- **Slate Digital FG-DS 902.** Secondo il riassunto della ricerca, due pagine di rivenditori risultavano senza recensioni
  utente (non verificato pagina per pagina); GearNews rileva solo che costa più dell'emulazione Lindell del dbx 902 —
  [GearNews](https://www.gearnews.com/slate-digital-fg-ds-902-de-esser-plugin). Le affermazioni di marketing
  sull'assenza di artefatti non risultano verificate in modo indipendente.
- **De-esser di serie delle DAW.** Adobe Audition: 3 thread (2017 audiolibro con effetto scarso; 2019 dilemma
  lisca/sibilanti; 2025 fischio non rimosso) — [2017](https://community.adobe.com/t5/audition-discussions/getting-rid-of-harsh-ess-sounds-in-speech/m-p/9228774),
  [2019](https://community.adobe.com/questions-729/correcting-harsh-sibilance-in-premiere-or-audition-1355627),
  [2025](https://community.adobe.com/questions-544/double-whammy-whistling-and-sibilance-164162). Cubase: un utente
  riferisce poco successo con il de-esser; per usarne due in serie un altro lamenta gli slot insert limitati (problema
  dell'host) — [Steinberg](https://forums.steinberg.net/t/deesser-before-or-after-normal-compressor/659854). Logic: DeEsser 2
  ha Max Reduction e modo Relative di default — [Apple](https://support.apple.com/en-in/102006); thread Apple Discussions
  del 2008 (snippet): evitare i preset, 3–5 dB di automazione di volume suonano più naturali — [Apple Discussions](https://discussions.apple.com/thread/1655940).
  Nuendo: modo Live che disattiva il lookahead — [Steinberg](https://steinberg.help/nuendo_plugin_reference/v12/en/_shared/topics/plug_ref/deesser_r.html).
  DaVinci Resolve: una guida dedicata alla lisca del de-esser (aggiornata a ottobre 2026, snippet) ricorda che se la lisca
  resta col bypass la causa è altrove nella catena o nella sorgente — [tryuncle](https://tryuncle.com/learn/davinci-resolve/davinci-resolve-de-esser-sounds-lispy).

Inferenze della nota: i de-esser "classici" (compressore con side-chain filtrato, wideband, di serie) sono associati alla
lisca, quelli con detection evoluta sono il rimedio consigliato, ma secondo la recensione SOS nemmeno questi battono
l'editing manuale; le critiche a soothe2 e allo split-band indicano che anche gli approcci spettrali avanzati hanno un
costo timbrico da misurare. Nessun confronto prodotto contro prodotto qui è basato su misure: queste fonti non vanno usate
per affermare la superiorità di nessuno. Per FG-DS 902, soothe3, Sonnox SuprEsser, SSL DeEss e TDR Nova non è emerso alcun
lamento specifico nel tempo disponibile.

---

## 4. Workflow con cui i fonici compensano i limiti dei de-esser

Il workflow dominante è a strati: prevenzione in ripresa, clip gain o automazione manuale sulle S peggiori, poi
de-essing automatico leggero (spesso due istanze da pochi dB, prima e dopo la compressione), de-essing delle mandate di
riverbero, dynamic EQ o soothe per l'asprezza sostenuta, strumenti offline per la preparazione. Il motivo dichiarato è che
nessun de-esser da solo tratta tutte le S in modo coerente senza lisca.

- **Clip gain o automazione manuale prima del plug-in** (il consiglio più ripetuto): ridurre il guadagno delle S per clip
  o automazione così il de-esser lavora meno (KVR 2020, utente telepathy) — [KVR](https://www.kvraudio.com/forum/viewtopic.php?p=7819453);
  clip gain o automazione e poi plug-in più leggeri, nei lavori pagati prima clip gain e poi soothe o RX (KVR 2021, utenti
  fese, Funkybot's Evil Twin, Mathematics) — [KVR](https://www.kvraudio.com/forum/viewtopic.php?p=8188691); automazione
  delle S peggiori, poi Pro-DS, E2 o Melodyne (utenti cryophonik 2024 e DCrown marzo 2026) — [KVR](https://www.kvraudio.com/forum/viewtopic.php?p=9223653);
  riduzione selettiva di 2–10 dB su una traccia duplicata (Steinberg 2016, utente RickerHart) — [Steinberg](https://forums.steinberg.net/t/deesser-before-or-after-normal-compressor/659854);
  automazione di fader o EQ necessaria per i casi peggiori (SOS 2009) e S spostate su una traccia separata (SOS 2020) —
  [SOS 2009](https://www.soundonsound.com/techniques/techniques-vocal-de-essing), [SOS 2020](https://www.soundonsound.com/techniques/managing-sibilance).
  Perché: è più naturale (Apple Discussions 2008, snippet: 3–5 dB di automazione) e non dipende da soglie che cambiano con
  la catena — [Apple Discussions](https://discussions.apple.com/thread/1655940).
- **Due de-esser leggeri invece di uno pesante:** non schiacciare tutto con uno solo (utente sfoster, febbraio 2026) —
  [KVR](https://www.kvraudio.com/forum/viewtopic.php?p=9223653); prima e dopo il compressore, entrambi delicati (utenti
  jochicago e donkey tugger, 2019) — [KVR](https://www.kvraudio.com/forum/viewtopic.php?p=7464527); due istanze suonano
  più gentili e naturali di una (utente matjones, Steinberg 2016) — [Steinberg](https://forums.steinberg.net/t/deesser-before-or-after-normal-compressor/659854);
  iZotope (snippet): non è sbagliato metterne uno dopo l'EQ e uno dopo il compressore — [iZotope](https://izotope.com/en/learn/the-dos-and-donts-of-de-essing.html).
- **Ordine nella catena:** nessun consenso (prima, dopo o entrambi rispetto alla compressione); il consenso c'è solo sul
  de-esser prima di enhancer e saturazione e sul ritocco dopo ogni modifica a monte (vedi P8) — [SOS 2009](https://www.soundonsound.com/techniques/techniques-vocal-de-essing),
  [SOS 2020](https://www.soundonsound.com/techniques/managing-sibilance).
- **Dynamic EQ o multibanda per l'asprezza sostenuta:** l'asprezza può stare intorno a 3 kHz, sotto il range tipico dei
  de-esser; meglio un dynamic EQ a campana che uno shelf, 3–4 dB (utente trmupstage, KVR 2021) — [KVR](https://www.kvraudio.com/forum/viewtopic.php?p=8188691);
  separare le S transitorie (de-esser) dall'asprezza risonante sostenuta (dynamic EQ) (utente kernaudioio, aprile 2026) —
  [KVR](https://www.kvraudio.com/forum/viewtopic.php?p=9223653); multibanda o dynamic EQ (utente sjm, 2019) — [KVR](https://www.kvraudio.com/forum/viewtopic.php?p=7464527).
- **soothe con parsimonia:** solo sulle frequenze problematiche che l'EQ statico non risolve, a bassa riduzione (KVR,
  ottobre 2024) — [KVR](https://www.kvraudio.com/forum/viewtopic.php?p=8982359).
- **Prevenzione in ripresa:** cantare fuori asse, cambiare microfono (utente cryophonik) — [KVR](https://www.kvraudio.com/forum/viewtopic.php?p=9223653);
  pop shield, distanza, livello del foldback (KVR 2019) — [KVR](https://www.kvraudio.com/forum/viewtopic.php?p=7464527);
  matita sul microfono, microfono capovolto, cera dentale (SOS 2020) — [SOS](https://www.soundonsound.com/techniques/managing-sibilance);
  microfoni brillanti o condensatori economici con risonanze della capsula (SOS 2009; KVR 2021) — [SOS](https://www.soundonsound.com/techniques/techniques-vocal-de-essing).
- **Mandate FX:** de-essare o filtrare la mandata prima di riverbero e delay (SOS 2020; utente BM-TSR su Steinberg 2016) —
  [SOS](https://www.soundonsound.com/techniques/managing-sibilance), [Steinberg](https://forums.steinberg.net/t/deesser-before-or-after-normal-compressor/659854).
- **Strumenti offline o ARA:** RX, Melodyne 5 e Revoice Pro molto accurati per la preparazione, meno comodi a mix avviato
  (SOS 2020) — [SOS](https://www.soundonsound.com/techniques/managing-sibilance); strumenti per le sibilanti di Melodyne
  (utenti cryophonik e matjones) — [KVR](https://www.kvraudio.com/forum/viewtopic.php?p=9223653).
- **Monitoraggio:** ascolto del detector (SOS 2009), ascolto delta e traccia di riferimento (SOS 2020) —
  [SOS 2009](https://www.soundonsound.com/techniques/techniques-vocal-de-essing), [SOS 2020](https://www.soundonsound.com/techniques/managing-sibilance).
- **Parlato:** EQ parametrico statico come soluzione accettata su un audiolibro (Adobe 2017) — [Adobe](https://community.adobe.com/t5/audition-discussions/getting-rid-of-harsh-ess-sounds-in-speech/m-p/9228774).

Inferenze della nota: ogni workflow compensa un limite del de-esser (clip gain = decisione per evento; due istanze =
riduzione distribuita e meno lisca; dynamic EQ = asprezza sostenuta che non fa scattare il detector; mandate de-essate =
code di riverbero). Un prodotto che integri questi pezzi (riduzione per evento con lookahead, stadio pre/post interno,
modulo separato per l'asprezza sostenuta, uscita per le mandate, ascolto delta) risponde a pratiche reali. Il default
"leggero" (pochi dB per stadio) è il consenso della community e va rispettato nei preset. Lacune: nessun dato
quantitativo su quanti fonici usino ciascun workflow; le motivazioni sul "prima o dopo la compressione" restano opinioni
contrastanti senza misure.

---

## 5. Tipi di voce e contesti d'uso

- **Voci femminili e maschili.** Apple (Logic): sibilanti femminili circa 5–8 kHz, maschili circa 3–6 kHz —
  [Apple](https://support.apple.com/en-in/102006); SOS 2020: le voci femminili tendono ad avere S più acute di quelle
  maschili, con gran parte dell'energia a 3–6 kHz ma voci che ne hanno molta più in alto — [SOS](https://www.soundonsound.com/techniques/managing-sibilance);
  Wikipedia (snippet) indica 6–8 kHz per le voci femminili, in disaccordo con Apple — [Wikipedia](https://en.wikipedia.org/wiki/De-essing).
  Osservazione aneddotica: 3 dei casi di lisca letti riguardano voci femminili (KVR 2020, KVR 2021, Adobe 2019,
  quest'ultimo con un preset "Female Voice" centrato a 12 kHz) — [KVR 2020](https://www.kvraudio.com/forum/viewtopic.php?p=7819453),
  [KVR 2021](https://www.kvraudio.com/forum/viewtopic.php?p=8188691), [Adobe](https://community.adobe.com/questions-729/correcting-harsh-sibilance-in-premiere-or-audition-1355627);
  il caso più difficile della recensione SOS di Pro-DS erano invece due cantanti maschi molto sibilanti —
  [SOS](https://www.soundonsound.com/reviews/fabfilter-pro-ds). **Collegamento con la letteratura:** picco medio delle
  fricative F 6809 Hz contro M 6066 Hz ([Jongman et al. 1998](https://zenodo.org/records/3733338)); Freq_M di /s/ a metà
  fricativa 6320 Hz (F) contro 4843 Hz (M) negli adolescenti ([Koenig et al. 2013](https://pmc.ncbi.nlm.nih.gov/articles/PMC4457315/));
  la percezione ottimale di /s/ richiede 4–5 kHz di banda per la voce maschile e 9 kHz per quella femminile e infantile
  ([Stelmachowicz et al. 2001](https://pubmed.ncbi.nlm.nih.gov/11681394/)).
- **Rap e consegna veloce.** Nessuna fonte specifica trovata. Principi applicabili: release corto (circa 10 ms) per
  evitare sbalzi di livello (SOS 2009) — [SOS](https://www.soundonsound.com/techniques/techniques-vocal-de-essing); con
  sillabe rapide un release lento spalma la riduzione sulle parole successive (Boris FX, snippet) —
  [Boris FX](https://borisfx.com/blog/best-ways-to-de-ess-in-samplitude/).
- **Sussurri, voci ariose, ASMR.** Nessuna fonte specifica trovata. SOS 2009: il close-miking e la posizione sul piano
  della bocca esaltano le componenti di rumore — [SOS](https://www.soundonsound.com/techniques/techniques-vocal-de-essing);
  KVR 2019: per cantanti morbidi e ariosi il rientro delle cuffie è un problema maggiore (contesto di ripresa) —
  [KVR](https://www.kvraudio.com/forum/viewtopic.php?p=7464527); una pagina commerciale cita l'ASMR come caso d'uso
  (affermazione di marketing) — [Notevibes](https://notevibes.com/de-esser).
- **Voci molto compresse o saturate.** I compressori reagiscono poco all'energia HF delle sibilanti, che quindi salgono;
  gli enhancer a saturazione rendono le S aspre (SOS 2009) — [SOS](https://www.soundonsound.com/techniques/techniques-vocal-de-essing);
  ritaratura necessaria dopo distorsione e saturazione (SOS 2020) — [SOS](https://www.soundonsound.com/techniques/managing-sibilance);
  con compressione forte le sibilanti rientrano (Steinberg 2016) e le S emergono dopo la compressione (KVR 2019) —
  [Steinberg](https://forums.steinberg.net/t/deesser-before-or-after-normal-compressor/659854), [KVR](https://www.kvraudio.com/forum/viewtopic.php?p=7464527);
  saturazione multibanda sulle frequenze della S provata da un utente e giudicata [OPINIONE] decisamente non trasparente
  (snippet) — [KVR](https://www.kvraudio.com/forum/viewtopic.php?p=9096887).
- **Podcast, dialogo, audiolibri, narrazione.** Audiolibro con speaker non professionista: il De-Esser di Audition fa
  poco, l'editing manuale è efficace ma lento, risolto con EQ statico (2017) — [Adobe](https://community.adobe.com/t5/audition-discussions/getting-rid-of-harsh-ess-sounds-in-speech/m-p/9228774);
  narratore con S fischianti su 7 file, strumenti di Audition falliti, editing manuale impraticabile (2025) —
  [Adobe](https://community.adobe.com/questions-544/double-whammy-whistling-and-sibilance-164162); voce femminile per video,
  dilemma lisca/sibilanti irrisolto (2019) — [Adobe](https://community.adobe.com/questions-729/correcting-harsh-sibilance-in-premiere-or-audition-1355627);
  RX De-ess, pensato anche per il dialogo, con soglia relativa al livello del parlato e modo Spectral che non modula il
  rumore ambiente — [iZotope](https://s3.amazonaws.com/izotopedownloads/docs/rx8/en/de-ess/index.html); guida DaVinci
  Resolve (snippet): la lisca può venire da altri insert, da artefatti di codec o dalla sorgente — [tryuncle](https://tryuncle.com/learn/davinci-resolve/davinci-resolve-de-esser-sounds-lispy).

Inferenze della nota: la banda di detection non può essere fissa (differenza femminile/maschile e discrepanze tra fonti
richiedono il tracking del picco sibilante per voce ed evento); nel sussurro anche le vocali sono non sonore e rumorose,
quindi un detector basato su energia HF o su assenza di periodicità scatterebbe di continuo e servono feature diverse
(forma spettrale, contrasto con il contesto) e un test dedicato (inferenza da verificare); nel rap l'alta densità di
consonanti rende critici il release adattivo e i confini fonetici, con un test di parlato veloce ricco di /s t k/; chi
lavora su dialogo e audiolibri chiede consistenza in batch, stabilità del rumore di fondo e velocità, chi mixa musica
chiede naturalezza e integrazione in catena: due profili di preset e di benchmark. Lacune: nessuna fonte specifica su
rap, sussurri e ASMR (Reddit e Gearspace non leggibili); nessuna fonte affidabile dice che le voci femminili siano "più
difficili" da de-essare, solo che le loro S stanno più in alto; nessun thread podcast dedicato letto (trovato ma non letto:
[ThePodcastHost](https://www.thepodcasthost.com/recording-skills/how-to-fix-sibilance-with-velvet/)).

---

## 6. Benchmark minimo derivato e lacune

### 6.1 Un test per ogni riga della classifica (inferenza della nota)

| Problema | Test minimo |
|---|---|
| P1 Lisca | Coppie minime s/θ, confusione s→θ in ABX/MUSHRA, centroide e livello S/vocale a riduzione equivalente |
| P3 Rilevamento incoerente | Invarianza al guadagno (-18/-12/-6/0 dBFS) e sweep di livello delle S su 20 dB, recall/precision |
| P2 Brillantezza | LTAS e centroide sui soli frame vocalici, variazione 8–16 kHz a parità di riduzione sulle S |
| P4 Falsi positivi | Riduzione per classe fonetica su corpus allineato; picco e durata del burst di /t/ prima e dopo |
| P8 Catena a valle | Catena compressore → saturatore → shelf, rapporto S/vocale a fine catena; energia sibilante nella coda del riverbero |
| P12 Taratura | Test di usabilità: tempo, parametri toccati, consistenza tra utenti |
| P6 Artefatti | Null test a 0 dB di riduzione, risposta di ampiezza e fase, ritardo di gruppo, deviazione delle formanti |
| P7 S fischiante | S sintetica con componente tonale 6–10 kHz: attenuazione del tono contro conservazione della frizione |
| P5 Pumping | Riduzione oltre l'offset etichettato, fluttuazione RMS della vocale successiva, THD/IMD |
| P11 Cori | Quattro doppie sfasate di 0–40 ms: energia sibilante totale e numero di onset |
| P9 Latenza | Latenza reale contro riportata; riduzione sui primi 5 ms con lookahead 0/2/5/10 ms |
| P13 Bus e master | Mix con hi-hat: riduzione sui segmenti di solo hi-hat (obiettivo circa 0 dB) |
| P10 Stereo | Voce panoramicata al 30% con riverbero: spostamento della differenza interaurale, correlazione L/R |

Criterio di successo coerente con la filosofia del progetto (inferenza della nota): non "quanta S si toglie", ma "quanta S
si toglie a parità di lisca, brillantezza e articolazione conservate"; ogni confronto con i concorrenti va fatto a
riduzione sibilante equivalente. Nessun risultato di questi test esiste ancora: la tabella è un piano, non un esito.

### 6.2 Lacune

- Reddit e Gearspace non leggibili (HTTP 403): frequenze sottostimate e nessuna citazione da lì; VI-Control e i forum di
  SOS non esplorati.
- Pochi thread accessibili descrivono esplicitamente "prende le T/F" o un suono metallico: il sintomo è probabilmente
  riportato come "lisp" o "innaturale", ma non è dimostrato.
- Nessuna misura indipendente di laboratorio sui de-esser (lisca, perdita di brillantezza) trovata.
- Nessun sondaggio quantitativo: i conteggi sono solo thread e articoli trovati.
- Nessun thread Reddit o Gearspace leggibile sui singoli prodotti; per FG-DS 902, soothe3, Sonnox SuprEsser, SSL DeEss e
  TDR Nova nessun lamento specifico trovato; forum utenti FabFilter e recensioni dei clienti Lindell 902 non letti per
  intero.
- Il punteggio della classifica è soggettivo; per validarlo servirebbe la lettura sistematica di un campione più ampio di
  thread (per esempio lettura manuale di Reddit e Gearspace da parte dell'utente, o un dataset di post).
