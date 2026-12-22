# 0013 — Il livello richiesto si anticipa dentro l'evento

Data: 2026-12-22.

**Contesto.** I primi 10 ms di una sibilante erano l'unica misura in cui ZYGOTE DEESS perdeva contro quasi tutti
gli altri de-esser a parità di lavoro ([`rivals.md`](../../Research/Reports/rivals.md)): −0,50 dB, contro −0,68 …
−1,87 dei classici. La traccia degli attacchi su voci di sviluppo ([`diagnose_onsets.py`](../../Research/Python/diagnose_onsets.py),
190 sibilanti) dice perché. L'energia sopra 3 kHz di una S cresce di circa 10 dB nei primi 40 ms, quindi la
richiesta di riduzione (il livello sopra soglia) parte bassa: 0,9 dB all'inizio, 1,8 dB a 5 ms, 4,5 dB a 40 ms.
Il lookahead anticipava già la confidenza dell'evento ([0008](0008-region-energy-and-event-duration.md)), ma non
il livello: anche con 30 ms di lookahead i primi 10 ms ricevevano circa un quarto della riduzione del corpo.

**Decisione.** In [`GainShaper`](../../Source/Engine/ZLPE/GainShaper.h), con lookahead $L$, rampa $A$ e $W = L - A$:

$$p[n] = \big(l[s] + g[s]\,\max(0,\ l[s+W]-l[s])\big)\cdot\max_{0\le i\le W} c[s+i],\qquad s = n - W$$

dove $g[s] = 1$ se l'evento ZTPE è attivo in qualche campione di $[s, s+2\ \text{ms}]$. Dentro un evento, una
richiesta che sale prende fin dall'inizio il livello che raggiungerà $W$ campioni dopo; prima dell'evento (la coda
della vocale) nulla cambia. Si anticipa solo la salita: un massimo sull'intera finestra alzava ogni fluttuazione.

**Misure** (14 voci di addestramento, a parità di lavoro, contro 0.4.0):

| Lookahead | Primi 10 ms / corpo | /t/ per dB di lavoro | vocali per dB di lavoro | /f th/ per dB di lavoro |
|---|---|---|---|---|
| 5 ms (di serie) | 20 % → 26 % | +2 % | −3 % | −1 % |
| 15 ms | 27 % → 43 % | −3 % | −3 % | −5 % |

Il controllo per misure ([`quality_gate.py`](../../Research/Python/quality_gate.py)) su tutte le impostazioni: nessuna
misura peggiore; primi 10 ms e allineamento delle voci migliori di serie e in High Quality.

**Alternative scartate.**
- *Massimo del livello sull'intera finestra:* stesso guadagno sugli attacchi, ma con 15 ms le vocali per dB di lavoro
  peggioravano del 22 %.
- *Anticipo senza la condizione dell'evento:* il livello della S finiva sulla coda della vocale precedente.
- *Prove nette più permissive* (soglie della regola [0012](0012-clear-evidence.md) a 0,35–0,6 e 0,2–0,4):
  +2 % sugli attacchi, ma /t/ peggiori.
