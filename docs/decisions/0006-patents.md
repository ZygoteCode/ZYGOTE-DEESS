# 0006 — Brevetti da far valutare (nessun parere legale)

La ricerca ha trovato brevetti relativi al de-essing, tra cui:
- US 11,322,170 B2 / EP 3692530 B1 e continuazioni (Dolby): de-esser indipendente dal livello basato
  sul rapporto tra banda sibilante e banda larga e sullo zero-crossing rate;
- US 12,462,826 B2;
- US 10,770,051, che riguarda la separazione armonico-percussivo-residuo.

Elenco completo in `docs/research/scientific_literature.md`.

ZYDA usa questi descrittori (rapporto di banda, ZCR) solo tra 16 ingressi di un classificatore,
accanto a momenti spettrali, indice di sibilanza, sonorità e durata. Il confronto tra banda alta e
banda piena è anche nell'hardware dbx 902, degli anni '80. Non è un parere legale: prima di una
distribuzione commerciale i brevetti vanno esaminati da un consulente.
