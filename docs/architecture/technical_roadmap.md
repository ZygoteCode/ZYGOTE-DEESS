# Roadmap tecnica

Stato per milestone (spec §15). Ogni milestone ha obiettivi, deliverable, test, criteri di
accettazione, problemi noti e decisioni. Le decisioni architetturali motivate sono in
`docs/decisions/`, il diario in `docs/DEVELOPMENT_LOG.md`.

| Milestone | Stato v0.6.0 | Deliverable | Test e criteri di accettazione | Problemi noti |
|---|---|---|---|---|
| M0 Audit | fatto | ambiente (MSVC, CMake, Ninja, JUCE 9.0.7, Catch2, Python 3.11 + NumPy/SciPy), repository | build pulita, test verdi | — |
| M1 Concorrenza | fatto | `docs/research/competitive_analysis.md` | 11 prodotti, tabella a 9 dimensioni, fonti | nessun dato CPU pubblico dei concorrenti |
| M2 Letteratura | fatto | `scientific_literature.md`, `phonetic_acoustic_analysis.md` | ogni scheda con fonte e livello di accesso | testo JASA 2000 di Jongman non consultabile (numeri dal working paper 1998) |
| M3 Lamentele | fatto | `user_pain_points.md` | 13 problemi, causa, soluzione, test | Reddit/Gearspace inaccessibili: frequenze come limiti inferiori |
| M4 Architettura | fatto | `zyda_architecture.md`, `lookahead_engine.md`, `consonant_preservation.md`, `dsp_formulation.md` | coerenza con il codice | — |
| M5 Fondamenta DSP | fatto | filterbank, descrittori, YIN, ritardi, FFT, filtri dinamici | test analitici (`AnalysisTests`, `EngineTests`) | — |
| M6 ZSCE | fatto (v2) | descrittori, medie brevi, regole, classificatore con 16 unità non lineari addestrato su voci reali, sintetiche e canto | F1 e falsi positivi per fono su parlanti, frasi e cantanti mai visti (`classifier_fit.md`) | un solo microfono reale; nessun canto con consonanti etichettate; affricate al 63 % |
| M7 ZTPE | fatto (v1) | eventi, isteresi, fasi, confidenza da durata, profilo | test di comportamento | segmentazione fine (onset/buildup) non validata su etichette reali |
| M8 Separazione | fatto (v1) | metodo A (tagli dinamici IIR), B+C (STFT con mappa armonica), E (ibrido) | trasparenza bit-exact, ricostruzione STFT < −200 dB | metodo D (transient-aware) realizzato come gate dei transienti, non come separazione |
| M9 Dinamica | fatto | soglia relativa, ratio, knee, range, max, stage 2, adattivi | test della curva | — |
| M10 Lookahead | fatto | ZLPE, Auto | latenza misurata = dichiarata, 6 frequenze × 5 modi | — |
| M11 Preservazione | fatto (v1) | ZCFM, ZIG | confronto con minimizzazione a forza bruta | i pesi sono scelte di progetto da validare all'ascolto |
| M12 Ricostruzione | fatto (v1) | wide, split, multiband, spettrale, ibrido | test di trasparenza, maschere | fase lineare solo nei modi STFT |
| M13 Stereo e sidechain | fatto | linked, independent, adaptive, mid, side, dual mono; surround fino a 9.1.6 a coppie; sidechain esterno con EQ e blend | test d'integrazione | — |
| M14 GUI | fatto (v3) | timeline, display di frequenza con la banda trascinabile, pannello di analisi, pagina EASY e 6 pagine complete, undo/redo, A/B | snapshot offline, apertura di ogni pagina a tre misure, test di undo, A/B e maniglie | nessun test di usabilità |
| M15 Preset | fatto | 200 preset in 50 categorie, tarati su voci reali e misurati su altre voci; 15 per S Leveler e De-Whistle, 10 per Neural e Studio | `preset_verification.md`, `leveler_presets.md`, test di caricamento | verificati per misura, non all'ascolto |
| M16 Validazione | parziale | report del classificatore, delle etichette, del processore, dei preset, CPU; confronto con 8 processori in commercio (9 impostazioni) a parità di lavoro; canzoni, cori, compressore e riverbero veri; controllo per misure contro la versione precedente | metriche di `benchmark_strategy.md` | mancano gli ascolti |
| M17 Ottimizzazione | fatto (v2) | SSE2, buffer senza divisioni, canali gemelli, riposo sul silenzio, STFT senza lavoro inutile; profilatore | `cpu_pairs.py`, `zygote_profile`, confronto bit per bit | i de-esser classici restano sotto l'1 % di un core |
| M18 Compatibilità | parziale | solo VST3; REAPER in automatico (`reaper.md`), host VST3 di JUCE | caricamento, latenza compensata, suono, automazione, progetto riaperto | altri DAW (Ableton, Cubase, Studio One, FL) da provare |
| M19 Release candidate | — | — | — | dipende da M16–M18 |
| Oltre la specifica: S Leveler | fatto (v2), facoltativo | ZSLE con Listen Ahead, [`sibilance_leveler.md`](sibilance_leveler.md) | livello chiesto, un guadagno per sibilante; voci mai viste: `leveler_whistle.md` | errore residuo quasi tutto dal riferimento di voce |
| Oltre la specifica: De-Whistle | fatto (v1), facoltativo | ZWSE, [`whistle_suppressor.md`](whistle_suppressor.md) | fischio che scivola, vocali identiche bit per bit; voci mai viste: `leveler_whistle.md` | con 10 ms di lookahead resta un 15 % di S che fischiano |

| Oltre la specifica: motori Neural e Studio | fatto (v1), facoltativi | ZNSE: due reti proprie, [`neural_formulation.md`](../mathematics/neural_formulation.md), dieci preset | plugin = addestramento (`neural_same.py`), misure contro la 0.5.0 (`engine_neural.md`, `engine_studio.md`), rivali, canzoni, cori, prove di resistenza (`neural_modes.py`) | qualche misura peggiore di Classic, che resta di serie; costo di calcolo non misurato; nessun ascolto |

## Prossimi passi

1. Test d'ascolto ciechi a loudness allineata (`benchmark_strategy.md` §6) e taratura dei pesi di ZIG.
2. Registrazioni di canto reale con consonanti (originali o con licenza adatta), per etichettarle con lo stesso
   allineatore e verificare ZSCE sul canto, non solo sul parlato.
3. Prove in altri DAW.
4. Costo di calcolo di Neural e Studio, poi la scelta del motore di serie.
