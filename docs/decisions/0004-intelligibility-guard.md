# 0004 — ZIG come minimizzazione di un costo convesso in forma chiusa

**Contesto.** La specifica propone un costo
$J = \lambda_s D_s + \lambda_f D_f + \lambda_t D_t + \lambda_h D_h$ e chiede di verificarne
normalizzazione, stabilità e limiti. La lisca è la lamentela più frequente, e il limite di 3–6 dB di
riduzione oltre il quale compare è ricorrente nelle fonti.

**Decisione.** Il costo (sibilanza residua + spinta sotto il livello naturale + alterazione di
fricative, transienti e armoniche) è convesso e quadratico a tratti nella riduzione $G$. Il suo
minimo si calcola in forma chiusa, a ogni passo di controllo e per ogni regione. Proprietà:
- continuo;
- $G^* \le E$;
- con pesi nulli coincide con la richiesta $E$.

La verifica è un test unitario che lo confronta con una minimizzazione a forza bruta su 300 casi
casuali.

**Conseguenze.** Il sistema "sa fermarsi": la riduzione satura vicino al livello naturale scelto
(Natural Sibilance). Non è una misura dell'intelligibilità, e i pesi sono scelte di progetto da
tarare con test d'ascolto.
