# ZYGOTE DEESS in REAPER

REAPER con un profilo suo (`-cfgfile`), senza scheda audio; 15 s di voce reale stereo a 48 kHz. Il render di REAPER, con la latenza compensata dall'host, è confrontato campione per campione con `zygote_render`; poi il progetto salvato viene riaperto in un altro REAPER, renderizzato e confrontato allo stesso modo. Ampiezza 1 = fondo scala.

| Impostazione | Caricato | Spostamento (campioni) | Differenza massima dal renderer | La stessa, progetto riaperto |
|---|---|---|---|---|
| di serie | sì | 0 | 3.0e-08 | 3.0e-08 |
| S Leveler + De-Whistle | sì | 0 | 1.5e-08 | 1.5e-08 |
| High Quality, Intelligent Hybrid | sì | 0 | 3.0e-08 | 3.0e-08 |
| Listen Ahead | sì | 0 | 7.5e-09 | 7.5e-09 |
| Neural | sì | 0 | 1.5e-08 | 1.5e-08 |
| Neural, Zero Latency | sì | 0 | 1.5e-08 | 1.5e-08 |
| Studio | sì | 0 | 7.5e-09 | 7.5e-09 |
| automazione | sì | 0 | 3.0e-08 | 0.0e+00 |

*Automazione*: S Leveler acceso da un inviluppo di REAPER a 4 s. Prima di quel punto il suono è quello delle impostazioni di serie (colonna della differenza), dopo cambia: la differenza dal suono di serie sale a -23 dB rispetto al segnale. La colonna del progetto riaperto lo confronta qui con il primo render.
