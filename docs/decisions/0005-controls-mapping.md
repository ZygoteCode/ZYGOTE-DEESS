# 0005 — Nessun controllo decorativo

La specifica elenca molti controlli (§8) e vieta quelli decorativi (§17.12). Ogni parametro di
`Source/Engine/ZSCI/ParameterSpecs.cpp` ha un effetto preciso, documentato in
`docs/architecture/zyda_architecture.md`. Le voci della specifica che non sono controlli sono
diventate indicatori o funzioni di un altro parametro:

| Voce della specifica | Realizzazione |
|---|---|
| Sibilance Probability (Detection) | indicatore (timeline, pannello di analisi) |
| Low Cut / High Cut | filtri del side-chain (SC Low Cut / SC High Cut) |
| Frequency Range | Frequency Low / Frequency High |
| Dry/Wet | Mix |
| Gain Matching | Auto Gain (GAIN MATCH) |
| Delta | ascolto "Removed (Delta)" |
| Output Meter | meter OUT |
| Mono Compatibility | indicatore di correlazione di uscita nei meter del DSP |
| Minimum / Linear Phase | parametro Phase; Linear richiede High Quality o Ultra (STFT) |
| Multiband | modo di processing Multiband (regioni /s/ e /sh/) |
| Sidechain Listen | ascolto "Detection" |
| Lookahead Custom / Auto | voci della scelta Lookahead, più Custom Lookahead |
