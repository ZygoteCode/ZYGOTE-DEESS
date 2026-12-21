# 0007 — ZSCE addestrato su voci reali etichettate, con memoria breve e 16 unità non lineari

Data: 2026-12-21. Supera in parte la [0002](0002-classifier.md).

**Contesto.** In v0.1.0 il classificatore era una regressione logistica su 16 descrittori, addestrata
solo su voci sintetiche. Le etichette reali disponibili allora erano deboli: una manciata di sibilanti
per frase, trovate con soglie di energia. Dicevano "precision 0,49, recall 0,56" e facevano pensare a
troppi falsi allarmi. Con etichette di fono vere la diagnosi si è rovesciata: la precisione era alta
(0,91) e il difetto era perdere il 45 % degli istanti di sibilante.

**Dati.** Nessun nuovo corpus scaricato.
- **CMU ARCTIC scartato:** è a 16 kHz, quindi l'audio finisce a 8 kHz e manca proprio la parte alta
  delle sibilanti.
- **PTDB-TUG:** già presente in locale, 48 kHz, 20 parlanti, 9,6 ore, con i testi delle frasi. Mancavano
  le etichette dei foni.
- **Etichette:** ricavate per allineamento forzato (`Research/Python/align_ptdb.py`) con il
  dizionario di pronuncia CMUdict (3,6 MB, scaricato con l'approvazione del proprietario). Modelli
  di Markov a singolo fono, addestrati direttamente sul dataset, senza modelli preaddestrati.
- **Controllo delle etichette** ([report](../../Research/Reports/alignment_check.md)):
  - il laringografo, mai usato dall'allineatore, trova voce nel 3 % degli istanti di /s sh ch/ e
    nell'87 % di quelli delle vocali;
  - due allineatori addestrati su metà diverse mettono il 95 % dei limiti entro 10 ms;
  - su 96 sibilanti a caso, guardate sullo spettrogramma, 95 erano al posto giusto e 87 avevano limiti
    giusti; nelle altre, quasi tutte /z/ deboli, l'inizio era troppo presto (quegli istanti sono
    esclusi).
- **Canto:** scale e arpeggi su sole vocali (VocalSet, già in locale) come esempi di ciò che non è mai
  una sibilante.

**Decisione.**
- **Ingressi:** ai 16 descrittori si aggiungono le medie a 8 e 30 ms di sei di essi. Il motore le
  calcola da sé, senza latenza.
- **Modello:** softmax di una parte lineare più 16 unità tanh, 734 coefficienti congelati in
  `ClassifierModel.h`. Meno di mille operazioni a 4 kHz, nessuna dipendenza, nessuna allocazione.
- **Materiale:** 55 % voci reali (14 parlanti), 30 % sintetico, 15 % canto di vocali (14 cantanti).
- **Prove:** 6 parlanti che leggono altre frasi e 6 altri cantanti, scelti prima di guardare i
  risultati e mai usati per scegliere il modello (per quello c'erano 4 parlanti di sviluppo).

**Perché una piccola rete e non solo la parte lineare.** Sui parlanti di sviluppo, a parità di dati:

| Modello | F1 | /t/ chiamate sibilante | /sh ch/ trovate |
|---|---|---|---|
| lineare, 16 ingressi | 0,886 | 34 % | 70 % |
| lineare, 28 ingressi | 0,905 | 29 % | 77 % |
| 16 unità, 28 ingressi | 0,916 | 22 % | 81 % |
| 32 unità, 28 ingressi | 0,919 | 23 % | 83 % |

Tra 16 e 32 unità la differenza è dell'ordine della variabilità tra semi (±0,003). Ricampionare le voci
di ±12 % non cambia nulla di misurabile; resta per coprire più tipi di voce.

**Conseguenze** ([report](../../Research/Reports/classifier_fit.md),
[effetto sul suono](../../Research/Reports/real_speech_ptdb.md)).
- **Voci reali mai viste:** F1 da 0,688 a 0,889; recall da 0,554 a 0,834; precision da 0,906 a 0,952.
- **Canto di sole vocali:** falsi eventi da 15,7 a 0,09 al minuto.
- **Voci sintetiche:** invariato (0,976 e 0,977).
- **Più riduzione a parità di impostazioni:** con la soglia predefinita, il solo classificatore porta
  /s/ da −1,75 a −2,61 dB (−3,10 con la [0008](0008-region-energy-and-event-duration.md)). Chi aggiorna
  sente il de-esser lavorare di più: va detto nelle note di rilascio, e i preset sono ritarati.
- **Regole:** restano come riferimento e ripiego, con le soglie calibrate per v0.1.0.
- **Attribuzioni:** `THIRD_PARTY_NOTICES.md` cita PTDB-TUG (ODbL) e VocalSet (CC BY 4.0). Etichette e
  audio restano locali.

**Limiti.**
- Un solo microfono e un solo studio per le voci reali; le altre catene sono simulate.
- Parlato inglese letto; nessun canto reale con consonanti etichettate.
- Le etichette sono automatiche: parte dell'errore residuo è loro.
- Le affricate /tʃ dʒ/ restano le più difficili (63 % trovate): sono brevi e la conferma dell'evento
  richiede tempo.
