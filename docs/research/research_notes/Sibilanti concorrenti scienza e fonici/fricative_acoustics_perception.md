# Acustica fonetica e percezione di fricative e sibilanti (base scientifica per ZYGOTE DEESS)

> Note di ricerca in italiano (titoli e citazioni in lingua originale). Ogni dato numerico riporta la fonte inline.
> Stato: completo (ricerca chiusa il 2026-12-20, budget di circa 25 minuti). Le sezioni 1-8 seguono le domande chiave dell'incarico.
> Legenda: M1 = centroide (media spettrale), M2 = varianza, M3 = skewness (asimmetria), M4 = kurtosis (curtosi);
> "sibilanti" = /s z ʃ ʒ/ (+ affricate /tʃ dʒ/); "non sibilanti" = /f v θ ð/.

## 1. Jongman, Wayland & Wong (2000), "Acoustic characteristics of English fricatives" (JASA 108(3)): metodi e valori misurati

### Takeaway
Su 20 parlanti (10 F, 10 M) x 8 fricative x 6 vocali x 3 ripetizioni (2880 token), tutte le misure tranne le locus equation separano sibilanti da non sibilanti; picco spettrale, momenti spettrali e ampiezza (normalizzata e relativa) separano tutti e quattro i luoghi. Valori chiave (versione working paper 1998, stesso corpus): picco /s z/ = 6882 Hz contro /ʃ ʒ/ = 3712 Hz; ampiezza del rumore meno ampiezza vocalica = -10 dB (/s z/) e -9,1 dB (/ʃ ʒ/) contro -17/-18 dB (non sibilanti); durata sibilanti circa 148-150 ms contro 123-126 ms.

### Cited Findings
**Scheda bibliografica.** Jongman A., Wayland R., Wong S. (2000), "Acoustic characteristics of English fricatives", J. Acoust. Soc. Am. 108(3 Pt 1):1252-1263, DOI 10.1121/1.1288413, PMID 11008825 — [PubMed](https://pubmed.ncbi.nlm.nih.gov/11008825/); [DOI](https://doi.org/10.1121/1.1288413). Versione preliminare con le sole misure statiche: Jongman, Wayland & Wong (1998), "Acoustic Characteristics of English Fricatives: I. Static Cues", working paper Cornell (la serie non è nominata nella pagina Zenodo; il nome file "wpcpl12" suggerisce Working Papers of the Cornell Phonetics Laboratory vol. 12; pagine 195-205 secondo la scansione), DOI 10.5281/zenodo.3733338 (CC BY-NC-ND 4.0) — [Zenodo](https://zenodo.org/records/3733338). Nota: il PDF del JASA (CORE, KU ScholarWorks) era bloccato (HTTP 403) al momento della ricerca; i numeri sotto vengono dal working paper (scansione letta pagina per pagina) e dall'abstract JASA. Dove il JASA finale potrebbe differire lo segnalo.

**Problema.** Nessuna singola metrica classificava con alta accuratezza il luogo di articolazione delle fricative; confronto su larga scala di indici statici (picco spettrale, momenti, durata del rumore, ampiezza normalizzata, F2 onset) e dinamici (ampiezza relativa, locus equation) — [PubMed abstract](https://pubmed.ncbi.nlm.nih.gov/11008825/).

**Metodo (dal working paper, stesso corpus).**
- 20 parlanti americani (10 F, 10 M), studenti Cornell; /f v θ ð s z ʃ ʒ/ iniziali in sillabe CVC (C finale sempre /p/) con 6 vocali /i e æ ɑ o u/, frase cornice "Say ___ again", 3 ripetizioni = 144 token per parlante — [Jongman et al. 1998, pp. 197-198](https://zenodo.org/records/3733338).
- Microfono Electro-Voice RE20 a 15 cm e 45 gradi dall'angolo della bocca (per evitare che il flusso d'aria colpisca la capsula), tono di calibrazione registrato; campionamento 22 kHz, 16 bit; analisi in Waves+/ESPS — [Jongman et al. 1998, p. 198](https://zenodo.org/records/3733338).
- Segmentazione: onset = prima comparsa di energia ad alta frequenza nello spettrogramma e/o rapido aumento degli zero crossing; offset (sorde) = minimo di intensità prima dell'inizio della periodicità vocalica; offset (sonore) = zero crossing del periodo che precede il primo periodo con forma d'onda cambiata — [Jongman et al. 1998, p. 198](https://zenodo.org/records/3733338).
- Picco spettrale = picco di ampiezza massima dello spettro FFT, finestra Hamming da 40 ms al centro del rumore, pre-enfasi 98%; LPC a 24 poli usato solo come controllo — [Jongman et al. 1998, p. 199](https://zenodo.org/records/3733338).
- Ampiezza: RMS in dB su tutto il rumore; normalizzata come (fricativa - vocale), con l'ampiezza vocalica = RMS su 3 periodi consecutivi nel punto di massima ampiezza della vocale — [Jongman et al. 1998, p. 199](https://zenodo.org/records/3733338).

**Risultati numerici (working paper 1998).**

| Luogo | Picco spettrale (Hz) | Durata frizione (ms) | Ampiezza rumore (dB) | Ampiezza vocale (dB) | Differenza (dB) |
|---|---|---|---|---|---|
| labiodentali /f v/ | 7678 | 123 | 59,4 | 76,4 | -17 |
| interdentali /θ ð/ | 7503 | 126 | 58,7 | 76,7 | -18 |
| alveolari /s z/ | 6882 | 148 | 66,3 | 76,3 | -10 |
| palato-alveolari /ʃ ʒ/ | 3712 | 150 | 67,3 | 76,4 | -9,1 |

Fonte della tabella: [Jongman et al. 1998, Tabelle 1-3, pp. 199-201](https://zenodo.org/records/3733338) (medie su vocali, sonorità e sesso).
- Picco: effetto principale del luogo F(3, 2498) = 327,69, p < 0,0001; /ʃ ʒ/ diverso da tutti, /s z/ diverso da /f v/ e /θ ð/; /f v/ e /θ ð/ NON diversi (p > 0,208). Sesso: picco medio F 6809 Hz vs M 6066 Hz, F(1, 2498) = 55,06; nessun effetto di sonorità o vocale — [Jongman et al. 1998, p. 199](https://zenodo.org/records/3733338).
- Durata: sorde 171 ms vs sonore 102 ms, F(1, 3094) = 2478,0; F 139 ms vs M 135 ms; effetto della vocale: davanti a /u/ 149 ms, /i/ 143, /o/ 138, /e/ 136, /ɑ/ 129, /æ/ 126 ms — [Jongman et al. 1998, p. 200](https://zenodo.org/records/3733338).
- Ampiezza normalizzata: tutti e quattro i luoghi diversi tra loro, F(3, 3094) = 1489,51; sonore -15,9 dB vs sorde -11,1 dB rispetto alla vocale; nessun effetto del sesso — [Jongman et al. 1998, pp. 200-201](https://zenodo.org/records/3733338).
- Letteratura precedente citata dagli autori: le sibilanti /s ʃ/ hanno ampiezza maggiore di 10-15 dB rispetto a /f θ/; /ʃ ʒ/ ha picco a circa 2,5-3 kHz (spesso coincidente con F3 della vocale seguente), /s z/ intorno a 4-5 kHz; /f v θ ð/ spettro piatto senza picco dominante — [Jongman et al. 1998, pp. 196-197](https://zenodo.org/records/3733338).
- Dall'abstract JASA 2000: tutte le misure tranne le locus equation separano sibilanti da non sibilanti; picco spettrale, momenti spettrali, ampiezza normalizzata e relativa separano tutti e quattro i luoghi nonostante la variazione di parlante, vocale e sonorità — [PubMed](https://pubmed.ncbi.nlm.nih.gov/11008825/).

### Inferences
- Per un de-esser: la regola "sibilante = rumore forte (ampiezza vicina a quella della vocale, circa -10 dB) + picco spettrale definito" è più robusta della sola frequenza, perché /f θ/ hanno picchi "alti" (7,5-7,7 kHz in media) ma energia 7-8 dB più bassa e spettro piatto. Un detector basato solo su "energia sopra 6-7 kHz" rischia falsi positivi su /f θ/ e sui respiri.
- Il picco di /ʃ/ (circa 3,7 kHz) cade in banda di presenza vocale: un de-esser a banda fissa tarato su /s/ (6-8 kHz) non controlla /ʃ/, mentre uno tarato in basso intacca formanti e brillantezza della vocale.
- La differenza sorda/sonora (-11,1 vs -15,9 dB) suggerisce soglie relative diverse per /s/ e /z/.

### Gaps
- Non ho potuto leggere le tabelle del JASA 2000 (momenti M1-M4 per finestra, ampiezza relativa, F2 onset, locus equation, accuratezza dell'analisi discriminante) perché il PDF era bloccato; le sezioni 2 e 8 riportano quanto recuperato da fonti secondarie (es. M1 separa /s/ da /ʃ/ con alta accuratezza secondo Wong & Munson 2025; donne con M2 maggiore, L3 minore, L4 maggiore e durata relativa alla sillaba minore secondo Koenig et al. 2013). Da verificare sul testo JASA prima di citare valori di momenti attribuiti a Jongman et al. (2000).
- Nel working paper l'F del luogo per la durata è stampato identico a quello del picco (327,69): probabile refuso dell'originale.

## 2. Altri studi su momenti spettrali e classificazione; range tipici dei picchi di /s/ e /ʃ/ per uomini, donne e bambini

### Takeaway
I momenti spettrali (Forrest et al. 1988) separano bene /s/ da /ʃ/ (fino al 98% di classificazione corretta delle sole sibilanti sorde con spettri in Bark) ma non le quattro classi (non oltre l'80%); la letteratura recente (Shadle 2023; Koenig et al. 2013; Wong & Munson 2025) mostra che il picco di frequenza nella banda media (F_M, 3-7 kHz uomini, 3-8 kHz donne, fino a 3-9 kHz per bambini piccoli) è una misura più fedele all'articolazione e alla percezione di M1. Valori tipici: /s/ adulto con picco più basso tra 3,5 e 5 kHz ma energia principale sopra 4 kHz; F_M di /s/ in adolescenti circa 4,4-4,8 kHz (maschi) e 5,7-6,3 kHz (femmine); M1 di /s/ a metà fricativa, sempre negli adolescenti in contesto non labiale, circa 6,0 kHz (maschi) e 7,6 kHz (femmine); nei bambini di 2,5-3,5 anni F_M(3-9 kHz) circa 6,8 kHz per [s] e 4,6 kHz per [ʃ].

### Cited Findings
**Forrest, Weismer, Milenkovic & Dougall (1988)**, "Statistical analysis of word-initial voiceless obstruents: preliminary data", J. Acoust. Soc. Am. 84(1):115-123, DOI 10.1121/1.396977, PMID 3411039 — [PubMed](https://pubmed.ncbi.nlm.nih.gov/3411039/); [DOI](https://doi.org/10.1121/1.396977).
- Metodo: parole monosillabiche con ostruente sorda iniziale, 6 ripetizioni nella frase "I can say ___ again", 10 parlanti; FFT con finestra Hamming da 20 ms ogni 10 ms dall'onset fino al terzo ciclo della vocale; ogni FFT trattata come distribuzione di probabilità da cui si calcolano media, varianza, skewness, kurtosis, su spettri lineari e in Bark; analisi discriminante — [PubMed abstract](https://pubmed.ncbi.nlm.nih.gov/3411039/).
- Formula (come descritta da Koenig et al. 2013): spettro normalizzato in modo che le ampiezze sommino a 1; M1 = media; momenti 2-4 centrati (si sottrae M1); M3 e M4 normalizzati da M2 per ottenere i coefficienti di skewness (L3) e kurtosis (L4) — [Koenig et al. 2013, PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC4457315/).
- Risultati: occlusive sorde 92% corrette con aspetti dinamici; modello addestrato sui maschi classifica circa 94% delle occlusive femminili; fricative sorde a quattro luoghi non oltre 80%; sole sibilanti sorde 98% con momenti da spettri Bark; il modello regge tra i sessi — [PubMed abstract](https://pubmed.ncbi.nlm.nih.gov/3411039/). /s/ e /ʃ/ discriminate già nei primi 20 ms del rumore (83% momenti lineari, 98% Bark), L3 il predittore principale — [Koenig et al. 2013 (sintesi di Forrest et al.)](https://pmc.ncbi.nlm.nih.gov/articles/PMC4457315/).
- Limiti: corpus piccolo (10 parlanti, 14 parole, 6 ripetizioni); nessuna media spettrale; /f/ e /θ/ non distinti — [Koenig et al. 2013](https://pmc.ncbi.nlm.nih.gov/articles/PMC4457315/); [Shadle 2023 via abstract riportato da McGill](https://mcling.blogs.mcgill.ca/p-group-2-12-massimo-lipari/).

**Shadle (2023)**, "Alternatives to moments for characterizing fricatives: Reconsidering Forrest et al. (1988)", J. Acoust. Soc. Am. 153:1412-1426 (testo completo non consultato; coautori non verificati: le fonti trovate nominano solo Shadle) — citato in [Wong & Munson 2025](https://pmc.ncbi.nlm.nih.gov/articles/PMC12499953/).
- Critiche ai momenti: assenza di media spettrale, necessità di normalizzare l'ampiezza, correlazione tra coppie di momenti; i momenti descrivono solo scostamenti dalla forma gaussiana e non consentono inferenze dirette sulle variabili articolatorie — [sintesi dell'abstract, McGill](https://mcling.blogs.mcgill.ca/p-group-2-12-massimo-lipari/).
- Alternativa proposta: picco nella banda media F_M come misura della risonanza della cavità anteriore (luogo di articolazione); Shadle et al. (2023) definiscono la banda media 3-7 kHz per i maschi e 3-8 kHz per le femmine, sconsigliando 9 kHz perché il picco massimo in quella banda spesso non è la risonanza più bassa della cavità anteriore — [Wong & Munson 2025](https://pmc.ncbi.nlm.nih.gov/articles/PMC12499953/).

**Koenig, Shadle, Preston & Mooshammer (2013)**, "Toward improved spectral measures of /s/: results from adolescents", J. Speech Lang. Hear. Res. 56(4):1175-1189, DOI 10.1044/1092-4388(2012/12-0038), PMID 23785194 — [PMC full text](https://pmc.ncbi.nlm.nih.gov/articles/PMC4457315/).
- Metodo: 12 adolescenti 10-15 anni (6 F, 6 M), 620 /s/ da parole e parlato connesso; campionamento 22 kHz; finestre da 25 ms a inizio, centro e fine (b, m, e) della /s/; spettri multitaper (8 taper); nessuna pre-enfasi; esclusione sotto 550 Hz (rumore e armoniche della sonorità; circa 10% dei token con sonorità che persiste 30 ms o più nella fricativa) — [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC4457315/).
- Bande e misure: bassa 550-3000 Hz, media 3000-7000 Hz, alta 7000-11025 Hz; Freq_M = frequenza del picco di ampiezza nella banda media; AmpD_M-LMin = picco medio meno minimo in banda bassa ("grado di sibilanza"); LevelD_M-H = livello banda media meno livello banda alta; ΔFreq = (Freq_M(b)+Freq_M(m))/2 - Freq_M(e) — [PMC, Tabella 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC4457315/).
- Momenti a metà /s/ (contesto non labiale): M1 F 7643 Hz, M 5985 Hz; M2 (in Hz, deviazione) F 1492, M 1675; L3 F -0,836, M 0,342; L4 F 2,181, M 0,445. Contesto labiale: M1 F 7306, M 5605 Hz. Inizio e fine hanno M1 più bassi (es. F non labiale: 6260 b, 6507 e) — [PMC, Tabella 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC4457315/).
- Freq_M (b/m/e): F non labiale 5727/6320/5953 Hz; M non labiale 4593/4843/4672 Hz; F labiale 5176/5742/5030; M labiale 4118/4401/3857 Hz. ΔFreq circa 19-64 Hz in contesto non labiale contro 424-456 Hz in contesto labiale — [PMC, Tabella 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC4457315/).
- AmpD_M-LMin: circa 21-23 dB all'inizio, 27-30 dB a metà, 21-24 dB alla fine (aumento di circa 6-10 dB verso il centro); negli adulti 28-45 dB a metà e aumento di 5-15 dB (Shadle 2012; Jesus & Shadle 2002); per le sibilanti adulte 20-45 dB (Shadle 1985) — [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC4457315/).
- LevelD_M-H: femmine negative a metà (-4,55 dB non labiale) cioè più energia sopra 7 kHz che in 3-7 kHz; maschi positive (+3,53 dB) — [PMC, Tabella 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC4457315/).
- Le ragazze avevano /s/ in media 21 ms più brevi dei ragazzi — [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC4457315/).
- Contesto: negli adulti /s/ ha i picchi più bassi tra 3,5 e 5 kHz e gran parte dell'energia sopra 4 kHz (Behrens & Blumstein 1988 e altri); Strevens (1960) notò energia considerevole sopra 8 kHz in alcuni parlanti, per cui campionare a 16 kHz o meno perde informazione; nelle donne adulte M1 e picchi di /s/ sono più alti (Jongman et al. 2000; Maniwa et al. 2009; Schwartz 1968), M2 maggiore, L3 minore, L4 maggiore — [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC4457315/).
- Bambini: rispetto agli adulti, a 3-7 anni M1 più alto per /ʃ/ e più basso per /s/, per cui il contrasto /s/-/ʃ/ è meno marcato (Nittrouer et al. 1989) — [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC4457315/).

**Wong & Munson (2025)**, "Beyond spectral moments: Validating alternative measures of sibilant fricatives using listener ratings of children's speech", rivista ASA/AIP (formato lettera breve; sede esatta, JASA o JASA Express Letters, non verificata), DOI 10.1121/10.0039497, PMID 41032108 — [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC12499953/).
- 63 bambini di 2,5-3,5 anni, 1193 token di /s/ e /ʃ/, 76 ascoltatori adulti, 33652 valutazioni su scala analogica visiva (VAS) s-sh; spettri medi su 6 finestre da 15 ms nell'80% centrale, passa-alto a 300 Hz, nessuna pre-enfasi — [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC12499953/).
- Medie: [s] M1 6976 Hz, F_M(3-7) 5640, F_M(3-8) 6403, F_M(3-9) 6769 Hz; [ʃ] M1 4913 Hz, F_M(3-7) 4256, F_M(3-9) 4558 Hz; produzioni intermedie nel mezzo — [PMC, Tabella 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC12499953/).
- F_M predice le valutazioni meglio di M1 (AIC più basso); migliore la banda 3-9 kHz; circa 5% dei token con "salto" sospetto del picco sopra 8 kHz — [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC12499953/).

**Reidy (2015)**, "A comparison of spectral estimation methods for the analysis of sibilant fricatives", J. Acoust. Soc. Am. 137(4), DOI 10.1121/1.4915064, PMID 25920873: il metodo di stima (pre-enfasi, stimatore a bassa varianza come il multitaper) cambia i valori di centroide e "grado di sibilanza" ma nessuno dei quattro contrasti linguistici testati — [PubMed abstract](https://pubmed.ncbi.nlm.nih.gov/25920873/).

### Inferences
- Per ZYGOTE DEESS: la frequenza della sibilante varia di circa 1,5 kHz tra uomini e donne e ancora di più tra adulti e bambini; un detector a frequenza fissa sbaglia su voci diverse. Serve un detector adattivo che stimi F_M per parlante (es. picco nella banda 3-8/9 kHz mediato su più finestre) e normalizzi la banda di intervento.
- AmpD_M-LMin (picco medio meno minimo in banda bassa, 20-45 dB nelle sibilanti adulte) è un indice di "sibilanza" economico e calcolabile in realtime: distingue la sibilante (picco netto) dal rumore piatto di /f θ/ e dai respiri.
- Usare medie su più finestre o stimatori multitaper: le stime su una sola FFT sono rumorose (Koenig et al. 2013; Reidy 2015).

### Gaps
- Testo completo di Shadle (2023) e di Maniwa, Jongman & Wade (2009) non consultato; per Maniwa et al. ho solo l'abstract (vedi sezione 6).
- Mancano valori adulti per sesso con F_M (le tabelle adulte di Jongman 2000 per sesso non erano accessibili; ho solo il picco medio F 6809 vs M 6066 Hz su tutte le fricative).

## 3. Struttura temporale delle fricative (durata, attacco/rilascio, inviluppo, evoluzione del rumore, transizioni fricativa-vocale)

### Takeaway
Le sibilanti sono lunghe (circa 150 ms in sillabe CV lette, contro circa 125 ms per /f θ/) e non stazionarie: il "grado di sibilanza" (picco medio rispetto al minimo in banda bassa) cresce di 5-15 dB dall'inizio al centro e poi ricade; il picco principale si abbassa verso la fine in contesto labiale (ΔFreq circa 0,4-0,5 kHz). Le sorde durano molto più delle sonore (171 vs 102 ms).

### Cited Findings
- Durate (CV iniziali, frase cornice): sibilanti 148-150 ms vs non sibilanti 123-126 ms; sorde 171 ms vs sonore 102 ms; la durata varia con la vocale seguente (149 ms davanti a /u/, 126 ms davanti a /æ/) — [Jongman et al. 1998, Tab. 2](https://zenodo.org/records/3733338).
- Gli autori ritengono la durata un indice secondario del luogo: l'identificazione del luogo è già abbastanza accurata dai primi 20 ms di fricative naturali (Jongman 1989) e la durata non sembra un indice importante neanche della sonorità in posizione iniziale — [Jongman et al. 1998, p. 202](https://zenodo.org/records/3733338).
- Evoluzione interna di /s/: all'onset c'è già abbastanza rumore per eccitare il picco principale e creare l'antirisonanza in bassa frequenza; verso il centro la riduzione dell'energia bassa e l'aumento di quella media alzano AmpD_M-LMin; al rilascio le condizioni tornano simili all'onset. Valori: +6-10 dB dall'inizio al centro negli adolescenti (27-30 dB a metà), +5-15 dB negli adulti (28-45 dB a metà) — [Koenig et al. 2013](https://pmc.ncbi.nlm.nih.gov/articles/PMC4457315/).
- Il livello in banda alta (sopra 7 kHz) rispetto alla banda 3-7 kHz cresce a metà fricativa (LevelD_M-H minimo al centro), cioè lo spettro si "alza" al centro della sibilante — [Koenig et al. 2013, Tab. 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC4457315/).
- Base aeroacustica: con l'aumento della velocità delle particelle d'aria nella costrizione il rumore cresce in ampiezza soprattutto sopra circa 3 kHz (Jesus & Shadle 2002; Shadle 1985, 2012; Shadle & Mair 1996) — [Koenig et al. 2013](https://pmc.ncbi.nlm.nih.gov/articles/PMC4457315/).
- Coarticolazione: in contesto labiale (vocale arrotondata) il picco medio scende, e l'effetto cresce verso la fine della fricativa (anticipazione): ΔFreq 424-456 Hz in contesto labiale vs 19-64 Hz non labiale; prima di /u/ il picco di /s/ è più basso che prima di vocali non arrotondate — [Koenig et al. 2013](https://pmc.ncbi.nlm.nih.gov/articles/PMC4457315/).
- Le stime su una singola FFT sono temporalmente precise ma con grande errore per la natura casuale del rumore di frizione; le medie su più DFT o i multitaper riducono la varianza — [Koenig et al. 2013](https://pmc.ncbi.nlm.nih.gov/articles/PMC4457315/); [Reidy 2015](https://pubmed.ncbi.nlm.nih.gov/25920873/).
- Le proprietà spettrali sono relativamente stabili lungo il rumore, con picchi alti più probabili a metà e alla fine (Behrens & Blumstein 1988a, citato) — [Jongman et al. 1998, p. 198-199](https://zenodo.org/records/3733338).
- Transizioni fricativa-vocale: lo studio JASA 2000 misura F2 onset e locus equation; le locus equation NON separano sibilanti e non sibilanti — [Jongman et al. 2000, abstract PubMed](https://pubmed.ncbi.nlm.nih.gov/11008825/). In bambini e adulti di lingua inglese F2 onset non è necessario per distinguere /s/ da /ʃ/ (Li 2012), mentre lo è in giapponese — [Wong & Munson 2025](https://pmc.ncbi.nlm.nih.gov/articles/PMC12499953/).

### Inferences
- Per il de-esser: inviluppo tipico della sibilante = rampa di qualche decina di ms, plateau con spettro più "sibilante" al centro, rilascio verso la vocale. Un attacco del detector troppo lento lascia passare i primi 20-30 ms; troppo veloce (senza lookahead) taglia l'onset che porta già l'informazione del luogo (primi 20 ms). Lookahead di circa 5-20 ms e rilascio sul fronte di salita della periodicità vocalica sono coerenti con questi dati (deduzione, non misurata qui).
- La durata è un indice debole di identità ma utile come vincolo: un evento di rumore ad alta frequenza molto breve (meno di circa 30-40 ms) è più probabilmente un burst di occlusiva che una sibilante (vedi sezione 5).

### Gaps
- Non ho trovato in questo giro dati quantitativi sulla forma dell'inviluppo di ampiezza (tempi di salita/discesa in ms) di /s/ in parlato connesso, a parte i rise time delle affricate (sezione 5).

## 4. Fricative sonore e sorde (/z/ vs /s/): sonorità durante la frizione, miscela periodico + rumore

### Takeaway
/z/ è più breve (circa 100 ms) e circa 5 dB più debole rispetto alla vocale di /s/; la sonorità è spesso parziale e gli ascoltatori decidono la sorda/sonora in base all'intervallo senza vibrazione glottale (oltre circa 60 ms = sorda), non alla sola presenza di rumore.

### Cited Findings
- Fricative sonore -15,9 dB rispetto alla vocale contro -11,1 dB per le sorde; durata 102 vs 171 ms; il picco spettrale NON dipende dalla sonorità (nessun effetto principale) — [Jongman et al. 1998](https://zenodo.org/records/3733338).
- **Stevens, Blumstein, Glicksman, Burton & Kurowski (1992)**, "Acoustic and perceptual characteristics of voicing in fricatives and fricative clusters", J. Acoust. Soc. Am. 91(5):2979-3000, DOI 10.1121/1.402933, PMID 1629490: la vibrazione glottale dura più a lungo nell'intervallo ostruente per le sonore; transizioni di F1 più estese vicino alle sonore; con fricative adiacenti di sonorità diversa si può avere assimilazione completa; percettivamente gli ascoltatori valutano l'intervallo senza vibrazione glottale, che deve superare circa 60 ms perché la fricativa intervocalica sia giudicata sorda (con piccola correzione per il troncamento di F1) — [PubMed](https://pubmed.ncbi.nlm.nih.gov/1629490/); [DOI](https://doi.org/10.1121/1.402933).
- **Pirello, Blumstein & Kurowski (1997)**, "The characteristics of voicing in syllable-initial fricatives in American English", J. Acoust. Soc. Am. 101(6):3754-3765, DOI 10.1121/1.418334, PMID 9193062: /f v s z/ con 5 vocali, 4 parlanti; la sonorità della consonante precedente influenza solo le prime decine di ms; una misura della presenza/assenza di eccitazione glottale ai confini acustici del rumore classifica correttamente il 93% delle fricative per sonorità — [PubMed](https://pubmed.ncbi.nlm.nih.gov/9193062/); [DOI](https://doi.org/10.1121/1.418334).
- Circa il 10% delle /s/ di adolescenti in lettura/ripetizione mostrava sonorità che persiste 30 ms o più dentro la fricativa (dopo suoni sonori) — [Koenig et al. 2013](https://pmc.ncbi.nlm.nih.gov/articles/PMC4457315/).

### Inferences
- Per il detector: in /z/ e /ʒ/ coesistono armoniche (f0 e prime armoniche sotto circa 500-600 Hz) e rumore ad alta frequenza; un rilevatore che richieda "assenza di periodicità" mancherebbe /z/. Meglio un indice di sibilanza calcolato sopra circa 550 Hz (come Koenig et al.) o sopra 2-3 kHz, indipendente dalla sonorità.
- Poiché /z/ è circa 5 dB più debole e più breve, una soglia fissa tarata su /s/ lascia /z/ quasi intatta: spesso è desiderabile (meno lisping), ma va documentato.

### Gaps
- Non ho trovato valori del rapporto armoniche/rumore (HNR) misurato in /z/ di parlato o canto.

## 5. Affricate /tʃ dʒ/ vs fricative vs burst occlusivi /t k/: tempo di salita e durata

### Takeaway
Affricate e occlusive hanno un'energia che sale molto più rapidamente delle fricative: la velocità di salita del log-RMS (rate of rise, ROR) più lo zero-crossing rate separano occlusive+affricate da fricative sorde con il 96,8% di accuratezza; ma il tempo di salita assoluto dipende dal materiale (frasi, parole, sillabe), per cui nessuna soglia fissa in ms è universale.

### Cited Findings
- **Howell & Rosen (1983)**, "Production and perception of rise time in the voiceless affricate/fricative distinction", J. Acoust. Soc. Am. 73(3):976-984, DOI 10.1121/1.389023, PMID 6841824: misurati i rise time di affricate e fricative sorde in frasi, parole isolate e sillabe senza senso; affricate con rise time significativamente più brevi delle fricative; i rise time variano col tipo di materiale e sono più lunghi di quelli di Gerstman (1957); il confine percettivo (continuo di rise time, stimoli verbali e non verbali) cambia sostanzialmente con l'intervallo di rise time presentato, quindi nessuna sensibilità uditiva a un singolo valore spiega la distinzione — [PubMed](https://pubmed.ncbi.nlm.nih.gov/6841824/); [DOI](https://doi.org/10.1121/1.389023).
- **Weigelt, Sadoff & Miller (1990)**, "Plosive/fricative distinction: the voiceless case", J. Acoust. Soc. Am. 87(6):2729-2737, DOI 10.1121/1.399063, PMID 2373806: tre misure dalla forma d'onda (zero-crossing rate, log RMS, derivata temporale del log RMS = ROR); il primo picco significativo del contorno ROR è il classificatore primario; 1364 token in posizione iniziale, mediana e finale; addestramento su 4 parlanti (360 token), test sul resto: 96,8% di classificazione corretta occlusive (incluse affricate) vs fricative — [PubMed](https://pubmed.ncbi.nlm.nih.gov/2373806/); [DOI](https://doi.org/10.1121/1.399063).
- Durate di riferimento delle fricative in CV lette: 123-150 ms secondo il luogo, sorde 171 ms — [Jongman et al. 1998](https://zenodo.org/records/3733338) (per confronto con il rumore più breve delle affricate e dei burst).

### Inferences
- Per ZYGOTE DEESS: la ROR (dB/ms) del livello in banda alta è un indice semplice e realtime per distinguere il burst di /t k/ e l'attacco di /tʃ/ (salita ripida, rumore breve) dalla /s/ (salita graduale, rumore lungo). Un de-esser che vuole preservare i transienti consonantici dovrebbe ridurre o ritardare la riduzione sugli eventi con ROR alta e durata breve, e agire sulla parte stazionaria successiva (la frizione di /tʃ/ è comunque sibilante: va trattata, ma senza schiacciare il burst).
- Dato che le soglie assolute dipendono dal materiale (Howell & Rosen 1983), le soglie vanno relative al contesto (es. normalizzate sul livello medio del parlante e sul tempo).

### Gaps
- Non ho recuperato i valori numerici in ms dei rise time di Howell & Rosen (1983) né di Gerstman (1957), né durate tipiche dei burst di /t k/ (testo completo non accessibile in questo giro).

## 6. Percezione: indici usati dagli ascoltatori, ruolo della frequenza del picco, effetto dell'attenuazione delle sibilanti, sibilanza nel canto

### Takeaway
Il luogo delle sibilanti è percepito soprattutto dallo spettro del rumore (picco sotto circa 3 kHz = /ʃ/, circa 4,5-6,5 kHz = /s/, sopra 6,5 kHz = /f θ/ nei sintetici di Heinz & Stevens 1961) e l'intensità del rumore è un indice primario sibilante vs non sibilante; /f/ e /θ/ si distinguono quasi solo sopra 8 kHz. Gli ascoltatori percepiscono variazioni di livello in banda 8 kHz di 1-6 dB, quindi una riduzione di sibilanti di pochi dB è udibile.

### Cited Findings
- Heinz & Stevens (1961), fricative sintetiche con picco variato tra 2 e 8 kHz: picco sotto 3 kHz identificato come /ʃ/, tra circa 4,5 e 6,5 kHz come /s/, sopra 6,5 kHz come /f/ o /θ/; /f/ e /θ/ non distinguibili — [Jongman et al. 1998, pp. 201-202 (sintesi)](https://zenodo.org/records/3733338). Nota: Heinz J.M. & Stevens K.N. (1961), "On the properties of voiceless fricative consonants", J. Acoust. Soc. Am. 33:589-596 (non indicizzato in PubMed; non consultato direttamente).
- Esperimenti di cross-splicing (es. McCasland 1979): l'intensità del rumore è una caratteristica primaria che distingue /s ʃ/ da /f θ/; Behrens & Blumstein (1988b) avvertono che stimoli spettralmente incompatibili limitano le conclusioni — [Jongman et al. 1998, p. 202](https://zenodo.org/records/3733338).
- Il picco nella banda media F_M predice le valutazioni continue s-sh degli ascoltatori meglio di M1 (bambini 2,5-3,5 anni, 33652 valutazioni); M1 è meno informativo per giudicare /s/ perché /s/ confina sia con /ʃ/ (differenza in M1) sia con /θ/ (differenza in M2, diffusione dello spettro) — [Wong & Munson 2025](https://pmc.ncbi.nlm.nih.gov/articles/PMC12499953/).
- Lisping (fronting di /s/ verso [θ] o [s̪]): nelle valutazioni continue s/θ conta soprattutto M2 (spettro più diffuso) (Schellinger et al. 2017, citato) — [Wong & Munson 2025](https://pmc.ncbi.nlm.nih.gov/articles/PMC12499953/).
- Banda e percezione di /s/: con stimoli /s f θ/ filtrati passa-basso a 2, 3, 4, 5, 6 e 9 kHz (80 soggetti), per il parlante maschio la prestazione ottimale di /s/ si raggiunge a circa 4-5 kHz, per la parlante femmina e il bambino solo a 9 kHz — [Stelmachowicz et al. 2001, PubMed](https://pubmed.ncbi.nlm.nih.gov/11681394/); [DOI](https://doi.org/10.1121/1.1400757).
- Discriminazione /f/-/θ/: le uniche differenze significative erano nelle bande di terzo d'ottava a 8 e 10 kHz (Monson et al. 2012a) — [Monson et al. 2014, review](https://pmc.ncbi.nlm.nih.gov/articles/PMC4059169/).
- Soglie di discriminazione del livello ad alta frequenza: su vocali cantate isolate, DL mediane nell'ottava di 8 kHz = 5-6 dB (canto forte), DL minime 1-5 dB nelle ottave di 8 e 16 kHz; con parlato e canto continui la sensibilità è ancora maggiore (Monson et al. 2011, 2014) — [Monson et al. 2014](https://pmc.ncbi.nlm.nih.gov/articles/PMC4059169/).
- Preferenza: ascoltatori normoudenti (n = 4) preferivano significativamente per "pleasantness" e "clarity" il parlato filtrato a 10 kHz rispetto a 7 kHz (Füllgrabe et al. 2010) — [Monson et al. 2014](https://pmc.ncbi.nlm.nih.gov/articles/PMC4059169/).
- Identità del parlante: identificazione del sesso da fricative isolate di 1 s: /s/ 93%, /ʃ/ 90%, /f/ 74%, /θ/ 69% (le ultime due non sopra il caso) (Schwartz 1968) — [Monson et al. 2014](https://pmc.ncbi.nlm.nih.gov/articles/PMC4059169/). La variazione di M1 di /s/ è socialmente significativa (genere percepito) — [Wong & Munson 2025](https://pmc.ncbi.nlm.nih.gov/articles/PMC12499953/).
- Parlato chiaro: **Maniwa, Jongman & Wade (2009)**, "Acoustic characteristics of clearly spoken English fricatives", J. Acoust. Soc. Am. 125(6):3962-3973, DOI 10.1121/1.2990715, PMID 19507978: 10 F + 10 M, fricative in VCV, stile conversazionale vs chiaro (elicitato con errori di riconoscimento simulati); effetti di stile coerenti su durata della consonante, frequenza del picco e momenti spettrali; il rapporto di intensità consonante-vocale non si comportava come in studi precedenti; grande variabilità tra parlatori — [PubMed](https://pubmed.ncbi.nlm.nih.gov/19507978/); [DOI](https://doi.org/10.1121/1.2990715).
- Canto: nei LTAS di registrazioni anecoiche, il canto ha più energia ad alta frequenza (HFE) del parlato a livello soft e normale ma non forte; aumentando il livello di produzione cresce l'HFE assoluta ma cala quella relativa; i livelli di terzo d'ottava distinguono la classe delle fricative sorde; HFE femminile maggiore di quella maschile solo sopra 11 kHz — [Monson, Lotto & Story 2012, PubMed](https://pubmed.ncbi.nlm.nih.gov/22978902/); [DOI](https://doi.org/10.1121/1.4742724). Nel parlato normale l'HFE media (ottave 8+16 kHz) era 47 dB SPL, 15 dB sotto il livello globale di 62 dB SPL — [Monson et al. 2014](https://pmc.ncbi.nlm.nih.gov/articles/PMC4059169/).
- Canto, percezione: variando la banda 6-8 kHz di un baritono reale e sintetico a passi di 6 dB (da -12 a +12 dB), ogni aumento di 6 dB aumentava significativamente la "buzziness" percepita (Ternström & Howard 2004); energia alta presente anche su /n/ nel canto femminile (Ternström 2008) — [Monson et al. 2014](https://pmc.ncbi.nlm.nih.gov/articles/PMC4059169/).
- Arrotondamento labiale e fischio: in un soggetto il picco di /s/ passava da circa 5,5 kHz (/pasa/, /pisi/) a 7,5 kHz (/pusu/), spiegato da un fischio sovrapposto alla turbolenza (Shadle & Scully 1995) — [Monson et al. 2014](https://pmc.ncbi.nlm.nih.gov/articles/PMC4059169/). Shadle & Mair (1996) osservarono M2 più basso e L4 molto più alto a metà /s/ in contesto u_u, coerente con /s/ "fischiante" — [Koenig et al. 2013](https://pmc.ncbi.nlm.nih.gov/articles/PMC4457315/).

### Inferences
- Una attenuazione forte e larga della /s/ sposta il percetto verso [θ]/[f] (lisping) perché riduce proprio l'indice primario sibilante/non sibilante (intensità del rumore, circa 7-8 dB sopra /f θ/) e appiattisce il picco; inferenza dai dati sopra, non da un test diretto su de-esser.
- La sensibilità di 1-6 dB in banda 8 kHz implica che il de-esser deve essere trasparente già a riduzioni di 2-3 dB: conviene una riduzione dinamica limitata al picco della sibilante (banda stretta adattiva) invece di un taglio a scaffale largo.
- Nel canto l'HFE è più alta del parlato a livelli moderati: soglie e range tarati sul parlato possono sovra-intervenire su voci cantate; il "fischio" di /s/ su vocali arrotondate genera picchi stretti e molto alti (L4 alto) da trattare in modo specifico.

### Gaps
- Non ho trovato studi peer-reviewed che misurino direttamente l'effetto di un de-esser (attenuazione dinamica delle sibilanti) su chiarezza, naturalezza o lisping percepiti; né studi quantitativi specifici sulla sibilanza percepita come fastidiosa ("harshness") nel canto.

## 7. Contributo dell'energia ad alta frequenza e delle fricative all'intelligibilità

### Takeaway
L'Articulation Index classico raggiunge il valore massimo con taglio a 7 kHz e dava circa 95% di accuratezza con passa-basso a 4 kHz, ma studi successivi mostrano che la banda sopra 4-5 kHz conta per le consonanti: in rumore gli ascoltatori danno il peso maggiore alla banda 3,5-10 kHz; con solo alte frequenze (oltre 3,15 kHz + sotto 800 Hz) l'identificazione delle consonanti resta al 92%; l'apprendimento di parole nuove nei bambini richiede tre volte più esposizioni con banda limitata a 4 kHz invece di 9 kHz.

### Cited Findings
- Articulation Index (French & Steinberg 1947; Fletcher & Galt 1950): circa 95% di accuratezza per parlato passa-basso a 4 kHz; indice massimo (1) con taglio a 7 kHz; base storica della banda telefonica 300-3400 Hz — [Monson et al. 2014](https://pmc.ncbi.nlm.nih.gov/articles/PMC4059169/).
- Lippmann (1996): CVC di una parlante, 16 consonanti, passa-basso 800 Hz combinato con passa-alto a 3,15-10 kHz; identificazione delle consonanti dal 92% (passa-alto 3,15 kHz) al 75% (8 kHz) e 53% (10 kHz); 44% con il solo passa-basso a 800 Hz; contraddice le previsioni dell'Articulation Index — [Monson et al. 2014](https://pmc.ncbi.nlm.nih.gov/articles/PMC4059169/).
- Apoux & Bacon (2004): in rumore, peso maggiore alla banda 3,5-10 kHz per l'identificazione di 21 consonanti (CV) e 22 (VC); rimuovere questa banda peggiora più che rimuovere 0-1,12, 1,12-2,25 o 2,25-3,5 kHz — [Monson et al. 2014](https://pmc.ncbi.nlm.nih.gov/articles/PMC4059169/).
- Stelmachowicz et al. (2001): percezione di /s/ ottimale a circa 4-5 kHz di banda per voce maschile ma solo a 9 kHz per voce femminile e infantile; bambini peggio degli adulti a parità di banda — [PubMed](https://pubmed.ncbi.nlm.nih.gov/11681394/).
- Pittman (2008): bambini normoudenti e ipoacusici esposti a parole senza senso ricche di fricative (voce femminile) filtrate a 4 o 9 kHz; il gruppo a 4 kHz ha richiesto tre volte più esposizioni per apprendere le parole — [Monson et al. 2014](https://pmc.ncbi.nlm.nih.gov/articles/PMC4059169/).
- LeGendre et al. (2009): nel parlato disartrico la modulazione d'ampiezza dell'ottava di 8 kHz era la più predittiva dell'intelligibilità complessiva (ipotesi: aiuta la segmentazione di sillabe e parole) — [Monson et al. 2014](https://pmc.ncbi.nlm.nih.gov/articles/PMC4059169/).
- Snow (1931): ascoltatori distinguevano parlato integro da parlato filtrato con 60% (vicino al caso) a 8,5 kHz (maschi) e 10 kHz (femmine), e con 80% a 7 e 9 kHz — [Monson et al. 2014](https://pmc.ncbi.nlm.nih.gov/articles/PMC4059169/).
- Lo spettro del parlato sopra 5 kHz è tipicamente da 20 a 40 dB più basso della parte a bassa frequenza (Moore et al.) — [Monson et al. 2014](https://pmc.ncbi.nlm.nih.gov/articles/PMC4059169/).
- **Monson, Hunter, Lotto & Story (2014)**, "The perceptual significance of high-frequency energy in the human voice", Front. Psychol. 5:587, DOI 10.3389/fpsyg.2014.00587, PMID 24982643 (review): l'energia sopra circa 5 kHz è stata trascurata per ragioni storiche e tecnologiche ma non è mai stata dimostrata percettivamente irrilevante; evidenze crescenti del suo ruolo specie per bambini e ipoacusici — [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC4059169/).

### Inferences
- Le sibilanti sono portatrici di intelligibilità soprattutto nel rumore e per voci femminili e infantili (energia utile fino a 9 kHz e oltre); un de-esser che taglia "la banda delle S" in modo statico riduce informazione utile. Obiettivo coerente con la filosofia ZYGOTE DEESS: ridurre solo l'eccesso (picchi di livello e di risonanza) preservando presenza e inviluppo della banda 4-10 kHz.
- La modulazione d'ampiezza in banda 8 kHz aiuta la segmentazione: un de-esser con rilascio lento che "spiana" l'inviluppo alto tra sillabe potrebbe nuocere all'intelligibilità più di un attenuatore veloce e selettivo (inferenza).

### Gaps
- Non ho estratto i pesi numerici delle funzioni di band-importance ANSI S3.5-1997 (SII) per banda; servirebbe consultare la norma o tabelle pubblicate.

## 8. Classificazione automatica di fricative e consonanti da feature acustiche

### Takeaway
Con feature acustico-fonetiche esplicite si ottengono circa 87-98% a seconda del compito: 98% per /s/ vs /ʃ/ (momenti Bark), 96,8% per occlusive vs fricative (ROR + zero crossing), 93% per sonorità (eccitazione glottale ai confini), 91% per luogo e 87% per la classificazione completa delle fricative in TIMIT, ma non oltre l'80% per i quattro luoghi con soli momenti.

### Cited Findings
- **Ali, Van der Spiegel & Mueller (2001)**, "Acoustic-phonetic features for the automatic classification of fricatives", J. Acoust. Soc. Am. 109(5 Pt 1):2217-2235, DOI 10.1121/1.1357814, PMID 11386573: sistema knowledge-based con front-end uditivo e nuove feature; test su fricative del parlato continuo TIMIT di 60 parlanti non usati in addestramento, 7 dialetti; 93% sonorità, 91% luogo, 87% classificazione completa — [PubMed](https://pubmed.ncbi.nlm.nih.gov/11386573/); [DOI](https://doi.org/10.1121/1.1357814). Versione ICASSP 1998 (22 parlanti, 5 dialetti): 95% sonorità, 93% luogo — [dblp](https://dblp.uni-trier.de/rec/conf/icassp/AliSM98.html) (dato riportato dalla sintesi di ricerca, non verificato sul testo).
- Forrest et al. (1988): momenti spettrali + analisi discriminante; 4 luoghi non oltre 80%; sibilanti sorde 98% (Bark); modello trasferibile tra sessi — [PubMed](https://pubmed.ncbi.nlm.nih.gov/3411039/).
- Weigelt, Sadoff & Miller (1990): ROR + log RMS + zero-crossing; 96,8% occlusive/affricate vs fricative su 1364 token — [PubMed](https://pubmed.ncbi.nlm.nih.gov/2373806/).
- Pirello, Blumstein & Kurowski (1997): presenza/assenza di eccitazione glottale ai confini del rumore classifica il 93% delle fricative per sonorità — [PubMed](https://pubmed.ncbi.nlm.nih.gov/9193062/).
- Jongman et al. (2000): l'analisi discriminante combina più indici statici e dinamici; nell'abstract nessuna singola metrica classifica i quattro luoghi con alta accuratezza (percentuali non verificate in questo giro) — [PubMed](https://pubmed.ncbi.nlm.nih.gov/11008825/).
- Altro lavoro individuato ma non letto: "Identifying the Russian voiceless non-palatalized fricatives /f/, /s/, and /ʃ/ from acoustic cues using machine learning" — [HAL](https://hal.archives-ouvertes.fr/hal-03435810).

### Inferences
- Le feature più utili per un detector realtime sono economiche: livello e ROR in banda alta, zero-crossing rate, picco nella banda media F_M (adattivo per parlante), indice di sibilanza (picco medio meno minimo in banda bassa), diffusione spettrale (M2) per separare /s/ da /f θ/ e dai respiri, e presenza di periodicità per /z ʒ/.
- Le accuratezze riportate sono su compiti chiusi (fonemi già segmentati); in un plugin realtime frame per frame su voce mixata le prestazioni saranno inferiori e vanno misurate su un corpus etichettato (es. TIMIT per il parlato, corpus cantati per il canto).

### Gaps
- Non ho cercato in questo giro classificatori moderni (reti neurali, MFCC) di fricative con accuratezze su parlato e canto; la letteratura ML è stata lasciata ad altri ricercatori dell'incarico.
