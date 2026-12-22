# Verifica dei preset di fabbrica

Generato da `Presets/Authoring/factory_presets.py`. 200 preset in 50 categorie. La soglia di ogni preset è cercata finché la riduzione media sulle sibilanti raggiunge l'obiettivo sulle sorgenti di riferimento della sua categoria: voci reali (PTDB-TUG, 4 voci) per le categorie parlate; metà voci reali e metà canto sintetico per quelle cantate. Le voci reali passano nella catena della categoria (sibilanti più forti o più deboli, brillantezza, microfono, compressione, saturazione, rumore).

La verifica usa **altre** voci reali (parlanti di prova), mai usate per addestrare il rilevatore né per tarare i preset, nella stessa catena. **Nessun preset è stato verificato all'ascolto.**

Ogni valore è la media in dB sui singoli suoni, pesata per la durata, così conta ogni sibilante e non solo le più forti (per le vocali: energia sopra 3 kHz). Colonne: *Tarato* = riduzione sulle sorgenti di taratura; *Voci di prova* = variazione su sibilanti, fricative non sibilanti, occlusive, vocali; *Sintetico* = sibilanti della voce sintetica della categoria. OK = taratura entro max(1 dB, 25 %) dall'obiettivo.

| # | Preset | Categoria | Modo | Intensità | Obiettivo (dB) | Soglia (dB re voce) | Tarato | Voci di prova: sibilanti | fricative | occlusive | vocali HF | Sintetico | Latenza | OK |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Natural Male Vocal Gentle | Natural Male Vocal | Natural Vocal | Gentle | 2.5 | -21.0 | -2.44 | -2.62 | -0.01 | -0.41 | -0.03 | -2.21 | 240 | sì |
| 2 | Natural Male Vocal Balanced | Natural Male Vocal | Natural Vocal | Moderate | 4.5 | -29.5 | -4.03 | -4.48 | -0.03 | -0.57 | -0.06 | -3.73 | 240 | sì |
| 3 | Natural Male Vocal Firm | Natural Male Vocal | Natural Vocal | Strong | 7.0 | -34.1 | -6.31 | -6.56 | -0.09 | -0.81 | -0.11 | -6.35 | 240 | sì |
| 4 | Natural Male Vocal Air Keeper | Natural Male Vocal | Natural Vocal | Moderate | 3.5 | -16.2 | -3.47 | -3.71 | -0.02 | -0.58 | -0.04 | -3.14 | 240 | sì |
| 5 | Natural Female Vocal Gentle | Natural Female Vocal | Natural Vocal | Gentle | 2.5 | -29.6 | -2.42 | -2.38 | -0.00 | -0.01 | -0.04 | -1.58 | 240 | sì |
| 6 | Natural Female Vocal Balanced | Natural Female Vocal | Natural Vocal | Moderate | 4.5 | -33.6 | -3.74 | -3.67 | -0.01 | -0.02 | -0.06 | -2.68 | 240 | sì |
| 7 | Natural Female Vocal Firm | Natural Female Vocal | Natural Vocal | Strong | 7.0 | -31.4 | -5.60 | -5.29 | -0.02 | -0.03 | -0.09 | -4.39 | 240 | sì |
| 8 | Natural Female Vocal Air Keeper | Natural Female Vocal | Natural Vocal | Moderate | 3.5 | -18.6 | -3.45 | -3.22 | -0.00 | -0.01 | -0.04 | -2.38 | 240 | sì |
| 9 | Bright Male Vocal Gentle | Bright Male Vocal | Intelligent Hybrid | Gentle | 2.5 | -13.0 | -2.49 | -3.02 | -0.08 | -0.00 | -0.05 | -2.09 | 240 | sì |
| 10 | Bright Male Vocal Balanced | Bright Male Vocal | Intelligent Hybrid | Moderate | 4.5 | -22.6 | -4.45 | -4.67 | -0.13 | -0.00 | -0.08 | -4.09 | 240 | sì |
| 11 | Bright Male Vocal Firm | Bright Male Vocal | Intelligent Hybrid | Strong | 7.0 | -28.7 | -6.65 | -6.67 | -0.18 | -0.00 | -0.12 | -6.51 | 240 | sì |
| 12 | Bright Male Vocal Bright Vowel Guard | Bright Male Vocal | Intelligent Hybrid | Moderate | 4.5 | -22.7 | -4.45 | -4.67 | -0.13 | -0.00 | -0.08 | -4.09 | 240 | sì |
| 13 | Bright Female Vocal Gentle | Bright Female Vocal | Intelligent Hybrid | Moderate | 2.5 | -10.6 | -2.58 | -2.84 | -0.00 | -0.00 | -0.02 | -2.36 | 240 | sì |
| 14 | Bright Female Vocal Balanced | Bright Female Vocal | Intelligent Hybrid | Moderate | 4.5 | -23.0 | -4.44 | -4.82 | -0.03 | -0.02 | -0.05 | -4.25 | 240 | sì |
| 15 | Bright Female Vocal Firm | Bright Female Vocal | Intelligent Hybrid | Strong | 7.0 | -31.5 | -6.65 | -7.26 | -0.08 | -0.04 | -0.09 | -6.58 | 240 | sì |
| 16 | Bright Female Vocal Bright Vowel Guard | Bright Female Vocal | Intelligent Hybrid | Moderate | 4.5 | -23.0 | -4.44 | -4.82 | -0.03 | -0.02 | -0.05 | -4.25 | 240 | sì |
| 17 | Dark Male Vocal Gentle | Dark Male Vocal | Natural Vocal | Gentle | 2.5 | -32.9 | -2.40 | -2.91 | -0.00 | -0.02 | -0.02 | -2.51 | 240 | sì |
| 18 | Dark Male Vocal Balanced | Dark Male Vocal | Natural Vocal | Moderate | 4.5 | -31.3 | -3.78 | -3.94 | -0.00 | -0.03 | -0.04 | -4.08 | 240 | sì |
| 19 | Dark Male Vocal Firm | Dark Male Vocal | Natural Vocal | Strong | 7.0 | -35.1 | -6.22 | -5.73 | -0.00 | -0.13 | -0.06 | -6.77 | 240 | sì |
| 20 | Dark Male Vocal SH Focus | Dark Male Vocal | Natural Vocal | Moderate | 4.0 | -35.3 | -3.90 | -4.04 | -0.00 | -0.04 | -0.04 | -4.20 | 240 | sì |
| 21 | Dark Female Vocal Gentle | Dark Female Vocal | Natural Vocal | Gentle | 2.5 | -28.9 | -2.41 | -2.32 | -0.13 | -0.01 | -0.02 | -2.18 | 240 | sì |
| 22 | Dark Female Vocal Balanced | Dark Female Vocal | Natural Vocal | Moderate | 4.5 | -28.3 | -3.41 | -3.33 | -0.16 | -0.03 | -0.03 | -3.08 | 240 | sì |
| 23 | Dark Female Vocal Firm | Dark Female Vocal | Natural Vocal | Strong | 7.0 | -31.8 | -5.34 | -4.90 | -0.21 | -0.06 | -0.06 | -5.24 | 240 | sì |
| 24 | Dark Female Vocal SH Focus | Dark Female Vocal | Natural Vocal | Moderate | 4.0 | -30.7 | -3.48 | -3.39 | -0.17 | -0.03 | -0.03 | -3.16 | 240 | sì |
| 25 | Aggressive Sibilance Gentle | Aggressive Sibilance | Intelligent Hybrid | Moderate | 2.5 | +1.6 | -2.53 | -2.02 | -0.02 | -0.00 | -0.02 | -2.26 | 240 | sì |
| 26 | Aggressive Sibilance Balanced | Aggressive Sibilance | Intelligent Hybrid | Strong | 4.5 | -6.1 | -4.52 | -3.80 | -0.08 | -0.03 | -0.04 | -4.22 | 240 | sì |
| 27 | Aggressive Sibilance Firm | Aggressive Sibilance | Intelligent Hybrid | Strong | 7.0 | -17.4 | -7.04 | -6.24 | -0.19 | -0.13 | -0.11 | -7.06 | 240 | sì |
| 28 | Aggressive Sibilance Two-Stage Tamer | Aggressive Sibilance | Intelligent Hybrid | Strong | 8.0 | -22.0 | -5.84 | -5.48 | -0.17 | -0.12 | -0.10 | -5.73 | 240 | no |
| 29 | Soft Sibilance Gentle | Soft Sibilance | Precision Sibilance | Gentle | 2.5 | -31.5 | -2.39 | -2.04 | -0.08 | -0.01 | -0.03 | -1.99 | 240 | sì |
| 30 | Soft Sibilance Balanced | Soft Sibilance | Precision Sibilance | Moderate | 4.5 | -32.7 | -3.21 | -2.53 | -0.09 | -0.01 | -0.04 | -2.40 | 240 | no |
| 31 | Soft Sibilance Firm | Soft Sibilance | Precision Sibilance | Moderate | 7.0 | -31.1 | -4.23 | -3.22 | -0.11 | -0.01 | -0.06 | -3.17 | 240 | no |
| 32 | Soft Sibilance Only The Peaks | Soft Sibilance | Precision Sibilance | Gentle | 2.0 | -23.5 | -1.38 | -1.90 | -0.07 | -0.00 | -0.03 | -1.76 | 240 | sì |
| 33 | Long Sibilance Gentle | Long Sibilance | Singing | Gentle | 2.5 | -11.4 | -2.42 | -2.69 | -0.11 | -0.00 | -0.08 | -2.28 | 240 | sì |
| 34 | Long Sibilance Balanced | Long Sibilance | Singing | Moderate | 4.5 | -25.9 | -4.40 | -4.89 | -0.18 | -0.01 | -0.10 | -4.67 | 240 | sì |
| 35 | Long Sibilance Firm | Long Sibilance | Singing | Strong | 7.0 | -35.7 | -6.34 | -7.00 | -0.24 | -0.03 | -0.13 | -6.89 | 240 | sì |
| 36 | Long Sibilance Sustained S | Long Sibilance | Singing | Strong | 5.0 | -28.6 | -4.52 | -5.00 | -0.20 | -0.02 | -0.12 | -4.79 | 240 | sì |
| 37 | Short Sibilance Gentle | Short Sibilance | Broadcast | Gentle | 2.5 | -12.8 | -2.48 | -2.76 | -0.24 | -0.00 | -0.04 | -4.48 | 240 | sì |
| 38 | Short Sibilance Balanced | Short Sibilance | Broadcast | Moderate | 4.5 | -30.5 | -4.41 | -4.23 | -0.34 | -0.01 | -0.07 | -6.48 | 240 | sì |
| 39 | Short Sibilance Firm | Short Sibilance | Broadcast | Strong | 7.0 | -30.9 | -5.99 | -5.51 | -0.44 | -0.01 | -0.09 | -8.48 | 240 | sì |
| 40 | Short Sibilance Snappy | Short Sibilance | Broadcast | Moderate | 4.5 | -33.7 | -4.42 | -4.22 | -0.31 | -0.01 | -0.06 | -6.50 | 240 | sì |
| 41 | Strong S Gentle | Strong S | Precision Sibilance | Gentle | 2.5 | -22.2 | -2.40 | -2.65 | -0.00 | -0.00 | -0.05 | -2.95 | 240 | sì |
| 42 | Strong S Balanced | Strong S | Precision Sibilance | Moderate | 4.5 | -28.3 | -2.95 | -3.39 | -0.00 | -0.00 | -0.08 | -3.31 | 240 | no |
| 43 | Strong S Firm | Strong S | Precision Sibilance | Moderate | 7.0 | -30.1 | -3.82 | -4.39 | -0.00 | -0.00 | -0.12 | -4.14 | 240 | no |
| 44 | Strong S Pinpoint S | Strong S | Precision Sibilance | Gentle | 6.0 | -29.1 | -2.33 | -2.79 | -0.00 | -0.00 | -0.06 | -2.49 | 240 | no |
| 45 | Strong SH Gentle | Strong SH | Precision Sibilance | Gentle | 2.5 | -13.1 | -2.49 | -1.80 | -0.00 | -0.17 | -0.04 | -2.37 | 240 | sì |
| 46 | Strong SH Balanced | Strong SH | Precision Sibilance | Moderate | 4.5 | -29.7 | -4.43 | -2.72 | -0.00 | -0.22 | -0.08 | -3.39 | 240 | sì |
| 47 | Strong SH Firm | Strong SH | Precision Sibilance | Strong | 7.0 | -30.9 | -5.88 | -3.53 | -0.00 | -0.28 | -0.10 | -4.34 | 240 | sì |
| 48 | Strong SH Pinpoint SH | Strong SH | Precision Sibilance | Moderate | 5.5 | -29.9 | -3.85 | -2.23 | -0.00 | -0.18 | -0.06 | -2.72 | 240 | no |
| 49 | Sibilant Singing Gentle | Sibilant Singing | Singing | Gentle | 2.5 | -12.6 | -2.49 | -2.58 | -0.01 | -0.00 | -0.07 | -2.93 | 240 | sì |
| 50 | Sibilant Singing Balanced | Sibilant Singing | Singing | Moderate | 4.5 | -35.7 | -4.39 | -4.38 | -0.03 | -0.02 | -0.11 | -5.10 | 240 | sì |
| 51 | Sibilant Singing Firm | Sibilant Singing | Singing | Strong | 7.0 | -30.7 | -5.98 | -5.79 | -0.04 | -0.03 | -0.13 | -7.15 | 240 | sì |
| 52 | Sibilant Singing Vibrato Safe | Sibilant Singing | Singing | Moderate | 5.0 | -30.9 | -4.30 | -4.29 | -0.03 | -0.01 | -0.10 | -5.00 | 240 | sì |
| 53 | Pop Vocal Gentle | Pop Vocal | Intelligent Hybrid | Moderate | 2.5 | -7.3 | -2.59 | -2.47 | -0.02 | -0.06 | -0.02 | -2.95 | 240 | sì |
| 54 | Pop Vocal Balanced | Pop Vocal | Intelligent Hybrid | Moderate | 4.5 | -15.0 | -4.50 | -3.91 | -0.02 | -0.10 | -0.03 | -5.35 | 240 | sì |
| 55 | Pop Vocal Firm | Pop Vocal | Intelligent Hybrid | Strong | 7.0 | -22.8 | -6.96 | -5.83 | -0.04 | -0.16 | -0.06 | -8.42 | 240 | sì |
| 56 | Pop Vocal Modern Tight | Pop Vocal | Intelligent Hybrid | Strong | 6.5 | -18.6 | -6.61 | -5.94 | -0.03 | -0.15 | -0.05 | -7.77 | 240 | sì |
| 57 | Rock Vocal Gentle | Rock Vocal | Natural Vocal | Gentle | 2.5 | -5.5 | -2.39 | -1.76 | -0.02 | -0.06 | -0.03 | -2.56 | 240 | sì |
| 58 | Rock Vocal Balanced | Rock Vocal | Natural Vocal | Moderate | 4.5 | -11.5 | -4.46 | -3.28 | -0.02 | -0.09 | -0.06 | -4.75 | 240 | sì |
| 59 | Rock Vocal Firm | Rock Vocal | Natural Vocal | Strong | 7.0 | -15.2 | -6.91 | -5.29 | -0.04 | -0.12 | -0.10 | -7.10 | 240 | sì |
| 60 | Rock Vocal Grit Keeper | Rock Vocal | Natural Vocal | Moderate | 4.5 | -12.4 | -4.48 | -3.23 | -0.02 | -0.08 | -0.06 | -4.76 | 240 | sì |
| 61 | Metal Vocal Gentle | Metal Vocal | Wide Control | Moderate | 2.5 | -4.6 | -2.60 | -2.69 | -0.03 | -0.00 | -0.07 | -2.97 | 240 | sì |
| 62 | Metal Vocal Balanced | Metal Vocal | Wide Control | Strong | 4.5 | -10.6 | -4.62 | -4.28 | -0.07 | -0.01 | -0.14 | -5.37 | 240 | sì |
| 63 | Metal Vocal Firm | Metal Vocal | Wide Control | Strong | 7.0 | -16.0 | -7.06 | -6.14 | -0.13 | -0.02 | -0.23 | -8.32 | 240 | sì |
| 64 | Metal Vocal Harsh Screams | Metal Vocal | Wide Control | Strong | 7.0 | -16.3 | -6.94 | -6.35 | -0.25 | -0.02 | -0.27 | -8.16 | 240 | sì |
| 65 | Rap Vocal Gentle | Rap Vocal | Broadcast | Gentle | 2.5 | -3.5 | -2.46 | -1.38 | -0.00 | -0.03 | -0.03 | -3.10 | 240 | sì |
| 66 | Rap Vocal Balanced | Rap Vocal | Broadcast | Moderate | 4.5 | -13.3 | -4.48 | -3.09 | -0.01 | -0.12 | -0.08 | -5.30 | 240 | sì |
| 67 | Rap Vocal Firm | Rap Vocal | Broadcast | Strong | 7.0 | -28.8 | -6.91 | -4.94 | -0.03 | -0.33 | -0.17 | -7.73 | 240 | sì |
| 68 | Rap Vocal Fast Delivery | Rap Vocal | Broadcast | Strong | 5.0 | -19.5 | -4.95 | -3.46 | -0.02 | -0.16 | -0.08 | -5.67 | 240 | sì |
| 69 | Hip-Hop Vocal Gentle | Hip-Hop Vocal | Natural Vocal | Gentle | 2.5 | -11.0 | -2.38 | -2.66 | -0.13 | -0.01 | -0.05 | -4.34 | 240 | sì |
| 70 | Hip-Hop Vocal Balanced | Hip-Hop Vocal | Natural Vocal | Moderate | 4.5 | -22.6 | -4.38 | -4.49 | -0.17 | -0.02 | -0.12 | -6.65 | 240 | sì |
| 71 | Hip-Hop Vocal Firm | Hip-Hop Vocal | Natural Vocal | Strong | 7.0 | -31.4 | -6.64 | -6.68 | -0.23 | -0.05 | -0.21 | -9.33 | 240 | sì |
| 72 | Hip-Hop Vocal Punch Keeper | Hip-Hop Vocal | Natural Vocal | Moderate | 4.0 | -18.9 | -3.95 | -4.10 | -0.16 | -0.01 | -0.10 | -6.26 | 240 | sì |
| 73 | R&B Vocal Gentle | R&B Vocal | Singing | Gentle | 2.5 | -14.3 | -2.48 | -2.93 | -0.04 | -0.00 | -0.04 | -2.04 | 240 | sì |
| 74 | R&B Vocal Balanced | R&B Vocal | Singing | Moderate | 4.5 | -24.3 | -4.40 | -4.82 | -0.07 | -0.00 | -0.07 | -4.15 | 240 | sì |
| 75 | R&B Vocal Firm | R&B Vocal | Singing | Strong | 7.0 | -30.6 | -6.52 | -6.89 | -0.13 | -0.00 | -0.11 | -6.47 | 240 | sì |
| 76 | R&B Vocal Silky Runs | R&B Vocal | Singing | Moderate | 4.0 | -19.0 | -3.93 | -4.41 | -0.07 | -0.00 | -0.07 | -3.58 | 240 | sì |
| 77 | EDM Vocal Gentle | EDM Vocal | Intelligent Hybrid | Moderate | 2.5 | -4.0 | -2.51 | -2.15 | -0.01 | -0.15 | -0.01 | -2.08 | 240 | sì |
| 78 | EDM Vocal Balanced | EDM Vocal | Intelligent Hybrid | Strong | 4.5 | -10.0 | -4.53 | -3.60 | -0.04 | -0.28 | -0.03 | -4.34 | 240 | sì |
| 79 | EDM Vocal Firm | EDM Vocal | Intelligent Hybrid | Strong | 7.0 | -16.4 | -6.90 | -5.32 | -0.09 | -0.47 | -0.06 | -6.95 | 240 | sì |
| 80 | EDM Vocal Loud And Bright | EDM Vocal | Intelligent Hybrid | Strong | 7.0 | -19.6 | -7.10 | -5.28 | -0.09 | -0.45 | -0.05 | -7.32 | 240 | sì |
| 81 | Acoustic Vocal Gentle | Acoustic Vocal | Natural Vocal | Gentle | 2.5 | -13.1 | -2.48 | -1.93 | -0.01 | -0.02 | -0.03 | -2.22 | 240 | sì |
| 82 | Acoustic Vocal Balanced | Acoustic Vocal | Natural Vocal | Moderate | 4.5 | -22.0 | -4.47 | -3.33 | -0.02 | -0.11 | -0.04 | -4.31 | 240 | sì |
| 83 | Acoustic Vocal Firm | Acoustic Vocal | Natural Vocal | Strong | 7.0 | -23.0 | -6.98 | -4.76 | -0.03 | -0.23 | -0.07 | -7.30 | 240 | sì |
| 84 | Acoustic Vocal Organic | Acoustic Vocal | Natural Vocal | Moderate | 3.0 | -12.0 | -3.01 | -2.40 | -0.01 | -0.02 | -0.03 | -2.65 | 240 | sì |
| 85 | Intimate Vocal Gentle | Intimate Vocal | Natural Vocal | Gentle | 2.5 | -14.7 | -2.44 | -2.98 | -0.00 | -0.02 | -0.02 | -3.30 | 240 | sì |
| 86 | Intimate Vocal Balanced | Intimate Vocal | Natural Vocal | Moderate | 4.5 | -32.7 | -4.43 | -5.32 | -0.01 | -0.08 | -0.06 | -5.97 | 240 | sì |
| 87 | Intimate Vocal Firm | Intimate Vocal | Natural Vocal | Strong | 7.0 | -35.7 | -6.47 | -7.63 | -0.01 | -0.17 | -0.12 | -8.32 | 240 | sì |
| 88 | Intimate Vocal Close Mic | Intimate Vocal | Natural Vocal | Moderate | 4.0 | -23.6 | -3.89 | -4.77 | -0.00 | -0.04 | -0.04 | -5.35 | 240 | sì |
| 89 | Whisper Vocal Gentle | Whisper Vocal | Natural Vocal | Gentle | 2.5 | -29.7 | -1.59 | -2.44 | -0.00 | -0.07 | -0.02 | -3.45 | 240 | sì |
| 90 | Whisper Vocal Balanced | Whisper Vocal | Natural Vocal | Moderate | 4.5 | -32.5 | -4.10 | -3.87 | -0.00 | -0.09 | -0.05 | -4.76 | 240 | sì |
| 91 | Whisper Vocal Firm | Whisper Vocal | Natural Vocal | Strong | 7.0 | -32.0 | -6.63 | -5.64 | -0.01 | -0.16 | -0.08 | -6.61 | 240 | sì |
| 92 | Whisper Vocal Breath Aware | Whisper Vocal | Natural Vocal | Gentle | 2.5 | -16.2 | -2.47 | -2.64 | -0.00 | -0.02 | -0.02 | -3.88 | 240 | sì |
| 93 | Spoken Word Gentle | Spoken Word | Broadcast | Moderate | 2.5 | -10.6 | -2.59 | -2.83 | -0.11 | -0.02 | -0.03 | -3.99 | 240 | sì |
| 94 | Spoken Word Balanced | Spoken Word | Broadcast | Moderate | 4.5 | -18.8 | -4.43 | -4.12 | -0.15 | -0.05 | -0.06 | -5.99 | 240 | sì |
| 95 | Spoken Word Firm | Spoken Word | Broadcast | Strong | 7.0 | -29.7 | -6.92 | -5.76 | -0.21 | -0.13 | -0.10 | -8.34 | 240 | sì |
| 96 | Spoken Word Clarity First | Spoken Word | Broadcast | Moderate | 3.5 | -13.5 | -3.41 | -3.46 | -0.13 | -0.03 | -0.04 | -5.06 | 240 | sì |
| 97 | Podcast Gentle | Podcast | Broadcast | Gentle | 2.5 | -9.0 | -2.48 | -1.84 | -0.34 | -0.00 | -0.04 | -5.04 | 240 | sì |
| 98 | Podcast Balanced | Podcast | Broadcast | Moderate | 4.5 | -17.8 | -4.46 | -3.00 | -0.48 | -0.01 | -0.08 | -7.10 | 240 | sì |
| 99 | Podcast Firm | Podcast | Broadcast | Strong | 7.0 | -30.5 | -6.93 | -4.59 | -0.68 | -0.04 | -0.17 | -9.63 | 240 | sì |
| 100 | Podcast Live Zero Latency | Podcast | Broadcast | Moderate | 4.0 | -15.9 | -3.98 | -2.62 | -0.46 | -0.01 | -0.05 | -6.83 | 0 | sì |
| 101 | Broadcast Gentle | Broadcast | Broadcast | Gentle | 2.5 | -5.5 | -2.40 | -1.98 | -0.00 | -0.03 | -0.02 | -3.36 | 96 | sì |
| 102 | Broadcast Balanced | Broadcast | Broadcast | Moderate | 4.5 | -15.0 | -4.46 | -3.47 | -0.01 | -0.09 | -0.05 | -5.11 | 96 | sì |
| 103 | Broadcast Firm | Broadcast | Broadcast | Strong | 7.0 | -30.4 | -6.68 | -5.30 | -0.04 | -0.16 | -0.09 | -7.09 | 96 | sì |
| 104 | Broadcast On Air | Broadcast | Broadcast | Moderate | 4.5 | -17.4 | -4.47 | -3.51 | -0.01 | -0.09 | -0.05 | -5.15 | 0 | sì |
| 105 | Voiceover Gentle | Voiceover | Broadcast | Gentle | 2.5 | -14.3 | -2.47 | -3.21 | -0.02 | -0.01 | -0.06 | -2.63 | 240 | sì |
| 106 | Voiceover Balanced | Voiceover | Broadcast | Moderate | 4.5 | -34.2 | -3.74 | -5.01 | -0.04 | -0.03 | -0.09 | -3.63 | 240 | sì |
| 107 | Voiceover Firm | Voiceover | Broadcast | Strong | 7.0 | -31.9 | -4.92 | -6.83 | -0.06 | -0.05 | -0.11 | -4.70 | 240 | no |
| 108 | Voiceover Commercial Polish | Voiceover | Broadcast | Strong | 6.0 | -29.7 | -4.62 | -6.89 | -0.04 | -0.04 | -0.10 | -4.36 | 240 | sì |
| 109 | Audiobook Gentle | Audiobook | Broadcast | Gentle | 2.5 | -25.6 | -2.39 | -3.09 | -0.04 | -0.01 | -0.03 | -3.97 | 240 | sì |
| 110 | Audiobook Balanced | Audiobook | Broadcast | Moderate | 4.5 | -28.7 | -3.30 | -3.96 | -0.05 | -0.02 | -0.04 | -5.47 | 240 | no |
| 111 | Audiobook Firm | Audiobook | Broadcast | Strong | 7.0 | -32.7 | -4.81 | -5.35 | -0.07 | -0.03 | -0.07 | -7.78 | 240 | no |
| 112 | Audiobook Long Session Consistency | Audiobook | Broadcast | Moderate | 3.5 | -29.2 | -2.98 | -3.55 | -0.05 | -0.01 | -0.03 | -5.22 | 240 | sì |
| 113 | Streaming Gentle | Streaming | Broadcast | Moderate | 2.5 | -11.0 | -2.57 | -2.63 | -0.01 | -0.05 | -0.01 | -3.69 | 0 | sì |
| 114 | Streaming Balanced | Streaming | Broadcast | Moderate | 4.5 | -34.1 | -4.39 | -4.37 | -0.03 | -0.10 | -0.04 | -5.79 | 0 | sì |
| 115 | Streaming Firm | Streaming | Broadcast | Strong | 7.0 | -30.9 | -5.61 | -5.54 | -0.04 | -0.13 | -0.06 | -7.47 | 0 | sì |
| 116 | Streaming Game Stream Safe | Streaming | Broadcast | Moderate | 4.0 | -21.7 | -3.96 | -3.85 | -0.02 | -0.05 | -0.03 | -5.30 | 0 | sì |
| 117 | Female High Register Gentle | Female High Register | Singing | Gentle | 2.5 | -7.1 | -2.45 | -2.96 | -0.00 | -0.01 | -0.05 | -2.38 | 240 | sì |
| 118 | Female High Register Balanced | Female High Register | Singing | Strong | 4.5 | -15.0 | -4.56 | -4.93 | -0.03 | -0.02 | -0.10 | -4.86 | 240 | sì |
| 119 | Female High Register Firm | Female High Register | Singing | Strong | 7.0 | -21.8 | -6.99 | -7.35 | -0.07 | -0.03 | -0.17 | -7.63 | 240 | sì |
| 120 | Female High Register Head Voice Safe | Female High Register | Singing | Moderate | 4.0 | -11.9 | -3.98 | -4.58 | -0.02 | -0.01 | -0.09 | -4.12 | 240 | sì |
| 121 | Male High Register Gentle | Male High Register | Singing | Gentle | 2.5 | -11.0 | -2.43 | -2.82 | -0.00 | -0.11 | -0.05 | -1.60 | 240 | sì |
| 122 | Male High Register Balanced | Male High Register | Singing | Moderate | 4.5 | -17.0 | -4.49 | -4.01 | -0.00 | -0.19 | -0.09 | -4.29 | 240 | sì |
| 123 | Male High Register Firm | Male High Register | Singing | Strong | 7.0 | -21.1 | -6.90 | -5.50 | -0.00 | -0.29 | -0.15 | -7.49 | 240 | sì |
| 124 | Male High Register Belt Safe | Male High Register | Singing | Moderate | 4.0 | -14.9 | -3.94 | -3.81 | -0.00 | -0.17 | -0.08 | -3.47 | 240 | sì |
| 125 | Low Register Gentle | Low Register | Natural Vocal | Gentle | 2.5 | -26.6 | -2.41 | -2.30 | -0.02 | -0.19 | -0.04 | -2.33 | 240 | sì |
| 126 | Low Register Balanced | Low Register | Natural Vocal | Moderate | 4.5 | -28.9 | -3.97 | -3.24 | -0.03 | -0.23 | -0.05 | -4.09 | 240 | sì |
| 127 | Low Register Firm | Low Register | Natural Vocal | Strong | 7.0 | -31.0 | -6.53 | -4.61 | -0.06 | -0.35 | -0.09 | -7.24 | 240 | sì |
| 128 | Low Register Deep Voice | Low Register | Natural Vocal | Moderate | 4.0 | -27.3 | -3.89 | -3.17 | -0.03 | -0.23 | -0.05 | -4.03 | 240 | sì |
| 129 | Falsetto Gentle | Falsetto | Singing | Gentle | 2.5 | -12.8 | -2.49 | -3.05 | -0.00 | -0.01 | -0.04 | -2.22 | 240 | sì |
| 130 | Falsetto Balanced | Falsetto | Singing | Moderate | 4.5 | -18.8 | -4.44 | -4.49 | -0.00 | -0.03 | -0.07 | -4.59 | 240 | sì |
| 131 | Falsetto Firm | Falsetto | Singing | Strong | 7.0 | -22.3 | -6.98 | -6.24 | -0.00 | -0.06 | -0.11 | -7.75 | 240 | sì |
| 132 | Falsetto Airy Falsetto | Falsetto | Singing | Moderate | 3.0 | -14.2 | -3.00 | -3.46 | -0.00 | -0.01 | -0.04 | -2.70 | 240 | sì |
| 133 | Backing Vocals Gentle | Backing Vocals | Wide Control | Moderate | 2.5 | -5.0 | -2.52 | -2.45 | -0.00 | -0.00 | -0.02 | -2.78 | 240 | sì |
| 134 | Backing Vocals Balanced | Backing Vocals | Wide Control | Moderate | 4.5 | -9.3 | -4.40 | -4.24 | -0.01 | -0.01 | -0.04 | -4.93 | 240 | sì |
| 135 | Backing Vocals Firm | Backing Vocals | Wide Control | Strong | 7.0 | -13.7 | -7.03 | -6.89 | -0.03 | -0.03 | -0.07 | -8.00 | 240 | sì |
| 136 | Backing Vocals Tuck Them In | Backing Vocals | Wide Control | Strong | 7.0 | -16.9 | -6.98 | -6.50 | -0.03 | -0.02 | -0.07 | -8.04 | 240 | sì |
| 137 | Choir Gentle | Choir | Wide Control | Gentle | 2.5 | -13.1 | -2.49 | -2.07 | -0.03 | -0.10 | -0.04 | -2.07 | 240 | sì |
| 138 | Choir Balanced | Choir | Wide Control | Moderate | 4.5 | -18.1 | -4.49 | -3.61 | -0.07 | -0.15 | -0.08 | -4.15 | 240 | sì |
| 139 | Choir Firm | Choir | Wide Control | Strong | 7.0 | -21.2 | -6.90 | -5.53 | -0.14 | -0.22 | -0.12 | -6.68 | 240 | sì |
| 140 | Choir Ensemble Smooth | Choir | Wide Control | Strong | 5.0 | -20.7 | -4.95 | -3.93 | -0.11 | -0.18 | -0.10 | -4.79 | 240 | sì |
| 141 | Doubled Vocals Gentle | Doubled Vocals | Intelligent Hybrid | Moderate | 2.5 | -11.0 | -2.59 | -2.71 | -0.14 | -0.02 | -0.02 | -2.83 | 240 | sì |
| 142 | Doubled Vocals Balanced | Doubled Vocals | Intelligent Hybrid | Moderate | 4.5 | -18.8 | -4.43 | -4.28 | -0.19 | -0.05 | -0.04 | -5.20 | 240 | sì |
| 143 | Doubled Vocals Firm | Doubled Vocals | Intelligent Hybrid | Strong | 7.0 | -28.1 | -6.94 | -6.29 | -0.25 | -0.11 | -0.07 | -8.38 | 240 | sì |
| 144 | Doubled Vocals Double Lock | Doubled Vocals | Intelligent Hybrid | Strong | 5.5 | -29.4 | -4.98 | -4.62 | -0.20 | -0.08 | -0.05 | -5.94 | 240 | sì |
| 145 | Layered Vocals Gentle | Layered Vocals | Wide Control | Gentle | 2.5 | -19.8 | -2.42 | -2.50 | -0.00 | -0.08 | -0.03 | -1.60 | 240 | sì |
| 146 | Layered Vocals Balanced | Layered Vocals | Wide Control | Moderate | 4.5 | -27.4 | -4.43 | -4.12 | -0.00 | -0.15 | -0.06 | -3.74 | 240 | sì |
| 147 | Layered Vocals Firm | Layered Vocals | Wide Control | Strong | 7.0 | -26.1 | -6.91 | -5.90 | -0.01 | -0.22 | -0.08 | -6.56 | 240 | sì |
| 148 | Layered Vocals Stack Control | Layered Vocals | Wide Control | Strong | 7.0 | -26.2 | -6.96 | -6.96 | -0.01 | -0.21 | -0.08 | -5.19 | 240 | sì |
| 149 | Compressed Vocals Gentle | Compressed Vocals | Intelligent Hybrid | Moderate | 2.5 | -5.1 | -2.53 | -2.84 | -0.07 | -0.11 | -0.09 | -3.18 | 240 | sì |
| 150 | Compressed Vocals Balanced | Compressed Vocals | Intelligent Hybrid | Strong | 4.5 | -15.0 | -4.61 | -4.49 | -0.12 | -0.20 | -0.17 | -5.83 | 240 | sì |
| 151 | Compressed Vocals Firm | Compressed Vocals | Intelligent Hybrid | Strong | 7.0 | -29.5 | -6.63 | -6.47 | -0.20 | -0.36 | -0.33 | -8.19 | 240 | sì |
| 152 | Compressed Vocals Post-Compressor | Compressed Vocals | Intelligent Hybrid | Strong | 6.5 | -23.7 | -6.41 | -6.55 | -0.18 | -0.31 | -0.26 | -7.93 | 240 | sì |
| 153 | Saturated Vocals Gentle | Saturated Vocals | Wide Control | Moderate | 2.5 | -6.1 | -2.60 | -2.73 | -0.02 | -0.02 | -1.08 | -3.14 | 240 | sì |
| 154 | Saturated Vocals Balanced | Saturated Vocals | Wide Control | Strong | 4.5 | -11.2 | -4.54 | -4.38 | -0.05 | -0.03 | -1.43 | -5.45 | 240 | sì |
| 155 | Saturated Vocals Firm | Saturated Vocals | Wide Control | Strong | 7.0 | -15.5 | -7.03 | -6.26 | -0.10 | -0.06 | -1.70 | -8.28 | 240 | sì |
| 156 | Saturated Vocals Drive Tamer | Saturated Vocals | Wide Control | Strong | 6.0 | -13.5 | -5.90 | -5.48 | -0.07 | -0.04 | -1.65 | -7.00 | 240 | sì |
| 157 | Bright Condenser Recordings Gentle | Bright Condenser Recordings | Intelligent Hybrid | Gentle | 2.5 | -7.4 | -2.47 | -2.25 | -0.01 | -0.04 | -0.03 | -2.36 | 240 | sì |
| 158 | Bright Condenser Recordings Balanced | Bright Condenser Recordings | Intelligent Hybrid | Moderate | 4.5 | -15.0 | -4.47 | -3.71 | -0.03 | -0.09 | -0.05 | -4.64 | 240 | sì |
| 159 | Bright Condenser Recordings Firm | Bright Condenser Recordings | Intelligent Hybrid | Strong | 7.0 | -22.0 | -6.99 | -5.60 | -0.06 | -0.17 | -0.09 | -7.50 | 240 | sì |
| 160 | Bright Condenser Recordings Large Diaphragm | Bright Condenser Recordings | Intelligent Hybrid | Strong | 5.0 | -19.5 | -4.95 | -3.99 | -0.04 | -0.10 | -0.06 | -5.23 | 240 | sì |
| 161 | Dynamic Microphone Recordings Gentle | Dynamic Microphone Recordings | Natural Vocal | Gentle | 2.5 | -14.6 | -2.48 | -2.27 | -0.01 | -0.06 | -0.07 | -3.97 | 240 | sì |
| 162 | Dynamic Microphone Recordings Balanced | Dynamic Microphone Recordings | Natural Vocal | Moderate | 4.5 | -20.6 | -4.44 | -3.67 | -0.02 | -0.12 | -0.12 | -5.78 | 240 | sì |
| 163 | Dynamic Microphone Recordings Firm | Dynamic Microphone Recordings | Natural Vocal | Strong | 7.0 | -23.1 | -6.97 | -5.47 | -0.04 | -0.19 | -0.19 | -8.09 | 240 | sì |
| 164 | Dynamic Microphone Recordings Broadcast Dynamic | Dynamic Microphone Recordings | Natural Vocal | Moderate | 3.5 | -13.5 | -3.42 | -2.95 | -0.02 | -0.07 | -0.08 | -5.12 | 240 | sì |
| 165 | Harsh Recordings Gentle | Harsh Recordings | Aggressive Repair | Gentle | 2.5 | +6.3 | -2.40 | -2.71 | -0.00 | -0.00 | -0.05 | -2.74 | 240 | sì |
| 166 | Harsh Recordings Balanced | Harsh Recordings | Aggressive Repair | Strong | 4.5 | +0.1 | -4.53 | -4.91 | -0.00 | -0.00 | -0.10 | -5.69 | 240 | sì |
| 167 | Harsh Recordings Firm | Harsh Recordings | Aggressive Repair | Strong | 7.0 | -6.6 | -7.07 | -7.76 | -0.02 | -0.02 | -0.18 | -9.06 | 240 | sì |
| 168 | Harsh Recordings Harsh Room | Harsh Recordings | Aggressive Repair | Very strong | 9.0 | -24.0 | -8.91 | -10.24 | -0.21 | -0.04 | -0.27 | -11.89 | 240 | sì |
| 169 | Vintage Recordings Gentle | Vintage Recordings | Natural Vocal | Moderate | 2.5 | -7.3 | -2.54 | -1.76 | -0.00 | -0.11 | -0.01 | -2.52 | 240 | sì |
| 170 | Vintage Recordings Balanced | Vintage Recordings | Natural Vocal | Moderate | 4.5 | -19.2 | -4.46 | -3.50 | -0.00 | -0.16 | -0.04 | -4.75 | 240 | sì |
| 171 | Vintage Recordings Firm | Vintage Recordings | Natural Vocal | Strong | 7.0 | -28.3 | -6.97 | -5.62 | -0.02 | -0.25 | -0.08 | -7.63 | 240 | sì |
| 172 | Vintage Recordings Archive | Vintage Recordings | Natural Vocal | Moderate | 3.5 | -10.6 | -3.49 | -2.55 | -0.00 | -0.10 | -0.02 | -3.48 | 240 | sì |
| 173 | Repair Gentle | Repair | Aggressive Repair | Gentle | 2.5 | +4.0 | -2.44 | -2.06 | -0.04 | -0.02 | -0.01 | -2.29 | 240 | sì |
| 174 | Repair Balanced | Repair | Aggressive Repair | Strong | 4.5 | -2.0 | -4.56 | -3.86 | -0.06 | -0.06 | -0.01 | -4.56 | 240 | sì |
| 175 | Repair Firm | Repair | Aggressive Repair | Strong | 7.0 | -7.9 | -7.05 | -6.05 | -0.10 | -0.11 | -0.03 | -7.00 | 240 | sì |
| 176 | Repair Problem Spot | Repair | Aggressive Repair | Very strong | 8.0 | -18.9 | -8.05 | -7.47 | -0.14 | -0.15 | -0.08 | -7.96 | 240 | sì |
| 177 | Extreme Repair Gentle | Extreme Repair | Aggressive Repair | Gentle | 2.5 | +3.5 | -2.44 | -2.76 | -0.01 | -0.00 | -0.05 | -2.56 | 736 | sì |
| 178 | Extreme Repair Balanced | Extreme Repair | Aggressive Repair | Strong | 4.5 | -1.8 | -4.51 | -4.67 | -0.02 | -0.02 | -0.07 | -4.87 | 736 | sì |
| 179 | Extreme Repair Firm | Extreme Repair | Aggressive Repair | Strong | 7.0 | -7.0 | -7.02 | -6.69 | -0.06 | -0.07 | -0.11 | -7.80 | 736 | sì |
| 180 | Extreme Repair Last Resort | Extreme Repair | Aggressive Repair | Very strong | 12.0 | -33.6 | -10.92 | -9.47 | -0.15 | -0.24 | -0.26 | -13.32 | 736 | sì |
| 181 | Mix Bus Gentle | Mix Bus | Split-Band | Moderate | 2.5 | -11.0 | -2.50 | -2.10 | -0.04 | -0.01 | -0.05 | -2.07 | 240 | sì |
| 182 | Mix Bus Balanced | Mix Bus | Split-Band | Moderate | 4.5 | -16.7 | -4.49 | -3.49 | -0.05 | -0.02 | -0.09 | -4.02 | 240 | sì |
| 183 | Mix Bus Firm | Mix Bus | Split-Band | Strong | 7.0 | -20.5 | -6.93 | -5.29 | -0.08 | -0.04 | -0.14 | -6.40 | 240 | sì |
| 184 | Mix Bus Master Gentle | Mix Bus | Split-Band | Gentle | 2.0 | -10.0 | -2.02 | -1.70 | -0.03 | -0.01 | -0.04 | -1.67 | 240 | sì |
| 185 | Dialogue Gentle | Dialogue | Broadcast | Moderate | 2.5 | -11.0 | -2.55 | -2.76 | -0.06 | -0.06 | -0.07 | -3.24 | 240 | sì |
| 186 | Dialogue Balanced | Dialogue | Broadcast | Moderate | 4.5 | -29.9 | -4.39 | -4.42 | -0.10 | -0.20 | -0.14 | -4.80 | 240 | sì |
| 187 | Dialogue Firm | Dialogue | Broadcast | Strong | 7.0 | -30.7 | -5.92 | -5.77 | -0.14 | -0.30 | -0.20 | -6.26 | 240 | sì |
| 188 | Dialogue Production Dialogue | Dialogue | Broadcast | Strong | 5.0 | -25.8 | -4.93 | -5.01 | -0.11 | -0.20 | -0.15 | -5.42 | 240 | sì |
| 189 | Film Voice Gentle | Film Voice | Natural Vocal | Moderate | 2.5 | -10.6 | -2.60 | -3.12 | -0.01 | -0.01 | -0.03 | -2.73 | 736 | sì |
| 190 | Film Voice Balanced | Film Voice | Natural Vocal | Moderate | 4.5 | -15.5 | -4.41 | -4.92 | -0.01 | -0.02 | -0.05 | -4.21 | 736 | sì |
| 191 | Film Voice Firm | Film Voice | Natural Vocal | Strong | 7.0 | -19.4 | -7.10 | -7.39 | -0.03 | -0.05 | -0.08 | -6.56 | 736 | sì |
| 192 | Film Voice Linear Phase Post | Film Voice | Natural Vocal | Moderate | 4.5 | -15.5 | -4.41 | -4.92 | -0.01 | -0.02 | -0.05 | -4.21 | 736 | sì |
| 193 | Creative Gentle | Creative | Creative | Moderate | 2.5 | -11.0 | -2.56 | -3.76 | -0.05 | -0.02 | -0.09 | -2.22 | 240 | sì |
| 194 | Creative Balanced | Creative | Creative | Moderate | 4.5 | -26.2 | -4.01 | -5.22 | -0.08 | -0.05 | -0.14 | -3.73 | 240 | sì |
| 195 | Creative Firm | Creative | Creative | Strong | 7.0 | -26.7 | -5.03 | -6.79 | -0.11 | -0.07 | -0.17 | -4.67 | 240 | no |
| 196 | Creative Lisp Effect | Creative | Creative | Very strong | 16.0 | -35.7 | -15.99 | -14.45 | -0.18 | -0.13 | -0.23 | -17.55 | 240 | sì |
| 197 | Experimental Gentle | Experimental | Creative | Gentle | 2.5 | -14.7 | -1.38 | -1.37 | -0.02 | -0.02 | -0.02 | -1.45 | 240 | no |
| 198 | Experimental Balanced | Experimental | Creative | Gentle | 4.5 | -15.0 | -1.54 | -1.51 | -0.02 | -0.03 | -0.02 | -1.58 | 240 | no |
| 199 | Experimental Firm | Experimental | Creative | Gentle | 7.0 | -20.0 | -1.89 | -1.88 | -0.02 | -0.04 | -0.02 | -1.98 | 240 | no |
| 200 | Experimental Side Sibilance Only | Experimental | Creative | Gentle | 12.0 | -30.0 | -2.11 | -2.09 | -0.02 | -0.05 | -0.03 | -2.19 | 240 | no |

Riepilogo: obiettivo raggiunto in 185/200 preset. Mediane sulle voci di prova: sibilanti -3.98 dB, fricative -0.03 dB, occlusive -0.04 dB, vocali HF -0.06 dB. Differenza tra voci di prova e taratura: mediana +0.12 dB, dal 10° al 90° percentile -0.56 … +1.37 dB. Soglie da -35.7 a +6.3 dB re voce.
