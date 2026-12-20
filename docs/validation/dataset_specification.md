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

Un classificatore addestrato su questo materiale può imparare caratteristiche del sintetizzatore:
per questo la verifica su parlato reale (§3) è obbligatoria.

## 3. Parlato reale: PTDB-TUG

- **Fonte e licenza:** PTDB-TUG, Pitch Tracking Database della TU Graz, ODbL 1.0 + DbCL 1.0. La copia
  locale è quella già scaricata e approvata per il progetto ZYGOTE TUNE, usata in sola lettura.
- **Contenuto:** 20 parlanti inglesi (10 donne, 10 uomini) che leggono frasi TIMIT; microfono a
  48 kHz, 16 bit; segnale laringografico sincronizzato.
- **Frasi usate:** SA1 ("She had your dark suit in greasy wash water all year") e SA2 ("Don't ask me
  to carry an oily rag like that"), lette da tutti i parlanti.

**Etichette semi-automatiche delle sibilanti.** SA1 contiene quattro sibilanti nell'ordine noto:
/ʃ/ di *she*, /s/ di *suit*, /s/ o /z/ di *greasy*, /ʃ/ di *wash*. SA2 ne contiene una: /s/ di *ask*.
Si cercano i segmenti in cui:

- il laringografo indica assenza di vibrazione;
- l'energia sopra 2,5 kHz supera di 20 dB il rumore di fondo;
- la durata supera 40 ms.

I segmenti più lunghi, nel numero e nell'ordine attesi dalla frase, sono etichettati sibilanti; i
segmenti brevi (burst di /t k d g/) occlusivi; le parti sonore vocali. Il /z/ sonoro di *greasy*
può sfuggire al criterio del laringografo ed è segnalato come incerto. Le etichette sono controllate
visivamente su spettrogrammi di un campione di file (vedi il report di validazione). Sono
etichette semi-automatiche e lo si dichiara: misurano l'accordo tra il rilevatore e un etichettatore
offline non causale, non la verità fonetica.

## 4. Canto reale: VocalSet

- **Fonte e licenza:** VocalSet 1.1, CC BY 4.0, 44,1 kHz; copia locale del progetto ZYGOTE TUNE.
- **Materiale:** brani cantati da 20 cantanti (*Row, Row, Row Your Boat*, *Caro mio ben*,
  *Dona nobis pacem*).
- **Uso:** metriche senza etichette, cioè quanto il processore cambia la banda alta durante gli
  eventi rilevati rispetto al resto, preservazione della banda alta delle vocali cantate, stabilità
  del guadagno, e verifica che le note tenute e il vibrato non attivino il rilevatore.

## 5. Da fare (richiede il proprietario)

- **Parlato con etichette fonetiche e licenza permissiva.** CMU ARCTIC ha etichette di fono
  allineate e una licenza che permette uso e ridistribuzione, ma è a 16 kHz. Il download va
  approvato.
- **Registrazioni originali** con microfoni dinamici e a condensatore, diverse distanze, voci
  sibilanti e non, parlato e canto. Sono la base per i test d'ascolto.
