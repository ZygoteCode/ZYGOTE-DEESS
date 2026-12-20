# ZYGOTE DEESS — Letteratura scientifica e tecnica

Documento di ricerca. Raccoglie, una scheda per fonte, i lavori citati nelle note di ricerca del 20 dicembre 2026 in
`research_notes/Sibilanti concorrenti scienza e fonici/` (`fricative_acoustics_perception.md`, `dsp_methods.md`;
per alcune fonti di settore `user_pain_points.md`). Nessun fatto, numero o riferimento è stato aggiunto: dati, formule e
link vengono dalle note. Titoli, formule e nomi restano in originale; il resto è parafrasato in italiano.

## Livello di accesso (da leggere prima delle schede)

Ogni scheda dichiara come la fonte è stata consultata, secondo quanto scrivono le note:

- **TESTO COMPLETO**: le note dichiarano la lettura del testo integrale (per esempio "PMC full text" o "scansione letta
  pagina per pagina").
- **TESTO CONSULTATO**: le note riportano dettagli interni (tabelle, equazioni, parametri) ma non dichiarano
  esplicitamente una lettura integrale.
- **ABSTRACT**: solo abstract (PubMed, arXiv o simili).
- **SECONDARIA**: fonte nota solo attraverso un'altra fonte, che è indicata; i dati vanno verificati sull'originale.
- **SNIPPET**: visto solo come estratto di un motore di ricerca.
- **NON LETTO**: individuato ma non consultato.
- **[NON VERIFICATO]**: dettaglio che le note stesse marcano come non confermato su fonte primaria.

Le voci "Applicazioni a ZYGOTE DEESS" riportano le inferenze delle note, sempre etichettate come tali: sono ipotesi di
progetto da validare, non risultati.

## Indice

- A. Acustica delle fricative
- B. Percezione e intelligibilità
- C. Classificazione automatica e descrittori spettrali
- D. Separazione armonico/rumore e maschere tempo-frequenza
- E. STFT, banchi di filtri e multirisoluzione
- F. Rilevamento di onset e transienti
- G. Psicoacustica
- H. Dinamica, split-band e fase
- I. Metriche oggettive
- J. Open source e brevetti
- K. Riepilogo per livello di accesso

---

## A. Acustica delle fricative

Legenda: M1 = centroide (media spettrale), M2 = varianza (o deviazione), M3/L3 = skewness, M4/L4 = kurtosis;
"sibilanti" = /s z ʃ ʒ/ (più le affricate /tʃ dʒ/), "non sibilanti" = /f v θ ð/.

### A1. Jongman, Wayland & Wong (1998) — working paper con le misure statiche

- **Titolo:** Acoustic Characteristics of English Fricatives: I. Static Cues
- **Autori, anno:** A. Jongman, R. Wayland, S. Wong — 1998
- **DOI / URL:** 10.5281/zenodo.3733338 (CC BY-NC-ND 4.0) — [Zenodo](https://zenodo.org/records/3733338). La serie non è
  nominata nella pagina Zenodo; il nome file "wpcpl12" suggerisce Working Papers of the Cornell Phonetics Laboratory
  vol. 12; pp. 195–205 secondo la scansione.
- **Accesso:** TESTO COMPLETO (scansione letta pagina per pagina). È la versione preliminare, con le sole misure
  statiche, dello stesso corpus pubblicato nel JASA 2000 (scheda A2).
- **Problema:** caratterizzare le fricative inglesi con indici statici (picco spettrale, durata, ampiezza normalizzata).
- **Metodologia:** 20 parlanti americani (10 F, 10 M), studenti Cornell; /f v θ ð s z ʃ ʒ/ iniziali in sillabe CVC
  (C finale sempre /p/) con 6 vocali /i e æ ɑ o u/, frase cornice "Say ___ again", 3 ripetizioni = 144 token per
  parlante. Microfono Electro-Voice RE20 a 15 cm e 45 gradi dall'angolo della bocca, tono di calibrazione registrato;
  22 kHz, 16 bit; analisi in Waves+/ESPS. Onset = prima energia ad alta frequenza nello spettrogramma e/o rapido aumento
  degli zero crossing; offset delle sorde = minimo di intensità prima della periodicità vocalica; offset delle sonore =
  zero crossing del periodo che precede il primo periodo con forma d'onda cambiata — [Jongman et al. 1998, pp. 197–198](https://zenodo.org/records/3733338).
- **Formulazione:** picco spettrale = massimo dello spettro FFT con finestra Hamming da 40 ms al centro del rumore,
  pre-enfasi 98% (LPC a 24 poli solo come controllo); ampiezza = RMS in dB su tutto il rumore; ampiezza normalizzata =
  ampiezza della fricativa − ampiezza della vocale, con la vocale misurata come RMS su 3 periodi consecutivi nel punto di
  massima ampiezza — [Jongman et al. 1998, p. 199](https://zenodo.org/records/3733338).
- **Risultati** (medie su vocali, sonorità e sesso; Tabelle 1–3, pp. 199–201):

| Luogo | Picco spettrale (Hz) | Durata frizione (ms) | Ampiezza rumore (dB) | Ampiezza vocale (dB) | Differenza (dB) |
|---|---|---|---|---|---|
| labiodentali /f v/ | 7678 | 123 | 59,4 | 76,4 | -17 |
| interdentali /θ ð/ | 7503 | 126 | 58,7 | 76,7 | -18 |
| alveolari /s z/ | 6882 | 148 | 66,3 | 76,3 | -10 |
| palato-alveolari /ʃ ʒ/ | 3712 | 150 | 67,3 | 76,4 | -9,1 |

  - Picco: effetto del luogo F(3, 2498) = 327,69, p < 0,0001; /ʃ ʒ/ diverso da tutti, /s z/ diverso da /f v/ e /θ ð/;
    /f v/ e /θ ð/ non diversi (p > 0,208). Sesso: F 6809 Hz contro M 6066 Hz, F(1, 2498) = 55,06; nessun effetto di
    sonorità o vocale sul picco — [p. 199](https://zenodo.org/records/3733338).
  - Durata: sorde 171 ms contro sonore 102 ms, F(1, 3094) = 2478,0; F 139 ms contro M 135 ms; effetto della vocale:
    /u/ 149 ms, /i/ 143, /o/ 138, /e/ 136, /ɑ/ 129, /æ/ 126 ms — [p. 200](https://zenodo.org/records/3733338).
  - Ampiezza normalizzata: tutti e quattro i luoghi diversi, F(3, 3094) = 1489,51; sonore -15,9 dB contro sorde
    -11,1 dB rispetto alla vocale; nessun effetto del sesso — [pp. 200–201](https://zenodo.org/records/3733338).
  - Gli autori ritengono la durata un indice secondario del luogo: l'identificazione del luogo è già abbastanza accurata
    dai primi 20 ms di fricative naturali (Jongman 1989) — [p. 202](https://zenodo.org/records/3733338).
- **Limiti (dalle note):** nel working paper l'F del luogo per la durata è stampato identico a quello del picco
  (327,69), probabile refuso dell'originale; momenti spettrali, ampiezza relativa, F2 onset e locus equation non sono in
  questa versione; dove il JASA finale differisce, le note non hanno potuto verificarlo.
- **Applicazioni a ZYGOTE DEESS (inferenze delle note):** la regola "sibilante = rumore forte (circa -10 dB rispetto
  alla vocale) + picco spettrale definito" è più robusta della sola frequenza, perché /f θ/ hanno picchi alti
  (7,5–7,7 kHz) ma energia 7–8 dB più bassa e spettro piatto; un detector basato solo su "energia sopra 6–7 kHz" rischia
  falsi positivi su /f θ/ e sui respiri. Il picco di /ʃ/ (circa 3,7 kHz) cade nella banda di presenza vocale. La
  differenza sorda/sonora (-11,1 contro -15,9 dB) suggerisce soglie relative diverse per /s/ e /z/.

### A2. Jongman, Wayland & Wong (2000) — articolo JASA

- **Titolo:** Acoustic characteristics of English fricatives
- **Autori, anno:** A. Jongman, R. Wayland, S. Wong — 2000
- **DOI / URL:** J. Acoust. Soc. Am. 108(3 Pt 1):1252–1263, DOI 10.1121/1.1288413, PMID 11008825 —
  [PubMed](https://pubmed.ncbi.nlm.nih.gov/11008825/); [DOI](https://doi.org/10.1121/1.1288413); copia citata anche su
  [KU ScholarWorks](https://kuscholarworks.ku.edu/entities/publication/15c12015-5a45-4520-bdc5-784782e34b2a).
- **Accesso:** ABSTRACT (il PDF su CORE e KU ScholarWorks era bloccato, HTTP 403).
- **Problema:** nessuna singola metrica classificava con alta accuratezza il luogo di articolazione delle fricative.
- **Metodologia:** 20 parlanti (10 F, 10 M) × 8 fricative × 6 vocali × 3 ripetizioni (2880 token); indici statici
  (picco, momenti, durata del rumore, ampiezza normalizzata, F2 onset) e dinamici (ampiezza relativa, locus equation);
  analisi discriminante — [PubMed](https://pubmed.ncbi.nlm.nih.gov/11008825/).
- **Risultati:** tutte le misure tranne le locus equation separano sibilanti da non sibilanti; picco spettrale, momenti
  spettrali, ampiezza normalizzata e relativa separano tutti e quattro i luoghi nonostante la variazione di parlante,
  vocale e sonorità — [PubMed](https://pubmed.ncbi.nlm.nih.gov/11008825/). Percentuali dell'analisi discriminante: non
  verificate.
- **Limiti:** tabelle (momenti M1–M4 per finestra, ampiezza relativa, F2 onset, accuratezze) non lette; i valori di
  momenti attribuiti a questo lavoro vanno verificati sul testo prima di citarli.
- **Applicazioni:** l'abstract stesso indica che nessuna singola metrica basta a classificare i quattro luoghi; le note
  ne traggono (inferenza) che un detector dovrebbe combinare più feature economiche (vedi sezione C).

### A3. Forrest, Weismer, Milenkovic & Dougall (1988)

- **Titolo:** Statistical analysis of word-initial voiceless obstruents: preliminary data
- **Autori, anno:** Forrest, Weismer, Milenkovic, Dougall (le note riportano solo i cognomi) — 1988
- **DOI / URL:** J. Acoust. Soc. Am. 84(1):115–123, DOI 10.1121/1.396977, PMID 3411039 — [PubMed](https://pubmed.ncbi.nlm.nih.gov/3411039/);
  [DOI](https://doi.org/10.1121/1.396977).
- **Accesso:** ABSTRACT + SECONDARIA (sintesi in Koenig et al. 2013, scheda A5).
- **Problema:** caratterizzare le ostruenti sorde iniziali con statistiche dello spettro.
- **Metodologia:** parole monosillabiche con ostruente sorda iniziale, 6 ripetizioni nella frase "I can say ___ again",
  10 parlanti; FFT con finestra Hamming da 20 ms ogni 10 ms dall'onset al terzo ciclo della vocale; ogni FFT trattata
  come distribuzione di probabilità da cui si calcolano media, varianza, skewness, kurtosis, su spettri lineari e in
  Bark; analisi discriminante — [PubMed](https://pubmed.ncbi.nlm.nih.gov/3411039/).
- **Formulazione** (come descritta da Koenig et al. 2013): spettro normalizzato in modo che le ampiezze sommino a 1;
  M1 = media; momenti 2–4 centrati (si sottrae M1); M3 e M4 normalizzati da M2 per ottenere i coefficienti di skewness
  (L3) e kurtosis (L4) — [Koenig et al. 2013, PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC4457315/).
- **Risultati:** occlusive sorde 92% corrette con aspetti dinamici; un modello addestrato sui maschi classifica circa il
  94% delle occlusive femminili; fricative sorde a quattro luoghi non oltre l'80%; sole sibilanti sorde 98% con momenti
  da spettri Bark; il modello regge tra i sessi — [PubMed](https://pubmed.ncbi.nlm.nih.gov/3411039/). /s/ e /ʃ/
  discriminate già nei primi 20 ms del rumore (83% con momenti lineari, 98% Bark), con L3 come predittore principale —
  [Koenig et al. 2013 (sintesi)](https://pmc.ncbi.nlm.nih.gov/articles/PMC4457315/).
- **Limiti:** corpus piccolo (10 parlanti, 14 parole, 6 ripetizioni); nessuna media spettrale; /f/ e /θ/ non distinti —
  [Koenig et al. 2013](https://pmc.ncbi.nlm.nih.gov/articles/PMC4457315/); [sintesi dell'abstract di Shadle 2023, McGill](https://mcling.blogs.mcgill.ca/p-group-2-12-massimo-lipari/).
- **Applicazioni (inferenza delle note):** M1/L3 separano bene /s/ da /ʃ/ anche su finestre brevi; per le quattro classi
  i soli momenti non bastano.

### A4. Shadle (2023)

- **Titolo:** Alternatives to moments for characterizing fricatives: Reconsidering Forrest et al. (1988)
- **Autori, anno:** Shadle (coautori non verificati: le fonti trovate nominano solo Shadle) — 2023
- **DOI / URL:** J. Acoust. Soc. Am. 153:1412–1426 (DOI non riportato nelle note); citato in [Wong & Munson 2025](https://pmc.ncbi.nlm.nih.gov/articles/PMC12499953/).
- **Accesso:** SECONDARIA (testo completo non consultato; sintesi dell'abstract su un blog McGill e citazioni in Wong &
  Munson 2025).
- **Problema:** limiti dei momenti spettrali come descrittori delle fricative.
- **Risultati riportati:** critiche ai momenti: assenza di media spettrale, necessità di normalizzare l'ampiezza,
  correlazione tra coppie di momenti; i momenti descrivono solo scostamenti dalla forma gaussiana e non consentono
  inferenze dirette sulle variabili articolatorie — [sintesi dell'abstract, McGill](https://mcling.blogs.mcgill.ca/p-group-2-12-massimo-lipari/).
  Alternativa: picco nella banda media F_M come misura della risonanza della cavità anteriore (luogo di articolazione);
  Shadle et al. (2023) definiscono la banda media 3–7 kHz per i maschi e 3–8 kHz per le femmine e sconsigliano 9 kHz,
  perché il picco massimo in quella banda spesso non è la risonanza più bassa della cavità anteriore — [Wong & Munson 2025](https://pmc.ncbi.nlm.nih.gov/articles/PMC12499953/).
- **Limiti:** dati non verificati sul testo originale.
- **Applicazioni (inferenza delle note):** F_M come descrittore più fedele all'articolazione di M1; banda di ricerca del
  picco dipendente dal sesso.

### A5. Koenig, Shadle, Preston & Mooshammer (2013)

- **Titolo:** Toward improved spectral measures of /s/: results from adolescents
- **Autori, anno:** Koenig, Shadle, Preston, Mooshammer (le note riportano solo i cognomi) — 2013
- **DOI / URL:** J. Speech Lang. Hear. Res. 56(4):1175–1189, DOI 10.1044/1092-4388(2012/12-0038), PMID 23785194 —
  [PMC full text](https://pmc.ncbi.nlm.nih.gov/articles/PMC4457315/).
- **Accesso:** TESTO COMPLETO (PMC).
- **Problema:** misure spettrali di /s/ più fedeli all'articolazione rispetto ai momenti.
- **Metodologia:** 12 adolescenti di 10–15 anni (6 F, 6 M), 620 /s/ da parole e parlato connesso; campionamento 22 kHz;
  finestre da 25 ms a inizio, centro e fine della /s/ (b, m, e); spettri multitaper (8 taper); nessuna pre-enfasi;
  esclusione sotto 550 Hz (rumore e armoniche della sonorità; circa il 10% dei token con sonorità che persiste 30 ms o
  più nella fricativa).
- **Formulazione** (Tabella 1): banda bassa 550–3000 Hz, media 3000–7000 Hz, alta 7000–11025 Hz; Freq_M = frequenza del
  picco di ampiezza nella banda media; AmpD_M-LMin = picco medio meno minimo in banda bassa ("grado di sibilanza");
  LevelD_M-H = livello della banda media meno livello della banda alta; `ΔFreq = (Freq_M(b) + Freq_M(m))/2 − Freq_M(e)`.
- **Risultati:**
  - Momenti a metà /s/, contesto non labiale: M1 F 7643 Hz, M 5985 Hz; M2 (deviazione, Hz) F 1492, M 1675; L3 F -0,836,
    M 0,342; L4 F 2,181, M 0,445. Contesto labiale: M1 F 7306, M 5605 Hz. Inizio e fine hanno M1 più bassi (per esempio
    F non labiale: 6260 b, 6507 e) — Tabella 2.
  - Freq_M (b/m/e): F non labiale 5727/6320/5953 Hz; M non labiale 4593/4843/4672 Hz; F labiale 5176/5742/5030 Hz;
    M labiale 4118/4401/3857 Hz. ΔFreq circa 19–64 Hz in contesto non labiale contro 424–456 Hz in contesto labiale —
    Tabella 4.
  - AmpD_M-LMin: circa 21–23 dB all'inizio, 27–30 dB a metà, 21–24 dB alla fine (aumento di circa 6–10 dB verso il
    centro); negli adulti 28–45 dB a metà con aumento di 5–15 dB (Shadle 2012; Jesus & Shadle 2002); per le sibilanti
    adulte 20–45 dB (Shadle 1985).
  - LevelD_M-H a metà: femmine negative (-4,55 dB, non labiale), cioè più energia sopra 7 kHz che in 3–7 kHz; maschi
    positive (+3,53 dB) — Tabella 4. Le ragazze avevano /s/ in media 21 ms più brevi dei ragazzi.
  - Evoluzione interna: all'onset c'è già abbastanza rumore per eccitare il picco principale e creare l'antirisonanza in
    bassa frequenza; verso il centro calano l'energia bassa e cresce quella media (AmpD_M-LMin sale); al rilascio si torna
    a condizioni simili all'onset. LevelD_M-H è minimo al centro: lo spettro si "alza" a metà sibilante.
  - Coarticolazione: in contesto labiale il picco medio scende e l'effetto cresce verso la fine (anticipazione); prima
    di /u/ il picco di /s/ è più basso che prima di vocali non arrotondate.
  - Contesto dalla letteratura citata: negli adulti /s/ ha i picchi più bassi tra 3,5 e 5 kHz e gran parte dell'energia
    sopra 4 kHz (Behrens & Blumstein 1988 e altri); Strevens (1960) notò energia considerevole sopra 8 kHz in alcuni
    parlanti, per cui campionare a 16 kHz o meno perde informazione; nelle donne adulte M1 e picchi di /s/ sono più alti
    (Jongman et al. 2000; Maniwa et al. 2009; Schwartz 1968), con M2 maggiore, L3 minore, L4 maggiore; nei bambini di
    3–7 anni M1 è più alto per /ʃ/ e più basso per /s/ rispetto agli adulti, quindi il contrasto è meno marcato
    (Nittrouer et al. 1989); con l'aumento della velocità dell'aria nella costrizione il rumore cresce soprattutto sopra
    circa 3 kHz (Jesus & Shadle 2002; Shadle 1985, 2012; Shadle & Mair 1996); Shadle & Mair (1996) osservarono M2 più
    basso e L4 molto più alto a metà /s/ in contesto u_u, coerente con una /s/ "fischiante".
  - Stima spettrale: una singola FFT è temporalmente precisa ma con grande errore per la natura casuale del rumore di
    frizione; medie su più DFT o multitaper riducono la varianza.
  - Tutti i dati di questa scheda: [Koenig et al. 2013, PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC4457315/).
- **Limiti:** adolescenti, non adulti né cantanti; i valori adulti citati sono di seconda mano.
- **Applicazioni (inferenze delle note):** la frequenza della sibilante varia di circa 1,5 kHz tra uomini e donne e
  ancora di più tra adulti e bambini, quindi serve un detector adattivo che stimi F_M per parlante (picco nella banda
  3–8/9 kHz mediato su più finestre) e normalizzi la banda di intervento; AmpD_M-LMin è un indice di sibilanza economico
  e calcolabile in realtime che distingue il picco netto della sibilante dal rumore piatto di /f θ/ e dei respiri;
  usare medie su più finestre o stimatori multitaper.

### A6. Wong & Munson (2025)

- **Titolo:** Beyond spectral moments: Validating alternative measures of sibilant fricatives using listener ratings of
  children's speech
- **Autori, anno:** Wong, Munson — 2025
- **DOI / URL:** DOI 10.1121/10.0039497, PMID 41032108 — [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC12499953/). Rivista
  ASA/AIP in formato lettera breve; sede esatta (JASA o JASA Express Letters) non verificata.
- **Accesso:** TESTO CONSULTATO (PMC; le note citano la Tabella 2).
- **Problema:** quale misura acustica predice meglio la percezione s–sh nel parlato infantile.
- **Metodologia:** 63 bambini di 2,5–3,5 anni, 1193 token di /s/ e /ʃ/, 76 ascoltatori adulti, 33652 valutazioni su
  scala analogica visiva (VAS) s–sh; spettri medi su 6 finestre da 15 ms nell'80% centrale, passa-alto a 300 Hz, nessuna
  pre-enfasi.
- **Risultati:** medie [s] M1 6976 Hz, F_M(3–7) 5640, F_M(3–8) 6403, F_M(3–9) 6769 Hz; [ʃ] M1 4913 Hz, F_M(3–7) 4256,
  F_M(3–9) 4558 Hz; produzioni intermedie nel mezzo (Tabella 2). F_M predice le valutazioni meglio di M1 (AIC più basso),
  con la banda 3–9 kHz migliore; circa il 5% dei token mostra un "salto" sospetto del picco sopra 8 kHz. M1 è meno
  informativo per giudicare /s/ perché /s/ confina sia con /ʃ/ (differenza in M1) sia con /θ/ (differenza in M2,
  diffusione dello spettro). Nelle valutazioni continue s/θ (lisping) conta soprattutto M2 (Schellinger et al. 2017,
  citato). La variazione di M1 di /s/ è socialmente significativa (genere percepito). In inglese F2 onset non è
  necessario per distinguere /s/ da /ʃ/ (Li 2012, citato), mentre lo è in giapponese — tutti da [Wong & Munson 2025](https://pmc.ncbi.nlm.nih.gov/articles/PMC12499953/).
- **Limiti:** bambini piccoli; nota di divergenza con Shadle et al. (2023), che sconsigliano la banda fino a 9 kHz
  (scheda A4).
- **Applicazioni (inferenze delle note):** stimare F_M per parlante; usare M2 (diffusione) per separare /s/ da /θ/ e per
  sorvegliare il rischio di lisping.

### A7. Reidy (2015)

- **Titolo:** A comparison of spectral estimation methods for the analysis of sibilant fricatives
- **Autori, anno:** Reidy — 2015
- **DOI / URL:** J. Acoust. Soc. Am. 137(4), DOI 10.1121/1.4915064, PMID 25920873 — [PubMed](https://pubmed.ncbi.nlm.nih.gov/25920873/).
- **Accesso:** ABSTRACT.
- **Risultati:** il metodo di stima (pre-enfasi, stimatore a bassa varianza come il multitaper) cambia i valori di
  centroide e di "grado di sibilanza", ma nessuno dei quattro contrasti linguistici testati.
- **Applicazioni (inferenze delle note):** usare medie su più finestre o stimatori multitaper, perché le stime su una
  sola FFT sono rumorose; fissare una sola rappresentazione spettrale e documentarla (vedi sezione C).

### A8. Stevens, Blumstein, Glicksman, Burton & Kurowski (1992)

- **Titolo:** Acoustic and perceptual characteristics of voicing in fricatives and fricative clusters
- **Autori, anno:** Stevens, Blumstein, Glicksman, Burton, Kurowski — 1992
- **DOI / URL:** J. Acoust. Soc. Am. 91(5):2979–3000, DOI 10.1121/1.402933, PMID 1629490 — [PubMed](https://pubmed.ncbi.nlm.nih.gov/1629490/);
  [DOI](https://doi.org/10.1121/1.402933).
- **Accesso:** ABSTRACT.
- **Risultati:** la vibrazione glottale dura più a lungo nell'intervallo ostruente per le sonore; transizioni di F1 più
  estese vicino alle sonore; con fricative adiacenti di sonorità diversa si può avere assimilazione completa;
  percettivamente gli ascoltatori valutano l'intervallo senza vibrazione glottale, che deve superare circa 60 ms perché
  la fricativa intervocalica sia giudicata sorda (con una piccola correzione per il troncamento di F1).
- **Applicazioni (inferenza delle note):** in /z/ e /ʒ/ coesistono armoniche e rumore; un rilevatore che richieda
  assenza di periodicità mancherebbe /z/.

### A9. Pirello, Blumstein & Kurowski (1997)

- **Titolo:** The characteristics of voicing in syllable-initial fricatives in American English
- **Autori, anno:** Pirello, Blumstein, Kurowski — 1997
- **DOI / URL:** J. Acoust. Soc. Am. 101(6):3754–3765, DOI 10.1121/1.418334, PMID 9193062 — [PubMed](https://pubmed.ncbi.nlm.nih.gov/9193062/);
  [DOI](https://doi.org/10.1121/1.418334).
- **Accesso:** ABSTRACT.
- **Metodologia e risultati:** /f v s z/ con 5 vocali, 4 parlanti; la sonorità della consonante precedente influenza solo
  le prime decine di ms; una misura di presenza/assenza di eccitazione glottale ai confini acustici del rumore classifica
  correttamente il 93% delle fricative per sonorità.
- **Applicazioni (inferenza delle note):** la sonorità si decide ai confini del rumore; l'indice di sibilanza va
  calcolato in modo indipendente dalla sonorità (sopra circa 550 Hz come Koenig et al., o sopra 2–3 kHz).

### A10. Howell & Rosen (1983)

- **Titolo:** Production and perception of rise time in the voiceless affricate/fricative distinction
- **Autori, anno:** Howell, Rosen — 1983
- **DOI / URL:** J. Acoust. Soc. Am. 73(3):976–984, DOI 10.1121/1.389023, PMID 6841824 — [PubMed](https://pubmed.ncbi.nlm.nih.gov/6841824/);
  [DOI](https://doi.org/10.1121/1.389023).
- **Accesso:** ABSTRACT (valori in ms non recuperati: testo completo non accessibile).
- **Metodologia e risultati:** rise time di affricate e fricative sorde misurati in frasi, parole isolate e sillabe senza
  senso; le affricate hanno rise time significativamente più brevi; i rise time variano con il tipo di materiale e sono
  più lunghi di quelli di Gerstman (1957); il confine percettivo (continuo di rise time, stimoli verbali e non verbali)
  cambia sostanzialmente con l'intervallo di rise time presentato, quindi nessuna sensibilità uditiva a un singolo valore
  spiega la distinzione.
- **Limiti:** nessun valore numerico disponibile nelle note.
- **Applicazioni (inferenza delle note):** le soglie assolute in ms dipendono dal materiale, quindi le soglie del
  detector vanno rese relative al contesto (livello medio del parlante e tempo).

### A11. Fonti di acustica note solo di seconda mano

| Fonte citata | Cosa riportano le note | Attraverso |
|---|---|---|
| Behrens & Blumstein (1988a) | Proprietà spettrali relativamente stabili lungo il rumore, picchi alti più probabili a metà e alla fine | [Jongman et al. 1998, pp. 198–199](https://zenodo.org/records/3733338) |
| Behrens & Blumstein (1988), Strevens (1960) | /s/ adulta: picchi più bassi tra 3,5 e 5 kHz, energia sopra 4 kHz; energia considerevole sopra 8 kHz in alcuni parlanti | [Koenig et al. 2013](https://pmc.ncbi.nlm.nih.gov/articles/PMC4457315/) |
| Letteratura precedente a Jongman (non specificata) | Sibilanti 10–15 dB più ampie di /f θ/; /ʃ ʒ/ picco a circa 2,5–3 kHz, spesso coincidente con F3 della vocale seguente; /s z/ intorno a 4–5 kHz; /f v θ ð/ spettro piatto senza picco dominante | [Jongman et al. 1998, pp. 196–197](https://zenodo.org/records/3733338) |
| Jongman (1989) | Luogo identificabile dai primi 20 ms di fricative naturali | [Jongman et al. 1998, p. 202](https://zenodo.org/records/3733338) |
| Nittrouer et al. (1989) | Bambini 3–7 anni: contrasto /s/–/ʃ/ meno marcato in M1 | [Koenig et al. 2013](https://pmc.ncbi.nlm.nih.gov/articles/PMC4457315/) |
| Shadle (1985, 2012), Jesus & Shadle (2002), Shadle & Mair (1996) | AmpD_M-LMin adulto; crescita del rumore sopra circa 3 kHz con la velocità dell'aria; /s/ "fischiante" in u_u | [Koenig et al. 2013](https://pmc.ncbi.nlm.nih.gov/articles/PMC4457315/) |
| Li (2012) | F2 onset non necessario per /s/–/ʃ/ in inglese | [Wong & Munson 2025](https://pmc.ncbi.nlm.nih.gov/articles/PMC12499953/) |
| Gerstman (1957) | Rise time più brevi di quelli misurati da Howell & Rosen | [Howell & Rosen 1983, abstract](https://pubmed.ncbi.nlm.nih.gov/6841824/) |

Altro lavoro individuato ma NON LETTO: "Identifying the Russian voiceless non-palatalized fricatives /f/, /s/, and /ʃ/
from acoustic cues using machine learning" — [HAL](https://hal.archives-ouvertes.fr/hal-03435810).

---

## B. Percezione e intelligibilità

### B1. Heinz & Stevens (1961)

- **Titolo:** On the properties of voiceless fricative consonants
- **Autori, anno:** J. M. Heinz, K. N. Stevens — 1961
- **DOI / URL:** J. Acoust. Soc. Am. 33:589–596 (non indicizzato in PubMed; nessun link nelle note).
- **Accesso:** SECONDARIA (sintesi in [Jongman et al. 1998, pp. 201–202](https://zenodo.org/records/3733338); non consultato
  direttamente).
- **Metodologia e risultati:** fricative sintetiche con picco variato tra 2 e 8 kHz: picco sotto 3 kHz identificato come
  /ʃ/, tra circa 4,5 e 6,5 kHz come /s/, sopra 6,5 kHz come /f/ o /θ/; /f/ e /θ/ non distinguibili.
- **Applicazioni (inferenza delle note):** la posizione del picco guida il percetto del luogo; un'attenuazione che sposta
  o appiattisce il picco può spostare il percetto.

### B2. Stelmachowicz et al. (2001)

- **Titolo:** non riportato nelle note
- **Autori, anno:** Stelmachowicz et al. — 2001
- **DOI / URL:** DOI 10.1121/1.1400757 — [PubMed](https://pubmed.ncbi.nlm.nih.gov/11681394/); [DOI](https://doi.org/10.1121/1.1400757).
- **Accesso:** ABSTRACT.
- **Metodologia e risultati:** stimoli /s f θ/ filtrati passa-basso a 2, 3, 4, 5, 6 e 9 kHz, 80 soggetti; per il
  parlante maschio la percezione di /s/ è ottimale con circa 4–5 kHz di banda, per la parlante femmina e il bambino
  solo a 9 kHz; i bambini rendono peggio degli adulti a parità di banda.
- **Applicazioni (inferenza delle note):** per voci femminili e infantili l'energia utile della /s/ arriva fino a 9 kHz e
  oltre; tagliare staticamente la banda delle S riduce informazione utile.

### B3. Monson, Hunter, Lotto & Story (2014) — review

- **Titolo:** The perceptual significance of high-frequency energy in the human voice
- **Autori, anno:** Monson, Hunter, Lotto, Story — 2014
- **DOI / URL:** Front. Psychol. 5:587, DOI 10.3389/fpsyg.2014.00587, PMID 24982643 — [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC4059169/).
- **Accesso:** TESTO CONSULTATO (PMC; le note ne riportano molti dettagli interni). Gli studi che la review cita sono
  fonti SECONDARIE (tabella B6).
- **Problema:** il ruolo percettivo dell'energia ad alta frequenza (HFE) della voce.
- **Risultati:** l'energia sopra circa 5 kHz è stata trascurata per ragioni storiche e tecnologiche ma non è mai stata
  dimostrata percettivamente irrilevante; evidenze crescenti del suo ruolo, specie per bambini e ipoacusici. Nel parlato
  normale l'HFE media (ottave di 8 e 16 kHz) era 47 dB SPL, 15 dB sotto il livello globale di 62 dB SPL.
- **Limiti:** review; i singoli dati provengono dagli studi citati.
- **Applicazioni (inferenze delle note):** le sibilanti portano intelligibilità soprattutto nel rumore e per voci
  femminili e infantili; obiettivo coerente: ridurre solo l'eccesso (picchi di livello e di risonanza) preservando
  presenza e inviluppo della banda 4–10 kHz.

### B4. Monson, Lotto & Story (2012)

- **Titolo:** non riportato nelle note
- **Autori, anno:** Monson, Lotto, Story — 2012
- **DOI / URL:** DOI 10.1121/1.4742724 — [PubMed](https://pubmed.ncbi.nlm.nih.gov/22978902/); [DOI](https://doi.org/10.1121/1.4742724).
- **Accesso:** ABSTRACT.
- **Risultati:** negli spettri medi a lungo termine (LTAS) di registrazioni anecoiche il canto ha più HFE del parlato a
  livello soft e normale, ma non forte; aumentando il livello di produzione cresce l'HFE assoluta ma cala quella
  relativa; i livelli di terzo d'ottava distinguono la classe delle fricative sorde; l'HFE femminile supera quella
  maschile solo sopra 11 kHz.
- **Applicazioni (inferenza delle note):** soglie e range tarati sul parlato possono sovra-intervenire su voci cantate.

### B5. Maniwa, Jongman & Wade (2009)

- **Titolo:** Acoustic characteristics of clearly spoken English fricatives
- **Autori, anno:** Maniwa, Jongman, Wade — 2009
- **DOI / URL:** J. Acoust. Soc. Am. 125(6):3962–3973, DOI 10.1121/1.2990715, PMID 19507978 — [PubMed](https://pubmed.ncbi.nlm.nih.gov/19507978/);
  [DOI](https://doi.org/10.1121/1.2990715).
- **Accesso:** ABSTRACT (le note dichiarano di avere solo l'abstract).
- **Metodologia e risultati:** 10 F + 10 M, fricative in VCV, stile conversazionale contro chiaro (elicitato con errori
  di riconoscimento simulati); effetti di stile coerenti su durata della consonante, frequenza del picco e momenti
  spettrali; il rapporto di intensità consonante-vocale non si comportava come in studi precedenti; grande variabilità
  tra parlanti.
- **Applicazioni:** nessuna inferenza specifica nelle note; segnala che lo stile di eloquio cambia i parametri delle
  fricative (fatto dell'abstract).

### B6. Studi di percezione e intelligibilità noti solo attraverso altre fonti (SECONDARIA)

| Studio citato | Cosa riportano le note | Attraverso |
|---|---|---|
| McCasland (1979), cross-splicing; Behrens & Blumstein (1988b) | L'intensità del rumore è una caratteristica primaria che distingue /s ʃ/ da /f θ/; Behrens & Blumstein avvertono che stimoli spettralmente incompatibili limitano le conclusioni | [Jongman et al. 1998, p. 202](https://zenodo.org/records/3733338) |
| Schellinger et al. (2017) | Nelle valutazioni continue s/θ (lisping) conta soprattutto M2 | [Wong & Munson 2025](https://pmc.ncbi.nlm.nih.gov/articles/PMC12499953/) |
| Monson et al. (2012a) | Discriminazione /f/–/θ/: differenze significative solo nelle bande di terzo d'ottava a 8 e 10 kHz | [Monson et al. 2014](https://pmc.ncbi.nlm.nih.gov/articles/PMC4059169/) |
| Monson et al. (2011, 2014) | Soglie di discriminazione del livello su vocali cantate isolate: mediane 5–6 dB nell'ottava di 8 kHz (canto forte), minime 1–5 dB nelle ottave di 8 e 16 kHz; sensibilità ancora maggiore con parlato e canto continui | [Monson et al. 2014](https://pmc.ncbi.nlm.nih.gov/articles/PMC4059169/) |
| Füllgrabe et al. (2010) | Normoudenti (n = 4) preferivano per "pleasantness" e "clarity" il parlato filtrato a 10 kHz rispetto a 7 kHz | [Monson et al. 2014](https://pmc.ncbi.nlm.nih.gov/articles/PMC4059169/) |
| Schwartz (1968) | Identificazione del sesso da fricative isolate di 1 s: /s/ 93%, /ʃ/ 90%, /f/ 74%, /θ/ 69% (le ultime due non sopra il caso) | [Monson et al. 2014](https://pmc.ncbi.nlm.nih.gov/articles/PMC4059169/) |
| Ternström & Howard (2004); Ternström (2008) | Ogni aumento di 6 dB della banda 6–8 kHz di un baritono (reale e sintetico, da -12 a +12 dB) aumentava la "buzziness" percepita; energia alta anche su /n/ nel canto femminile | [Monson et al. 2014](https://pmc.ncbi.nlm.nih.gov/articles/PMC4059169/) |
| Shadle & Scully (1995) | In un soggetto il picco di /s/ passava da circa 5,5 kHz (/pasa/, /pisi/) a 7,5 kHz (/pusu/), spiegato da un fischio sovrapposto alla turbolenza | [Monson et al. 2014](https://pmc.ncbi.nlm.nih.gov/articles/PMC4059169/) |
| French & Steinberg (1947); Fletcher & Galt (1950) | Articulation Index: circa 95% di accuratezza con parlato passa-basso a 4 kHz; indice massimo con taglio a 7 kHz; base storica della banda telefonica 300–3400 Hz | [Monson et al. 2014](https://pmc.ncbi.nlm.nih.gov/articles/PMC4059169/) |
| Lippmann (1996) | CVC di una parlante, 16 consonanti, passa-basso 800 Hz + passa-alto da 3,15 a 10 kHz: identificazione dal 92% (3,15 kHz) al 75% (8 kHz) e 53% (10 kHz); 44% con il solo passa-basso a 800 Hz | [Monson et al. 2014](https://pmc.ncbi.nlm.nih.gov/articles/PMC4059169/) |
| Apoux & Bacon (2004) | In rumore, peso maggiore alla banda 3,5–10 kHz per 21 consonanti (CV) e 22 (VC); toglierla peggiora più che togliere 0–1,12, 1,12–2,25 o 2,25–3,5 kHz | [Monson et al. 2014](https://pmc.ncbi.nlm.nih.gov/articles/PMC4059169/) |
| Pittman (2008) | Bambini esposti a parole ricche di fricative (voce femminile) filtrate a 4 o 9 kHz: il gruppo a 4 kHz ha richiesto tre volte più esposizioni | [Monson et al. 2014](https://pmc.ncbi.nlm.nih.gov/articles/PMC4059169/) |
| LeGendre et al. (2009) | Nel parlato disartrico la modulazione d'ampiezza dell'ottava di 8 kHz era la più predittiva dell'intelligibilità | [Monson et al. 2014](https://pmc.ncbi.nlm.nih.gov/articles/PMC4059169/) |
| Snow (1931) | Distinzione tra parlato integro e filtrato al 60% (vicino al caso) a 8,5 kHz (maschi) e 10 kHz (femmine), all'80% a 7 e 9 kHz | [Monson et al. 2014](https://pmc.ncbi.nlm.nih.gov/articles/PMC4059169/) |
| Moore et al. | Lo spettro del parlato sopra 5 kHz è tipicamente 20–40 dB più basso della parte a bassa frequenza | [Monson et al. 2014](https://pmc.ncbi.nlm.nih.gov/articles/PMC4059169/) |

**Inferenze delle note su questa sezione.** Un'attenuazione forte e larga della /s/ sposta il percetto verso [θ]/[f]
perché riduce l'indice primario sibilante/non sibilante (intensità del rumore) e appiattisce il picco: inferenza dai
dati, non da un test diretto su de-esser. La sensibilità di 1–6 dB in banda 8 kHz implica che il de-esser deve essere
trasparente già a riduzioni di 2–3 dB. Un rilascio lento che spiana l'inviluppo alto tra sillabe potrebbe nuocere alla
segmentazione (LeGendre et al.). Le note non hanno trovato studi peer-reviewed che misurino direttamente l'effetto di un
de-esser su chiarezza, naturalezza o lisping percepiti.

---

## C. Classificazione automatica e descrittori spettrali

### C1. Ali, Van der Spiegel & Mueller (2001)

- **Titolo:** Acoustic-phonetic features for the automatic classification of fricatives
- **Autori, anno:** Ali, Van der Spiegel, Mueller — 2001
- **DOI / URL:** J. Acoust. Soc. Am. 109(5 Pt 1):2217–2235, DOI 10.1121/1.1357814, PMID 11386573 — [PubMed](https://pubmed.ncbi.nlm.nih.gov/11386573/);
  [DOI](https://doi.org/10.1121/1.1357814).
- **Accesso:** ABSTRACT. Versione ICASSP 1998 (22 parlanti, 5 dialetti: 95% sonorità, 93% luogo) riportata da una
  sintesi di ricerca, non verificata sul testo — [dblp](https://dblp.uni-trier.de/rec/conf/icassp/AliSM98.html).
- **Metodologia:** sistema knowledge-based con front-end uditivo e nuove feature; test sulle fricative del parlato
  continuo TIMIT di 60 parlanti non usati in addestramento, 7 dialetti.
- **Risultati:** 93% sonorità, 91% luogo, 87% classificazione completa.
- **Limiti (inferenza delle note):** accuratezze su compiti chiusi (fonemi già segmentati); in un plugin realtime frame
  per frame su voce mixata le prestazioni saranno inferiori e vanno misurate su un corpus etichettato.

### C2. Weigelt, Sadoff & Miller (1990)

- **Titolo:** Plosive/fricative distinction: the voiceless case
- **Autori, anno:** Weigelt, Sadoff, Miller — 1990
- **DOI / URL:** J. Acoust. Soc. Am. 87(6):2729–2737, DOI 10.1121/1.399063, PMID 2373806 — [PubMed](https://pubmed.ncbi.nlm.nih.gov/2373806/);
  [DOI](https://doi.org/10.1121/1.399063).
- **Accesso:** ABSTRACT.
- **Metodologia:** tre misure dalla forma d'onda: zero-crossing rate, log RMS e derivata temporale del log RMS (rate of
  rise, ROR); il primo picco significativo del contorno ROR è il classificatore primario; 1364 token in posizione
  iniziale, mediana e finale; addestramento su 4 parlanti (360 token), test sul resto.
- **Formulazione:** ROR = derivata temporale del log RMS (nessuna formula esplicita nelle note).
- **Risultati:** 96,8% di classificazione corretta occlusive (incluse le affricate) contro fricative.
- **Applicazioni (inferenza delle note):** la ROR in dB/ms del livello in banda alta è un indice semplice e realtime per
  distinguere il burst di /t k/ e l'attacco di /tʃ/ (salita ripida, rumore breve) dalla /s/ (salita graduale, rumore
  lungo); la riduzione andrebbe attenuata o ritardata sugli eventi con ROR alta e durata breve, agendo sulla parte
  stazionaria successiva.

### C3. Accuratezze riportate con feature acustico-fonetiche esplicite (riepilogo)

| Compito | Accuratezza | Fonte (scheda) |
|---|---|---|
| /s/ contro /ʃ/ (sibilanti sorde, momenti da spettri Bark) | 98% | Forrest et al. 1988 (A3) |
| Occlusive (incluse affricate) contro fricative (ROR + log RMS + zero crossing) | 96,8% | Weigelt et al. 1990 (C2) |
| Sonorità delle fricative (eccitazione glottale ai confini del rumore) | 93% | Pirello et al. 1997 (A9) |
| Sonorità / luogo / classificazione completa su TIMIT | 93% / 91% / 87% | Ali et al. 2001 (C1) |
| Fricative sorde a quattro luoghi con soli momenti | non oltre 80% | Forrest et al. 1988 (A3) |

Le note non hanno cercato classificatori moderni (reti neurali, MFCC) di fricative su parlato e canto: lacuna dichiarata.

### C4. Peeters, Giordano, Susini, Misdariis & McAdams (2011) — Timbre Toolbox

- **Titolo:** The Timbre Toolbox: Extracting audio descriptors from musical signals
- **Autori, anno:** Peeters, G., Giordano, B. L., Susini, P., Misdariis, N., McAdams, S. — 2011
- **DOI / URL:** JASA 130(5):2902–2916, DOI 10.1121/1.3642604 — [PDF McGill](https://www.mcgill.ca/mpcl/files/mpcl/peeters_2011_jasa.pdf).
- **Accesso:** TESTO CONSULTATO (le note citano le equazioni 7–18 e i parametri).
- **Metodologia:** rappresentazioni d'ingresso: STFT in magnitudo, STFT in potenza, parziali armoniche, uscita di un
  modello ERB; STFT con finestra Hamming 23,2 ms, hop 5,8 ms (frame rate 172,26 Hz indipendente da fs); parziali
  armoniche con Blackman 100 ms, hop 25 ms.
- **Formulazione** (eq. 7–18):
  - normalizzazione `p_k(t_m) = a_k(t_m) / Σ_{k=1..K} a_k(t_m)` (probabilità di osservare k);
  - centroid `μ1(t_m) = Σ_k f_k · p_k(t_m)`; spread `μ2 = (Σ_k (f_k − μ1)² · p_k)^{1/2}`;
    skewness `μ3 = (Σ_k (f_k − μ1)³ · p_k) / μ2³` (μ3 > 0 = più energia sopra la media);
    kurtosis `μ4 = (Σ_k (f_k − μ1)⁴ · p_k) / μ2⁴` (μ4 = 3 gaussiana, > 3 più "a picco");
  - rolloff (Scheirer & Slaney 1997): `Σ_{f=0}^{f_c} a_f² = 0.95 Σ_{f=0}^{sr/2} a_f²`; slope per regressione lineare
    (linearmente dipendente dal centroid); decrease (Krimphoff 1993) che enfatizza le basse frequenze;
  - flatness (Johnston 1988; MPEG-7): `SFM = (Π_k a_k)^{1/K} / ((1/K) Σ_k a_k)`, circa 0 per spettri tonali e circa 1
    per il rumore (l'originale lavorava per bande, la toolbox usa una banda unica); crest `SCM = max_k a_k / ((1/K) Σ_k a_k)`;
  - energia armonica e rumore: `E_H = Σ_h a_h²`, `E_N = E_T − E_H`, `noisiness = E_N / E_T`;
  - spectral variation ("spectral flux"): 1 meno la correlazione normalizzata tra spettri successivi (Krimphoff et al. 1994).
- **Risultati:** per il centroide temporale si usano solo i campioni con inviluppo sopra il 15% del massimo, per non
  includere segmenti silenziosi; l'energia di frame è normalizzata per la finestra; il clustering delle correlazioni dà
  circa dieci classi di descrittori relativamente indipendenti (oltre 6000 suoni MUMS).
- **Limiti:** suoni musicali, non voce; nessuna misura di robustezza al rumore di fondo su voce trovata dalle note.
- **Applicazioni (inferenze delle note):** (a) nel silenzio o nel rumore di fondo il centroid riflette il rumore, serve
  un gate assoluto e/o relativo; (b) la media geometrica dell'SFM va a zero con un solo bin nullo: epsilon e calcolo in
  log-dominio `exp(mean(log(a+ε)))`; (c) l'SFM a banda intera è dominato dai bin alti: calcolarlo per banda o su bande
  ERB; (d) magnitudo e potenza danno valori diversi: fissare una rappresentazione e documentarla; (e) lo ZCR è sensibile
  a offset DC e rumore in bassa frequenza (definizione standard, non verificata dalle note su fonte primaria).
  Descrittori indipendenti dal livello (rapporti, momenti) per decidere "sibilante sì/no"; descrittori assoluti (energia
  di banda in dB) per decidere quanto ridurre; un rapporto banda alta / banda intera fallisce quando il contenuto basso è
  scarso e va combinato con un gate assoluto. Per la voce: M1 e picco nella banda 3–12 kHz separano /s/ da /ʃ/; M2 e
  flatness separano le sibilanti da /f θ/.

### C5. Altre fonti sui descrittori

- Kazazis, Esterer, Depalle, McAdams (ISMA 2017): confrontano Timbre Toolbox e MIRtoolbox con suoni sintetici e
  segnalano e correggono bug importanti: le implementazioni di riferimento vanno verificate con segnali di test —
  [Kazazis et al. 2017](https://www.mcgill.ca/mpcl/files/mpcl/kazazis_2017_isma.pdf). Accesso: non dichiarato nelle
  note, che riportano solo la conclusione.
- Peeters, G. (2004), "A large set of audio features for sound description (similarity and classification) in the
  CUIDADO project", IRCAM — [copia SoundSoftware](https://code.soundsoftware.ac.uk/hg/afontology/raw-file/3a6fda9dee4f/papers/feature%20classification/A%20large%20set%20of%20audio%20features%20for%20sound%20description-Peeters-2004.pdf).
  Accesso: NON LETTO (contenuto non riletto).

---

## D. Separazione armonico/rumore e maschere tempo-frequenza

### D1. FitzGerald (2010) — HPSS a filtri mediani

- **Titolo:** Harmonic/Percussive Separation using Median Filtering
- **Autori, anno:** FitzGerald, D. — 2010
- **DOI / URL:** Proc. DAFx-10, Graz, pp. 246–253 — [PDF autore/AudioLabs](https://www.audiolabs-erlangen.com/resources/aps-w23/papers/2010_FitzGerald_HarmonicPercussiveSep_DAFx.pdf);
  [DAFx archive](https://dafx.de/paper-archive/details/DsmIVcydPX66AuaqEmKyTQ).
- **Accesso:** TESTO CONSULTATO (formule e parametri riportati dalle note).
- **Problema:** separare componenti armoniche e percussive di un segnale musicale.
- **Metodologia:** le armoniche sono outlier lungo la frequenza in un frame, gli eventi percussivi outlier lungo il tempo
  in un bin; filtri mediani nelle due direzioni.
- **Formulazione:** `y(n) = median{x(n − k : n + k), k = (l − 1)/2}`; spettro percussion-enhanced `P_i = M{S_i, l_perc}`
  (lungo la frequenza), harmonic-enhanced `H_h = M{S_h, l_harm}` (lungo il tempo); maschera binaria `M_H = 1 se H > P,
  0 altrimenti`; maschere soft "based on Wiener Filtering" `M_H = H^p / (H^p + P^p)`, `M_P = P^p / (H^p + P^p)`, con p
  tipicamente 1 o 2; ricostruzione `Ĥ = Ŝ ⊗ M_H` sullo spettrogramma complesso originale.
- **Risultati:** FFT 4096, hop 1024, fs 44,1 kHz, mediani di lunghezza 17 (qualità stabile tra 15 e 30); FFT più lunghe =
  separazione migliore; maschere soft = meno artefatti nella risintesi ma un po' più di interferenza; p = 2 nettamente
  migliore di p = 1; circa 2x più veloce di Ono et al. (30 iterazioni).
- **Limiti dichiarati:** gli attacchi di chitarra e basso finiscono nel percussivo; il metodo assume intonazione
  stazionaria (note con pitch variabile finiscono nel percussivo).
- **Applicazioni (inferenze delle note):** latenza "come pubblicata": un mediano orizzontale centrato di 17 frame con hop
  1024 richiede 8 frame futuri (8·1024 = 8192 campioni ≈ 186 ms a 44,1 kHz) più la finestra (4096 ≈ 93 ms), circa
  280 ms: incompatibile con lo zero-latency e anche con 30 ms di lookahead. Alternative: mediano solo sul passato (causale,
  ritarda il riconoscimento dell'armonicità all'attacco della vocale) o ranking su 3–5 frame con hop di 1–2 ms. Le maschere
  soft (p = 2) sono preferibili per una riduzione parziale: maschera di riduzione `G = 1 − (1 − g_min)·M_s`.

### D2. Driedger, Müller & Disch (2014) — estensione a tre componenti H/P/R

- **Titolo:** Extending Harmonic-Percussive Separation of Audio Signals
- **Autori, anno:** Driedger, J., Müller, M., Disch, S. — 2014
- **DOI / URL:** ISMIR 2014, Taipei, pp. 611–616 (CC BY 4.0) — [PDF AudioLabs](https://audiolabs-erlangen.com/resources/2014-ISMIR-ExtHPSep/2014_DriedgerMuellerDisch_ExtensionsHPSeparation_ISMIR.pdf);
  [pagina risorse](https://audiolabs-erlangen.com/resources/2014-ISMIR-ExtHPSep/).
- **Accesso:** TESTO CONSULTATO.
- **Formulazione:** STFT con finestra seno, `H = N/4`; `Ỹh(t,k) := median(Y(t−ℓh,k),…,Y(t+ℓh,k))`,
  `Ỹp(t,k) := median(Y(t,k−ℓp),…,Y(t,k+ℓp))`; fattore di separazione β ≥ 1: `Mh(t,k) := (Ỹh/(Ỹp+ε)) > β`,
  `Mp(t,k) := (Ỹp/(Ỹh+ε)) ≥ β`, residuo `Mr(t,k) := 1 − (Mh(t,k) + Mp(t,k))`; le tre componenti sommano sempre al segnale
  originale (decomposizione, non modello parametrico). Procedura iterativa: prima passata con Nh = 4096 (βh), seconda su
  r+p con Np = 256 (βp); `xh := xh_first, xr := xh_second + xr_second, xp := xp_second`.
- **Risultati:** mediani fissati a 200 ms (tempo) e 500 Hz (frequenza); la loro lunghezza conta poco, la dimensione di
  frame N invece sposta energia (N grandi spingono i percussivi nell'armonico, N piccoli sbavano le righe orizzontali);
  con N = 1024 e β = 2 un mix violino/nacchere/applauso si divide in terzi circa uguali; βh = βp = 2, Nh = 4096, Np = 256
  danno buone decomposizioni in modo robusto; il residuo suona come una "sound texture".
- **Applicazioni (inferenze delle note, ipotesi da validare):** vocali e sonoranti → componente armonica; burst di
  /t k p/ → percussiva; fricative sostenute /s ʃ z/ → prevalentemente residuo. Un de-esser potrebbe attenuare soprattutto
  il "residuo ad alta frequenza" lasciando intatto il percussivo (articolazione). β > 1 è un parametro naturale di
  confidenza: attenuare solo le tessere chiaramente sibilanti.

### D3. Serra & Smith III (1990) — Spectral Modeling Synthesis

- **Titolo:** Spectral Modeling Synthesis: A Sound Analysis/Synthesis System Based on a Deterministic plus Stochastic
  Decomposition
- **Autori, anno:** Serra, X., Smith III, J. O. — 1990
- **DOI / URL:** Computer Music Journal 14(4):12–24, DOI 10.2307/3680788 — [repositorio UPF](https://repositori.upf.edu/items/544323f8-f0d0-4ee6-8824-8a9bac100502);
  [PDF](https://audiolabs-erlangen.de/content/05_fau/professor/00_mueller/02_teaching/2024s_sarntal/02_group_SYNTH/1990_SerraS_SpectralModelingSynthesis_CMJ.pdf);
  [sms-tools](https://www.upf.edu/web/mtg/sms-tools).
- **Accesso:** le note riportano la descrizione con link al PDF ma non dichiarano il livello di lettura.
- **Contenuto:** parte deterministica = sinusoidi tracciate dai picchi della STFT; parte stocastica = residuo ottenuto per
  sottrazione spettrale e modellato come rumore bianco filtrato tempo-variante.

### D4. Stylianou (2001) — Harmonic plus Noise Model

- **Titolo:** Applying the Harmonic Plus Noise Model in Concatenative Speech Synthesis
- **Autori, anno:** Stylianou, Y. — 2001
- **DOI / URL:** IEEE Trans. Speech and Audio Processing 9(1) — [PDF Columbia (non raggiungibile)](https://ee.columbia.edu/~dpwe/classes/e6820-2007-05/papers/Styl01-hnm.pdf);
  [catalogo](https://tuklas.up.edu.ph/Record/UP-99796217609598934).
- **Accesso:** NON LETTO (PDF non raggiungibile).
- **Contenuto riportato:** voce = componente armonica tempo-variante + rumore modulato; la parte di rumore copre il
  contenuto aperiodico come le fricative. [NON VERIFICATO sul testo: divisione in banda armonica sotto una "maximum voiced
  frequency" Fm e rumore sopra, con inviluppo temporale del rumore.]

### D5. Cappé (1994) — rumore musicale

- **Titolo:** Elimination of the musical noise phenomenon with the Ephraim and Malah noise suppressor
- **Autori, anno:** Cappé, O. — 1994
- **DOI / URL:** IEEE TSAP 2(2):345–349, DOI 10.1109/89.279283 — [PDF autore](https://www.di.ens.fr/olivier.cappe/Publications/Self-archive/ephma94.pdf).
- **Accesso:** PDF dell'autore citato; le note non dichiarano una lettura integrale e indicano il meccanismo (smoothing
  "decision-directed" dell'SNR a priori) come conoscenza pregressa, non riletta.
- **Contenuto:** il residuo contiene toni che compaiono e scompaiono da frame a frame; prima la rimozione completa
  richiedeva una forte sovrastima dello spettro del rumore, mentre il soppressore di Ephraim–Malah la elimina senza
  distorcere il segnale.
- **Applicazioni (inferenza delle note):** guadagni lisciati nel tempo e in frequenza limitano il rumore musicale.

### D6. Altre fonti citate su separazione e bassa latenza

| Fonte | Cosa riportano le note | Accesso |
|---|---|---|
| Ono, Miyamoto, Kameoka, Sagayama (2008), "A real-time equalizer of harmonic and percussive components in music signals", ISMIR 2008, pp. 139–144 | Implementazione con analisi a blocchi scorrevoli | SECONDARIA, via [FitzGerald 2010, rif. 6](https://www.audiolabs-erlangen.com/resources/aps-w23/papers/2010_FitzGerald_HarmonicPercussiveSep_DAFx.pdf) |
| Tachibana, Ono, Sagayama, "Singing voice enhancement in monaural music signals based on two-stage harmonic/percussive sound separation on multiple resolution spectrograms", IEEE/ACM TASLP 22(1):228–237 | Origine del modello a due risoluzioni; anno 2013 nella bibliografia di Driedger, ma il volume 22 corrisponde al 2014 (da verificare) | SECONDARIA, via [Driedger et al. 2014, rif. 13](https://audiolabs-erlangen.com/resources/2014-ISMIR-ExtHPSep/2014_DriedgerMuellerDisch_ExtensionsHPSeparation_ISMIR.pdf) |
| Levine & Smith III (1998), AES 105th Convention | Modello sines+transients+noise, ispirazione dell'HPR (titolo non riportato nelle note) | SECONDARIA, via [Driedger et al. 2014, rif. 8](https://audiolabs-erlangen.com/resources/2014-ISMIR-ExtHPSep/2014_DriedgerMuellerDisch_ExtensionsHPSeparation_ISMIR.pdf) |
| "Low-Latency Bass Separation Using Harmonic-Percussion Decomposition", DAFx 2013 | Regolarizzazione di Tikhonov e analisi della pitch-likelihood come alternativa a NMF ad alta latenza | Dettagli NON LETTI — [DAFx archive](https://dafx.de/paper-archive/details/dgpKeABdgGFTwgv_0JjsgQ) |
| Reti per separazione a bassa latenza (per esempio Hybrid Spectrogram-TasNet, circa 5 ms riportati) | Finestre ridotte da 4096 a 1024 e LSTM unidirezionali; la dipendenza dal contesto futuro resta il problema centrale | Livello non dichiarato — [arXiv 2402.17701](https://arxiv.org/html/2402.17701v1); [arXiv 2511.13146](https://arxiv.org/html/2511.13146v1) |

Lacuna dichiarata dalle note: nessuna formulazione pubblicata di HPSS strettamente causale con latenza misurata per la
voce è stata trovata.

---

## E. STFT, banchi di filtri e multirisoluzione

### E1. Smith III, J. O. — Spectral Audio Signal Processing (libro online, CCRMA)

- **Titolo / pagine:** "Overlap-Add (OLA) STFT Processing"; "Weighted Overlap Add"; "Choice of WOLA Window"
- **Autore:** J. O. Smith III — anno non riportato nelle note
- **URL:** [OLA](https://ccrma.stanford.edu/~jos/sasp/Overlap_Add_OLA_STFT_Processing.html); [WOLA](https://ccrma.stanford.edu/~jos/sasp/Weighted_Overlap_Add.html);
  [Choice of WOLA Window](https://ccrma.stanford.edu/~jos/sasp/Choice_WOLA_Window.html).
- **Accesso:** TESTO CONSULTATO (pagine web).
- **Formulazione:** COLA, `Σ_m w(n − mR) = 1, ∀ n ∈ Z` (w ∈ COLA(R)): con questa condizione la somma dei frame
  finestrati ricostruisce il segnale; nel processore OLA ogni frame modificato è `y_m = x_m * h_m`; quando si fanno
  modifiche spettrali la densità di campionamento sul cerchio unitario va aumentata (zero-padding). WOLA: una finestra di
  sintesi dopo la IFFT attenua gli errori di modifica spettrale ai bordi del frame, utile per elaborazioni non lineari;
  con finestra di sintesi uguale a quella di analisi la condizione diventa potenza-complementare
  `Σ_m w²(n − mR) = costante ∀ n`; un modo semplice è prendere la radice quadrata di una buona finestra OLA (root-Hann).

### E2. SciPy (check_NOLA, check_COLA) e Griffin & Lim (1984)

- **URL:** [SciPy check_NOLA](https://docs.scipy.org/doc/scipy/reference/generated/scipy.signal.check_NOLA.html);
  [SciPy check_COLA](https://docs.scipy.org/doc/scipy-1.6.1/reference/generated/scipy.signal.check_COLA.html).
- **Accesso:** documentazione consultata.
- **Contenuto:** NOLA: per invertire una STFT la somma dei quadrati della finestra traslata di H = nperseg − noverlap deve
  essere non nulla in ogni campione (è il denominatore della normalizzazione OLA); COLA è una condizione sufficiente più
  restrittiva; `istft` usa la stima ai minimi quadrati di Griffin & Lim, che minimizza l'errore rispetto a una STFT
  modificata (per esempio mascherata).
- **Riferimento:** Griffin, D. W. & Lim, J. S. (1984), "Signal estimation from modified short-time Fourier transform",
  IEEE TASSP 32(2):236–243 — SECONDARIA, citato in [Driedger et al. 2014, rif. 7](https://audiolabs-erlangen.com/resources/2014-ISMIR-ExtHPSep/2014_DriedgerMuellerDisch_ExtensionsHPSeparation_ISMIR.pdf).

### E3. Wang, Wichern, Watanabe & Le Roux (2022) — latenza algoritmica molto bassa

- **Titolo:** STFT-Domain Neural Speech Enhancement with Very Low Algorithmic Latency
- **Autori, anno:** Wang, Wichern, Watanabe, Le Roux — 2022
- **DOI / URL:** arXiv:2204.09911 (IEEE/ACM TASLP) — [arXiv 2204.09911](https://arxiv.org/abs/2204.09911).
- **Accesso:** pagina arXiv /abs (abstract); le note non dichiarano la lettura del testo completo.
- **Risultati:** l'overlap-add usa la stessa finestra della STFT, quindi una finestra di 32 ms dà una latenza algoritmica
  di 32 ms in un sistema online; con una finestra d'ingresso regolare e una finestra d'uscita più corta per
  l'overlap-add si mantengono buone prestazioni con latenza algoritmica fino a 2 ms.

### E4. Finestre asimmetriche (analisi lunga, sintesi corta)

- Origine dello schema attribuita a Mauler & Martin (enhancement real-time); RT-GCC-NMF lo descrive come finestra di
  analisi lunga + finestra di sintesi corta il cui prodotto forma una Hann — [arXiv 2106.11794](https://arxiv.org/pdf/2106.11794);
  [arXiv 1904.03130](https://arxiv.org/pdf/1904.03130). Titolo e sede del lavoro di Mauler & Martin: non verificati.
- Uno studio del 2024 nota che la latenza OLA dipende soprattutto dalla lunghezza della finestra di sintesi —
  [arXiv 2409.10358](https://arxiv.org/pdf/2409.10358).
- Un lavoro del 2026 per apparecchi acustici indica come miglior compromesso una sintesi Hann asimmetrica di 8 ms, mentre
  le root-Hann standard peggiorano rapidamente con sintesi corte — [arXiv 2607.01834](https://arxiv.org/pdf/2607.01834).
- Accesso: citati nelle note senza dichiarazione del livello di lettura.

### E5. Holighaus, Dörfler, Velasco & Grill (2013) — CQT invertibile e real-time

- **Titolo:** A framework for invertible, real-time constant-Q transforms
- **Autori, anno:** Holighaus, Dörfler, Velasco, Grill — 2013
- **DOI / URL:** IEEE TASLP 21(4):775–785, DOI 10.1109/TASL.2012.2234114 — [arXiv 1210.0084](https://arxiv.org/abs/1210.0084).
- **Accesso:** pagina arXiv; livello di lettura non dichiarato.
- **Contenuto:** CQ-NSGT (frame di Gabor non stazionari) a ricostruzione perfetta; la variante a fette "sliCQ" con FFT
  consente ritardo limitato ("bounded delay") e tempo lineare. Precursore: Velasco, Holighaus, Dörfler, Grill,
  "Constructing an invertible constant-Q transform with nonstationary Gabor frames", DAFx-11 — [DAFx archive](https://dafx.de/paper-archive/details/Arqzq2voolasngYBj1UckA).

### E6. Necciari, Holighaus, Balázs & Průša (2016) — banco di filtri percettivo

- **Titolo:** A Perceptually Motivated Filter Bank with Perfect Reconstruction for Audio Signal Processing
- **Autori, anno:** Necciari, Holighaus, Balázs, Průša — 2016
- **DOI / URL:** arXiv:1601.06652 — [arXiv 1601.06652](https://arxiv.org/abs/1601.06652).
- **Accesso:** pagina arXiv; livello di lettura non dichiarato.
- **Contenuto:** filtri spaziati linearmente su scala percettiva (ERB, Bark o Mel), ridondanza regolabile, duale canonico
  analitico per ridondanza ≥ 3; errore di ricostruzione e resistenza all'elaborazione per sotto-canale migliori rispetto
  al gammatone; nessuna affermazione sulla latenza.

### E7. Hohmann (2002) — gammatone analisi-sintesi

- **Titolo:** Frequency analysis and synthesis using a Gammatone filterbank
- **Autori, anno:** Hohmann, V. — 2002
- **DOI / URL:** Acta Acustica united with Acustica 88(3):433–442; port Python [pyfar gammatone](https://pyfar.readthedocs.io/en/latest/_modules/pyfar/dsp/filter/gammatone.html)
  (da AMT `hohmann2002_process.m`).
- **Accesso:** NON LETTO direttamente; i ritardi per sommare le bande sono nella Sez. 4 del paper; il port pyfar usa un
  ritardo di default di 0,004 s. I numeri esatti del banco gammatone di Hohmann non sono verificati.

### Applicazioni a ZYGOTE DEESS per la sezione E (inferenze delle note)

- Calcolo (non da fonte): risoluzione = fs/N; a 48 kHz N = 256 → 5,3 ms e 187,5 Hz/bin; N = 512 → 10,7 ms e 93,8 Hz;
  N = 1024 → 21,3 ms e 46,9 Hz; a 192 kHz servono N quattro volte maggiori per la stessa durata, quindi conviene
  analizzare il detector su segnale decimato (per esempio 48 kHz) e applicare i guadagni alla frequenza nativa.
- La banda sibilante (circa 3–12 kHz) è larga e rumorosa: 100–200 Hz/bin bastano; la risoluzione fine serve solo per
  armonicità e voicing in basso. Architettura multirisoluzione: finestra lunga solo nel side-chain di analisi, finestra
  corta per la sintesi.
- Opzione zero-latency: nessuna STFT nel percorso del segnale; detector nel side-chain (con ritardo di decisione
  dichiarato) e attenuazione con filtri IIR dinamici. Opzione lookahead (fino a 30 ms): STFT con sintesi corta
  (2–8 ms) e analisi lunga, oppure ritardo del segnale pari al ritardo del detector.
- I guadagni per bin vanno lisciati in frequenza (bande ERB) e nel tempo: un guadagno che varia bruscamente tra bin
  equivale a un filtro con risposta all'impulso lunga che, senza zero-padding, produce aliasing circolare.
- Lacune dichiarate: Brown (1991), "Calculation of a constant Q spectral transform" (JASA), non verificato; nessuna fonte
  con misure di latenza per STFT asimmetriche applicate al de-essing.

---

## F. Rilevamento di onset e transienti

### F1. Bello, Daudet, Abdallah, Duxbury, Davies & Sandler (2005)

- **Titolo:** A Tutorial on Onset Detection in Music Signals
- **Autori, anno:** Bello, J. P., Daudet, L., Abdallah, S., Duxbury, C., Davies, M., Sandler, M. B. — 2005
- **DOI / URL:** IEEE TSAP 13(5):1035–1047, DOI 10.1109/TSA.2005.851998 — [PDF BU](https://www.cs.bu.edu/fac/snyder/cs583/Literature%20and%20Resources/bello_onset_tutorial.pdf);
  [BibTeX FMP](https://www.audiolabs-erlangen.de/resources/MIR/FMP/data/bibtex/FMP_bibtex_BelloDADDS05_OnsetTutorial_IEEE-TSA.txt).
- **Accesso:** TESTO CONSULTATO; la formula dell'HFC (eq. 4) è ricostruita dal testo estratto (simboli persi
  nell'estrazione, struttura confermata dalla descrizione).
- **Metodologia:** pre-processing opzionale → funzione di rilevamento a frame rate ridotto → peak-picking; famiglie:
  inviluppo/energia, magnitudo spettrale, fase, rappresentazioni tempo-frequenza, modelli probabilistici.
- **Formulazione:** HFC (Masri) `Ẽ(n) = (1/N) Σ_k W_k |X_k(n)|²` con `W_k = |k|` (peso lineare in frequenza);
  spectral difference (Duxbury): norma L2 della differenza rettificata con `H(x) = (x+|x|)/2`, per enfatizzare gli onset e
  non gli offset.
- **Risultati** (database commerciale, punto ottimo, % corretti / % falsi positivi): negative log-likelihood 90,6 / 4,7;
  HFC 90 / 7; spectral difference 83,0 / 4,1; phase deviation 81,8 / 5,6; wavelet regularity modulus 79,9 / 8,3. L'HFC
  arriva al 95% di veri positivi con il 10% di falsi positivi ma cala sotto il 5% di falsi positivi; dà picchi netti sugli
  attacchi ed è particolarmente efficace sugli onset percussivi, i cui transienti somigliano a burst di rumore bianco, ma
  è meno robusto su eventi gravi e non percussivi; i metodi temporali sono semplici ma fragili con modulazioni d'ampiezza
  (vibrato, tremolo) e sovrapposizioni.
- **Limiti:** dati su musica (strumenti), non su voce.
- **Applicazioni (inferenze delle note):** HFC e flux in banda alta rispondono sia alle sibilanti sia ai burst di /t k/;
  per distinguerli servono durata (burst 5–30 ms contro fricativa 60–200 ms: valori indicati dalle note come da
  verificare con la ricerca fonetica), forma dell'inviluppo (attacco ripido + decadimento contro plateau) e la componente
  percussiva contro residuo (sezione D). Un onset ripido seguito da decadimento rapido indica un'occlusiva da preservare.

### F2. Dixon (2006)

- **Titolo:** Onset Detection Revisited
- **Autori, anno:** Dixon, S. — 2006
- **DOI / URL:** DAFx-06, Montreal — [DAFx archive](https://dafx.de/paper-archive/details/_kscRgr98aSFW4l-j1YJuA); [SoundSoftware](https://code.soundsoftware.ac.uk/publications/21).
- **Accesso:** NON LETTO per intero (formule esatte di weighted phase deviation e complex difference non estratte).
- **Risultati riportati:** propone la weighted phase deviation (deviazione di fase pesata per la magnitudo del bin) e la
  complex difference rettificata; spectral flux, weighted phase deviation e complex difference raggiungono prestazioni
  simili e alte. Lo spectral flux "alla Dixon" somma solo gli aumenti di magnitudo — [Wikipedia, Spectral flux](https://en.wikipedia.org/wiki/Spectral_flux)
  (fonte terziaria).

### F3. Böck, Krebs & Schedl (2012) — onset detection online

- **Titolo:** Evaluating the Online Capabilities of Onset Detection Methods
- **Autori, anno:** Böck, S., Krebs, F., Schedl, M. — 2012
- **DOI / URL:** ISMIR 2012, Porto, pp. 49–54 — [PDF ISMIR](https://archives.ismir.net/ismir2012/paper/000049.pdf); [dblp](https://dblp.org/rec/conf/ismir/BockKS12.html).
- **Accesso:** TESTO CONSULTATO.
- **Metodologia:** molti metodi normalizzano nel tempo e sono quindi inutilizzabili online; frame di 23 ms (2048 campioni
  a 44,1 kHz), Hann, hop 10 ms (100 fps); 27 774 onset annotati.
- **Formulazione:** `SF(n) = Σ_{k=1}^{N/2} H(|X(n,k)| − |X(n−1,k)|)`, `H(x) = (x+|x|)/2`; compressione
  `X_log(n,k) = log(λ·X(n,k) + 1)`; filtro pseudo-constant-Q a semitoni (27,5 Hz–16 kHz, B = 82 bande). Peak-picking:
  `ODF(n) = max(ODF(n−w1 : n+w2))`, `ODF(n) ≥ mean(ODF(n−w3 : n+w4)) + δ`, `n − n_last_onset > w5`; online `w2 = w4 = 0`.
- **Risultati:** phase deviation, HFC e rectified complex domain omessi per prestazioni inferiori nei loro test;
  log-magnitudo e adaptive whitening migliorano tutte le funzioni di rilevamento; in modalità online gli onset arrivano in
  media un frame prima dell'annotazione; con normalizzazioni solo causali si arriva vicino alle prestazioni offline.
- **Applicazioni (inferenze delle note):** un ODF online su finestra N ha ritardo di gruppo di circa N/2; con
  peak-picking causale il ritardo di decisione è almeno un hop. A 48 kHz con N = 512 (10,7 ms) e hop di 1–2 ms la
  decisione arriva in circa 6–12 ms: compatibile con un lookahead di 10–15 ms ma non con lo zero-latency, dove l'onset può
  solo modulare l'attacco del detector. La compressione logaritmica rende l'ODF meno dipendente dal livello.
- **Lacuna dichiarata:** nessuna valutazione di ODF specifica su sibilanti e occlusive in voce cantata.

---

## G. Psicoacustica

### G1. Glasberg & Moore (1990) — ERB

- **Titolo:** Derivation of auditory filter shapes from notched-noise data
- **Autori, anno:** Glasberg, Moore — 1990
- **DOI / URL:** Hearing Research 47(1–2):103–138 — formula tramite [Wikipedia, Equivalent rectangular bandwidth](https://www.Wikipedia.org/wiki/Equivalent_rectangular_bandwidth)
  e [Springer JARO 2003](https://link.springer.com/doi/10.1007/s10162-002-3058-y).
- **Accesso:** SECONDARIA (articolo originale non letto).
- **Formulazione:** `ERB = 24.7 (4.37 F + 1)` con F in kHz (equivalente `24.7(4.37f/1000 + 1)` con f in Hz),
  approssimazione lineare del 1990 che segue quella del 1983. [NON VERIFICATO: ERB-number `21.4 log10(4.37F + 1)`.]
- **Applicazioni (calcolo e inferenze delle note):** ERB ≈ 456 Hz a 4 kHz, 672 Hz a 6 kHz, 888 Hz a 8 kHz, 1104 Hz a
  10 kHz; smussare i guadagni del de-esser su 1 ERB (o più) è percettivamente coerente e riduce il rumore musicale;
  risoluzioni FFT di 50–100 Hz sono molto più fini del necessario in quella regione.

### G2. Zwicker & Terhardt (1980) — Bark e banda critica

- **Titolo:** Analytical expressions for critical-band rate and critical bandwidth as a function of frequency
- **Autori, anno:** Zwicker, Terhardt — 1980
- **DOI / URL:** JASA 68:1523–1525 — [Fastl, pagina pubblicazioni](https://fastl.userweb.mwn.de/ter/ab/047.html);
  [JOS, Critical Bandwidths](https://ccrma.stanford.edu/~jos/bosse/Critical_Bandwidths.html).
- **Accesso:** SECONDARIA.
- **Formulazione:** equazioni al posto delle tabelle (precisione < 0,2 Bark); forma usata da JOS:
  `z(f) = 13 arctan(0.00076 f) + 3.5 arctan((f/7500)²)`; banda critica approssimata `BW(f) = 100 Hz per f < 500 Hz;
  0.2 f per f ≥ 500 Hz` (quindi circa 0,8–2 kHz tra 4 e 10 kHz, calcolo delle note). Völk (DAGA 2015) segnala la
  correzione della banda critica minima da 80 a 100 Hz nelle tabelle ristampate e propone espressioni aggiornate —
  [DAGA 2015](https://pub.dega-akustik.de/DAGA_2015/data/articles/000054.pdf).

### G3. Schroeder, Atal & Hall (1979) — funzione di spreading

- **DOI / URL:** JASA (dettagli non riportati nelle note) — [JOS, Spreading Function](https://ccrma.stanford.edu/~jos/bosse/Spreading_Function.html);
  [JOS, Implemented Model](https://ccrma.stanford.edu/~jos/bosse/Implemented_Model_Spreading_Function.html).
- **Accesso:** SECONDARIA (paper originale non letto).
- **Formulazione:** `sf(z) = 15.81 + 7.5(z + 0.474) − 17.5 √(1 + (z + 0.474)²)` dB, z in Bark; variante dipendente dal
  livello `(15.81 − i) + 7.5(z + 0.474) − (17.5 − i) √(1 + (z + 0.474)²)` con i ∈ [0, 2] (2 = spreading più ampio).
- **Applicazioni (inferenza delle note):** la pendenza superiore più dolce implica che una vocale forte maschera in parte
  il contenuto 3–5 kHz: riduzioni lì durante le vocali sono meno udibili ma tolgono presenza; il detector dovrebbe evitare
  interventi durante i segmenti armonici.

### G4. Ries, Schlauch & DiGiovanni — mascheramento temporale

- **Titolo, anno:** non riportati nelle note
- **URL:** [PMC2676627](https://pmc.ncbi.nlm.nih.gov/articles/PMC2676627)
- **Accesso:** TESTO CONSULTATO (PMC; le note citano dati di un soggetto).
- **Risultati:** il forward masking ha un decorso di decadimento molto più lungo della crescita del backward masking
  (Fastl 1976–1977, citato); le soglie in backward masking calano rapidamente, quelle in forward più gradualmente;
  costanti di tempo esponenziali stimate relativamente brevi (< 11 ms); esempio (soggetto 1, masker di 50 ms con rampe,
  sonda a 4 kHz, criterio 5 dB SL): estensione del backward masking 3,1 ms, del forward 27,9 ms.

### G5. Overshoot (PMC4368652)

- **Autori, titolo:** non riportati nelle note — [PMC4368652](https://pmc.ncbi.nlm.nih.gov/articles/PMC4368652)
- **Contenuto:** l'overshoot compare solo per segnali più brevi di circa 20 ms (Fastl 1977, citato).

### G6. Jesteadt, Bacon & Lehman (1982)

- **DOI / URL:** JASA — [PDF Vanderbilt](https://cdn.vanderbilt.edu/vu-my/wp-content/uploads/sites/583/2017/12/05110028/Jesteadt-Bacon-Lehman-1982-JASA.pdf)
- **Accesso:** NON LETTO. Riferimento classico per il decadimento del forward masking in funzione di frequenza, livello e
  ritardo. [NON VERIFICATO: la regola di manuale secondo cui il forward masking si annulla intorno a 100–200 ms e il
  backward si estende per circa 5–20 ms, attribuita a Fastl & Zwicker, Psychoacoustics: Facts and Models, non letto.]

### Applicazioni a ZYGOTE DEESS per la sezione G (inferenze delle note)

- Velocità del guadagno (deduzione, non da fonte): moltiplicare per un guadagno g(t) convolve lo spettro con lo spettro
  di g; un cambio in circa 1 ms ha una banda di circa 1 kHz e sparge energia attorno alle componenti tonali gravi della
  voce, un cambio in 5–10 ms resta entro circa 100–200 Hz. Attacchi di 1–5 ms sono plausibili solo se il guadagno agisce
  sulla sola banda alta; su banda intera servono attacchi più lenti o lookahead.
- Asimmetria temporale: un lookahead di 2–5 ms può sfruttare il backward masking per iniziare la riduzione appena prima
  dell'onset; release di decine di ms possono sfruttare il forward masking (la vocale successiva maschera la coda del
  recupero).
- Lacune dichiarate: durate numeriche di forward/backward masking da fonte primaria non verificate; nessuna fonte lega
  direttamente le costanti di un de-esser a soglie di udibilità degli artefatti (serve un test d'ascolto proprio).

---

## H. Dinamica, split-band e fase

### H1. Giannoulis, Massberg & Reiss (2012)

- **Titolo:** Digital Dynamic Range Compressor Design — A Tutorial and Analysis
- **Autori, anno:** Giannoulis, D., Massberg, M., Reiss, J. D. — 2012
- **DOI / URL:** JAES 60(6):399–408 — [AES E-Library elib 16354](https://www.aes.org/e-lib/browse.cfm?elib=16354).
- **Accesso:** NON LETTO per intero (il PDF dell'autore su QMUL dava 404); formule riprese da [MathWorks, compressor System object](https://www.mathworks.com/help/audio/ref/compressor-system-object.html),
  che cita il paper.
- **Contenuto:** approcci RMS e di picco, feed-forward e feedback, rilevamento nel dominio lineare e logaritmico; gli
  autori raccomandano algoritmi feed-forward perché stabili e prevedibili; codice ed esempi audio disponibili online.
- **Formulazione** (MathWorks): gain computer con soft knee `x_sc = x_dB` se `x_dB < T − W/2`;
  `x_sc = x_dB + (1/R − 1)(x_dB − T + W/2)² / (2W)` se `T − W/2 ≤ x_dB ≤ T + W/2`; `x_sc = T + (x_dB − T)/R` se
  `x_dB > T + W/2`; `g_c = x_sc − x_dB`. Smoothing: `g_s[n] = α_A g_s[n−1] + (1 − α_A) g_c[n]` se `g_c[n] ≤ g_s[n−1]`
  (attacco), altrimenti con α_R; `α_A = exp(−log(9)/(F_s · T_A))`, `α_R = exp(−log(9)/(F_s · T_R))`; attack = tempo per
  passare dal 10% al 90% del valore finale.
- **Definizione alternativa** (Zölzer, citata in un progetto universitario, SECONDARIA): `g(n) = (1 − k) g(n−1) + k f(n)`,
  `k = 1 − e^{−2.2T/t}` — [White & Dick, U. Rochester 2016](https://hajim.rochester.edu/ece/sites/zduan/teaching/ece472/projects/2016/White_Dick_paper.pdf).
- [NON VERIFICATO sul PDF, da conoscenza del paper secondo le note] Varianti di rilevatore di picco: branching
  (`y[n] = α_A y[n−1] + (1−α_A) x[n]` se `x[n] > y[n−1]`, altrimenti `α_R y[n−1]`), smooth branching (rilascio
  `α_R y[n−1] + (1−α_R) x[n]`), decoupled (`y1[n] = max(x[n], α_R y1[n−1])`, poi `y[n] = α_A y[n−1] + (1−α_A) y1[n]`) e
  smooth decoupled; costante di tempo al 63% (1 − 1/e) con `α = e^{−1/(τ f_s)}`; conclusione a favore di un rilevatore
  "smooth" nel dominio log dopo il gain computer. Da verificare sul testo prima dell'uso.
- **Nota:** le definizioni di "attack time" al 63% e al 10–90% differiscono di un fattore di circa 2,2 (= ln 9).
- **Applicazioni (inferenze delle note):** dichiarare la convenzione dei tempi nel manuale e nel codice; per un de-esser
  il livello in ingresso al gain computer dovrebbe essere una misura relativa (banda sibilante contro banda larga) più
  una confidenza del classificatore, `g_c = f(livello relativo) · confidenza`; lookahead = percorso audio ritardato di L
  campioni con side-chain non ritardato e latenza L dichiarata all'host (in VST3 tramite `IAudioProcessor::getLatencySamples`
  — [doc VST3 SDK](https://steinbergmedia.github.io/vst3_doc/vstinterfaces/classSteinberg_1_1Vst_1_1IAudioProcessor.html),
  pagina non aperta); con attacco di durata circa L il guadagno raggiunge il target all'onset; L va ricalcolato per ogni
  frequenza di campionamento (30 ms = 1323 campioni a 44,1 kHz, 5760 a 192 kHz); lo smoothing nel dominio dB rende i
  tempi indipendenti dalla profondità di riduzione.

### H2. Crossover, ricombinazione e dynamic EQ

- LR4 = cascata di due Butterworth del 2° ordine; le uscite LP e HP sommano a modulo piatto; la somma ha la fase di un
  allpass del 2° ordine — [Wikipedia, Linkwitz–Riley filter](https://Www.Wikipedia.org/wiki/Linkwitz-Riley_filter).
- Con tre o più bande la somma non è più allpass senza compensazione; la soluzione standard aggiunge filtri allpass negli
  stadi successivi — [KVR forum, multiband IIR allpass-sum](https://www.kvraudio.com/forum/viewtopic.php?p=3985874) (le note
  citano anche un documento brevettuale, sezione J).
- La somma resta piatta solo se nessuna banda è modificata: i guadagni per banda sono dove nascono gli errori di
  ricombinazione — [KVR forum](https://www.kvraudio.com/forum/viewtopic.php?p=3986581) (fonte non accademica).
- "Dynamic phase" = dynamic EQ: il segnale non viene diviso e il guadagno è applicato da un filtro su un solo percorso,
  quindi nessun errore di split/recombine (ma non è un processore indipendente per banda) — [KVR forum](https://www.kvraudio.com/forum/viewtopic.php?p=8221618)
  ([OPINIONE] di forum).
- Rassegna accademica individuata ma NON LETTA: "Crossover networks: a review" (Università Politecnica delle Marche) —
  [IRIS UnivPM](https://iris.univpm.it/bitstream/11566/322173/3/Crossover_networks_a_review.pdf).
- **Applicazioni (inferenze e calcoli delle note):** con un guadagno g sulla banda alta di un LR4,
  `Y = AP(e^{jω}) · (|LP| + g|HP|) · X`, cioè uno shelf a fase minima con fase aggiuntiva fissa; con LR2 serve invertire la
  polarità di una banda (`LP − g·HP = (1 − g s²)/(1 + s)²`), altrimenti si ha un notch al crossover già con g = 1. Dynamic
  EQ IIR = latenza zero ma fase che varia con il guadagno; FIR a fase lineare = fase costante ma latenza N/2 e
  pre-ringing, che nella regione 4–10 kHz è verosimilmente mascherato per FIR brevi (ipotesi da verificare con l'ascolto).
  Alternativa senza ricombinazione: `y = x − (1 − g)·HP(x)`, errore nullo a g = 1 per costruzione; con HP del 1° ordine
  si ottiene lo shelf esatto `(g s + 1)/(s + 1)`; con HP Butterworth del 2° ordine `(g s² + √2 s + 1)/(s² + √2 s + 1)`
  compare una lieve sovraelongazione vicino al taglio (circa +0,5 dB a g = 0,5, circa +1,1 dB a g = 0,25). Coefficienti
  IIR tempo-varianti: preferire topologie robuste alla modulazione (per esempio state-variable/TPT; da conoscenza, non
  verificato).
- **Lacuna dichiarata:** nessuna fonte accademica letta quantifica l'udibilità della modulazione di fase di un dynamic EQ
  rispetto al pre-ringing di un FIR nel de-essing.

---

## I. Metriche oggettive

### I1. STOI — Taal, Hendriks, Heusdens & Jensen (2011)

- **Titolo:** An Algorithm for Intelligibility Prediction of Time-Frequency Weighted Noisy Speech
- **Autori, anno:** Taal, Hendriks, Heusdens, Jensen — 2011 (versione ICASSP 2010, pp. 4214–4217)
- **DOI / URL:** IEEE TASLP 19(7):2125–2136, DOI 10.1109/TASL.2011.2114881 — [PDF TU Delft](https://sps.ewi.tudelft.nl/pubs/Taal2011_1.pdf);
  [repository STOI](https://sps.ewi.tudelft.nl/Repository/repitem.php?id=1); [MathWorks stoi](https://kr.mathworks.com/help/audio/ref/stoi.html).
- **Accesso:** PDF e documentazione citati; livello di lettura non dichiarato.
- **Contenuto:** 15 bande di terzo d'ottava ottenute raggruppando bin DFT di circa 25 ms, circa 150–4500 Hz; segmenti di
  correlazione di circa 386 ms (circa 400 ms in altre descrizioni). [NON VERIFICATO: ricampionamento interno a 10 kHz
  nell'implementazione di riferimento.]

### I2. ESTOI — Jensen & Taal (2016)

- **Titolo:** An Algorithm for Predicting the Intelligibility of Speech Masked by Modulated Noise Maskers
- **Autori, anno:** Jensen, J., Taal, C. H. — 2016
- **DOI / URL:** IEEE/ACM TASLP 24(11):2009–2022, DOI 10.1109/TASLP.2016.2585878 — [dblp](https://dblp.uni-trier.de/rec/journals/taslp/JensenT16.html);
  [OpenAlex](https://api.openalex.org/works/doi:10.1109%2FTASLP.2016.2585878).
- **Accesso:** metadati e descrizione (dblp, OpenAlex).
- **Contenuto:** estensione di STOI che non assume indipendenza tra le bande e confronta spettrogrammi completi di
  400 ms; adatta a mascheratori fortemente modulati e a segnali elaborati con pesatura tempo-frequenza.

### I3. POLQA (ITU-T P.863) e PESQ (ITU-T P.862)

- **P.863 (POLQA):** predice la qualità d'ascolto dal narrowband (300–3400 Hz) al fullband (20–20 000 Hz), con due
  modalità (NB e FB); l'edizione 3 ha eliminato il passa-basso iniziale a 14 kHz estendendo l'uso a codec fullband
  (Opus, EVS); il super-wideband (50–14 000 Hz) si simula limitando la banda di riferimento e degradato —
  [ITU-T P.863](https://www.itu.int/ITU-T/recommendations/rec.aspx?rec=P.863); [Wikipedia POLQA](https://en.wikipedia.com/wiki/POLQA).
  P.863.2: valutazione multidimensionale fino al fullband (edizione 05/2024) — [ITU-T P.863.2 TOC](https://www.itu.int/dms_pubrec/itu-t/rec/p/T-REC-P.863.2-202405-I!!TOC-HTM-E.htm).
- **P.862 (PESQ)** narrowband, con modello di cornetta che attenua sotto 300 e sopra 3100 Hz, e **P.862.2** (wideband,
  50–7000 Hz): la famiglia P.862/P.862.1/P.862.2/P.862.3 risulta superata e cancellata il 5 gennaio 2024, con rinvio a
  P.863 — [ITU-T P.862.2](https://www.itu.int/itu-t/recommendations/rec.aspx?rec=9275); [ITU-T, pagina P.862](https://www.itu.int/ITU-T/recommendations/rec.aspx?lang=en&rec=15010).
- **Accesso:** pagine ITU consultate; requisiti d'ingresso dettagliati di P.863 (livelli, allineamento, durata) non letti.

### I4. WER e test d'ascolto

- WER di un riconoscitore automatico come indicatore secondario: nessuna fonte specifica su WER e de-essing trovata.
- Test MUSHRA-like (ITU-R BS.1534): citati nelle note come opzione, non verificati.

### Applicazioni a ZYGOTE DEESS per la sezione I (inferenze delle note)

- STOI ed ESTOI misurano la correlazione degli inviluppi sotto circa 4,5 kHz: un de-esser che agisce solo sopra 5 kHz
  otterrebbe valori vicini a 1,0 anche con un lisping marcato. Utili solo come "guardia" (verificare che la banda vocale
  principale non venga toccata), non come prova di qualità.
- Queste metriche sono intrusive e richiedono un riferimento; nel de-essing il "pulito" non esiste. Strategia: (a)
  confronti relativi tra de-esser alla stessa riduzione media di sibilanza; (b) metriche per segmento etichettato:
  riduzione di energia 4–12 kHz nelle /s ʃ/ contro variazione in /t k p f θ/ e nelle vocali (falsi positivi), durata e
  forma delle fricative preservate; (c) POLQA fullband (48 kHz) solo come indicatore di degradazione globale; (d) test
  d'ascolto MUSHRA-like.
- WER/ASR: la confusione /s/–/f/–/θ/ dopo una riduzione eccessiva potrebbe emergere come errori di riconoscimento;
  indicatore indiretto del lisping, dipendente dal modello ASR (non validato per voce cantata).
- POLQA FB lavora a 48 kHz e STOI/ESTOI ricampionano internamente: i test a 96/192 kHz vanno ricampionati e la scelta
  documentata.
- Lacuna dichiarata: nessuna letteratura trovata che validi STOI, ESTOI o POLQA per il de-essing o per la voce cantata.

---

## J. Open source e brevetti

### J1. Implementazioni open source citate

| Progetto | Cosa riportano le note | Licenza (stato della verifica) | Fonti |
|---|---|---|---|
| Airwindows DeEss, DeEss2, DeEss3, DeBess | DeEss: gratuito, VST/AU, lavora tracciando gli slew rate invece di filtrare per frequenze; DeEss2 indicato come ultima versione; DeEss3 con matematica interna a 80 bit e switch Sense Monitoring; DeBess descritto come open source per Linux/Mac/Windows | DeEss: MIT secondo la fonte; licenza delle versioni nuove non verificata; repository GitHub non aperto | [Synth Anatomy, 2018](https://synthanatomy.com/2018/11/news-airwindows-deess-free-deesser-vst-au-effect-plugin.html); [airwindows DeEss2](https://airwindows.com/deess2); [airwindows DeEss3](https://www.airwindows.com/deess3/); [Ardour Discourse](https://discourse.ardour.org/t/de-esser-plugin-debess-alternative/110258); [airwindows DeBess](https://airwindows.com/debess) |
| Calf Studio Gear – Deesser | Schema classico split/wide con side-chain filtrato (inferenza delle note) | Il repository elenca LGPL-2.1 (più GPL-2.0 in COPYING.GPL); la pagina About dice principalmente GPL e in parte LGPL; Guix: GPL 2+ · LGPL 2.1+; licenza per file del Deesser non verificata | [GitHub calf](https://github.com/calf-studio-gear/calf); [Calf About](https://calf-studio-gear.org/doc/About.html); [Guix](https://packages.guix.gnu.org/packages/calf) |
| LSP (Linux Studio Plugins) | Utenti usano il Multiband Compressor come de-esser attivando solo la banda alta | Non verificata | [Ardour Discourse](https://discourse.ardour.org/t/this-is-the-best-open-source-de-esser-plugin/107235) |
| x42 | Nessun de-esser trovato; solo x42 scope usato per visualizzarne l'effetto | — | [Ardour Discourse](https://discourse.ardour.org/t/this-is-the-best-open-source-de-esser-plugin/107235) |
| TAP DeEsser (LADSPA) | Secondo il manuale (snippet) le impostazioni per "shh" valgono anche per "ch", "th" e per le consonanti dure t, d, k: condividono la banda del detector | Non riportata | [TAP docs](https://sources.debian.org/data/main/t/tap-plugins-doc/20140526-4/ladspa/deesser.html) |

Inferenze delle note: Airwindows è da studiare per l'idea di un detector basato su slew/derivata a latenza zero, Calf per
lo schema classico split/wide; da studiare per struttura, non per copiare codice. La compatibilità di ciascun file con la
licenza AGPL-3.0 del progetto va verificata file per file (le note dichiarano: nessun parere legale). Codice dei de-esser
non letto.

### J2. Brevetti individuati (solo numeri e titoli; nessuna analisi delle rivendicazioni, nessun parere legale)

| Numero | Titolo (come riportato nelle note) | Fonte |
|---|---|---|
| US 6,373,953 B1 | Apparatus and method for De-esser using adaptive filtering algorithms | [Google Patents](https://patents.google.com/patent/US6373953) |
| US 11,322,170 B2 | Audio de-esser independent of absolute signal level | [USPTO PDF](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/11322170) |
| EP 3692530 B1 | Audio de-esser independent of absolute signal level | [EPO](https://data.epo.org/gpi/EP3692530B1) |
| US 2022/0262387 A1 | Titolo non riportato nelle note | Nessun link nelle note |
| US 12,051,435 | Audio de-esser independent of absolute signal level | [USPTO PDF](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/12051435) |
| US 12,462,826 B2 | Titolo non riportato nelle note | [USPTO Official Gazette](https://patentsgazette.uspto.gov/week44/OG/html/1540-1/US12462826-20251104.html) |
| US 10,770,051 | Apparatus and method for harmonic-percussive-residual sound separation using a structure tensor on spectrograms (titolo da risultato di ricerca) | [USPTO PDF](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/10770051) |
| US 7,206,419 | Titolo non riportato nelle note | [USPTO PDF](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/7206419) |
| USPTO 12682912 | Titolo non riportato nelle note (documento visto solo come snippet) | [USPTO PDF](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/12682912) |

La ricerca brevettuale delle note non è esaustiva (solo i risultati principali USPTO/EPO). Ogni valutazione di questi
documenti rispetto al progetto spetta a un consulente qualificato.

---

## K. Riepilogo per livello di accesso

| Livello | Schede |
|---|---|
| TESTO COMPLETO (dichiarato nelle note) | A1 Jongman et al. 1998 (working paper, scansione); A5 Koenig et al. 2013 (PMC) |
| TESTO CONSULTATO (dettagli interni citati) | A6 Wong & Munson 2025; B3 Monson et al. 2014; C4 Peeters et al. 2011; D1 FitzGerald 2010; D2 Driedger et al. 2014; E1 Smith III (SASP); E2 documentazione SciPy; F1 Bello et al. 2005; F3 Böck et al. 2012; G4 Ries et al. (PMC2676627) |
| ABSTRACT | A2 Jongman et al. 2000; A3 Forrest et al. 1988 (più sintesi secondaria); A7 Reidy 2015; A8 Stevens et al. 1992; A9 Pirello et al. 1997; A10 Howell & Rosen 1983; B2 Stelmachowicz et al. 2001; B4 Monson et al. 2012; B5 Maniwa et al. 2009; C1 Ali et al. 2001; C2 Weigelt et al. 1990; E3 Wang et al. 2022 (pagina arXiv /abs) |
| SECONDARIA | A4 Shadle 2023; tabella A11; B1 Heinz & Stevens 1961; tabella B6; Griffin & Lim 1984 (E2); Ono et al. 2008, Tachibana et al., Levine & Smith III 1998 (D6); G1 Glasberg & Moore 1990; G2 Zwicker & Terhardt 1980; G3 Schroeder et al. 1979; Zölzer (H1, via White & Dick) |
| NON LETTO o in gran parte [NON VERIFICATO] | D4 Stylianou 2001; E7 Hohmann 2002; F2 Dixon 2006; G6 Jesteadt et al. 1982; H1 Giannoulis et al. 2012 (formule via MathWorks, varianti dei rilevatori non verificate); Peeters 2004 (C5); lavoro HAL sulle fricative russe (A11); rassegna UnivPM sui crossover (H2); paper DAFx 2013 sulla separazione del basso (D6) |
| Livello non dichiarato nelle note | D3 Serra & Smith III 1990; D5 Cappé 1994; E4 lavori arXiv sulle finestre asimmetriche; E5 Holighaus et al. 2013; E6 Necciari et al. 2016; reti a bassa latenza (D6); Kazazis et al. 2017 (C5); G5 PMC4368652; I1 STOI (PDF citato); I2 ESTOI (metadati) |

Fonti di settore e documentazione non accademica (forum KVR, Wikipedia, MathWorks, pagine ITU, documentazione VST3)
sono indicate nelle schede con la loro natura; le opinioni di forum sono marcate [OPINIONE].

### Lacune trasversali dichiarate dalle note

- Nessuno studio peer-reviewed trovato che misuri direttamente l'effetto di un de-esser su chiarezza, naturalezza o
  lisping percepiti, né sulla sibilanza percepita come fastidiosa nel canto.
- Valori in ms dei rise time (Howell & Rosen 1983; Gerstman 1957) e durate tipiche dei burst di /t k/: non recuperati.
- Rapporto armoniche/rumore (HNR) misurato in /z/ di parlato o canto: non trovato.
- Pesi numerici delle funzioni di band-importance ANSI S3.5-1997 (SII): non estratti.
- Classificatori moderni (reti neurali, MFCC) per fricative su parlato e canto: non cercati.
- Robustezza al rumore di fondo dei singoli descrittori su voce: nessuna fonte primaria.
- Forma quantitativa dell'inviluppo (tempi di salita e discesa in ms) di /s/ nel parlato connesso: non trovata.
