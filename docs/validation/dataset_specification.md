# Specifica dei dataset

## 1. Principi

- Nessun materiale protetto viene distribuito. I dataset di terze parti restano fuori dal
  repository (`Research/Datasets/` è ignorato da git) e si usano solo nei termini della loro licenza.
- Ogni numero indica il materiale da cui viene. Il materiale sintetico serve a misurare con verità
  certa, ma **non sostituisce** le registrazioni reali.

## 2. Corpus sintetico etichettato (`Research/Python/zd/corpus.py`)

Deterministico: ogni estrazione casuale è legata a un seme, quindi un report si rigenera identico.

**Fonemi e modelli acustici.** I valori vengono da `docs/research/phonetic_acoustic_analysis.md`;
ognuno è un parametro esplicito.

| Classe | Modello | Valori principali |
|---|---|---|
| Vocali | treno d'impulsi glottali (sorgente −12 dB/ott, radiazione +6 dB/ott), 5 formanti in cascata, jitter, shimmer, rumore di respiro | formanti maschili da manuale; scala 1,12–1,2 per le voci femminili; F0 95–140 Hz (M), 175–240 Hz (F) |
| /s z/ | rumore con picco ampio a f_s, poca energia sotto 0,6 f_s; /z/ aggiunge sonorità e frizione modulata dalla sonorità | f_s 4,3–6,8 kHz (M), 5,8–8,8 kHz (F); livello re vocale −14…−2 dB in funzione della "durezza" (Jongman: circa −10 dB) |
| /ʃ ʒ/ | picco più basso e più largo | 2,5–3,6 kHz (M), 3–4,4 kHz (F); livello −13…−2 dB |
| /tʃ dʒ/ | chiusura, burst, frizione /ʃ/ con salita rapida (4–10 ms) | — |
| /f v θ ð/ | rumore piatto e diffuso | livello re vocale N(−17,5; 2,5) dB (Jongman: circa −17/−18 dB) |
| /t k p/ | chiusura, burst (/t/ alto e compatto, /k/ medio, /p/ basso e diffuso), aspirazione modellata sulla vocale seguente | burst 4–12 ms; aspirazione 25–70 ms, −16…−8 dB |
| /h/ | aspirazione attraverso le formanti della vocale | −20…−13 dB |
| Respiri | rumore lento a basso centroide | 220–550 ms, −29…−18 dB |
| Silenzio | rumore rosa di fondo | −80…−58 dBFS |

**Etichette per campione:**

| Codice | Classe | Note |
|---|---|---|
| 0 | sibilante | compresa la frizione di /tʃ dʒ/ |
| 1 | fricativa non sibilante | — |
| 2 | vocale / sonoro | — |
| 3 | transiente occlusivo | burst più aspirazione |
| 4 | respiro | — |
| 5 | silenzio | rumore di fondo |

**Variabilità.**

- **Parlanti:** sesso, F0, scala formantica, picchi delle sibilanti, durezza, brillantezza.
- **Parlato e canto:** il canto ha vocali da 0,35 a 1,1 s con vibrato e sibilanti a volte lunghe.
- **Catena di registrazione:**
  - microfono piatto, condensatore brillante, dinamico o vintage;
  - compressione veloce con 0, 6 o 12 dB di riduzione;
  - saturazione;
  - livello e rumore di fondo.

**Split.**

| Uso | Semi | Note |
|---|---|---|
| Train del classificatore | 1000–1191 | — |
| Test del classificatore | 50000–50071 | parlanti e catene estratti con un offset diverso, quindi disgiunti dal train |
| Sorgenti di riferimento dei preset | 20000 + 10·categoria + k | parlante della categoria con seme 10000 + categoria |

**Limiti.**

- Formanti fisse per vocale, nessuna coarticolazione realistica.
- Fricative come rumore filtrato con forme spettrali semplificate.
- Nessuna variazione di stile del parlato.

Un classificatore addestrato solo su questo materiale impara anche caratteristiche del
sintetizzatore: v0.1.0 aveva F1 0,976 qui e 0,688 su voci reali mai viste. Per questo il materiale
reale (§3 e §4) è obbligatorio, in addestramento e in verifica.

## 3. Parlato reale: PTDB-TUG

- **Fonte e licenza:** PTDB-TUG, Pitch Tracking Database della TU Graz, ODbL 1.0 + DbCL 1.0. La copia
  locale è quella già scaricata e approvata per il progetto ZYGOTE TUNE, usata in sola lettura.
- **Contenuto:** 20 parlanti di inglese (10 donne, 10 uomini; Stati Uniti, Canada, Inghilterra,
  Irlanda, Sudafrica) che leggono frasi TIMIT; 4718 registrazioni, 9,6 ore; microfono a 48 kHz,
  16 bit; segnale laringografico sincronizzato; testi delle frasi.

**Etichette di fono** (`Research/Python/align_ptdb.py`, `zd/align.py`, `zd/lexicon.py`).

1. *Testo → foni:* dizionario CMUdict (licenza tipo BSD, copia locale con commit e SHA-256 in
   `Research/Datasets/cmudict/SOURCE.txt`), più 31 parole trascritte a mano. Occlusive e affricate sono
   divise in chiusura e rilascio; pause, respiri, varianti di pronuncia, rilasci mancanti e /t d/
   battute sono facoltativi e li decide l'audio.
2. *Foni → tempi:* modelli di Markov a singolo fono (3 stati, 8 gaussiane) su MFCC e derivate a passi
   di 5 ms, addestrati direttamente su PTDB-TUG e poi adattati a ogni parlante. Il laringografo non
   viene usato.
3. *Ritocco dei limiti:* i modelli anticipano di 20–35 ms l'inizio dei rumori; inizio e fine vengono
   riportati dove la banda 3–16 kHz passa a metà strada tra il livello esterno e quello interno.

**Controllo** (`check_alignment.py`, [report](../../Research/Reports/alignment_check.md)). Tre prove che
non si fidano dell'allineatore: il laringografo, la stabilità tra due allineatori addestrati su metà
diverse, l'esame a occhio di spettrogrammi presi a caso. Restano etichette automatiche: qualche
errore c'è, soprattutto sulle /z/ deboli.

**Dalle etichette alle classi** (`zd/ptdb.py`):

| Classe | Foni |
|---|---|
| sibilante | S Z SH ZH CH JH |
| fricativa non sibilante | F V TH DH HH |
| sonoro | vocali, L R M N NG W Y, /t d/ battute |
| transiente | rilasci di P T K B D G; nelle pause, i rumori sotto 60 ms (schiocchi) |
| respiro | nelle pause, i rumori più lunghi |
| silenzio | chiusure sorde, parte silenziosa delle pause |
| *non usati* | /tr dr/ e /t d h/ davanti a Y (a metà tra due classi), chiusure sonore, istanti di una sibilante 18 dB sotto il suo livello pieno, limiti dei rumori nelle pause |

**Split.** F0k e M0k leggono le stesse frasi: si tengono fuori coppie intere, così né la voce né il
testo di prova compaiono in addestramento. Le due frasi lette da tutti (SA1, SA2) sono escluse
dall'addestramento.

| Uso | Parlanti | Frasi per parlante |
|---|---|---|
| Addestramento | 14: coppie 1, 2, 4, 5, 7, 8, 10 | 120 |
| Scelta del modello | 4 di quelli (coppie 5 e 8), con un modello addestrato senza di loro | 80 |
| Prova | 6: coppie 3, 6, 9, fissate prima di guardare i risultati | 80 |
| Taratura dei preset | 8 di quelli di addestramento (4 per sesso) | 2 per categoria |
| Verifica dei preset | i 6 di prova (3 per sesso) | 2 o 4 per categoria |

## 4. Canto reale: VocalSet

- **Fonte e licenza:** VocalSet (Zenodo 1442513, `VocalSet11.zip`), CC BY 4.0, 44,1 kHz; copia locale del progetto ZYGOTE TUNE.
- **Materiale:** scale, arpeggi e note tenute su singole vocali, 20 cantanti, molte tecniche
  (normale, vibrato, belt, soffiato, vocal fry, forte, piano). Esclusi lip trill, note inspirate,
  parlato e brani con testo.
- **Uso:** non contiene consonanti, quindi ogni sibilante rilevata è un falso allarme. 14 cantanti in
  addestramento (femminili 1–6, maschili 1–8), 6 in prova (femminili 7–9, maschili 9–11).

## 5. Da fare (richiede il proprietario)

- **Canto reale con consonanti:** registrazioni originali o con licenza adatta, da etichettare con lo
  stesso allineatore. Oggi il canto con sibilanti è solo sintetico.
- **Registrazioni originali** con microfoni dinamici e a condensatore, diverse distanze, voci
  sibilanti e non, parlato e canto, anche in italiano. Sono la base per i test d'ascolto.
