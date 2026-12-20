# 0003 — Soglia relativa al livello della voce come default

**Contesto.** Il secondo problema più riportato dai fonici è il "dilemma della soglia": con una
soglia fissa si ottiene o la lisca o il ritorno delle sibilanti (`user_pain_points.md`). Inoltre
SSL, RX, SuprEsser e soothe3 convergono su soglie relative o adattive (`competitive_analysis.md`).

**Decisione.** Per default la soglia si esprime in dB rispetto al livello corrente della voce: media
in dB dei frame sonori, τ = 1 s. Una modalità assoluta in dBFS resta disponibile.

**Conseguenze.** La soglia regge ai cambi di livello e alla compressione a monte (spec §9.6). La
misura del livello della voce richiede qualche frame sonoro: all'avvio, e prima di qualsiasi
vocale, si usa il livello complessivo del frame.
