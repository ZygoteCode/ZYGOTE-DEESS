# ZYGOTE DEESS — Analisi fonetico-acustica per il rilevatore

Documento di ricerca. Profilo acustico delle classi di suoni che un de-esser incontra (sibilanti, affricate, fricative
non sibilanti, occlusive, respiri, vocali), costruito solo con i dati delle note di ricerca del 20 dicembre 2026 in
`research_notes/Sibilanti concorrenti scienza e fonici/` (soprattutto `fricative_acoustics_perception.md`, poi
`dsp_methods.md`, `user_pain_points.md` e, per le frequenze dichiarate dai produttori, `competitors_primary.md`).
Nessun fatto, numero o riferimento è stato aggiunto rispetto alle note.

## Legenda e avvertenze

- **M1** = centroide (media spettrale); **M2** = varianza o deviazione (diffusione dello spettro); **M3/L3** = skewness;
  **M4/L4** = kurtosis. **F_M (Freq_M)** = frequenza del picco di ampiezza nella banda media (3–7 kHz maschi, 3–8 kHz
  femmine secondo Shadle et al. 2023; varianti 3–9 kHz). **AmpD_M-LMin** = picco medio meno minimo in banda bassa
  ("grado di sibilanza"). **LevelD_M-H** = livello della banda 3–7 kHz meno livello della banda 7–11 kHz.
  **ROR** = rate of rise, derivata temporale del log RMS.
- I valori di Jongman et al. vengono dal working paper del 1998 (stesso corpus del JASA 2000, il cui PDF era bloccato):
  sillabe CVC lette in frase cornice da 20 parlanti americani, medie su vocali, sonorità e sesso. I valori di Koenig et al.
  sono di adolescenti; quelli di Wong & Munson di bambini di 2,5–3,5 anni. Nessuno dei dataset è voce cantata.
- Le accuratezze di classificazione citate sono su fonemi già segmentati: in un plugin realtime frame per frame su voce
  mixata saranno inferiori (inferenza delle note).
- Etichette: **(Inferenza)** = deduzione delle note, non verificata; **SECONDARIA** = dato noto attraverso un'altra fonte;
  **(snippet)** = estratto di ricerca; **lacuna** = dato non presente nelle note.

## Indice

1. Quadro di sintesi
2. Sibilanti alveolari /s z/
3. Sibilanti palato-alveolari /ʃ ʒ/
4. Affricate /tʃ dʒ/
5. Fricative non sibilanti /f v θ ð/
6. Occlusive /t k p/: burst e aspirazione
7. Respiri e rumore aspirato
8. Vocali e contesto vocalico
9. Differenze per sesso ed età
10. Indici percettivi
11. Contributo all'intelligibilità
12. Rischi di confusione per un de-esser
13. Implicazioni per il rilevatore
14. Lacune

---

## 1. Quadro di sintesi

| Classe | Picco spettrale medio | Ampiezza del rumore rispetto alla vocale | Durata media | Note | Fonte |
|---|---|---|---|---|---|
| /s z/ | 6882 Hz | -10 dB | 148 ms | Picco definito, rumore forte | [Jongman et al. 1998](https://zenodo.org/records/3733338) |
| /ʃ ʒ/ | 3712 Hz | -9,1 dB | 150 ms | Picco nella banda di presenza vocale | [Jongman et al. 1998](https://zenodo.org/records/3733338) |
| /f v/ | 7678 Hz | -17 dB | 123 ms | Spettro piatto, senza picco dominante (letteratura citata) | [Jongman et al. 1998](https://zenodo.org/records/3733338) |
| /θ ð/ | 7503 Hz | -18 dB | 126 ms | Picco non diverso da /f v/ (p > 0,208) | [Jongman et al. 1998](https://zenodo.org/records/3733338) |
| Fricative sorde (media su tutti i luoghi) | Nessun effetto della sonorità sul picco | -11,1 dB | 171 ms | — | [Jongman et al. 1998](https://zenodo.org/records/3733338) |
| Fricative sonore (media su tutti i luoghi) | Nessun effetto della sonorità sul picco | -15,9 dB | 102 ms | Armoniche e rumore coesistono | [Jongman et al. 1998](https://zenodo.org/records/3733338) |
| /tʃ dʒ/ | Lacuna | Lacuna | Lacuna | Rise time più brevi delle fricative sorde (valori in ms non recuperati) | [Howell & Rosen 1983](https://pubmed.ncbi.nlm.nih.gov/6841824/) |
| /t k p/ | Lacuna | Lacuna | Lacuna (durate dei burst non recuperate) | Separabili dalle fricative con ROR, log RMS e zero crossing | [Weigelt et al. 1990](https://pubmed.ncbi.nlm.nih.gov/2373806/) |
| Respiri | Lacuna | Lacuna | Lacuna | Nessuna misura acustica nelle note | — |
| Vocali (riferimento) | — | 0 dB (riferimento: 76,3–76,7 dB nelle tabelle) | — | Componente armonica | [Jongman et al. 1998](https://zenodo.org/records/3733338) |

Nel corpus di Jongman l'ampiezza vocalica è l'RMS su 3 periodi consecutivi nel punto di massima ampiezza della vocale;
l'ampiezza della fricativa è l'RMS in dB su tutto il rumore; il picco è il massimo di una FFT con finestra Hamming da
40 ms al centro del rumore, pre-enfasi 98% — [Jongman et al. 1998, p. 199](https://zenodo.org/records/3733338).

---

## 2. Sibilanti alveolari /s z/

- **Picco spettrale.** Media 6882 Hz su vocali, sonorità e sesso — [Jongman et al. 1998](https://zenodo.org/records/3733338).
  La letteratura precedente citata da Jongman colloca /s z/ intorno a 4–5 kHz — [Jongman et al. 1998, pp. 196–197](https://zenodo.org/records/3733338);
  negli adulti /s/ ha i picchi più bassi tra 3,5 e 5 kHz e gran parte dell'energia sopra 4 kHz; in alcuni parlanti c'è
  energia considerevole sopra 8 kHz, per cui campionare a 16 kHz o meno perde informazione (Behrens & Blumstein 1988;
  Strevens 1960; SECONDARIA via [Koenig et al. 2013](https://pmc.ncbi.nlm.nih.gov/articles/PMC4457315/)).
- **Momenti a metà /s/ (adolescenti, contesto non labiale).** M1 F 7643 Hz, M 5985 Hz; M2 F 1492 Hz, M 1675 Hz;
  L3 F -0,836, M 0,342; L4 F 2,181, M 0,445; contesto labiale M1 F 7306, M 5605 Hz; inizio e fine hanno M1 più bassi
  (F non labiale 6260 Hz all'inizio, 6507 Hz alla fine) — [Koenig et al. 2013, Tabella 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC4457315/).
- **F_M (inizio/centro/fine).** F non labiale 5727/6320/5953 Hz; M non labiale 4593/4843/4672 Hz; F labiale
  5176/5742/5030 Hz; M labiale 4118/4401/3857 Hz; ΔFreq circa 19–64 Hz non labiale contro 424–456 Hz labiale —
  [Koenig et al. 2013, Tabella 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC4457315/).
- **Grado di sibilanza (AmpD_M-LMin).** Adolescenti: circa 21–23 dB all'inizio, 27–30 dB a metà, 21–24 dB alla fine;
  adulti: 28–45 dB a metà con aumento di 5–15 dB verso il centro; sibilanti adulte in generale 20–45 dB —
  [Koenig et al. 2013](https://pmc.ncbi.nlm.nih.gov/articles/PMC4457315/) (dati adulti SECONDARI: Shadle 1985, 2012;
  Jesus & Shadle 2002).
- **Bilancio tra bande (LevelD_M-H) a metà /s/.** Femmine -4,55 dB (più energia sopra 7 kHz che in 3–7 kHz), maschi
  +3,53 dB; il valore è minimo al centro, cioè lo spettro "sale" a metà sibilante — [Koenig et al. 2013, Tabella 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC4457315/).
- **Ampiezza.** Rumore 66,3 dB, -10 dB rispetto alla vocale — [Jongman et al. 1998](https://zenodo.org/records/3733338).
- **Durata.** 148 ms in media per /s z/; le ragazze hanno /s/ in media 21 ms più brevi dei ragazzi — [Jongman et al. 1998](https://zenodo.org/records/3733338);
  [Koenig et al. 2013](https://pmc.ncbi.nlm.nih.gov/articles/PMC4457315/).
- **Evoluzione temporale interna.** All'onset c'è già abbastanza rumore per eccitare il picco principale e creare
  l'antirisonanza in bassa frequenza; verso il centro cala l'energia bassa e cresce quella media (il grado di sibilanza
  sale di 6–10 dB negli adolescenti); al rilascio si torna a condizioni simili all'onset — [Koenig et al. 2013](https://pmc.ncbi.nlm.nih.gov/articles/PMC4457315/).
  Le proprietà spettrali sono relativamente stabili lungo il rumore, con picchi alti più probabili a metà e alla fine
  (Behrens & Blumstein 1988a, SECONDARIA via [Jongman et al. 1998](https://zenodo.org/records/3733338)). Base
  aeroacustica: con l'aumento della velocità dell'aria nella costrizione il rumore cresce soprattutto sopra circa 3 kHz
  (SECONDARIA via [Koenig et al. 2013](https://pmc.ncbi.nlm.nih.gov/articles/PMC4457315/)).
- **/z/ e sonorità.** Le medie delle fricative sonore (-15,9 dB, 102 ms) contro le sorde (-11,1 dB, 171 ms) portano le note
  a sintetizzare /z/ come più breve (circa 100 ms) e circa 5 dB più debole di /s/ rispetto alla vocale; il picco non
  dipende dalla sonorità — [Jongman et al. 1998](https://zenodo.org/records/3733338). Gli ascoltatori giudicano sorda una
  fricativa intervocalica se l'intervallo senza vibrazione glottale supera circa 60 ms — [Stevens et al. 1992](https://pubmed.ncbi.nlm.nih.gov/1629490/);
  la presenza o assenza di eccitazione glottale ai confini del rumore classifica il 93% delle fricative per sonorità —
  [Pirello et al. 1997](https://pubmed.ncbi.nlm.nih.gov/9193062/); circa il 10% delle /s/ degli adolescenti mostra
  sonorità che persiste 30 ms o più dentro la fricativa — [Koenig et al. 2013](https://pmc.ncbi.nlm.nih.gov/articles/PMC4457315/).
- **/s/ fischiante.** In un soggetto il picco di /s/ passava da circa 5,5 kHz (/pasa/, /pisi/) a 7,5 kHz (/pusu/), per un
  fischio sovrapposto alla turbolenza (Shadle & Scully 1995, SECONDARIA via [Monson et al. 2014](https://pmc.ncbi.nlm.nih.gov/articles/PMC4059169/));
  in contesto u_u M2 più basso e L4 molto più alto a metà /s/ (Shadle & Mair 1996, SECONDARIA via [Koenig et al. 2013](https://pmc.ncbi.nlm.nih.gov/articles/PMC4457315/)).
- **Stima.** Una singola FFT è precisa nel tempo ma con grande errore per la natura casuale del rumore; medie su più DFT o
  multitaper riducono la varianza — [Koenig et al. 2013](https://pmc.ncbi.nlm.nih.gov/articles/PMC4457315/); il metodo di
  stima cambia i valori di centroide e grado di sibilanza ma non i contrasti linguistici testati — [Reidy 2015](https://pubmed.ncbi.nlm.nih.gov/25920873/).

---

## 3. Sibilanti palato-alveolari /ʃ ʒ/

- **Picco spettrale.** Media 3712 Hz; /ʃ ʒ/ differisce da tutti gli altri luoghi — [Jongman et al. 1998](https://zenodo.org/records/3733338).
  La letteratura precedente citata da Jongman indica un picco a circa 2,5–3 kHz, spesso coincidente con F3 della vocale
  seguente — [Jongman et al. 1998, pp. 196–197](https://zenodo.org/records/3733338).
- **Ampiezza e durata.** Rumore 67,3 dB, -9,1 dB rispetto alla vocale (il valore più vicino alla vocale tra le classi
  misurate); durata media 150 ms — [Jongman et al. 1998](https://zenodo.org/records/3733338).
- **Bambini.** A 2,5–3,5 anni [ʃ] ha M1 4913 Hz, F_M(3–7) 4256 Hz, F_M(3–9) 4558 Hz — [Wong & Munson 2025, Tabella 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC12499953/);
  a 3–7 anni M1 di /ʃ/ è più alto che negli adulti e il contrasto con /s/ è meno marcato (Nittrouer et al. 1989,
  SECONDARIA via [Koenig et al. 2013](https://pmc.ncbi.nlm.nih.gov/articles/PMC4457315/)).
- **Contrasto con /s/.** /s/ e /ʃ/ sono discriminate già nei primi 20 ms del rumore (83% con momenti lineari, 98% con
  momenti Bark), con L3 come predittore principale (Forrest et al. 1988, sintesi in [Koenig et al. 2013](https://pmc.ncbi.nlm.nih.gov/articles/PMC4457315/));
  /s/ ha M1 più alto di /ʃ/ (letteratura successiva, SECONDARIA via [PMC4457315](https://pmc.ncbi.nlm.nih.gov/articles/PMC4457315));
  in inglese F2 onset non è necessario per distinguerle (Li 2012, SECONDARIA via [Wong & Munson 2025](https://pmc.ncbi.nlm.nih.gov/articles/PMC12499953/)).
- **Indicazioni dei produttori (non scientifiche).** Il manuale di Waves Renaissance DeEsser colloca la "s" di "sugar"
  a circa 4 kHz e quella di "sweet" a circa 6 kHz (voce maschile) — [R-DeEsser User Guide](https://assets.wavescdn.com/pdf/plugins/renaissance-deesser.pdf);
  Waves Sibilance consiglia una Detection Width più larga per i suoni SH — [Sibilance User Guide](https://assets.wavescdn.com/pdf/plugins/sibilance.pdf).
- **(Inferenza delle note)** Il picco di /ʃ/ cade nella banda di presenza vocale: un de-esser a banda fissa tarato su /s/
  (6–8 kHz) non controlla /ʃ/, mentre uno tarato in basso intacca formanti e brillantezza della vocale.

## 4. Affricate /tʃ dʒ/

- **Tempo di salita.** Le affricate sorde hanno rise time significativamente più brevi delle fricative sorde; i rise time
  variano con il materiale (frasi, parole isolate, sillabe senza senso) e il confine percettivo cambia con l'intervallo
  di rise time presentato, quindi nessun singolo valore in ms spiega la distinzione — [Howell & Rosen 1983](https://pubmed.ncbi.nlm.nih.gov/6841824/).
  I valori numerici non sono stati recuperati (lacuna).
- **Classificazione.** Nel lavoro di Weigelt et al. le affricate sono raggruppate con le occlusive: il primo picco
  significativo della ROR, con log RMS e zero-crossing rate, separa occlusive e affricate dalle fricative nel 96,8% dei
  token (1364 token, test su parlanti non usati in addestramento) — [Weigelt et al. 1990](https://pubmed.ncbi.nlm.nih.gov/2373806/).
- **Banda condivisa.** Secondo il manuale del TAP DeEsser (snippet) le impostazioni per "shh" valgono anche per "ch" —
  [TAP docs](https://sources.debian.org/data/main/t/tap-plugins-doc/20140526-4/ladspa/deesser.html).
- **/dʒ/.** Nessun dato specifico nelle note (lacuna). Le note includono le affricate nella categoria "sibilanti".
- **(Inferenza delle note)** La frizione di /tʃ/ è sibilante e va trattata, ma senza schiacciare il burst iniziale: la
  riduzione andrebbe attenuata o ritardata sugli eventi con ROR alta e durata breve, agendo sulla parte stazionaria
  successiva.

## 5. Fricative non sibilanti /f v θ ð/

- **Picco spettrale.** /f v/ 7678 Hz, /θ ð/ 7503 Hz; i due luoghi non differiscono tra loro (p > 0,208) e differiscono
  da /s z/ e /ʃ ʒ/ — [Jongman et al. 1998](https://zenodo.org/records/3733338). Spettro piatto senza picco dominante
  (letteratura citata da [Jongman et al. 1998, pp. 196–197](https://zenodo.org/records/3733338)).
- **Ampiezza.** Rumore 59,4 dB (/f v/) e 58,7 dB (/θ ð/), cioè -17 e -18 dB rispetto alla vocale, contro -10 dB di
  /s z/ — [Jongman et al. 1998](https://zenodo.org/records/3733338); la letteratura citata dagli autori indica che /s ʃ/
  hanno ampiezza maggiore di 10–15 dB rispetto a /f θ/ — [Jongman et al. 1998, pp. 196–197](https://zenodo.org/records/3733338).
- **Durata.** 123 ms (/f v/) e 126 ms (/θ ð/) contro circa 148–150 ms delle sibilanti — [Jongman et al. 1998](https://zenodo.org/records/3733338).
- **Diffusione spettrale.** M2 differisce soprattutto tra sibilanti e non sibilanti (letteratura successiva, SECONDARIA
  via [PMC4457315](https://pmc.ncbi.nlm.nih.gov/articles/PMC4457315)); /s/ confina con /θ/ attraverso M2, cioè la
  diffusione dello spettro — [Wong & Munson 2025](https://pmc.ncbi.nlm.nih.gov/articles/PMC12499953/).
- **Percezione.** Nei sintetici di Heinz & Stevens un picco sopra 6,5 kHz viene identificato come /f/ o /θ/, e i due non
  sono distinguibili (SECONDARIA via [Jongman et al. 1998, pp. 201–202](https://zenodo.org/records/3733338)); le uniche
  differenze significative tra /f/ e /θ/ stanno nelle bande di terzo d'ottava a 8 e 10 kHz (Monson et al. 2012a,
  SECONDARIA via [Monson et al. 2014](https://pmc.ncbi.nlm.nih.gov/articles/PMC4059169/)); con i momenti di Forrest et al.
  /f/ e /θ/ non vengono distinti — [Koenig et al. 2013](https://pmc.ncbi.nlm.nih.gov/articles/PMC4457315/).
- **Identità del parlante.** Il sesso è identificato dal 74% delle /f/ e dal 69% delle /θ/ isolate (non sopra il caso),
  contro il 93% delle /s/ (Schwartz 1968, SECONDARIA via [Monson et al. 2014](https://pmc.ncbi.nlm.nih.gov/articles/PMC4059169/)).
- **Pratica di settore.** La documentazione di iZotope RX include la F tra i suoni aspri che il De-ess attenua —
  [RX 8 Help](https://s3.amazonaws.com/izotopedownloads/docs/rx8/en/de-ess/index.html); SOS 2009 nota che suoni "F" e
  "T" possono sfuggire al detector — [SOS](https://www.soundonsound.com/techniques/techniques-vocal-de-essing).

## 6. Occlusive /t k p/: burst e aspirazione

- **Dati acustici del burst.** Le note non contengono spettri né livelli dei burst di /t k p/; le durate tipiche dei
  burst di /t k/ non sono state recuperate perché il testo completo delle fonti non era accessibile (lacuna).
- **Aspirazione.** Nessun dato nelle note (lacuna).
- **Classificazione.** Occlusive sorde classificate correttamente al 92% usando aspetti dinamici; un modello
  addestrato sui maschi classifica circa il 94% delle occlusive femminili — [Forrest et al. 1988](https://pubmed.ncbi.nlm.nih.gov/3411039/).
  ROR, log RMS e zero-crossing rate separano occlusive (con le affricate) dalle fricative nel 96,8% dei token —
  [Weigelt et al. 1990](https://pubmed.ncbi.nlm.nih.gov/2373806/).
- **Valori di durata non verificati.** La nota DSP indica "burst 5–30 ms contro fricativa 60–200 ms" come valori da
  verificare con la ricerca fonetica; la nota fonetica suggerisce (inferenza) che un evento di rumore ad alta frequenza
  più breve di circa 30–40 ms sia più probabilmente un burst che una sibilante. Nessuno dei due intervalli è sostenuto da
  una misura nelle note.
- **Transienti e detector di onset.** L'HFC è particolarmente efficace sugli onset percussivi, i cui transienti
  somigliano a burst di rumore bianco — [Bello et al. 2005](https://www.cs.bu.edu/fac/snyder/cs583/Literature%20and%20Resources/bello_onset_tutorial.pdf);
  la nota DSP ne deduce (inferenza) che HFC e flux in banda alta rispondono sia alle sibilanti sia ai burst di /t k/.
  Nell'ipotesi HPSS/HPR delle note i burst finirebbero nella componente percussiva e le fricative sostenute nel residuo
  (ipotesi da validare) — [Driedger et al. 2014](https://audiolabs-erlangen.com/resources/2014-ISMIR-ExtHPSep/2014_DriedgerMuellerDisch_ExtensionsHPSeparation_ISMIR.pdf).
- **Indicazioni dei produttori.** FabFilter dichiara come scopo di Pro-DS la riduzione di "s" e "t" diventate eccessive
  dopo compressione o saturazione — [FF help index](https://www.fabfilter.com/help/pro-ds); il manuale SuprEsser avverte
  che un attack troppo lento non cattura i fronti duri delle T — [SuprEsser guide](https://www.hhb.co.uk/wp-content/uploads/user_manual_20141103153642_61688.pdf);
  iZotope avverte che tempi troppo veloci smussano i transienti e tolgono definizione HF al transiente iniziale —
  [RX 8 Help](https://s3.amazonaws.com/izotopedownloads/docs/rx8/en/de-ess/index.html); secondo il manuale TAP (snippet)
  t, d, k condividono la banda del detector con "shh" — [TAP docs](https://sources.debian.org/data/main/t/tap-plugins-doc/20140526-4/ladspa/deesser.html).

## 7. Respiri e rumore aspirato

- **Dati acustici.** Le note non contengono misure acustiche dei respiri (spettro, livello, durata): lacuna.
- **Cosa documentano i produttori.** E2Deesser ha una funzione Idle che mette in pausa il processing sotto una soglia
  calcolata dal livello d'ingresso; SOS osserva che così si evita anche di processare respiri e room tone — [Slate E2 docs](https://docs.slatedigital.com/E2Deesser/E2Deesser.html);
  [SOS 2016](https://www.soundonsound.com/reviews/eiosis-e2-de-esser-1216). Il modo Voice Over di E2Deesser è più reattivo
  e può scattare su rumore e respiri — [Slate E2 docs](https://docs.slatedigital.com/E2Deesser/E2Deesser.html).
- **Ripresa.** Il close-miking e la posizione sul piano della bocca esaltano le componenti di rumore (SOS 2009) —
  [SOS](https://www.soundonsound.com/techniques/techniques-vocal-de-essing).
- **(Inferenze delle note)** Un detector basato solo su "energia sopra 6–7 kHz" rischia falsi positivi su /f θ/ e sui
  respiri; il grado di sibilanza (AmpD_M-LMin) distingue il picco netto della sibilante dal rumore piatto di /f θ/ e dei
  respiri; né un detector a rapporto HF/banda piena (inferenza sul dbx 902) né un dynamic EQ a banda come TDR Nova
  distinguono la S da un respiro brillante; nel parlato sussurrato anche le vocali sono non sonore e rumorose, quindi un
  detector basato su energia HF o su assenza di periodicità scatterebbe di continuo (da verificare con un test dedicato).

## 8. Vocali e contesto vocalico

- **Riferimento di livello.** Nel corpus di Jongman l'ampiezza vocalica (76,3–76,7 dB nelle tabelle) è il riferimento
  dell'ampiezza normalizzata delle fricative — [Jongman et al. 1998](https://zenodo.org/records/3733338).
- **Effetto della vocale sulla fricativa.** Durata: davanti a /u/ 149 ms, /i/ 143, /o/ 138, /e/ 136, /ɑ/ 129, /æ/ 126 ms;
  nessun effetto principale della vocale sul picco spettrale medio delle fricative — [Jongman et al. 1998](https://zenodo.org/records/3733338).
  Negli adolescenti, però, il contesto labiale abbassa il picco di /s/ e l'effetto cresce verso la fine (anticipazione):
  ΔFreq 424–456 Hz contro 19–64 Hz; prima di /u/ il picco di /s/ è più basso che prima di vocali non arrotondate —
  [Koenig et al. 2013](https://pmc.ncbi.nlm.nih.gov/articles/PMC4457315/). Le due osservazioni vengono da misure e
  popolazioni diverse; le note non le confrontano.
- **Coincidenza con le formanti.** Il picco di /ʃ ʒ/ (circa 2,5–3 kHz nella letteratura citata) coincide spesso con F3
  della vocale seguente — [Jongman et al. 1998, pp. 196–197](https://zenodo.org/records/3733338).
- **Transizioni.** Le locus equation (transizioni fricativa-vocale) non separano sibilanti e non sibilanti — [Jongman et al. 2000, abstract](https://pubmed.ncbi.nlm.nih.gov/11008825/);
  vicino alle fricative sonore le transizioni di F1 sono più estese — [Stevens et al. 1992](https://pubmed.ncbi.nlm.nih.gov/1629490/).
- **Energia ad alta frequenza nella voce.** Lo spettro del parlato sopra 5 kHz è tipicamente 20–40 dB più basso della
  parte a bassa frequenza (Moore et al.); nel parlato normale l'HFE media (ottave di 8 e 16 kHz) era 47 dB SPL, 15 dB sotto
  il livello globale di 62 dB SPL — [Monson et al. 2014](https://pmc.ncbi.nlm.nih.gov/articles/PMC4059169/).
- **Canto.** Il canto ha più HFE del parlato a livello soft e normale, ma non forte; aumentando il livello cresce l'HFE
  assoluta ma cala quella relativa; i livelli di terzo d'ottava distinguono la classe delle fricative sorde —
  [Monson, Lotto & Story 2012](https://pubmed.ncbi.nlm.nih.gov/22978902/). Nel canto femminile c'è energia alta anche su
  /n/ (Ternström 2008); in un baritono ogni aumento di 6 dB della banda 6–8 kHz aumentava la "buzziness" percepita
  (Ternström & Howard 2004) — SECONDARIE via [Monson et al. 2014](https://pmc.ncbi.nlm.nih.gov/articles/PMC4059169/).
- **(Inferenze delle note)** Vocali e sonoranti corrispondono alla componente armonica (righe orizzontali nello
  spettrogramma); una vocale forte maschera in parte il contenuto 3–5 kHz, quindi riduzioni in quella zona durante le
  vocali sono meno udibili ma tolgono presenza, e il detector dovrebbe evitare interventi durante i segmenti armonici;
  soglie e range tarati sul parlato possono sovra-intervenire sulle voci cantate.

## 9. Differenze per sesso ed età

| Popolazione | Dato | Fonte |
|---|---|---|
| Adulti, tutte le fricative | Picco medio F 6809 Hz contro M 6066 Hz, F(1, 2498) = 55,06; durata F 139 ms contro M 135 ms; nessun effetto del sesso sull'ampiezza normalizzata | [Jongman et al. 1998](https://zenodo.org/records/3733338) |
| Donne adulte, /s/ | M1 e picchi più alti (Jongman et al. 2000; Maniwa et al. 2009; Schwartz 1968), M2 maggiore, L3 minore, L4 maggiore | SECONDARIA via [Koenig et al. 2013](https://pmc.ncbi.nlm.nih.gov/articles/PMC4457315/) |
| Adolescenti 10–15 anni, /s/ a metà, contesto non labiale | M1 F 7643 contro M 5985 Hz; Freq_M F 6320 contro M 4843 Hz; LevelD_M-H F -4,55 contro M +3,53 dB; /s/ delle ragazze 21 ms più brevi | [Koenig et al. 2013](https://pmc.ncbi.nlm.nih.gov/articles/PMC4457315/) |
| Bambini 2,5–3,5 anni | [s] M1 6976 Hz, F_M(3–7) 5640, F_M(3–8) 6403, F_M(3–9) 6769 Hz; [ʃ] M1 4913 Hz, F_M(3–7) 4256, F_M(3–9) 4558 Hz; circa il 5% dei token con "salto" del picco sopra 8 kHz | [Wong & Munson 2025](https://pmc.ncbi.nlm.nih.gov/articles/PMC12499953/) |
| Bambini 3–7 anni | M1 più alto per /ʃ/ e più basso per /s/ rispetto agli adulti: contrasto meno marcato (Nittrouer et al. 1989) | SECONDARIA via [Koenig et al. 2013](https://pmc.ncbi.nlm.nih.gov/articles/PMC4457315/) |
| Banda di ricerca del picco | Banda media 3–7 kHz per i maschi e 3–8 kHz per le femmine, 9 kHz sconsigliato (Shadle et al. 2023); nei bambini la banda 3–9 kHz predice meglio le valutazioni | SECONDARIA via [Wong & Munson 2025](https://pmc.ncbi.nlm.nih.gov/articles/PMC12499953/); [Wong & Munson 2025](https://pmc.ncbi.nlm.nih.gov/articles/PMC12499953/) |
| Percezione | /s/ ottimale con 4–5 kHz di banda per la voce maschile, solo con 9 kHz per quella femminile e infantile; bambini peggiori degli adulti a parità di banda | [Stelmachowicz et al. 2001](https://pubmed.ncbi.nlm.nih.gov/11681394/) |
| Energia ad alta frequenza | HFE femminile maggiore di quella maschile solo sopra 11 kHz | [Monson, Lotto & Story 2012](https://pubmed.ncbi.nlm.nih.gov/22978902/) |
| Robustezza tra sessi | Un modello di momenti addestrato sui maschi classifica circa il 94% delle occlusive femminili; il modello regge tra i sessi | [Forrest et al. 1988](https://pubmed.ncbi.nlm.nih.gov/3411039/) |

**Indicazioni di settore (non scientifiche, da confrontare con i dati sopra).** Apple (Logic): sibilanti femminili circa
5–8 kHz, maschili circa 3–6 kHz — [Apple](https://support.apple.com/en-in/102006); Wikipedia (snippet): 6–8 kHz per le voci
femminili — [Wikipedia](https://en.wikipedia.org/wiki/De-essing); SOS 2020: le voci femminili tendono ad avere S più acute —
[SOS](https://www.soundonsound.com/techniques/managing-sibilance); Waves R-DeEsser: sibilanza tipica 4–7 kHz —
[R-DeEsser User Guide](https://assets.wavescdn.com/pdf/plugins/renaissance-deesser.pdf); FabFilter: "s" normali intorno a
8–10 kHz — [FF Basic controls](https://www.fabfilter.com/help/pro-ds/using/basiccontrols). Le fonti di settore non
concordano tra loro.

**(Inferenza delle note)** La frequenza della sibilante varia di circa 1,5 kHz tra uomini e donne e ancora di più tra
adulti e bambini: un detector a frequenza fissa sbaglia su voci diverse; serve un detector adattivo che stimi F_M per
parlante e normalizzi la banda di intervento.

## 10. Indici percettivi

| Indice | Cosa dicono le fonti | Fonte |
|---|---|---|
| Spettro del rumore (posizione del picco) | Sintetici con picco tra 2 e 8 kHz: sotto 3 kHz → /ʃ/; circa 4,5–6,5 kHz → /s/; sopra 6,5 kHz → /f/ o /θ/, non distinguibili | Heinz & Stevens 1961, SECONDARIA via [Jongman et al. 1998, pp. 201–202](https://zenodo.org/records/3733338) |
| Intensità del rumore | Caratteristica primaria che distingue /s ʃ/ da /f θ/ (cross-splicing); conclusioni limitate da stimoli spettralmente incompatibili (Behrens & Blumstein 1988b) | McCasland 1979, SECONDARIA via [Jongman et al. 1998, p. 202](https://zenodo.org/records/3733338) |
| Primi 20 ms del rumore | Bastano per identificare con buona accuratezza il luogo nelle fricative naturali; la durata è un indice secondario del luogo e poco importante per la sonorità in posizione iniziale | Jongman 1989, SECONDARIA via [Jongman et al. 1998, p. 202](https://zenodo.org/records/3733338) |
| Intervallo senza vibrazione glottale | Deve superare circa 60 ms perché la fricativa intervocalica sia giudicata sorda | [Stevens et al. 1992](https://pubmed.ncbi.nlm.nih.gov/1629490/) |
| F_M contro M1 | F_M predice le valutazioni continue s–sh meglio di M1 (bambini, 33652 valutazioni) | [Wong & Munson 2025](https://pmc.ncbi.nlm.nih.gov/articles/PMC12499953/) |
| M2 (diffusione) | Nelle valutazioni continue s/θ, cioè nel lisping, conta soprattutto M2 | Schellinger et al. 2017, SECONDARIA via [Wong & Munson 2025](https://pmc.ncbi.nlm.nih.gov/articles/PMC12499953/) |
| Bande alte per /f/–/θ/ | Differenze significative solo nelle bande di terzo d'ottava a 8 e 10 kHz | Monson et al. 2012a, SECONDARIA via [Monson et al. 2014](https://pmc.ncbi.nlm.nih.gov/articles/PMC4059169/) |
| Sensibilità al livello in alta frequenza | Soglie di discriminazione mediane di 5–6 dB nell'ottava di 8 kHz (canto forte), minime di 1–5 dB nelle ottave di 8 e 16 kHz; sensibilità maggiore con parlato e canto continui | Monson et al. 2011, 2014, via [Monson et al. 2014](https://pmc.ncbi.nlm.nih.gov/articles/PMC4059169/) |
| Preferenza | Normoudenti (n = 4) preferivano per gradevolezza e chiarezza il parlato filtrato a 10 kHz rispetto a 7 kHz | Füllgrabe et al. 2010, SECONDARIA via [Monson et al. 2014](https://pmc.ncbi.nlm.nih.gov/articles/PMC4059169/) |
| Identità del parlante | Sesso identificato da fricative isolate di 1 s: /s/ 93%, /ʃ/ 90%, /f/ 74%, /θ/ 69%; la variazione di M1 di /s/ è socialmente significativa (genere percepito) | Schwartz 1968 via [Monson et al. 2014](https://pmc.ncbi.nlm.nih.gov/articles/PMC4059169/); [Wong & Munson 2025](https://pmc.ncbi.nlm.nih.gov/articles/PMC12499953/) |
| Stile di eloquio | Il parlato chiaro cambia durata della consonante, frequenza del picco e momenti spettrali, con grande variabilità tra parlanti | [Maniwa et al. 2009](https://pubmed.ncbi.nlm.nih.gov/19507978/) (abstract) |
| Canto | Ogni aumento di 6 dB della banda 6–8 kHz aumentava la "buzziness" percepita | Ternström & Howard 2004, SECONDARIA via [Monson et al. 2014](https://pmc.ncbi.nlm.nih.gov/articles/PMC4059169/) |

**(Inferenze delle note)** Un'attenuazione forte e larga della /s/ sposta il percetto verso [θ]/[f], perché riduce
l'indice primario sibilante/non sibilante (l'intensità del rumore, circa 7–8 dB sopra /f θ/) e appiattisce il picco:
deduzione dai dati, non da un test diretto su un de-esser. La sensibilità di 1–6 dB in banda 8 kHz implica che il
de-esser deve essere trasparente già a riduzioni di 2–3 dB: conviene una riduzione dinamica limitata al picco della
sibilante (banda stretta adattiva) invece di un taglio a scaffale largo. Il "fischio" di /s/ sulle vocali arrotondate
genera picchi stretti e molto alti (L4 alto) da trattare in modo specifico.
Lacuna dichiarata: nessuno studio peer-reviewed trovato che misuri direttamente l'effetto di un de-esser su chiarezza,
naturalezza o lisping percepiti, né sulla sibilanza percepita come fastidiosa nel canto.

## 11. Contributo all'intelligibilità

| Studio | Risultato | Fonte |
|---|---|---|
| Articulation Index (French & Steinberg 1947; Fletcher & Galt 1950) | Circa 95% di accuratezza con parlato passa-basso a 4 kHz; indice massimo con taglio a 7 kHz; base storica della banda telefonica 300–3400 Hz | SECONDARIA via [Monson et al. 2014](https://pmc.ncbi.nlm.nih.gov/articles/PMC4059169/) |
| Lippmann 1996 | Passa-basso 800 Hz + passa-alto da 3,15 a 10 kHz: consonanti identificate dal 92% (3,15 kHz) al 75% (8 kHz) e 53% (10 kHz); 44% con il solo passa-basso a 800 Hz | SECONDARIA via [Monson et al. 2014](https://pmc.ncbi.nlm.nih.gov/articles/PMC4059169/) |
| Apoux & Bacon 2004 | In rumore il peso maggiore va alla banda 3,5–10 kHz (21 consonanti CV, 22 VC); toglierla peggiora più che togliere una delle bande 0–1,12, 1,12–2,25 o 2,25–3,5 kHz | SECONDARIA via [Monson et al. 2014](https://pmc.ncbi.nlm.nih.gov/articles/PMC4059169/) |
| Stelmachowicz et al. 2001 | /s/ ottimale con 4–5 kHz di banda (voce maschile) contro 9 kHz (voce femminile e infantile) | [PubMed](https://pubmed.ncbi.nlm.nih.gov/11681394/) |
| Pittman 2008 | Con parole ricche di fricative filtrate a 4 kHz i bambini hanno avuto bisogno di tre volte più esposizioni che a 9 kHz | SECONDARIA via [Monson et al. 2014](https://pmc.ncbi.nlm.nih.gov/articles/PMC4059169/) |
| LeGendre et al. 2009 | Nel parlato disartrico la modulazione d'ampiezza dell'ottava di 8 kHz era la più predittiva dell'intelligibilità (ipotesi: aiuta a segmentare sillabe e parole) | SECONDARIA via [Monson et al. 2014](https://pmc.ncbi.nlm.nih.gov/articles/PMC4059169/) |
| Snow 1931 | Parlato integro e filtrato distinti al 60% (vicino al caso) a 8,5 kHz (maschi) e 10 kHz (femmine), all'80% a 7 e 9 kHz | SECONDARIA via [Monson et al. 2014](https://pmc.ncbi.nlm.nih.gov/articles/PMC4059169/) |
| Monson et al. 2014 (review) | L'energia sopra circa 5 kHz è stata trascurata per ragioni storiche e tecnologiche ma non è mai stata dimostrata percettivamente irrilevante; evidenze crescenti del suo ruolo, specie per bambini e ipoacusici | [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC4059169/) |

**(Inferenze delle note)** Le sibilanti portano intelligibilità soprattutto nel rumore e per le voci femminili e infantili
(energia utile fino a 9 kHz e oltre): un de-esser che taglia staticamente "la banda delle S" riduce informazione utile;
l'obiettivo coerente è ridurre solo l'eccesso (picchi di livello e di risonanza) preservando presenza e inviluppo della
banda 4–10 kHz. Poiché la modulazione d'ampiezza in banda 8 kHz aiuta la segmentazione, un rilascio lento che spiana
l'inviluppo alto tra le sillabe potrebbe nuocere all'intelligibilità più di un attenuatore veloce e selettivo.
Lacuna dichiarata: i pesi numerici della band-importance ANSI S3.5-1997 (SII) non sono stati estratti.

---

## 12. Rischi di confusione per un de-esser

Per ogni coppia: dove le classi si somigliano, cosa le separa secondo le note e con quale grado di supporto.
"Fatto" = dato misurato in una fonte citata; "inferenza" = deduzione delle note; "ipotesi" = da validare.

| Coppia a rischio | Dove si somigliano | Cosa le separa (secondo le note) | Supporto |
|---|---|---|---|
| Burst di /t k/ e attacco di /tʃ/ contro /s/ | Energia nella stessa regione 2–10 kHz (causa ipotizzata di P4 in `user_pain_points.md`); HFC e flux in banda alta rispondono a entrambi (inferenza della nota DSP su [Bello et al. 2005](https://www.cs.bu.edu/fac/snyder/cs583/Literature%20and%20Resources/bello_onset_tutorial.pdf)); t, d, k e "shh" condividono la banda del detector secondo il manuale TAP (snippet) | ROR (primo picco) con log RMS e zero crossing: 96,8% occlusive e affricate contro fricative ([Weigelt et al. 1990](https://pubmed.ncbi.nlm.nih.gov/2373806/)); rise time più brevi nelle affricate, senza una soglia universale in ms ([Howell & Rosen 1983](https://pubmed.ncbi.nlm.nih.gov/6841824/)); durata e forma dell'inviluppo (attacco ripido + decadimento contro plateau); componente percussiva contro residuo | Fatto su token segmentati per ROR e rise time; inferenza per durata e inviluppo (durate dei burst non verificate); ipotesi per la separazione percussivo/residuo |
| /f θ/ (e /v ð/) contro /s/ | Picco medio alto anche per /f θ/: 7678 e 7503 Hz contro 6882 Hz di /s z/ ([Jongman et al. 1998](https://zenodo.org/records/3733338)); un detector su "energia sopra 6–7 kHz" rischia falsi positivi | Ampiezza del rumore: -17/-18 dB contro -10 dB rispetto alla vocale ([Jongman et al. 1998](https://zenodo.org/records/3733338)); spettro piatto senza picco dominante (letteratura citata da Jongman); diffusione M2 ([Wong & Munson 2025](https://pmc.ncbi.nlm.nih.gov/articles/PMC12499953/)); flatness; grado di sibilanza AmpD_M-LMin | Fatto per ampiezza e M2; inferenza per l'uso di flatness e AmpD_M-LMin come discriminanti realtime |
| /ʃ ʒ/ contro vocali e formanti | Picco di /ʃ ʒ/ a 3712 Hz ([Jongman et al. 1998](https://zenodo.org/records/3733338)), circa 2,5–3 kHz spesso coincidente con F3 della vocale seguente (letteratura citata); ampiezza di /ʃ/ vicina a quella vocalica (-9,1 dB) | Natura del segnale: rumore contro struttura armonica (noisiness `E_N / E_T` e flatness come definiti da [Peeters et al. 2011](https://www.mcgill.ca/mpcl/files/mpcl/peeters_2011_jasa.pdf); componente armonica contro residuo) | Inferenza: un detector tarato in basso intacca formanti e brillantezza della vocale |
| /s/ contro /ʃ/ (due sibilanti da trattare su bande diverse) | Entrambe rumore forte con picco definito (-10 e -9,1 dB rispetto alla vocale) | Picco 6882 contro 3712 Hz ([Jongman et al. 1998](https://zenodo.org/records/3733338)); M1 e L3 già nei primi 20 ms, 98% con momenti Bark (Forrest et al. 1988 via [Koenig et al. 2013](https://pmc.ncbi.nlm.nih.gov/articles/PMC4457315/)); F_M ([Wong & Munson 2025](https://pmc.ncbi.nlm.nih.gov/articles/PMC12499953/)) | Fatto; nei bambini il contrasto è meno marcato (SECONDARIA); inferenza: una banda fissa tarata su /s/ non controlla /ʃ/ |
| /z ʒ/ contro segmenti sonori | In /z ʒ/ coesistono armoniche (f0 e prime armoniche sotto circa 500–600 Hz) e rumore ad alta frequenza | Sonorità decisa dall'eccitazione glottale ai confini del rumore, 93% ([Pirello et al. 1997](https://pubmed.ncbi.nlm.nih.gov/9193062/)); indice di sibilanza calcolato sopra circa 550 Hz (come Koenig et al.) o sopra 2–3 kHz, indipendente dalla sonorità | Fatto per la classificazione della sonorità; inferenza: un rilevatore che richieda assenza di periodicità mancherebbe /z/; una soglia fissa tarata su /s/ lascia /z/ quasi intatta (spesso desiderabile, da documentare) |
| Respiri, aria, rumore di fondo contro /s/ | Rumore ad alta frequenza; un detector a sola energia di banda non distingue la S da aria e respiro (causa ipotizzata di P2); il modo Voice Over di E2Deesser può scattare su rumore e respiri ([Slate E2 docs](https://docs.slatedigital.com/E2Deesser/E2Deesser.html)) | Grado di sibilanza (picco netto contro rumore piatto); M2 e flatness; gate o pausa del processing (E2Deesser Idle); nel silenzio i descrittori riflettono il rumore, quindi serve un gate assoluto e/o relativo | Inferenze; nessuna misura acustica dei respiri nelle note |
| /s/ fischiante contro /s/ normale | Componente stretta e alta: picco da circa 5,5 a 7,5 kHz in /pusu/ (Shadle & Scully 1995, SECONDARIA via [Monson et al. 2014](https://pmc.ncbi.nlm.nih.gov/articles/PMC4059169/)) | M2 più basso e L4 molto più alto in contesto u_u (Shadle & Mair 1996, SECONDARIA via [Koenig et al. 2013](https://pmc.ncbi.nlm.nih.gov/articles/PMC4457315/)); misura di tonalità o prominenza del picco | Fatto secondario per M2/L4; inferenza per la misura di tonalità; un detector a livello di banda la manca o deve abbassare tutta la banda (P7) |
| Piatti e hi-hat contro /s/ (bus, mix) | Sovrapposizione spettrale, nessuna informazione sulla sorgente (P13) | M/S, consapevolezza della sorgente, separazione armonico/percussivo | Inferenza; nessun dato acustico nelle note |
| Voce cantata contro parlato | Il canto ha più HFE del parlato a livello soft e normale ([Monson, Lotto & Story 2012](https://pubmed.ncbi.nlm.nih.gov/22978902/)); energia alta anche su /n/ nel canto femminile (Ternström 2008, SECONDARIA) | — | Inferenza: soglie e range tarati sul parlato possono sovra-intervenire sul canto |
| Sussurro | Anche le vocali sono non sonore e rumorose | Forma spettrale, contrasto con il contesto | Inferenza da verificare con un test dedicato |
| Parlanti diversi e coarticolazione | Il picco di /s/ cambia di circa 1,5 kHz tra uomini e donne (inferenza sui dati di [Koenig et al. 2013](https://pmc.ncbi.nlm.nih.gov/articles/PMC4457315/)) e scende di 0,4–0,5 kHz verso la fine in contesto labiale (fatto) | Stima adattiva di F_M per parlante, mediata su più finestre | Inferenza: un detector a frequenza fissa sbaglia su voci diverse |

---

## 13. Implicazioni per il rilevatore

Queste implicazioni sono ipotesi di progetto tratte dalle note: nessuna è stata ancora misurata su ZYGOTE DEESS.

### 13.1 Descrittori sostenuti dalle note

| Descrittore | Cosa aiuta a separare | Supporto nelle note |
|---|---|---|
| Ampiezza del rumore relativa al livello della vocale | Sibilanti (circa -10/-9 dB) contro /f θ/ (circa -17/-18 dB) | Fatto ([Jongman et al. 1998](https://zenodo.org/records/3733338)); inferenza: la regola "rumore forte + picco definito" è più robusta della sola frequenza |
| Picco nella banda media F_M, con banda adattata al sesso (3–7, 3–8, 3–9 kHz) | Luogo di articolazione, /s/ contro /ʃ/, adattamento al parlante | Fatti ([Wong & Munson 2025](https://pmc.ncbi.nlm.nih.gov/articles/PMC12499953/); Shadle et al. 2023 via Wong & Munson); inferenza: stimare F_M per parlante mediando più finestre |
| M1 e L3 | /s/ contro /ʃ/ già nei primi 20 ms (98% con momenti Bark) | Fatto (Forrest et al. 1988 via [Koenig et al. 2013](https://pmc.ncbi.nlm.nih.gov/articles/PMC4457315/)) |
| M2 (diffusione) e flatness | Sibilanti contro /f θ/ e respiri; sorveglianza del lisping (continuum s/θ) | Fatto per M2 ([Wong & Munson 2025](https://pmc.ncbi.nlm.nih.gov/articles/PMC12499953/)); definizione della flatness da [Peeters et al. 2011](https://www.mcgill.ca/mpcl/files/mpcl/peeters_2011_jasa.pdf), uso come discriminante = inferenza |
| Grado di sibilanza AmpD_M-LMin | Picco netto della sibilante contro rumore piatto di /f θ/ e respiri | Valori misurati ([Koenig et al. 2013](https://pmc.ncbi.nlm.nih.gov/articles/PMC4457315/)); uso realtime = inferenza |
| LevelD_M-H (3–7 contro 7–11 kHz) | Bilancio delle bande con segno diverso tra femmine e maschi | Fatto ([Koenig et al. 2013](https://pmc.ncbi.nlm.nih.gov/articles/PMC4457315/)); con [Stelmachowicz et al. 2001](https://pubmed.ncbi.nlm.nih.gov/11681394/) sostiene l'inferenza che per le voci femminili l'energia utile arrivi fino a 9 kHz e oltre |
| ROR, log RMS, zero-crossing rate | Burst e attacchi di affricata contro fricative | Fatto su token segmentati, 96,8% ([Weigelt et al. 1990](https://pubmed.ncbi.nlm.nih.gov/2373806/)); inferenza: indice semplice e realtime |
| Eccitazione glottale ai confini del rumore | Sonorità (/z/ contro /s/) | Fatto, 93% ([Pirello et al. 1997](https://pubmed.ncbi.nlm.nih.gov/9193062/)) |
| L4 e prominenza del picco | /s/ fischiante | Fatto secondario (Shadle & Mair 1996 via Koenig et al. 2013); uso = inferenza |
| Rapporto rumore/armonico (`noisiness = E_N / E_T`) | Rumore di frizione contro vocale | Definizione da [Peeters et al. 2011](https://www.mcgill.ca/mpcl/files/mpcl/peeters_2011_jasa.pdf); uso = inferenza |

### 13.2 Indizi temporali

- **Onset informativo.** Il luogo è identificabile dai primi 20 ms (Jongman 1989 via [Jongman et al. 1998](https://zenodo.org/records/3733338))
  e /s/–/ʃ/ si separano nei primi 20 ms (Forrest et al. via [Koenig et al. 2013](https://pmc.ncbi.nlm.nih.gov/articles/PMC4457315/)).
  (Inferenza delle note) Un attacco del detector troppo lento lascia passare i primi 20–30 ms; uno troppo veloce senza
  lookahead taglia l'onset che porta già l'informazione del luogo.
- **Inviluppo.** Il grado di sibilanza sale di 5–15 dB verso il centro e ricade al rilascio ([Koenig et al. 2013](https://pmc.ncbi.nlm.nih.gov/articles/PMC4457315/)).
  (Inferenza delle note) Inviluppo tipico = rampa di qualche decina di ms, plateau più sibilante al centro, rilascio verso
  la vocale; un lookahead di circa 5–20 ms e un rilascio agganciato al ritorno della periodicità vocalica sono coerenti
  con questi dati (deduzione, non misurata).
- **Durata come vincolo.** Sibilanti circa 148–150 ms, /f θ/ circa 123–126 ms, sorde 171 ms contro sonore 102 ms
  ([Jongman et al. 1998](https://zenodo.org/records/3733338)); (inferenza) un evento di rumore ad alta frequenza molto
  breve, sotto circa 30–40 ms, è più probabilmente un burst che una sibilante; le durate dei burst non sono verificate.
- **Soglie relative.** I rise time assoluti dipendono dal materiale ([Howell & Rosen 1983](https://pubmed.ncbi.nlm.nih.gov/6841824/)):
  (inferenza) le soglie vanno relative al contesto, per esempio normalizzate sul livello medio del parlante e sul tempo.
- **Sonorità.** Oltre circa 60 ms senza vibrazione glottale la fricativa intervocalica è percepita sorda ([Stevens et al. 1992](https://pubmed.ncbi.nlm.nih.gov/1629490/));
  la sonorità della consonante precedente influenza solo le prime decine di ms ([Pirello et al. 1997](https://pubmed.ncbi.nlm.nih.gov/9193062/)).

### 13.3 Stima e normalizzazione

- Medie su più finestre o stimatori multitaper, perché una singola FFT sul rumore di frizione è molto rumorosa —
  [Koenig et al. 2013](https://pmc.ncbi.nlm.nih.gov/articles/PMC4457315/); [Reidy 2015](https://pubmed.ncbi.nlm.nih.gov/25920873/).
  Fissare e documentare la rappresentazione spettrale, che cambia i valori assoluti (inferenza della nota DSP).
- Campionare a 16 kHz o meno perde informazione sulla /s/ (Strevens 1960 via [Koenig et al. 2013](https://pmc.ncbi.nlm.nih.gov/articles/PMC4457315/));
  la nota DSP propone (inferenza) di analizzare il detector su segnale decimato a 48 kHz e applicare i guadagni alla
  frequenza nativa, il che conserva quella banda.
- Nel silenzio i descrittori riflettono il rumore di fondo: la Timbre Toolbox usa solo i campioni sopra il 15% del
  massimo per il centroide temporale ([Peeters et al. 2011](https://www.mcgill.ca/mpcl/files/mpcl/peeters_2011_jasa.pdf));
  la nota DSP ne deduce la necessità di un gate assoluto e/o relativo.

### 13.4 Limiti di validità

- Le accuratezze riportate (98%, 96,8%, 93%, 91%, 87%) sono su compiti chiusi con fonemi già segmentati; in un plugin
  realtime frame per frame su voce mixata saranno inferiori e vanno misurate su un corpus etichettato (per esempio TIMIT
  per il parlato e corpus cantati per il canto) — inferenza delle note.
- I dati vengono da parlato letto o connesso di adulti americani, adolescenti e bambini; nessuno dei dataset citati è
  voce cantata, e il canto ha un profilo HFE diverso dal parlato.
- Nelle note non compaiono dati acustici su parlanti italiani: i corpus citati sono in inglese, con un solo riferimento
  al giapponese (ruolo di F2 onset) e un lavoro sul russo individuato ma non letto.

---

## 14. Lacune

- Tabelle del JASA 2000 di Jongman et al. (momenti per finestra, ampiezza relativa, F2 onset, accuratezze
  dell'analisi discriminante) non lette; testi completi di Shadle (2023) e di Maniwa et al. (2009) non consultati.
- Valori adulti per sesso con F_M non disponibili (solo il picco medio di tutte le fricative, F 6809 contro M 6066 Hz).
- Nessun dato quantitativo sulla forma dell'inviluppo (tempi di salita e discesa in ms) di /s/ nel parlato connesso.
- Nessun valore del rapporto armoniche/rumore (HNR) in /z/ di parlato o canto.
- Valori in ms dei rise time (Howell & Rosen 1983; Gerstman 1957) e durate tipiche dei burst di /t k/ non recuperati;
  nessun dato su aspirazione, spettro dei burst, respiri e /dʒ/.
- Nessuno studio peer-reviewed sugli effetti percettivi di un de-esser (chiarezza, naturalezza, lisping) né sulla
  sibilanza percepita come fastidiosa nel canto.
- Pesi numerici della band-importance ANSI S3.5-1997 (SII) non estratti; classificatori moderni (reti neurali, MFCC)
  non cercati.
