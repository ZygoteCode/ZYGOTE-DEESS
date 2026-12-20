# Roadmap tecnica

Stato per milestone (spec §15). Ogni milestone ha obiettivi, deliverable, test, criteri di
accettazione, problemi noti e decisioni. Le decisioni architetturali motivate sono in
`docs/decisions/`, il diario in `docs/DEVELOPMENT_LOG.md`.

| Milestone | Stato v0.1.0 | Deliverable | Test e criteri di accettazione | Problemi noti |
|---|---|---|---|---|
| M0 Audit | fatto | ambiente (MSVC, CMake, Ninja, JUCE 9.0.7, Catch2, Python 3.11 + NumPy/SciPy), repository | build pulita, test verdi | — |
| M1 Concorrenza | fatto | `docs/research/competitive_analysis.md` | 11 prodotti, tabella a 9 dimensioni, fonti | nessun dato CPU pubblico dei concorrenti |
| M2 Letteratura | fatto | `scientific_literature.md`, `phonetic_acoustic_analysis.md` | ogni scheda con fonte e livello di accesso | testo JASA 2000 di Jongman non consultabile (numeri dal working paper 1998) |
| M3 Lamentele | fatto | `user_pain_points.md` | 13 problemi, causa, soluzione, test | Reddit/Gearspace inaccessibili: frequenze come limiti inferiori |
| M4 Architettura | fatto | `zyda_architecture.md`, `lookahead_engine.md`, `consonant_preservation.md`, `dsp_formulation.md` | coerenza con il codice | — |
| M5 Fondamenta DSP | fatto | filterbank, descrittori, YIN, ritardi, FFT, filtri dinamici | test analitici (`AnalysisTests`, `EngineTests`) | — |
| M6 ZSCE | fatto (v1) | descrittori, regole, classificatore logistico addestrato | F1, FPR per classe su test disgiunto; verifica su parlato reale | addestrato su sintetico |
| M7 ZTPE | fatto (v1) | eventi, isteresi, fasi, confidenza da durata, profilo | test di comportamento | segmentazione fine (onset/buildup) non validata su etichette reali |
| M8 Separazione | fatto (v1) | metodo A (tagli dinamici IIR), B+C (STFT con mappa armonica), E (ibrido) | trasparenza bit-exact, ricostruzione STFT < −200 dB | metodo D (transient-aware) realizzato come gate dei transienti, non come separazione |
| M9 Dinamica | fatto | soglia relativa, ratio, knee, range, max, stage 2, adattivi | test della curva | — |
| M10 Lookahead | fatto | ZLPE, Auto | latenza misurata = dichiarata, 6 frequenze × 5 modi | — |
| M11 Preservazione | fatto (v1) | ZCFM, ZIG | confronto con minimizzazione a forza bruta | i pesi sono scelte di progetto da validare all'ascolto |
| M12 Ricostruzione | fatto (v1) | wide, split, multiband, spettrale, ibrido | test di trasparenza, maschere | fase lineare solo nei modi STFT |
| M13 Stereo e sidechain | fatto | linked, independent, adaptive, mid, side, dual mono; sidechain esterno con EQ e blend | test d'integrazione | — |
| M14 GUI | fatto (v1) | timeline, display di frequenza, pannello di analisi, 6 pagine | snapshot offline | nessun test di usabilità |
| M15 Preset | fatto | 200 preset in 50 categorie, calibrati e misurati | `preset_verification.md`, test di caricamento | verificati per misura, non all'ascolto |
| M16 Validazione | parziale | report del classificatore, del processore, dei preset, CPU | metriche di `benchmark_strategy.md` | mancano ascolti, corpus reale etichettato, confronto con prodotti commerciali |
| M17 Ottimizzazione | parziale | misure CPU per modo | `zygote_perf` | nessuna ottimizzazione SIMD |
| M18 Compatibilità | parziale | test di hosting VST3 con l'host JUCE | caricamento, latenza, stato | prove nei DAW (Ableton, Reaper, Cubase, Studio One, FL) da fare |
| M19 Release candidate | — | — | — | dipende da M16–M18 |

## Prossimi passi

1. Parlato reale con etichette fonetiche, per riaddestrare e validare ZSCE fuori dal sintetico
   (CMU ARCTIC o registrazioni originali; il download va approvato).
2. Test d'ascolto ciechi a loudness allineata (`benchmark_strategy.md` §6) e taratura dei pesi di
   ZIG.
3. Prove nei DAW, pluginval e validator Steinberg (download da approvare).
4. Confronto con i de-esser commerciali (servono licenze).
5. Ottimizzazione (filterbank vettorizzato, FFT reale).
