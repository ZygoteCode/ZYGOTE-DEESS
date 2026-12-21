# Verifica dei preset di fabbrica

Generato da `Presets/Authoring/factory_presets.py`. 200 preset in 50 categorie. La soglia di ogni preset è cercata finché la riduzione media sulle sibilanti raggiunge l'obiettivo sulle sorgenti di riferimento della sua categoria: voci reali (PTDB-TUG, 4 voci) per le categorie parlate; metà voci reali e metà canto sintetico per quelle cantate. Le voci reali passano nella catena della categoria (sibilanti più forti o più deboli, brillantezza, microfono, compressione, saturazione, rumore).

La verifica usa **altre** voci reali (parlanti di prova), mai usate per addestrare il rilevatore né per tarare i preset, nella stessa catena. **Nessun preset è stato verificato all'ascolto.**

Ogni valore è la media in dB sui singoli suoni, pesata per la durata, così conta ogni sibilante e non solo le più forti (per le vocali: energia sopra 3 kHz). Colonne: *Tarato* = riduzione sulle sorgenti di taratura; *Voci di prova* = variazione su sibilanti, fricative non sibilanti, occlusive, vocali; *Sintetico* = sibilanti della voce sintetica della categoria. OK = taratura entro max(1 dB, 25 %) dall'obiettivo.

| # | Preset | Categoria | Modo | Intensità | Obiettivo (dB) | Soglia (dB re voce) | Tarato | Voci di prova: sibilanti | fricative | occlusive | vocali HF | Sintetico | Latenza | OK |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Natural Male Vocal Gentle | Natural Male Vocal | Natural Vocal | Gentle | 2.5 | -21.1 | -2.44 | -2.63 | -0.01 | -0.42 | -0.13 | -2.22 | 240 | sì |
| 2 | Natural Male Vocal Balanced | Natural Male Vocal | Natural Vocal | Moderate | 4.5 | -29.6 | -4.03 | -4.46 | -0.03 | -0.58 | -0.21 | -3.73 | 240 | sì |
| 3 | Natural Male Vocal Firm | Natural Male Vocal | Natural Vocal | Strong | 7.0 | -34.1 | -6.31 | -6.49 | -0.09 | -0.82 | -0.33 | -6.32 | 240 | sì |
| 4 | Natural Male Vocal Air Keeper | Natural Male Vocal | Natural Vocal | Moderate | 3.5 | -16.2 | -3.47 | -3.71 | -0.02 | -0.60 | -0.18 | -3.14 | 240 | sì |
| 5 | Natural Female Vocal Gentle | Natural Female Vocal | Natural Vocal | Gentle | 2.5 | -30.1 | -2.41 | -2.39 | -0.03 | -0.02 | -0.09 | -1.58 | 240 | sì |
| 6 | Natural Female Vocal Balanced | Natural Female Vocal | Natural Vocal | Moderate | 4.5 | -34.1 | -3.71 | -3.66 | -0.05 | -0.04 | -0.13 | -2.69 | 240 | sì |
| 7 | Natural Female Vocal Firm | Natural Female Vocal | Natural Vocal | Strong | 7.0 | -31.5 | -5.53 | -5.24 | -0.08 | -0.07 | -0.21 | -4.38 | 240 | sì |
| 8 | Natural Female Vocal Air Keeper | Natural Female Vocal | Natural Vocal | Moderate | 3.5 | -18.8 | -3.44 | -3.21 | -0.05 | -0.03 | -0.11 | -2.40 | 240 | sì |
| 9 | Bright Male Vocal Gentle | Bright Male Vocal | Intelligent Hybrid | Gentle | 2.5 | -13.1 | -2.50 | -3.01 | -0.13 | -0.01 | -0.15 | -2.11 | 240 | sì |
| 10 | Bright Male Vocal Balanced | Bright Male Vocal | Intelligent Hybrid | Moderate | 4.5 | -23.1 | -4.43 | -4.64 | -0.18 | -0.02 | -0.22 | -4.11 | 240 | sì |
| 11 | Bright Male Vocal Firm | Bright Male Vocal | Intelligent Hybrid | Strong | 7.0 | -29.4 | -6.59 | -6.60 | -0.24 | -0.04 | -0.33 | -6.52 | 240 | sì |
| 12 | Bright Male Vocal Bright Vowel Guard | Bright Male Vocal | Intelligent Hybrid | Moderate | 4.5 | -23.2 | -4.43 | -4.64 | -0.18 | -0.02 | -0.22 | -4.12 | 240 | sì |
| 13 | Bright Female Vocal Gentle | Bright Female Vocal | Intelligent Hybrid | Moderate | 2.5 | -11.0 | -2.62 | -2.85 | -0.00 | -0.01 | -0.09 | -2.42 | 240 | sì |
| 14 | Bright Female Vocal Balanced | Bright Female Vocal | Intelligent Hybrid | Moderate | 4.5 | -23.5 | -4.43 | -4.79 | -0.02 | -0.02 | -0.17 | -4.27 | 240 | sì |
| 15 | Bright Female Vocal Firm | Bright Female Vocal | Intelligent Hybrid | Strong | 7.0 | -32.3 | -6.62 | -7.18 | -0.07 | -0.06 | -0.27 | -6.62 | 240 | sì |
| 16 | Bright Female Vocal Bright Vowel Guard | Bright Female Vocal | Intelligent Hybrid | Moderate | 4.5 | -23.5 | -4.43 | -4.78 | -0.02 | -0.02 | -0.17 | -4.27 | 240 | sì |
| 17 | Dark Male Vocal Gentle | Dark Male Vocal | Natural Vocal | Gentle | 2.5 | -32.6 | -2.40 | -2.86 | -0.00 | -0.04 | -0.08 | -2.50 | 240 | sì |
| 18 | Dark Male Vocal Balanced | Dark Male Vocal | Natural Vocal | Moderate | 4.5 | -31.3 | -3.77 | -3.87 | -0.00 | -0.07 | -0.10 | -4.06 | 240 | sì |
| 19 | Dark Male Vocal Firm | Dark Male Vocal | Natural Vocal | Strong | 7.0 | -35.6 | -6.19 | -5.64 | -0.01 | -0.18 | -0.16 | -6.74 | 240 | sì |
| 20 | Dark Male Vocal SH Focus | Dark Male Vocal | Natural Vocal | Moderate | 4.0 | -35.4 | -3.89 | -3.97 | -0.01 | -0.08 | -0.11 | -4.18 | 240 | sì |
| 21 | Dark Female Vocal Gentle | Dark Female Vocal | Natural Vocal | Gentle | 2.5 | -29.2 | -2.41 | -2.33 | -0.27 | -0.03 | -0.06 | -2.19 | 240 | sì |
| 22 | Dark Female Vocal Balanced | Dark Female Vocal | Natural Vocal | Moderate | 4.5 | -28.3 | -3.38 | -3.31 | -0.34 | -0.05 | -0.09 | -3.07 | 240 | sì |
| 23 | Dark Female Vocal Firm | Dark Female Vocal | Natural Vocal | Strong | 7.0 | -31.9 | -5.27 | -4.82 | -0.45 | -0.10 | -0.14 | -5.21 | 240 | sì |
| 24 | Dark Female Vocal SH Focus | Dark Female Vocal | Natural Vocal | Moderate | 4.0 | -31.0 | -3.45 | -3.37 | -0.35 | -0.05 | -0.09 | -3.16 | 240 | sì |
| 25 | Aggressive Sibilance Gentle | Aggressive Sibilance | Intelligent Hybrid | Moderate | 2.5 | +1.7 | -2.52 | -2.02 | -0.04 | -0.00 | -0.06 | -2.25 | 240 | sì |
| 26 | Aggressive Sibilance Balanced | Aggressive Sibilance | Intelligent Hybrid | Strong | 4.5 | -6.1 | -4.51 | -3.80 | -0.13 | -0.03 | -0.09 | -4.20 | 240 | sì |
| 27 | Aggressive Sibilance Firm | Aggressive Sibilance | Intelligent Hybrid | Strong | 7.0 | -19.6 | -7.11 | -6.37 | -0.29 | -0.14 | -0.20 | -7.14 | 240 | sì |
| 28 | Aggressive Sibilance Two-Stage Tamer | Aggressive Sibilance | Intelligent Hybrid | Strong | 8.0 | -22.0 | -5.79 | -5.44 | -0.25 | -0.12 | -0.16 | -5.67 | 240 | no |
| 29 | Soft Sibilance Gentle | Soft Sibilance | Precision Sibilance | Gentle | 2.5 | -33.1 | -2.43 | -2.02 | -0.11 | -0.03 | -0.07 | -2.01 | 240 | sì |
| 30 | Soft Sibilance Balanced | Soft Sibilance | Precision Sibilance | Moderate | 4.5 | -29.4 | -3.02 | -2.42 | -0.12 | -0.03 | -0.09 | -2.32 | 240 | no |
| 31 | Soft Sibilance Firm | Soft Sibilance | Precision Sibilance | Moderate | 7.0 | -31.2 | -4.18 | -3.17 | -0.15 | -0.06 | -0.13 | -3.17 | 240 | no |
| 32 | Soft Sibilance Only The Peaks | Soft Sibilance | Precision Sibilance | Gentle | 2.0 | -23.5 | -1.38 | -1.89 | -0.11 | -0.03 | -0.07 | -1.76 | 240 | sì |
| 33 | Long Sibilance Gentle | Long Sibilance | Singing | Gentle | 2.5 | -13.1 | -2.50 | -2.71 | -0.17 | -0.03 | -0.25 | -2.47 | 240 | sì |
| 34 | Long Sibilance Balanced | Long Sibilance | Singing | Moderate | 4.5 | -33.1 | -4.40 | -4.75 | -0.26 | -0.06 | -0.37 | -4.74 | 240 | sì |
| 35 | Long Sibilance Firm | Long Sibilance | Singing | Strong | 7.0 | -30.8 | -5.91 | -6.35 | -0.35 | -0.10 | -0.51 | -6.50 | 240 | sì |
| 36 | Long Sibilance Sustained S | Long Sibilance | Singing | Moderate | 5.0 | -30.3 | -4.41 | -4.77 | -0.31 | -0.14 | -0.69 | -4.72 | 240 | sì |
| 37 | Short Sibilance Gentle | Short Sibilance | Broadcast | Gentle | 2.5 | -12.6 | -2.49 | -2.77 | -0.32 | -0.01 | -0.07 | -4.46 | 240 | sì |
| 38 | Short Sibilance Balanced | Short Sibilance | Broadcast | Moderate | 4.5 | -29.1 | -4.43 | -4.23 | -0.41 | -0.02 | -0.12 | -6.46 | 240 | sì |
| 39 | Short Sibilance Firm | Short Sibilance | Broadcast | Strong | 7.0 | -30.8 | -6.04 | -5.52 | -0.52 | -0.03 | -0.17 | -8.48 | 240 | sì |
| 40 | Short Sibilance Snappy | Short Sibilance | Broadcast | Moderate | 4.5 | -31.0 | -4.40 | -4.20 | -0.36 | -0.01 | -0.08 | -6.47 | 240 | sì |
| 41 | Strong S Gentle | Strong S | Precision Sibilance | Gentle | 2.5 | -22.7 | -2.39 | -2.64 | -0.00 | -0.01 | -0.07 | -2.96 | 240 | sì |
| 42 | Strong S Balanced | Strong S | Precision Sibilance | Moderate | 4.5 | -28.3 | -2.92 | -3.36 | -0.00 | -0.02 | -0.11 | -3.30 | 240 | no |
| 43 | Strong S Firm | Strong S | Precision Sibilance | Moderate | 7.0 | -30.1 | -3.78 | -4.34 | -0.00 | -0.04 | -0.16 | -4.13 | 240 | no |
| 44 | Strong S Pinpoint S | Strong S | Precision Sibilance | Gentle | 6.0 | -29.1 | -2.31 | -2.76 | -0.00 | -0.02 | -0.09 | -2.48 | 240 | no |
| 45 | Strong SH Gentle | Strong SH | Precision Sibilance | Gentle | 2.5 | -12.9 | -2.49 | -1.78 | -0.00 | -0.16 | -0.11 | -2.35 | 240 | sì |
| 46 | Strong SH Balanced | Strong SH | Precision Sibilance | Moderate | 4.5 | -30.3 | -4.41 | -2.71 | -0.00 | -0.22 | -0.18 | -3.39 | 240 | sì |
| 47 | Strong SH Firm | Strong SH | Precision Sibilance | Strong | 7.0 | -30.9 | -5.81 | -3.49 | -0.01 | -0.28 | -0.24 | -4.33 | 240 | sì |
| 48 | Strong SH Pinpoint SH | Strong SH | Precision Sibilance | Moderate | 5.5 | -29.9 | -3.83 | -2.22 | -0.00 | -0.18 | -0.15 | -2.71 | 240 | no |
| 49 | Sibilant Singing Gentle | Sibilant Singing | Singing | Gentle | 2.5 | -12.8 | -2.49 | -2.54 | -0.06 | -0.02 | -0.11 | -2.94 | 240 | sì |
| 50 | Sibilant Singing Balanced | Sibilant Singing | Singing | Moderate | 4.5 | -24.5 | -4.09 | -4.00 | -0.09 | -0.04 | -0.16 | -4.81 | 240 | sì |
| 51 | Sibilant Singing Firm | Sibilant Singing | Singing | Strong | 7.0 | -30.8 | -5.89 | -5.62 | -0.15 | -0.07 | -0.22 | -7.09 | 240 | sì |
| 52 | Sibilant Singing Vibrato Safe | Sibilant Singing | Singing | Moderate | 5.0 | -32.0 | -4.26 | -4.18 | -0.10 | -0.04 | -0.17 | -4.99 | 240 | sì |
| 53 | Pop Vocal Gentle | Pop Vocal | Intelligent Hybrid | Moderate | 2.5 | -7.4 | -2.59 | -2.48 | -0.07 | -0.07 | -0.06 | -2.95 | 240 | sì |
| 54 | Pop Vocal Balanced | Pop Vocal | Intelligent Hybrid | Moderate | 4.5 | -15.0 | -4.46 | -3.86 | -0.09 | -0.12 | -0.10 | -5.32 | 240 | sì |
| 55 | Pop Vocal Firm | Pop Vocal | Intelligent Hybrid | Strong | 7.0 | -23.5 | -6.93 | -5.76 | -0.14 | -0.19 | -0.16 | -8.41 | 240 | sì |
| 56 | Pop Vocal Modern Tight | Pop Vocal | Intelligent Hybrid | Strong | 6.5 | -19.0 | -6.59 | -5.87 | -0.12 | -0.17 | -0.15 | -7.77 | 240 | sì |
| 57 | Rock Vocal Gentle | Rock Vocal | Natural Vocal | Moderate | 2.5 | -5.8 | -2.51 | -1.79 | -0.03 | -0.05 | -0.11 | -2.66 | 240 | sì |
| 58 | Rock Vocal Balanced | Rock Vocal | Natural Vocal | Moderate | 4.5 | -11.3 | -4.46 | -3.23 | -0.05 | -0.07 | -0.18 | -4.73 | 240 | sì |
| 59 | Rock Vocal Firm | Rock Vocal | Natural Vocal | Strong | 7.0 | -15.3 | -6.91 | -5.25 | -0.09 | -0.11 | -0.30 | -7.14 | 240 | sì |
| 60 | Rock Vocal Grit Keeper | Rock Vocal | Natural Vocal | Moderate | 4.5 | -12.2 | -4.49 | -3.19 | -0.05 | -0.06 | -0.17 | -4.76 | 240 | sì |
| 61 | Metal Vocal Gentle | Metal Vocal | Wide Control | Moderate | 2.5 | -4.6 | -2.61 | -2.66 | -0.03 | -0.02 | -0.20 | -2.97 | 240 | sì |
| 62 | Metal Vocal Balanced | Metal Vocal | Wide Control | Strong | 4.5 | -10.6 | -4.61 | -4.21 | -0.07 | -0.03 | -0.32 | -5.37 | 240 | sì |
| 63 | Metal Vocal Firm | Metal Vocal | Wide Control | Strong | 7.0 | -15.5 | -6.95 | -5.98 | -0.14 | -0.06 | -0.46 | -8.22 | 240 | sì |
| 64 | Metal Vocal Harsh Screams | Metal Vocal | Wide Control | Strong | 7.0 | -16.3 | -6.93 | -6.30 | -0.25 | -0.06 | -0.50 | -8.15 | 240 | sì |
| 65 | Rap Vocal Gentle | Rap Vocal | Broadcast | Gentle | 2.5 | -3.3 | -2.46 | -1.38 | -0.00 | -0.03 | -0.07 | -3.06 | 240 | sì |
| 66 | Rap Vocal Balanced | Rap Vocal | Broadcast | Moderate | 4.5 | -13.1 | -4.48 | -3.09 | -0.02 | -0.12 | -0.16 | -5.31 | 240 | sì |
| 67 | Rap Vocal Firm | Rap Vocal | Broadcast | Strong | 7.0 | -28.4 | -6.91 | -4.93 | -0.04 | -0.35 | -0.31 | -7.74 | 240 | sì |
| 68 | Rap Vocal Fast Delivery | Rap Vocal | Broadcast | Strong | 5.0 | -19.3 | -4.96 | -3.46 | -0.02 | -0.16 | -0.12 | -5.67 | 240 | sì |
| 69 | Hip-Hop Vocal Gentle | Hip-Hop Vocal | Natural Vocal | Gentle | 2.5 | -11.0 | -2.42 | -2.66 | -0.17 | -0.02 | -0.14 | -4.34 | 240 | sì |
| 70 | Hip-Hop Vocal Balanced | Hip-Hop Vocal | Natural Vocal | Moderate | 4.5 | -22.6 | -4.39 | -4.42 | -0.22 | -0.03 | -0.26 | -6.63 | 240 | sì |
| 71 | Hip-Hop Vocal Firm | Hip-Hop Vocal | Natural Vocal | Strong | 7.0 | -32.1 | -6.61 | -6.57 | -0.31 | -0.08 | -0.44 | -9.29 | 240 | sì |
| 72 | Hip-Hop Vocal Punch Keeper | Hip-Hop Vocal | Natural Vocal | Moderate | 4.0 | -18.8 | -3.96 | -4.03 | -0.21 | -0.02 | -0.23 | -6.25 | 240 | sì |
| 73 | R&B Vocal Gentle | R&B Vocal | Singing | Gentle | 2.5 | -14.4 | -2.47 | -2.89 | -0.11 | -0.00 | -0.14 | -2.06 | 240 | sì |
| 74 | R&B Vocal Balanced | R&B Vocal | Singing | Moderate | 4.5 | -26.7 | -4.44 | -4.84 | -0.16 | -0.00 | -0.21 | -4.23 | 240 | sì |
| 75 | R&B Vocal Firm | R&B Vocal | Singing | Strong | 7.0 | -31.5 | -6.45 | -6.77 | -0.22 | -0.01 | -0.31 | -6.45 | 240 | sì |
| 76 | R&B Vocal Silky Runs | R&B Vocal | Singing | Moderate | 4.0 | -19.2 | -3.92 | -4.35 | -0.15 | -0.00 | -0.24 | -3.61 | 240 | sì |
| 77 | EDM Vocal Gentle | EDM Vocal | Intelligent Hybrid | Moderate | 2.5 | -3.9 | -2.50 | -2.15 | -0.10 | -0.16 | -0.06 | -2.06 | 240 | sì |
| 78 | EDM Vocal Balanced | EDM Vocal | Intelligent Hybrid | Strong | 4.5 | -10.0 | -4.53 | -3.59 | -0.14 | -0.30 | -0.10 | -4.33 | 240 | sì |
| 79 | EDM Vocal Firm | EDM Vocal | Intelligent Hybrid | Strong | 7.0 | -17.0 | -6.94 | -5.32 | -0.21 | -0.49 | -0.19 | -7.05 | 240 | sì |
| 80 | EDM Vocal Loud And Bright | EDM Vocal | Intelligent Hybrid | Strong | 7.0 | -20.0 | -7.08 | -5.23 | -0.20 | -0.48 | -0.18 | -7.31 | 240 | sì |
| 81 | Acoustic Vocal Gentle | Acoustic Vocal | Natural Vocal | Gentle | 2.5 | -13.0 | -2.48 | -1.90 | -0.02 | -0.04 | -0.08 | -2.22 | 240 | sì |
| 82 | Acoustic Vocal Balanced | Acoustic Vocal | Natural Vocal | Moderate | 4.5 | -21.9 | -4.47 | -3.27 | -0.04 | -0.16 | -0.13 | -4.30 | 240 | sì |
| 83 | Acoustic Vocal Firm | Acoustic Vocal | Natural Vocal | Strong | 7.0 | -23.0 | -6.96 | -4.68 | -0.06 | -0.32 | -0.19 | -7.28 | 240 | sì |
| 84 | Acoustic Vocal Organic | Acoustic Vocal | Natural Vocal | Moderate | 3.0 | -12.0 | -3.02 | -2.36 | -0.03 | -0.05 | -0.10 | -2.65 | 240 | sì |
| 85 | Intimate Vocal Gentle | Intimate Vocal | Natural Vocal | Gentle | 2.5 | -14.7 | -2.43 | -2.99 | -0.01 | -0.07 | -0.05 | -3.30 | 240 | sì |
| 86 | Intimate Vocal Balanced | Intimate Vocal | Natural Vocal | Moderate | 4.5 | -34.3 | -4.41 | -5.31 | -0.03 | -0.18 | -0.13 | -5.97 | 240 | sì |
| 87 | Intimate Vocal Firm | Intimate Vocal | Natural Vocal | Strong | 7.0 | -30.5 | -6.12 | -7.31 | -0.07 | -0.32 | -0.23 | -8.03 | 240 | sì |
| 88 | Intimate Vocal Close Mic | Intimate Vocal | Natural Vocal | Moderate | 4.0 | -25.8 | -3.95 | -4.87 | -0.02 | -0.13 | -0.11 | -5.49 | 240 | sì |
| 89 | Whisper Vocal Gentle | Whisper Vocal | Natural Vocal | Gentle | 2.5 | -29.7 | -1.58 | -2.49 | -0.00 | -0.08 | -0.06 | -3.45 | 240 | sì |
| 90 | Whisper Vocal Balanced | Whisper Vocal | Natural Vocal | Moderate | 4.5 | -33.5 | -4.08 | -3.91 | -0.00 | -0.13 | -0.11 | -4.76 | 240 | sì |
| 91 | Whisper Vocal Firm | Whisper Vocal | Natural Vocal | Strong | 7.0 | -33.2 | -6.55 | -5.66 | -0.02 | -0.24 | -0.18 | -6.62 | 240 | sì |
| 92 | Whisper Vocal Breath Aware | Whisper Vocal | Natural Vocal | Gentle | 2.5 | -16.4 | -2.46 | -2.67 | -0.00 | -0.05 | -0.06 | -3.90 | 240 | sì |
| 93 | Spoken Word Gentle | Spoken Word | Broadcast | Moderate | 2.5 | -10.4 | -2.61 | -2.78 | -0.15 | -0.05 | -0.07 | -3.95 | 240 | sì |
| 94 | Spoken Word Balanced | Spoken Word | Broadcast | Moderate | 4.5 | -18.5 | -4.44 | -4.04 | -0.20 | -0.09 | -0.12 | -5.96 | 240 | sì |
| 95 | Spoken Word Firm | Spoken Word | Broadcast | Strong | 7.0 | -30.1 | -6.91 | -5.69 | -0.28 | -0.19 | -0.22 | -8.34 | 240 | sì |
| 96 | Spoken Word Clarity First | Spoken Word | Broadcast | Moderate | 3.5 | -13.4 | -3.44 | -3.42 | -0.18 | -0.06 | -0.09 | -5.05 | 240 | sì |
| 97 | Podcast Gentle | Podcast | Broadcast | Gentle | 2.5 | -8.8 | -2.48 | -1.80 | -0.34 | -0.03 | -0.08 | -5.04 | 240 | sì |
| 98 | Podcast Balanced | Podcast | Broadcast | Moderate | 4.5 | -17.8 | -4.47 | -2.97 | -0.48 | -0.05 | -0.14 | -7.12 | 240 | sì |
| 99 | Podcast Firm | Podcast | Broadcast | Strong | 7.0 | -31.4 | -6.91 | -4.58 | -0.67 | -0.10 | -0.26 | -9.62 | 240 | sì |
| 100 | Podcast Live Zero Latency | Podcast | Broadcast | Moderate | 4.0 | -16.0 | -3.98 | -2.60 | -0.46 | -0.04 | -0.10 | -6.83 | 0 | sì |
| 101 | Broadcast Gentle | Broadcast | Broadcast | Gentle | 2.5 | -5.4 | -2.39 | -1.97 | -0.01 | -0.03 | -0.06 | -3.34 | 96 | sì |
| 102 | Broadcast Balanced | Broadcast | Broadcast | Moderate | 4.5 | -15.0 | -4.40 | -3.45 | -0.03 | -0.10 | -0.12 | -5.09 | 96 | sì |
| 103 | Broadcast Firm | Broadcast | Broadcast | Strong | 7.0 | -32.1 | -6.61 | -5.30 | -0.07 | -0.19 | -0.22 | -7.05 | 96 | sì |
| 104 | Broadcast On Air | Broadcast | Broadcast | Moderate | 4.5 | -18.1 | -4.46 | -3.53 | -0.03 | -0.11 | -0.13 | -5.14 | 0 | sì |
| 105 | Voiceover Gentle | Voiceover | Broadcast | Gentle | 2.5 | -14.6 | -2.47 | -3.23 | -0.04 | -0.02 | -0.09 | -2.64 | 240 | sì |
| 106 | Voiceover Balanced | Voiceover | Broadcast | Moderate | 4.5 | -34.6 | -3.71 | -4.99 | -0.07 | -0.05 | -0.15 | -3.61 | 240 | sì |
| 107 | Voiceover Firm | Voiceover | Broadcast | Strong | 7.0 | -32.0 | -4.87 | -6.78 | -0.11 | -0.08 | -0.20 | -4.67 | 240 | no |
| 108 | Voiceover Commercial Polish | Voiceover | Broadcast | Strong | 6.0 | -29.8 | -4.59 | -6.85 | -0.08 | -0.06 | -0.17 | -4.34 | 240 | sì |
| 109 | Audiobook Gentle | Audiobook | Broadcast | Gentle | 2.5 | -25.8 | -2.39 | -3.09 | -0.09 | -0.04 | -0.08 | -3.97 | 240 | sì |
| 110 | Audiobook Balanced | Audiobook | Broadcast | Moderate | 4.5 | -28.6 | -3.29 | -3.94 | -0.11 | -0.06 | -0.10 | -5.45 | 240 | no |
| 111 | Audiobook Firm | Audiobook | Broadcast | Strong | 7.0 | -32.7 | -4.79 | -5.30 | -0.16 | -0.11 | -0.15 | -7.74 | 240 | no |
| 112 | Audiobook Long Session Consistency | Audiobook | Broadcast | Moderate | 3.5 | -29.4 | -2.98 | -3.55 | -0.11 | -0.06 | -0.09 | -5.21 | 240 | sì |
| 113 | Streaming Gentle | Streaming | Broadcast | Moderate | 2.5 | -11.0 | -2.58 | -2.59 | -0.02 | -0.06 | -0.04 | -3.68 | 0 | sì |
| 114 | Streaming Balanced | Streaming | Broadcast | Moderate | 4.5 | -24.4 | -4.16 | -4.06 | -0.04 | -0.12 | -0.07 | -5.55 | 0 | sì |
| 115 | Streaming Firm | Streaming | Broadcast | Strong | 7.0 | -31.0 | -5.53 | -5.44 | -0.07 | -0.19 | -0.11 | -7.37 | 0 | sì |
| 116 | Streaming Game Stream Safe | Streaming | Broadcast | Moderate | 4.0 | -22.4 | -3.95 | -3.82 | -0.04 | -0.07 | -0.07 | -5.29 | 0 | sì |
| 117 | Female High Register Gentle | Female High Register | Singing | Gentle | 2.5 | -7.3 | -2.45 | -2.95 | -0.01 | -0.10 | -0.13 | -2.42 | 240 | sì |
| 118 | Female High Register Balanced | Female High Register | Singing | Moderate | 4.5 | -15.0 | -4.48 | -4.79 | -0.03 | -0.19 | -0.22 | -4.82 | 240 | sì |
| 119 | Female High Register Firm | Female High Register | Singing | Strong | 7.0 | -22.8 | -6.97 | -7.14 | -0.07 | -0.32 | -0.36 | -7.69 | 240 | sì |
| 120 | Female High Register Head Voice Safe | Female High Register | Singing | Moderate | 4.0 | -12.3 | -3.99 | -4.51 | -0.02 | -0.17 | -0.19 | -4.20 | 240 | sì |
| 121 | Male High Register Gentle | Male High Register | Singing | Gentle | 2.5 | -11.0 | -2.44 | -2.72 | -0.00 | -0.11 | -0.13 | -1.59 | 240 | sì |
| 122 | Male High Register Balanced | Male High Register | Singing | Moderate | 4.5 | -17.1 | -4.48 | -3.87 | -0.00 | -0.19 | -0.21 | -4.30 | 240 | sì |
| 123 | Male High Register Firm | Male High Register | Singing | Strong | 7.0 | -21.4 | -6.89 | -5.32 | -0.01 | -0.28 | -0.32 | -7.54 | 240 | sì |
| 124 | Male High Register Belt Safe | Male High Register | Singing | Moderate | 4.0 | -15.0 | -3.95 | -3.68 | -0.00 | -0.17 | -0.19 | -3.50 | 240 | sì |
| 125 | Low Register Gentle | Low Register | Natural Vocal | Gentle | 2.5 | -26.9 | -2.40 | -2.29 | -0.06 | -0.19 | -0.07 | -2.33 | 240 | sì |
| 126 | Low Register Balanced | Low Register | Natural Vocal | Moderate | 4.5 | -29.4 | -3.95 | -3.22 | -0.10 | -0.24 | -0.10 | -4.08 | 240 | sì |
| 127 | Low Register Firm | Low Register | Natural Vocal | Strong | 7.0 | -31.6 | -6.48 | -4.56 | -0.17 | -0.35 | -0.16 | -7.21 | 240 | sì |
| 128 | Low Register Deep Voice | Low Register | Natural Vocal | Moderate | 4.0 | -27.9 | -3.88 | -3.15 | -0.09 | -0.24 | -0.10 | -4.03 | 240 | sì |
| 129 | Falsetto Gentle | Falsetto | Singing | Gentle | 2.5 | -12.9 | -2.49 | -2.99 | -0.02 | -0.02 | -0.17 | -2.23 | 240 | sì |
| 130 | Falsetto Balanced | Falsetto | Singing | Moderate | 4.5 | -19.1 | -4.43 | -4.39 | -0.02 | -0.05 | -0.25 | -4.63 | 240 | sì |
| 131 | Falsetto Firm | Falsetto | Singing | Strong | 7.0 | -22.9 | -6.98 | -6.10 | -0.04 | -0.10 | -0.35 | -7.87 | 240 | sì |
| 132 | Falsetto Airy Falsetto | Falsetto | Singing | Moderate | 3.0 | -14.3 | -3.01 | -3.39 | -0.02 | -0.03 | -0.19 | -2.71 | 240 | sì |
| 133 | Backing Vocals Gentle | Backing Vocals | Wide Control | Moderate | 2.5 | -5.0 | -2.52 | -2.49 | -0.01 | -0.02 | -0.07 | -2.78 | 240 | sì |
| 134 | Backing Vocals Balanced | Backing Vocals | Wide Control | Moderate | 4.5 | -9.2 | -4.38 | -4.26 | -0.03 | -0.03 | -0.12 | -4.90 | 240 | sì |
| 135 | Backing Vocals Firm | Backing Vocals | Wide Control | Strong | 7.0 | -13.8 | -7.04 | -6.92 | -0.05 | -0.07 | -0.18 | -8.02 | 240 | sì |
| 136 | Backing Vocals Tuck Them In | Backing Vocals | Wide Control | Strong | 7.0 | -16.9 | -6.97 | -6.51 | -0.05 | -0.05 | -0.17 | -8.02 | 240 | sì |
| 137 | Choir Gentle | Choir | Wide Control | Gentle | 2.5 | -13.2 | -2.49 | -2.04 | -0.11 | -0.11 | -0.11 | -2.09 | 240 | sì |
| 138 | Choir Balanced | Choir | Wide Control | Moderate | 4.5 | -18.3 | -4.48 | -3.54 | -0.22 | -0.17 | -0.18 | -4.18 | 240 | sì |
| 139 | Choir Firm | Choir | Wide Control | Strong | 7.0 | -22.0 | -6.99 | -5.46 | -0.37 | -0.27 | -0.27 | -6.88 | 240 | sì |
| 140 | Choir Ensemble Smooth | Choir | Wide Control | Strong | 5.0 | -20.9 | -4.93 | -3.85 | -0.34 | -0.31 | -0.33 | -4.81 | 240 | sì |
| 141 | Doubled Vocals Gentle | Doubled Vocals | Intelligent Hybrid | Moderate | 2.5 | -11.0 | -2.59 | -2.70 | -0.28 | -0.05 | -0.05 | -2.83 | 240 | sì |
| 142 | Doubled Vocals Balanced | Doubled Vocals | Intelligent Hybrid | Moderate | 4.5 | -19.0 | -4.43 | -4.24 | -0.37 | -0.10 | -0.08 | -5.23 | 240 | sì |
| 143 | Doubled Vocals Firm | Doubled Vocals | Intelligent Hybrid | Strong | 7.0 | -29.0 | -6.92 | -6.21 | -0.49 | -0.22 | -0.15 | -8.39 | 240 | sì |
| 144 | Doubled Vocals Double Lock | Doubled Vocals | Intelligent Hybrid | Strong | 5.5 | -29.8 | -4.95 | -4.55 | -0.38 | -0.14 | -0.10 | -5.93 | 240 | sì |
| 145 | Layered Vocals Gentle | Layered Vocals | Wide Control | Gentle | 2.5 | -20.0 | -2.41 | -2.48 | -0.00 | -0.10 | -0.09 | -1.61 | 240 | sì |
| 146 | Layered Vocals Balanced | Layered Vocals | Wide Control | Moderate | 4.5 | -28.0 | -4.42 | -4.10 | -0.01 | -0.17 | -0.15 | -3.77 | 240 | sì |
| 147 | Layered Vocals Firm | Layered Vocals | Wide Control | Strong | 7.0 | -26.5 | -6.91 | -5.86 | -0.01 | -0.24 | -0.20 | -6.65 | 240 | sì |
| 148 | Layered Vocals Stack Control | Layered Vocals | Wide Control | Strong | 7.0 | -26.9 | -6.96 | -6.90 | -0.01 | -0.25 | -0.22 | -5.27 | 240 | sì |
| 149 | Compressed Vocals Gentle | Compressed Vocals | Intelligent Hybrid | Moderate | 2.5 | -5.0 | -2.52 | -2.83 | -0.11 | -0.10 | -0.17 | -3.17 | 240 | sì |
| 150 | Compressed Vocals Balanced | Compressed Vocals | Intelligent Hybrid | Strong | 4.5 | -15.0 | -4.60 | -4.45 | -0.18 | -0.18 | -0.29 | -5.83 | 240 | sì |
| 151 | Compressed Vocals Firm | Compressed Vocals | Intelligent Hybrid | Strong | 7.0 | -30.1 | -6.59 | -6.40 | -0.30 | -0.33 | -0.52 | -8.17 | 240 | sì |
| 152 | Compressed Vocals Post-Compressor | Compressed Vocals | Intelligent Hybrid | Strong | 6.5 | -24.0 | -6.39 | -6.49 | -0.28 | -0.29 | -0.43 | -7.94 | 240 | sì |
| 153 | Saturated Vocals Gentle | Saturated Vocals | Wide Control | Gentle | 2.5 | -5.2 | -2.46 | -2.58 | -0.03 | -0.02 | -1.13 | -2.89 | 240 | sì |
| 154 | Saturated Vocals Balanced | Saturated Vocals | Wide Control | Strong | 4.5 | -11.1 | -4.54 | -4.34 | -0.09 | -0.04 | -1.53 | -5.43 | 240 | sì |
| 155 | Saturated Vocals Firm | Saturated Vocals | Wide Control | Strong | 7.0 | -15.6 | -7.06 | -6.21 | -0.17 | -0.08 | -1.83 | -8.31 | 240 | sì |
| 156 | Saturated Vocals Drive Tamer | Saturated Vocals | Wide Control | Strong | 6.0 | -13.3 | -5.89 | -5.39 | -0.11 | -0.06 | -1.77 | -6.94 | 240 | sì |
| 157 | Bright Condenser Recordings Gentle | Bright Condenser Recordings | Intelligent Hybrid | Gentle | 2.5 | -7.5 | -2.47 | -2.24 | -0.02 | -0.05 | -0.06 | -2.39 | 240 | sì |
| 158 | Bright Condenser Recordings Balanced | Bright Condenser Recordings | Intelligent Hybrid | Moderate | 4.5 | -15.0 | -4.43 | -3.65 | -0.05 | -0.11 | -0.11 | -4.62 | 240 | sì |
| 159 | Bright Condenser Recordings Firm | Bright Condenser Recordings | Intelligent Hybrid | Strong | 7.0 | -23.0 | -6.97 | -5.54 | -0.10 | -0.21 | -0.19 | -7.55 | 240 | sì |
| 160 | Bright Condenser Recordings Large Diaphragm | Bright Condenser Recordings | Intelligent Hybrid | Strong | 5.0 | -20.1 | -4.94 | -3.95 | -0.06 | -0.13 | -0.12 | -5.26 | 240 | sì |
| 161 | Dynamic Microphone Recordings Gentle | Dynamic Microphone Recordings | Natural Vocal | Gentle | 2.5 | -14.6 | -2.48 | -2.24 | -0.02 | -0.06 | -0.13 | -3.97 | 240 | sì |
| 162 | Dynamic Microphone Recordings Balanced | Dynamic Microphone Recordings | Natural Vocal | Moderate | 4.5 | -20.7 | -4.44 | -3.62 | -0.03 | -0.12 | -0.20 | -5.77 | 240 | sì |
| 163 | Dynamic Microphone Recordings Firm | Dynamic Microphone Recordings | Natural Vocal | Strong | 7.0 | -23.5 | -6.96 | -5.42 | -0.06 | -0.21 | -0.31 | -8.07 | 240 | sì |
| 164 | Dynamic Microphone Recordings Broadcast Dynamic | Dynamic Microphone Recordings | Natural Vocal | Moderate | 3.5 | -13.5 | -3.42 | -2.92 | -0.03 | -0.08 | -0.16 | -5.11 | 240 | sì |
| 165 | Harsh Recordings Gentle | Harsh Recordings | Aggressive Repair | Gentle | 2.5 | +6.1 | -2.49 | -2.76 | -0.01 | -0.02 | -0.10 | -2.86 | 240 | sì |
| 166 | Harsh Recordings Balanced | Harsh Recordings | Aggressive Repair | Moderate | 4.5 | +0.7 | -4.41 | -4.75 | -0.01 | -0.04 | -0.17 | -5.51 | 240 | sì |
| 167 | Harsh Recordings Firm | Harsh Recordings | Aggressive Repair | Strong | 7.0 | -6.5 | -7.03 | -7.66 | -0.03 | -0.07 | -0.29 | -9.05 | 240 | sì |
| 168 | Harsh Recordings Harsh Room | Harsh Recordings | Aggressive Repair | Very strong | 9.0 | -30.8 | -8.88 | -10.31 | -0.27 | -0.17 | -0.50 | -11.90 | 240 | sì |
| 169 | Vintage Recordings Gentle | Vintage Recordings | Natural Vocal | Moderate | 2.5 | -7.3 | -2.54 | -1.75 | -0.01 | -0.11 | -0.07 | -2.51 | 240 | sì |
| 170 | Vintage Recordings Balanced | Vintage Recordings | Natural Vocal | Moderate | 4.5 | -19.8 | -4.46 | -3.46 | -0.05 | -0.17 | -0.15 | -4.78 | 240 | sì |
| 171 | Vintage Recordings Firm | Vintage Recordings | Natural Vocal | Strong | 7.0 | -30.5 | -6.95 | -5.59 | -0.12 | -0.29 | -0.28 | -7.69 | 240 | sì |
| 172 | Vintage Recordings Archive | Vintage Recordings | Natural Vocal | Moderate | 3.5 | -10.7 | -3.49 | -2.53 | -0.03 | -0.11 | -0.10 | -3.49 | 240 | sì |
| 173 | Repair Gentle | Repair | Aggressive Repair | Gentle | 2.5 | +4.2 | -2.42 | -2.06 | -0.08 | -0.02 | -0.02 | -2.24 | 240 | sì |
| 174 | Repair Balanced | Repair | Aggressive Repair | Strong | 4.5 | -2.1 | -4.62 | -3.90 | -0.13 | -0.07 | -0.04 | -4.59 | 240 | sì |
| 175 | Repair Firm | Repair | Aggressive Repair | Strong | 7.0 | -7.4 | -6.90 | -5.87 | -0.21 | -0.12 | -0.06 | -6.86 | 240 | sì |
| 176 | Repair Problem Spot | Repair | Aggressive Repair | Very strong | 8.0 | -20.1 | -8.04 | -7.45 | -0.30 | -0.18 | -0.13 | -7.97 | 240 | sì |
| 177 | Extreme Repair Gentle | Extreme Repair | Aggressive Repair | Moderate | 2.5 | +3.2 | -2.57 | -2.93 | -0.02 | -0.01 | -0.09 | -2.78 | 736 | sì |
| 178 | Extreme Repair Balanced | Extreme Repair | Aggressive Repair | Moderate | 4.5 | -1.6 | -4.50 | -4.67 | -0.04 | -0.03 | -0.14 | -4.90 | 736 | sì |
| 179 | Extreme Repair Firm | Extreme Repair | Aggressive Repair | Strong | 7.0 | -6.9 | -7.02 | -6.67 | -0.09 | -0.10 | -0.23 | -7.84 | 736 | sì |
| 180 | Extreme Repair Last Resort | Extreme Repair | Aggressive Repair | Very strong | 12.0 | -33.7 | -10.86 | -9.38 | -0.18 | -0.32 | -0.50 | -13.32 | 736 | sì |
| 181 | Mix Bus Gentle | Mix Bus | Split-Band | Gentle | 2.5 | -11.0 | -2.49 | -2.09 | -0.06 | -0.04 | -0.11 | -2.08 | 240 | sì |
| 182 | Mix Bus Balanced | Mix Bus | Split-Band | Moderate | 4.5 | -17.0 | -4.49 | -3.47 | -0.09 | -0.07 | -0.18 | -4.06 | 240 | sì |
| 183 | Mix Bus Firm | Mix Bus | Split-Band | Strong | 7.0 | -21.4 | -7.00 | -5.28 | -0.14 | -0.12 | -0.27 | -6.58 | 240 | sì |
| 184 | Mix Bus Master Gentle | Mix Bus | Split-Band | Gentle | 2.0 | -10.0 | -2.01 | -1.69 | -0.05 | -0.03 | -0.09 | -1.67 | 240 | sì |
| 185 | Dialogue Gentle | Dialogue | Broadcast | Moderate | 2.5 | -11.0 | -2.54 | -2.74 | -0.11 | -0.06 | -0.14 | -3.24 | 240 | sì |
| 186 | Dialogue Balanced | Dialogue | Broadcast | Moderate | 4.5 | -32.1 | -4.41 | -4.41 | -0.19 | -0.21 | -0.26 | -4.82 | 240 | sì |
| 187 | Dialogue Firm | Dialogue | Broadcast | Strong | 7.0 | -30.7 | -5.87 | -5.72 | -0.25 | -0.31 | -0.34 | -6.24 | 240 | sì |
| 188 | Dialogue Production Dialogue | Dialogue | Broadcast | Strong | 5.0 | -26.2 | -4.91 | -4.97 | -0.20 | -0.20 | -0.27 | -5.42 | 240 | sì |
| 189 | Film Voice Gentle | Film Voice | Natural Vocal | Moderate | 2.5 | -10.6 | -2.60 | -3.14 | -0.01 | -0.03 | -0.05 | -2.74 | 736 | sì |
| 190 | Film Voice Balanced | Film Voice | Natural Vocal | Moderate | 4.5 | -15.5 | -4.40 | -4.94 | -0.01 | -0.05 | -0.08 | -4.22 | 736 | sì |
| 191 | Film Voice Firm | Film Voice | Natural Vocal | Strong | 7.0 | -19.5 | -7.07 | -7.40 | -0.03 | -0.10 | -0.12 | -6.58 | 736 | sì |
| 192 | Film Voice Linear Phase Post | Film Voice | Natural Vocal | Moderate | 4.5 | -15.5 | -4.40 | -4.94 | -0.01 | -0.05 | -0.08 | -4.22 | 736 | sì |
| 193 | Creative Gentle | Creative | Creative | Moderate | 2.5 | -11.0 | -2.55 | -3.68 | -0.09 | -0.02 | -0.16 | -2.22 | 240 | sì |
| 194 | Creative Balanced | Creative | Creative | Moderate | 4.5 | -26.8 | -3.99 | -5.14 | -0.12 | -0.07 | -0.25 | -3.72 | 240 | sì |
| 195 | Creative Firm | Creative | Creative | Strong | 7.0 | -26.8 | -4.99 | -6.68 | -0.15 | -0.09 | -0.31 | -4.65 | 240 | no |
| 196 | Creative Lisp Effect | Creative | Creative | Very strong | 16.0 | -35.2 | -15.56 | -14.04 | -0.28 | -0.21 | -0.49 | -17.09 | 240 | sì |
| 197 | Experimental Gentle | Experimental | Creative | Gentle | 2.5 | -14.7 | -1.37 | -1.34 | -0.04 | -0.03 | -0.05 | -1.45 | 240 | no |
| 198 | Experimental Balanced | Experimental | Creative | Gentle | 4.5 | -15.0 | -1.53 | -1.48 | -0.04 | -0.04 | -0.05 | -1.58 | 240 | no |
| 199 | Experimental Firm | Experimental | Creative | Gentle | 7.0 | -20.0 | -1.88 | -1.84 | -0.05 | -0.06 | -0.07 | -1.97 | 240 | no |
| 200 | Experimental Side Sibilance Only | Experimental | Creative | Gentle | 12.0 | -30.0 | -2.10 | -2.06 | -0.05 | -0.08 | -0.11 | -2.19 | 240 | no |

Riepilogo: obiettivo raggiunto in 185/200 preset. Mediane sulle voci di prova: sibilanti -3.92 dB, fricative -0.07 dB, occlusive -0.07 dB, vocali HF -0.15 dB. Differenza tra voci di prova e taratura: mediana +0.12 dB, dal 10° al 90° percentile -0.54 … +1.39 dB. Soglie da -35.6 a +6.1 dB re voce.
