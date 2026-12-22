# 0015 — Niente oversampling: misurato, non serve

Data: 2026-12-22.

**Contesto.** FabFilter Pro-DS offre l'oversampling 2x e 4x, SSL DeEss lo applica da solo. Il motivo dichiarato è
l'aliasing dei cambi di guadagno rapidi: un guadagno che si muove allarga ogni frequenza in una banda, e ciò che
supera metà della frequenza di campionamento si ripiega.

**Misura** ([`measure_aliasing.py`](../../Research/Python/measure_aliasing.py)). Caso peggiore: *Wide Band*, dove un solo
guadagno moltiplica tutto il segnale, spinto a 12 dB di escursione. Il guadagno si legge dal motore campione per
campione (canale destro costante, collegato al sinistro); il prodotto a 48 kHz si confronta con lo stesso prodotto
calcolato a 384 kHz e riportato a 48 kHz.

| Impostazione | Voce | Tono a 20 kHz |
|---|---|---|
| Attacco e rilascio di serie, lookahead 5 ms | −90 dB | −87 dB |
| Zero Latency | −90 dB | −88 dB |
| Zero Latency, attacco 0 e rilascio 5 ms (i minimi) | −79 dB | −65 dB |

**Decisione.** Nessun oversampling. Sulla voce l'aliasing del guadagno sta 90 dB sotto il segnale di serie e 79 dB nel
caso più veloce che i controlli permettono. Un 2x costerebbe almeno il doppio della CPU e, con filtri a fase lineare,
latenza, per togliere qualcosa che non si sente. I guadagni di ZYDA sono già lisci: rampa lineare nel lookahead,
rilascio a un polo.

**Quando ripensarci.** Se un giorno il plug-in avrà uno stadio non lineare (saturazione, eccitatore): lì l'aliasing nasce
dalla forma d'onda, non dal guadagno.
