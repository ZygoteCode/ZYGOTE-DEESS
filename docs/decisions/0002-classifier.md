# 0002 — Classificatore ZSCE: regole deterministiche e regressione logistica addestrata offline

> Superata in parte dalla [0007](0007-real-speech-training.md) (v0.2.0): il modello è ora addestrato su
> voci reali etichettate e ha 16 unità non lineari.

**Contesto.** La specifica chiede prima una soluzione deterministica, poi un confronto con metodi
appresi (logistic regression, alberi, piccole reti). Un eventuale modello deve essere:
- addestrato offline;
- riproducibile, testato e leggero;
- senza rete;
- non obbligatorio per il funzionamento del plugin.

Nessun singolo descrittore basta (spec §2.3).

**Decisione.**
- **Due implementazioni nello stesso motore:**
  - regole dalla letteratura, con le due soglie che non si trasferiscono alla misura a terzi
    d'ottava calibrate sul train;
  - regressione logistica multinomiale su 16 descrittori, 6 classi.
- **Il modello:** è addestrato da `Research/Python/fit_classifier.py` sulle feature calcolate dal
  motore stesso (telemetria), e i coefficienti sono congelati in `ClassifierModel.h` con la loro
  provenienza.
- **A runtime:** circa 100 moltiplicazioni a 4 kHz, nessuna dipendenza esterna.
- **Rischio di overfitting sul sintetico:** è dichiarato, e la verifica su parlato reale fa parte
  del processo.
- **Alberi e reti:** non introdotti. La logistica ha già F1 0,975 sul test sintetico, e la causa
  degli errori su parlato reale è la mancanza di dati reali etichettati, non la capacità del modello.

**Conseguenze.** La regressione logistica è il metodo di default (Auto); le regole restano come
riferimento e fallback (`SibilanceClassifier::Method`). Il passo successivo è riaddestrare con
parlato reale etichettato.
