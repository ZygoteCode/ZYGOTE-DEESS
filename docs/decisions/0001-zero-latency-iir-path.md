# 0001 — Percorso a latenza zero: rilevatore IIR e tagli dinamici IIR

**Contesto.** La specifica chiede una modalità ZERO LATENCY con latenza algoritmica davvero nulla.
La ricerca (`docs/research/scientific_literature.md`, sezione STFT/HPSS) mostra che:
- la separazione armonico/percussiva come pubblicata non è causale (~280 ms con i parametri dei
  paper);
- la latenza di una STFT in overlap-add è pari alla finestra di sintesi.

**Decisione.** L'analisi usa un banco di filtri IIR causale (terzi d'ottava, 4° ordine) a controllo
~4 kHz. L'elaborazione nei modi Zero Latency, Low Latency e Balanced usa tagli dinamici IIR
sottrattivi: $y = x - (1-g)\,\mathrm{BP}(x)$, oppure split $y = x - (1-g)\,\mathrm{HP}_4(x)$. Con
$g = 1$ questi tagli sono identici all'ingresso bit per bit. La STFT (metodi B/C) è riservata ai
modi High Quality e Ultra, che dichiarano la loro latenza.

**Conseguenze.**
- Latenza misurata 0 in Zero Latency, verificata dai test a sei frequenze di campionamento.
- Senza lookahead il primo tratto di una sibilante sfugge per scelta: la confidenza cresce con la
  durata dell'evento (ZTPE).
