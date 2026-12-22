# 0017 — Due canali uguali, un'analisi sola

Data: 2026-12-22.

**Contesto.** Il motore analizza ogni canale: due banchi di filtri, due classificatori, due lane. La traccia più comune però
è una voce mono su una traccia stereo, con i due canali uguali bit per bit: metà del lavoro produceva due volte lo stesso
numero.

**Decisione.** Finché dall'inizio i due ingressi sono stati identici al bit (confronto di memoria per blocco, anche del
sidechain), girano un'analisi e una lane sole e l'uscita si copia. Al primo campione diverso lo stato del primo canale si
copia nel secondo, senza allocazioni, e si prosegue in due. L'uscita è la stessa al bit in ogni modo, anche dopo la
separazione (`OptionalStagesTests`, 8 configurazioni). I canali non tornano gemelli dopo una differenza: gli stati
convergono ma non diventano mai uguali.

**Nello stesso giro**, sempre senza cambiare un bit (939 casi di `regression_check.py`):
- nei modi STFT nessun logaritmo per le bande a guadagno 1, la maschera calcolata solo quando serve un frame, indici con
  maschere binarie invece di divisioni;
- sotto lo S Leveler gli stadi a soglia, che hanno richiesta zero, riposano;
- anticipazione ed esponenziali condivisi tra i sei shaper di una lane.

**Misure** ([`perf.md`](../../Research/Reports/perf.md), tempo CPU contro 0.4.0): la voce mono costa circa la metà, High Quality
e Ultra un quarto in meno anche in stereo vero.
