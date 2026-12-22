# Verifica dei preset di fabbrica

Generato da `Presets/Authoring/factory_presets.py`. 200 preset in 50 categorie. La soglia di ogni preset è cercata finché la riduzione media sulle sibilanti raggiunge l'obiettivo sulle sorgenti di riferimento della sua categoria: voci reali (PTDB-TUG, 4 voci) per le categorie parlate; metà voci reali e metà canto sintetico per quelle cantate. Le voci reali passano nella catena della categoria (sibilanti più forti o più deboli, brillantezza, microfono, compressione, saturazione, rumore).

La verifica usa **altre** voci reali (parlanti di prova), mai usate per addestrare il rilevatore né per tarare i preset, nella stessa catena. **Nessun preset è stato verificato all'ascolto.**

Ogni valore è la media in dB sui singoli suoni, pesata per la durata, così conta ogni sibilante e non solo le più forti (per le vocali: energia sopra 3 kHz). Colonne: *Tarato* = riduzione sulle sorgenti di taratura; *Voci di prova* = variazione su sibilanti, fricative non sibilanti, occlusive, vocali; *Sintetico* = sibilanti della voce sintetica della categoria. OK = taratura entro max(1 dB, 25 %) dall'obiettivo.

| # | Preset | Categoria | Modo | Intensità | Obiettivo (dB) | Soglia (dB re voce) | Tarato | Voci di prova: sibilanti | fricative | occlusive | vocali HF | Sintetico | Latenza | OK |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Natural Male Vocal Gentle | Natural Male Vocal | Natural Vocal | Gentle | 2.5 | -18.3 | -2.40 | -2.56 | -0.01 | -0.42 | -0.03 | -2.18 | 240 | sì |
| 2 | Natural Male Vocal Balanced | Natural Male Vocal | Natural Vocal | Moderate | 4.5 | -28.1 | -4.11 | -4.56 | -0.04 | -0.58 | -0.06 | -3.83 | 240 | sì |
| 3 | Natural Male Vocal Firm | Natural Male Vocal | Natural Vocal | Strong | 7.0 | -32.7 | -6.39 | -6.62 | -0.09 | -0.82 | -0.11 | -6.46 | 240 | sì |
| 4 | Natural Male Vocal Air Keeper | Natural Male Vocal | Natural Vocal | Moderate | 3.5 | -15.3 | -3.49 | -3.75 | -0.02 | -0.59 | -0.04 | -3.13 | 240 | sì |
| 5 | Natural Female Vocal Gentle | Natural Female Vocal | Natural Vocal | Gentle | 2.5 | -25.9 | -2.41 | -2.39 | -0.00 | -0.01 | -0.04 | -1.58 | 240 | sì |
| 6 | Natural Female Vocal Balanced | Natural Female Vocal | Natural Vocal | Moderate | 4.5 | -32.3 | -3.81 | -3.75 | -0.01 | -0.01 | -0.06 | -2.72 | 240 | sì |
| 7 | Natural Female Vocal Firm | Natural Female Vocal | Natural Vocal | Strong | 7.0 | -31.2 | -5.69 | -5.38 | -0.02 | -0.03 | -0.09 | -4.47 | 240 | sì |
| 8 | Natural Female Vocal Air Keeper | Natural Female Vocal | Natural Vocal | Moderate | 3.5 | -17.5 | -3.46 | -3.27 | -0.00 | -0.01 | -0.04 | -2.35 | 240 | sì |
| 9 | Bright Male Vocal Gentle | Bright Male Vocal | Intelligent Hybrid | Gentle | 2.5 | -12.4 | -2.49 | -3.07 | -0.08 | -0.00 | -0.05 | -2.06 | 240 | sì |
| 10 | Bright Male Vocal Balanced | Bright Male Vocal | Intelligent Hybrid | Moderate | 4.5 | -21.5 | -4.47 | -4.70 | -0.13 | -0.00 | -0.08 | -4.09 | 240 | sì |
| 11 | Bright Male Vocal Firm | Bright Male Vocal | Intelligent Hybrid | Strong | 7.0 | -35.0 | -6.91 | -6.90 | -0.20 | -0.01 | -0.14 | -6.84 | 240 | sì |
| 12 | Bright Male Vocal Bright Vowel Guard | Bright Male Vocal | Intelligent Hybrid | Moderate | 4.5 | -21.5 | -4.47 | -4.70 | -0.13 | -0.00 | -0.08 | -4.09 | 240 | sì |
| 13 | Bright Female Vocal Gentle | Bright Female Vocal | Intelligent Hybrid | Gentle | 2.5 | -9.1 | -2.48 | -2.86 | -0.01 | -0.00 | -0.03 | -2.20 | 240 | sì |
| 14 | Bright Female Vocal Balanced | Bright Female Vocal | Intelligent Hybrid | Moderate | 4.5 | -20.2 | -4.40 | -4.77 | -0.03 | -0.02 | -0.06 | -4.20 | 240 | sì |
| 15 | Bright Female Vocal Firm | Bright Female Vocal | Intelligent Hybrid | Strong | 7.0 | -35.5 | -6.88 | -7.41 | -0.09 | -0.05 | -0.09 | -6.85 | 240 | sì |
| 16 | Bright Female Vocal Bright Vowel Guard | Bright Female Vocal | Intelligent Hybrid | Moderate | 4.5 | -20.2 | -4.40 | -4.77 | -0.03 | -0.02 | -0.05 | -4.20 | 240 | sì |
| 17 | Dark Male Vocal Gentle | Dark Male Vocal | Natural Vocal | Gentle | 2.5 | -27.7 | -2.40 | -2.88 | -0.00 | -0.02 | -0.02 | -2.53 | 240 | sì |
| 18 | Dark Male Vocal Balanced | Dark Male Vocal | Natural Vocal | Moderate | 4.5 | -29.6 | -3.88 | -4.00 | -0.00 | -0.03 | -0.03 | -4.17 | 240 | sì |
| 19 | Dark Male Vocal Firm | Dark Male Vocal | Natural Vocal | Strong | 7.0 | -33.8 | -6.31 | -5.78 | -0.00 | -0.18 | -0.06 | -6.85 | 240 | sì |
| 20 | Dark Male Vocal SH Focus | Dark Male Vocal | Natural Vocal | Moderate | 4.0 | -31.3 | -3.93 | -4.03 | -0.00 | -0.04 | -0.04 | -4.22 | 240 | sì |
| 21 | Dark Female Vocal Gentle | Dark Female Vocal | Natural Vocal | Gentle | 2.5 | -24.7 | -2.41 | -2.33 | -0.12 | -0.01 | -0.02 | -2.20 | 240 | sì |
| 22 | Dark Female Vocal Balanced | Dark Female Vocal | Natural Vocal | Moderate | 4.5 | -28.1 | -3.52 | -3.44 | -0.16 | -0.03 | -0.03 | -3.20 | 240 | sì |
| 23 | Dark Female Vocal Firm | Dark Female Vocal | Natural Vocal | Strong | 7.0 | -31.6 | -5.47 | -4.99 | -0.21 | -0.06 | -0.06 | -5.41 | 240 | sì |
| 24 | Dark Female Vocal SH Focus | Dark Female Vocal | Natural Vocal | Moderate | 4.0 | -29.0 | -3.54 | -3.45 | -0.16 | -0.03 | -0.03 | -3.22 | 240 | sì |
| 25 | Aggressive Sibilance Gentle | Aggressive Sibilance | Intelligent Hybrid | Gentle | 2.5 | +2.5 | -2.45 | -2.01 | -0.02 | -0.00 | -0.02 | -2.18 | 240 | sì |
| 26 | Aggressive Sibilance Balanced | Aggressive Sibilance | Intelligent Hybrid | Moderate | 4.5 | -4.7 | -4.42 | -3.71 | -0.06 | -0.03 | -0.05 | -4.10 | 240 | sì |
| 27 | Aggressive Sibilance Firm | Aggressive Sibilance | Intelligent Hybrid | Strong | 7.0 | -16.0 | -7.05 | -6.20 | -0.18 | -0.13 | -0.12 | -7.09 | 240 | sì |
| 28 | Aggressive Sibilance Two-Stage Tamer | Aggressive Sibilance | Intelligent Hybrid | Strong | 8.0 | -22.0 | -5.92 | -5.56 | -0.17 | -0.13 | -0.11 | -5.84 | 240 | no |
| 29 | Soft Sibilance Gentle | Soft Sibilance | Precision Sibilance | Gentle | 2.5 | -30.2 | -2.41 | -2.07 | -0.08 | -0.00 | -0.03 | -2.02 | 240 | sì |
| 30 | Soft Sibilance Balanced | Soft Sibilance | Precision Sibilance | Moderate | 4.5 | -29.3 | -3.11 | -2.51 | -0.09 | -0.01 | -0.04 | -2.38 | 240 | no |
| 31 | Soft Sibilance Firm | Soft Sibilance | Precision Sibilance | Moderate | 7.0 | -30.8 | -4.27 | -3.26 | -0.11 | -0.01 | -0.06 | -3.22 | 240 | no |
| 32 | Soft Sibilance Only The Peaks | Soft Sibilance | Precision Sibilance | Gentle | 2.0 | -22.6 | -1.45 | -1.97 | -0.07 | -0.00 | -0.03 | -1.79 | 240 | sì |
| 33 | Long Sibilance Gentle | Long Sibilance | Singing | Gentle | 2.5 | -11.0 | -2.46 | -2.75 | -0.11 | -0.00 | -0.08 | -2.29 | 240 | sì |
| 34 | Long Sibilance Balanced | Long Sibilance | Singing | Moderate | 4.5 | -24.2 | -4.44 | -4.91 | -0.18 | -0.01 | -0.10 | -4.70 | 240 | sì |
| 35 | Long Sibilance Firm | Long Sibilance | Singing | Strong | 7.0 | -34.7 | -6.39 | -7.06 | -0.24 | -0.04 | -0.13 | -6.94 | 240 | sì |
| 36 | Long Sibilance Sustained S | Long Sibilance | Singing | Strong | 5.0 | -27.6 | -4.58 | -5.06 | -0.20 | -0.02 | -0.13 | -4.85 | 240 | sì |
| 37 | Short Sibilance Gentle | Short Sibilance | Broadcast | Gentle | 2.5 | -11.4 | -2.42 | -2.70 | -0.24 | -0.00 | -0.03 | -4.42 | 240 | sì |
| 38 | Short Sibilance Balanced | Short Sibilance | Broadcast | Moderate | 4.5 | -26.1 | -4.39 | -4.20 | -0.33 | -0.00 | -0.06 | -6.52 | 240 | sì |
| 39 | Short Sibilance Firm | Short Sibilance | Broadcast | Strong | 7.0 | -30.6 | -6.10 | -5.55 | -0.43 | -0.01 | -0.09 | -8.56 | 240 | sì |
| 40 | Short Sibilance Snappy | Short Sibilance | Broadcast | Moderate | 4.5 | -28.8 | -4.42 | -4.20 | -0.30 | -0.00 | -0.05 | -6.54 | 240 | sì |
| 41 | Strong S Gentle | Strong S | Precision Sibilance | Gentle | 2.5 | -19.1 | -2.38 | -2.58 | -0.00 | -0.00 | -0.04 | -2.91 | 240 | sì |
| 42 | Strong S Balanced | Strong S | Precision Sibilance | Moderate | 4.5 | -28.2 | -3.00 | -3.44 | -0.00 | -0.00 | -0.08 | -3.35 | 240 | no |
| 43 | Strong S Firm | Strong S | Precision Sibilance | Moderate | 7.0 | -29.9 | -3.86 | -4.43 | -0.00 | -0.00 | -0.12 | -4.18 | 240 | no |
| 44 | Strong S Pinpoint S | Strong S | Precision Sibilance | Gentle | 6.0 | -18.0 | -2.17 | -2.45 | -0.00 | -0.00 | -0.03 | -2.28 | 240 | no |
| 45 | Strong SH Gentle | Strong SH | Precision Sibilance | Gentle | 2.5 | -11.4 | -2.43 | -1.72 | -0.00 | -0.17 | -0.03 | -2.24 | 240 | sì |
| 46 | Strong SH Balanced | Strong SH | Precision Sibilance | Moderate | 4.5 | -26.8 | -4.41 | -2.70 | -0.00 | -0.22 | -0.07 | -3.40 | 240 | sì |
| 47 | Strong SH Firm | Strong SH | Precision Sibilance | Strong | 7.0 | -30.7 | -5.94 | -3.55 | -0.00 | -0.28 | -0.10 | -4.39 | 240 | sì |
| 48 | Strong SH Pinpoint SH | Strong SH | Precision Sibilance | Moderate | 5.5 | -29.7 | -3.91 | -2.26 | -0.00 | -0.18 | -0.06 | -2.76 | 240 | no |
| 49 | Sibilant Singing Gentle | Sibilant Singing | Singing | Gentle | 2.5 | -11.4 | -2.41 | -2.59 | -0.01 | -0.00 | -0.07 | -2.81 | 240 | sì |
| 50 | Sibilant Singing Balanced | Sibilant Singing | Singing | Moderate | 4.5 | -31.3 | -4.39 | -4.37 | -0.03 | -0.01 | -0.11 | -5.10 | 240 | sì |
| 51 | Sibilant Singing Firm | Sibilant Singing | Singing | Strong | 7.0 | -30.5 | -6.06 | -5.86 | -0.04 | -0.03 | -0.13 | -7.26 | 240 | sì |
| 52 | Sibilant Singing Vibrato Safe | Sibilant Singing | Singing | Moderate | 5.0 | -29.7 | -4.36 | -4.34 | -0.03 | -0.01 | -0.10 | -5.07 | 240 | sì |
| 53 | Pop Vocal Gentle | Pop Vocal | Intelligent Hybrid | Moderate | 2.5 | -6.7 | -2.59 | -2.54 | -0.02 | -0.06 | -0.02 | -2.90 | 240 | sì |
| 54 | Pop Vocal Balanced | Pop Vocal | Intelligent Hybrid | Strong | 4.5 | -14.6 | -4.57 | -4.00 | -0.02 | -0.11 | -0.03 | -5.43 | 240 | sì |
| 55 | Pop Vocal Firm | Pop Vocal | Intelligent Hybrid | Strong | 7.0 | -21.6 | -6.99 | -5.88 | -0.04 | -0.16 | -0.06 | -8.46 | 240 | sì |
| 56 | Pop Vocal Modern Tight | Pop Vocal | Intelligent Hybrid | Strong | 6.5 | -16.9 | -6.53 | -5.96 | -0.03 | -0.15 | -0.05 | -7.63 | 240 | sì |
| 57 | Rock Vocal Gentle | Rock Vocal | Natural Vocal | Moderate | 2.5 | -5.2 | -2.52 | -1.83 | -0.02 | -0.06 | -0.04 | -2.63 | 240 | sì |
| 58 | Rock Vocal Balanced | Rock Vocal | Natural Vocal | Moderate | 4.5 | -10.2 | -4.43 | -3.23 | -0.02 | -0.09 | -0.06 | -4.65 | 240 | sì |
| 59 | Rock Vocal Firm | Rock Vocal | Natural Vocal | Strong | 7.0 | -14.5 | -7.03 | -5.35 | -0.04 | -0.12 | -0.10 | -7.20 | 240 | sì |
| 60 | Rock Vocal Grit Keeper | Rock Vocal | Natural Vocal | Moderate | 4.5 | -11.0 | -4.45 | -3.19 | -0.02 | -0.08 | -0.06 | -4.67 | 240 | sì |
| 61 | Metal Vocal Gentle | Metal Vocal | Wide Control | Moderate | 2.5 | -4.1 | -2.59 | -2.72 | -0.03 | -0.00 | -0.08 | -2.92 | 240 | sì |
| 62 | Metal Vocal Balanced | Metal Vocal | Wide Control | Moderate | 4.5 | -8.7 | -4.39 | -4.23 | -0.06 | -0.01 | -0.13 | -5.03 | 240 | sì |
| 63 | Metal Vocal Firm | Metal Vocal | Wide Control | Strong | 7.0 | -14.9 | -7.03 | -6.17 | -0.12 | -0.02 | -0.23 | -8.25 | 240 | sì |
| 64 | Metal Vocal Harsh Screams | Metal Vocal | Wide Control | Strong | 7.0 | -15.2 | -6.90 | -6.40 | -0.24 | -0.02 | -0.27 | -8.02 | 240 | sì |
| 65 | Rap Vocal Gentle | Rap Vocal | Broadcast | Gentle | 2.5 | -2.8 | -2.46 | -1.37 | -0.00 | -0.04 | -0.03 | -3.08 | 240 | sì |
| 66 | Rap Vocal Balanced | Rap Vocal | Broadcast | Moderate | 4.5 | -12.3 | -4.47 | -3.10 | -0.01 | -0.13 | -0.08 | -5.38 | 240 | sì |
| 67 | Rap Vocal Firm | Rap Vocal | Broadcast | Strong | 7.0 | -27.1 | -6.92 | -4.96 | -0.03 | -0.34 | -0.17 | -7.79 | 240 | sì |
| 68 | Rap Vocal Fast Delivery | Rap Vocal | Broadcast | Strong | 5.0 | -18.3 | -4.98 | -3.50 | -0.02 | -0.17 | -0.08 | -5.75 | 240 | sì |
| 69 | Hip-Hop Vocal Gentle | Hip-Hop Vocal | Natural Vocal | Moderate | 2.5 | -11.0 | -2.53 | -2.83 | -0.13 | -0.01 | -0.06 | -4.52 | 240 | sì |
| 70 | Hip-Hop Vocal Balanced | Hip-Hop Vocal | Natural Vocal | Moderate | 4.5 | -20.9 | -4.43 | -4.54 | -0.16 | -0.02 | -0.12 | -6.74 | 240 | sì |
| 71 | Hip-Hop Vocal Firm | Hip-Hop Vocal | Natural Vocal | Strong | 7.0 | -35.4 | -6.90 | -6.90 | -0.23 | -0.06 | -0.23 | -9.59 | 240 | sì |
| 72 | Hip-Hop Vocal Punch Keeper | Hip-Hop Vocal | Natural Vocal | Moderate | 4.0 | -17.2 | -3.98 | -4.13 | -0.16 | -0.01 | -0.10 | -6.32 | 240 | sì |
| 73 | R&B Vocal Gentle | R&B Vocal | Singing | Gentle | 2.5 | -13.6 | -2.48 | -2.97 | -0.03 | -0.00 | -0.05 | -1.99 | 240 | sì |
| 74 | R&B Vocal Balanced | R&B Vocal | Singing | Moderate | 4.5 | -23.0 | -4.45 | -4.85 | -0.07 | -0.00 | -0.08 | -4.18 | 240 | sì |
| 75 | R&B Vocal Firm | R&B Vocal | Singing | Strong | 7.0 | -29.7 | -6.59 | -6.96 | -0.13 | -0.00 | -0.12 | -6.53 | 240 | sì |
| 76 | R&B Vocal Silky Runs | R&B Vocal | Singing | Moderate | 4.0 | -18.3 | -3.95 | -4.46 | -0.07 | -0.00 | -0.07 | -3.54 | 240 | sì |
| 77 | EDM Vocal Gentle | EDM Vocal | Intelligent Hybrid | Gentle | 2.5 | -3.5 | -2.49 | -2.23 | -0.01 | -0.17 | -0.01 | -2.01 | 240 | sì |
| 78 | EDM Vocal Balanced | EDM Vocal | Intelligent Hybrid | Strong | 4.5 | -9.4 | -4.53 | -3.69 | -0.04 | -0.30 | -0.03 | -4.28 | 240 | sì |
| 79 | EDM Vocal Firm | EDM Vocal | Intelligent Hybrid | Strong | 7.0 | -16.3 | -7.03 | -5.48 | -0.09 | -0.50 | -0.06 | -7.08 | 240 | sì |
| 80 | EDM Vocal Loud And Bright | EDM Vocal | Intelligent Hybrid | Strong | 7.0 | -17.7 | -7.06 | -5.30 | -0.08 | -0.46 | -0.05 | -7.23 | 240 | sì |
| 81 | Acoustic Vocal Gentle | Acoustic Vocal | Natural Vocal | Gentle | 2.5 | -11.0 | -2.41 | -1.87 | -0.01 | -0.02 | -0.03 | -2.13 | 240 | sì |
| 82 | Acoustic Vocal Balanced | Acoustic Vocal | Natural Vocal | Moderate | 4.5 | -19.2 | -4.41 | -3.24 | -0.02 | -0.10 | -0.04 | -4.29 | 240 | sì |
| 83 | Acoustic Vocal Firm | Acoustic Vocal | Natural Vocal | Strong | 7.0 | -21.9 | -6.99 | -4.76 | -0.03 | -0.23 | -0.07 | -7.28 | 240 | sì |
| 84 | Acoustic Vocal Organic | Acoustic Vocal | Natural Vocal | Moderate | 3.0 | -11.5 | -3.08 | -2.46 | -0.01 | -0.02 | -0.03 | -2.65 | 240 | sì |
| 85 | Intimate Vocal Gentle | Intimate Vocal | Natural Vocal | Gentle | 2.5 | -13.4 | -2.47 | -3.06 | -0.00 | -0.02 | -0.02 | -3.30 | 240 | sì |
| 86 | Intimate Vocal Balanced | Intimate Vocal | Natural Vocal | Moderate | 4.5 | -28.9 | -4.42 | -5.34 | -0.00 | -0.08 | -0.06 | -5.99 | 240 | sì |
| 87 | Intimate Vocal Firm | Intimate Vocal | Natural Vocal | Strong | 7.0 | -34.1 | -6.54 | -7.70 | -0.01 | -0.17 | -0.12 | -8.41 | 240 | sì |
| 88 | Intimate Vocal Close Mic | Intimate Vocal | Natural Vocal | Moderate | 4.0 | -22.1 | -3.92 | -4.85 | -0.00 | -0.04 | -0.05 | -5.38 | 240 | sì |
| 89 | Whisper Vocal Gentle | Whisper Vocal | Natural Vocal | Gentle | 2.5 | -27.7 | -1.72 | -2.59 | -0.00 | -0.07 | -0.02 | -3.51 | 240 | sì |
| 90 | Whisper Vocal Balanced | Whisper Vocal | Natural Vocal | Moderate | 4.5 | -34.6 | -4.41 | -4.10 | -0.00 | -0.10 | -0.06 | -4.89 | 240 | sì |
| 91 | Whisper Vocal Firm | Whisper Vocal | Natural Vocal | Strong | 7.0 | -33.6 | -6.88 | -5.86 | -0.01 | -0.17 | -0.09 | -6.77 | 240 | sì |
| 92 | Whisper Vocal Breath Aware | Whisper Vocal | Natural Vocal | Gentle | 2.5 | -14.8 | -2.48 | -2.68 | -0.00 | -0.02 | -0.02 | -3.90 | 240 | sì |
| 93 | Spoken Word Gentle | Spoken Word | Broadcast | Gentle | 2.5 | -9.2 | -2.50 | -2.76 | -0.10 | -0.02 | -0.03 | -3.81 | 240 | sì |
| 94 | Spoken Word Balanced | Spoken Word | Broadcast | Moderate | 4.5 | -17.6 | -4.46 | -4.13 | -0.15 | -0.05 | -0.06 | -6.00 | 240 | sì |
| 95 | Spoken Word Firm | Spoken Word | Broadcast | Strong | 7.0 | -27.8 | -6.95 | -5.78 | -0.21 | -0.12 | -0.10 | -8.37 | 240 | sì |
| 96 | Spoken Word Clarity First | Spoken Word | Broadcast | Moderate | 3.5 | -13.0 | -3.50 | -3.53 | -0.13 | -0.03 | -0.04 | -5.12 | 240 | sì |
| 97 | Podcast Gentle | Podcast | Broadcast | Gentle | 2.5 | -8.2 | -2.47 | -1.83 | -0.34 | -0.00 | -0.04 | -5.06 | 240 | sì |
| 98 | Podcast Balanced | Podcast | Broadcast | Moderate | 4.5 | -16.6 | -4.49 | -2.99 | -0.48 | -0.01 | -0.08 | -7.15 | 240 | sì |
| 99 | Podcast Firm | Podcast | Broadcast | Strong | 7.0 | -28.5 | -6.95 | -4.58 | -0.68 | -0.04 | -0.16 | -9.66 | 240 | sì |
| 100 | Podcast Live Zero Latency | Podcast | Broadcast | Moderate | 4.0 | -15.9 | -3.98 | -2.62 | -0.46 | -0.01 | -0.05 | -6.83 | 0 | sì |
| 101 | Broadcast Gentle | Broadcast | Broadcast | Gentle | 2.5 | -5.1 | -2.39 | -1.95 | -0.00 | -0.03 | -0.02 | -3.35 | 96 | sì |
| 102 | Broadcast Balanced | Broadcast | Broadcast | Strong | 4.5 | -15.0 | -4.52 | -3.52 | -0.01 | -0.09 | -0.05 | -5.16 | 96 | sì |
| 103 | Broadcast Firm | Broadcast | Broadcast | Strong | 7.0 | -30.0 | -6.70 | -5.31 | -0.04 | -0.17 | -0.09 | -7.11 | 96 | sì |
| 104 | Broadcast On Air | Broadcast | Broadcast | Moderate | 4.5 | -17.4 | -4.47 | -3.51 | -0.01 | -0.09 | -0.05 | -5.15 | 0 | sì |
| 105 | Voiceover Gentle | Voiceover | Broadcast | Gentle | 2.5 | -13.5 | -2.48 | -3.24 | -0.02 | -0.01 | -0.06 | -2.69 | 240 | sì |
| 106 | Voiceover Balanced | Voiceover | Broadcast | Moderate | 4.5 | -33.2 | -3.78 | -5.04 | -0.04 | -0.03 | -0.09 | -3.68 | 240 | sì |
| 107 | Voiceover Firm | Voiceover | Broadcast | Strong | 7.0 | -31.8 | -4.99 | -6.88 | -0.06 | -0.05 | -0.12 | -4.77 | 240 | no |
| 108 | Voiceover Commercial Polish | Voiceover | Broadcast | Strong | 6.0 | -29.6 | -4.71 | -6.98 | -0.04 | -0.04 | -0.10 | -4.47 | 240 | sì |
| 109 | Audiobook Gentle | Audiobook | Broadcast | Gentle | 2.5 | -23.5 | -2.42 | -3.11 | -0.04 | -0.01 | -0.03 | -4.05 | 240 | sì |
| 110 | Audiobook Balanced | Audiobook | Broadcast | Moderate | 4.5 | -34.9 | -3.55 | -4.17 | -0.05 | -0.02 | -0.04 | -5.77 | 240 | sì |
| 111 | Audiobook Firm | Audiobook | Broadcast | Strong | 7.0 | -32.5 | -4.90 | -5.41 | -0.07 | -0.03 | -0.07 | -7.92 | 240 | no |
| 112 | Audiobook Long Session Consistency | Audiobook | Broadcast | Moderate | 3.5 | -27.8 | -3.05 | -3.60 | -0.05 | -0.01 | -0.03 | -5.36 | 240 | sì |
| 113 | Streaming Gentle | Streaming | Broadcast | Moderate | 2.5 | -11.0 | -2.57 | -2.63 | -0.01 | -0.05 | -0.01 | -3.69 | 0 | sì |
| 114 | Streaming Balanced | Streaming | Broadcast | Moderate | 4.5 | -34.1 | -4.39 | -4.37 | -0.03 | -0.10 | -0.04 | -5.79 | 0 | sì |
| 115 | Streaming Firm | Streaming | Broadcast | Strong | 7.0 | -30.9 | -5.61 | -5.54 | -0.04 | -0.13 | -0.06 | -7.47 | 0 | sì |
| 116 | Streaming Game Stream Safe | Streaming | Broadcast | Moderate | 4.0 | -21.7 | -3.96 | -3.85 | -0.02 | -0.05 | -0.03 | -5.30 | 0 | sì |
| 117 | Female High Register Gentle | Female High Register | Singing | Gentle | 2.5 | -6.4 | -2.41 | -3.05 | -0.00 | -0.01 | -0.06 | -2.28 | 240 | sì |
| 118 | Female High Register Balanced | Female High Register | Singing | Strong | 4.5 | -14.4 | -4.61 | -5.07 | -0.03 | -0.02 | -0.12 | -4.89 | 240 | sì |
| 119 | Female High Register Firm | Female High Register | Singing | Strong | 7.0 | -20.0 | -6.90 | -7.40 | -0.06 | -0.04 | -0.18 | -7.49 | 240 | sì |
| 120 | Female High Register Head Voice Safe | Female High Register | Singing | Moderate | 4.0 | -11.1 | -3.95 | -4.70 | -0.02 | -0.01 | -0.10 | -4.04 | 240 | sì |
| 121 | Male High Register Gentle | Male High Register | Singing | Moderate | 2.5 | -11.0 | -2.55 | -2.95 | -0.00 | -0.12 | -0.05 | -1.68 | 240 | sì |
| 122 | Male High Register Balanced | Male High Register | Singing | Moderate | 4.5 | -16.1 | -4.43 | -4.07 | -0.00 | -0.20 | -0.09 | -4.11 | 240 | sì |
| 123 | Male High Register Firm | Male High Register | Singing | Strong | 7.0 | -20.7 | -6.96 | -5.61 | -0.00 | -0.30 | -0.16 | -7.51 | 240 | sì |
| 124 | Male High Register Belt Safe | Male High Register | Singing | Moderate | 4.0 | -14.5 | -3.98 | -3.92 | -0.00 | -0.18 | -0.08 | -3.43 | 240 | sì |
| 125 | Low Register Gentle | Low Register | Natural Vocal | Gentle | 2.5 | -22.5 | -2.41 | -2.27 | -0.02 | -0.18 | -0.03 | -2.37 | 240 | sì |
| 126 | Low Register Balanced | Low Register | Natural Vocal | Moderate | 4.5 | -32.5 | -4.28 | -3.40 | -0.04 | -0.25 | -0.06 | -4.41 | 240 | sì |
| 127 | Low Register Firm | Low Register | Natural Vocal | Strong | 7.0 | -35.3 | -6.92 | -4.82 | -0.06 | -0.37 | -0.10 | -7.66 | 240 | sì |
| 128 | Low Register Deep Voice | Low Register | Natural Vocal | Moderate | 4.0 | -24.6 | -3.92 | -3.14 | -0.03 | -0.23 | -0.05 | -4.13 | 240 | sì |
| 129 | Falsetto Gentle | Falsetto | Singing | Gentle | 2.5 | -11.7 | -2.40 | -3.05 | -0.00 | -0.01 | -0.03 | -2.03 | 240 | sì |
| 130 | Falsetto Balanced | Falsetto | Singing | Moderate | 4.5 | -18.0 | -4.46 | -4.57 | -0.00 | -0.03 | -0.07 | -4.54 | 240 | sì |
| 131 | Falsetto Firm | Falsetto | Singing | Strong | 7.0 | -21.3 | -6.90 | -6.30 | -0.00 | -0.06 | -0.10 | -7.56 | 240 | sì |
| 132 | Falsetto Airy Falsetto | Falsetto | Singing | Moderate | 3.0 | -13.0 | -2.88 | -3.46 | -0.00 | -0.01 | -0.04 | -2.44 | 240 | sì |
| 133 | Backing Vocals Gentle | Backing Vocals | Wide Control | Moderate | 2.5 | -4.5 | -2.54 | -2.52 | -0.01 | -0.00 | -0.02 | -2.76 | 240 | sì |
| 134 | Backing Vocals Balanced | Backing Vocals | Wide Control | Strong | 4.5 | -9.1 | -4.52 | -4.41 | -0.02 | -0.01 | -0.05 | -5.01 | 240 | sì |
| 135 | Backing Vocals Firm | Backing Vocals | Wide Control | Strong | 7.0 | -13.0 | -7.05 | -6.97 | -0.03 | -0.03 | -0.08 | -7.96 | 240 | sì |
| 136 | Backing Vocals Tuck Them In | Backing Vocals | Wide Control | Strong | 7.0 | -15.5 | -6.94 | -6.51 | -0.03 | -0.02 | -0.07 | -7.93 | 240 | sì |
| 137 | Choir Gentle | Choir | Wide Control | Gentle | 2.5 | -12.5 | -2.49 | -2.09 | -0.02 | -0.11 | -0.04 | -2.02 | 240 | sì |
| 138 | Choir Balanced | Choir | Wide Control | Moderate | 4.5 | -17.4 | -4.49 | -3.64 | -0.07 | -0.16 | -0.08 | -4.09 | 240 | sì |
| 139 | Choir Firm | Choir | Wide Control | Strong | 7.0 | -20.7 | -6.95 | -5.59 | -0.14 | -0.23 | -0.13 | -6.67 | 240 | sì |
| 140 | Choir Ensemble Smooth | Choir | Wide Control | Strong | 5.0 | -20.0 | -4.97 | -3.97 | -0.11 | -0.19 | -0.10 | -4.76 | 240 | sì |
| 141 | Doubled Vocals Gentle | Doubled Vocals | Intelligent Hybrid | Moderate | 2.5 | -10.4 | -2.62 | -2.74 | -0.14 | -0.02 | -0.02 | -2.82 | 240 | sì |
| 142 | Doubled Vocals Balanced | Doubled Vocals | Intelligent Hybrid | Moderate | 4.5 | -17.8 | -4.47 | -4.29 | -0.19 | -0.05 | -0.04 | -5.22 | 240 | sì |
| 143 | Doubled Vocals Firm | Doubled Vocals | Intelligent Hybrid | Strong | 7.0 | -25.1 | -6.89 | -6.23 | -0.24 | -0.10 | -0.07 | -8.30 | 240 | sì |
| 144 | Doubled Vocals Double Lock | Doubled Vocals | Intelligent Hybrid | Strong | 5.5 | -27.9 | -5.05 | -4.64 | -0.20 | -0.08 | -0.05 | -6.03 | 240 | sì |
| 145 | Layered Vocals Gentle | Layered Vocals | Wide Control | Gentle | 2.5 | -18.5 | -2.45 | -2.51 | -0.00 | -0.09 | -0.04 | -1.64 | 240 | sì |
| 146 | Layered Vocals Balanced | Layered Vocals | Wide Control | Moderate | 4.5 | -23.7 | -4.39 | -4.08 | -0.00 | -0.16 | -0.06 | -3.67 | 240 | sì |
| 147 | Layered Vocals Firm | Layered Vocals | Wide Control | Strong | 7.0 | -25.4 | -6.94 | -5.96 | -0.01 | -0.23 | -0.08 | -6.55 | 240 | sì |
| 148 | Layered Vocals Stack Control | Layered Vocals | Wide Control | Strong | 7.0 | -24.2 | -6.98 | -7.06 | -0.01 | -0.24 | -0.08 | -5.08 | 240 | sì |
| 149 | Compressed Vocals Gentle | Compressed Vocals | Intelligent Hybrid | Moderate | 2.5 | -4.6 | -2.54 | -2.89 | -0.07 | -0.12 | -0.09 | -3.16 | 240 | sì |
| 150 | Compressed Vocals Balanced | Compressed Vocals | Intelligent Hybrid | Moderate | 4.5 | -12.5 | -4.46 | -4.42 | -0.12 | -0.20 | -0.16 | -5.64 | 240 | sì |
| 151 | Compressed Vocals Firm | Compressed Vocals | Intelligent Hybrid | Strong | 7.0 | -27.9 | -6.68 | -6.49 | -0.20 | -0.36 | -0.33 | -8.23 | 240 | sì |
| 152 | Compressed Vocals Post-Compressor | Compressed Vocals | Intelligent Hybrid | Strong | 6.5 | -21.3 | -6.45 | -6.57 | -0.17 | -0.32 | -0.25 | -7.98 | 240 | sì |
| 153 | Saturated Vocals Gentle | Saturated Vocals | Wide Control | Gentle | 2.5 | -4.7 | -2.44 | -2.65 | -0.01 | -0.01 | -1.06 | -2.83 | 240 | sì |
| 154 | Saturated Vocals Balanced | Saturated Vocals | Wide Control | Strong | 4.5 | -10.4 | -4.55 | -4.48 | -0.04 | -0.03 | -1.42 | -5.41 | 240 | sì |
| 155 | Saturated Vocals Firm | Saturated Vocals | Wide Control | Strong | 7.0 | -14.8 | -7.08 | -6.38 | -0.10 | -0.06 | -1.70 | -8.26 | 240 | sì |
| 156 | Saturated Vocals Drive Tamer | Saturated Vocals | Wide Control | Strong | 6.0 | -13.0 | -6.02 | -5.71 | -0.07 | -0.04 | -1.66 | -7.04 | 240 | sì |
| 157 | Bright Condenser Recordings Gentle | Bright Condenser Recordings | Intelligent Hybrid | Gentle | 2.5 | -6.8 | -2.46 | -2.29 | -0.01 | -0.04 | -0.04 | -2.33 | 240 | sì |
| 158 | Bright Condenser Recordings Balanced | Bright Condenser Recordings | Intelligent Hybrid | Strong | 4.5 | -15.0 | -4.59 | -3.80 | -0.03 | -0.09 | -0.06 | -4.76 | 240 | sì |
| 159 | Bright Condenser Recordings Firm | Bright Condenser Recordings | Intelligent Hybrid | Strong | 7.0 | -20.0 | -6.91 | -5.56 | -0.06 | -0.16 | -0.09 | -7.38 | 240 | sì |
| 160 | Bright Condenser Recordings Large Diaphragm | Bright Condenser Recordings | Intelligent Hybrid | Strong | 5.0 | -18.5 | -4.98 | -4.01 | -0.04 | -0.10 | -0.06 | -5.25 | 240 | sì |
| 161 | Dynamic Microphone Recordings Gentle | Dynamic Microphone Recordings | Natural Vocal | Gentle | 2.5 | -13.2 | -2.49 | -2.28 | -0.01 | -0.06 | -0.07 | -4.00 | 240 | sì |
| 162 | Dynamic Microphone Recordings Balanced | Dynamic Microphone Recordings | Natural Vocal | Moderate | 4.5 | -19.3 | -4.46 | -3.68 | -0.02 | -0.12 | -0.12 | -5.83 | 240 | sì |
| 163 | Dynamic Microphone Recordings Firm | Dynamic Microphone Recordings | Natural Vocal | Strong | 7.0 | -21.9 | -6.98 | -5.47 | -0.04 | -0.19 | -0.19 | -8.17 | 240 | sì |
| 164 | Dynamic Microphone Recordings Broadcast Dynamic | Dynamic Microphone Recordings | Natural Vocal | Moderate | 3.5 | -13.0 | -3.51 | -3.02 | -0.02 | -0.07 | -0.08 | -5.23 | 240 | sì |
| 165 | Harsh Recordings Gentle | Harsh Recordings | Aggressive Repair | Gentle | 2.5 | +6.5 | -2.50 | -2.82 | -0.00 | -0.00 | -0.06 | -2.79 | 240 | sì |
| 166 | Harsh Recordings Balanced | Harsh Recordings | Aggressive Repair | Strong | 4.5 | +0.6 | -4.59 | -4.99 | -0.00 | -0.00 | -0.11 | -5.70 | 240 | sì |
| 167 | Harsh Recordings Firm | Harsh Recordings | Aggressive Repair | Strong | 7.0 | -5.7 | -7.07 | -7.75 | -0.01 | -0.02 | -0.18 | -9.04 | 240 | sì |
| 168 | Harsh Recordings Harsh Room | Harsh Recordings | Aggressive Repair | Very strong | 9.0 | -24.0 | -8.98 | -10.38 | -0.22 | -0.05 | -0.28 | -12.00 | 240 | sì |
| 169 | Vintage Recordings Gentle | Vintage Recordings | Natural Vocal | Moderate | 2.5 | -5.5 | -2.55 | -1.67 | -0.00 | -0.11 | -0.01 | -2.44 | 240 | sì |
| 170 | Vintage Recordings Balanced | Vintage Recordings | Natural Vocal | Moderate | 4.5 | -17.4 | -4.49 | -3.46 | -0.00 | -0.17 | -0.03 | -4.75 | 240 | sì |
| 171 | Vintage Recordings Firm | Vintage Recordings | Natural Vocal | Strong | 7.0 | -25.4 | -6.91 | -5.54 | -0.02 | -0.25 | -0.07 | -7.59 | 240 | sì |
| 172 | Vintage Recordings Archive | Vintage Recordings | Natural Vocal | Moderate | 3.5 | -8.7 | -3.47 | -2.42 | -0.00 | -0.10 | -0.02 | -3.37 | 240 | sì |
| 173 | Repair Gentle | Repair | Aggressive Repair | Moderate | 2.5 | +4.4 | -2.54 | -2.16 | -0.04 | -0.02 | -0.01 | -2.28 | 240 | sì |
| 174 | Repair Balanced | Repair | Aggressive Repair | Moderate | 4.5 | -0.9 | -4.50 | -3.84 | -0.06 | -0.06 | -0.01 | -4.41 | 240 | sì |
| 175 | Repair Firm | Repair | Aggressive Repair | Strong | 7.0 | -6.9 | -7.05 | -6.08 | -0.10 | -0.11 | -0.03 | -6.99 | 240 | sì |
| 176 | Repair Problem Spot | Repair | Aggressive Repair | Very strong | 8.0 | -17.1 | -8.07 | -7.48 | -0.13 | -0.15 | -0.08 | -8.03 | 240 | sì |
| 177 | Extreme Repair Gentle | Extreme Repair | Aggressive Repair | Gentle | 2.5 | +4.6 | -2.41 | -2.83 | -0.01 | -0.02 | -0.06 | -2.42 | 736 | sì |
| 178 | Extreme Repair Balanced | Extreme Repair | Aggressive Repair | Strong | 4.5 | -0.5 | -4.52 | -4.77 | -0.02 | -0.03 | -0.10 | -4.80 | 736 | sì |
| 179 | Extreme Repair Firm | Extreme Repair | Aggressive Repair | Strong | 7.0 | -5.4 | -7.03 | -6.79 | -0.05 | -0.09 | -0.14 | -7.70 | 736 | sì |
| 180 | Extreme Repair Last Resort | Extreme Repair | Aggressive Repair | Very strong | 12.0 | -30.0 | -11.06 | -9.66 | -0.14 | -0.24 | -0.26 | -13.74 | 736 | sì |
| 181 | Mix Bus Gentle | Mix Bus | Split-Band | Moderate | 2.5 | -11.0 | -2.59 | -2.17 | -0.04 | -0.01 | -0.06 | -2.15 | 240 | sì |
| 182 | Mix Bus Balanced | Mix Bus | Split-Band | Moderate | 4.5 | -15.4 | -4.42 | -3.51 | -0.05 | -0.01 | -0.10 | -3.90 | 240 | sì |
| 183 | Mix Bus Firm | Mix Bus | Split-Band | Strong | 7.0 | -20.0 | -7.00 | -5.37 | -0.08 | -0.04 | -0.14 | -6.46 | 240 | sì |
| 184 | Mix Bus Master Gentle | Mix Bus | Split-Band | Gentle | 2.0 | -10.0 | -2.08 | -1.75 | -0.03 | -0.01 | -0.05 | -1.73 | 240 | sì |
| 185 | Dialogue Gentle | Dialogue | Broadcast | Moderate | 2.5 | -10.5 | -2.60 | -2.79 | -0.06 | -0.07 | -0.07 | -3.27 | 240 | sì |
| 186 | Dialogue Balanced | Dialogue | Broadcast | Moderate | 4.5 | -27.5 | -4.42 | -4.44 | -0.10 | -0.21 | -0.14 | -4.82 | 240 | sì |
| 187 | Dialogue Firm | Dialogue | Broadcast | Strong | 7.0 | -30.5 | -6.00 | -5.83 | -0.14 | -0.32 | -0.20 | -6.32 | 240 | sì |
| 188 | Dialogue Production Dialogue | Dialogue | Broadcast | Strong | 5.0 | -23.7 | -4.96 | -5.03 | -0.10 | -0.21 | -0.15 | -5.44 | 240 | sì |
| 189 | Film Voice Gentle | Film Voice | Natural Vocal | Gentle | 2.5 | -7.4 | -2.46 | -3.09 | -0.01 | -0.01 | -0.04 | -2.62 | 736 | sì |
| 190 | Film Voice Balanced | Film Voice | Natural Vocal | Moderate | 4.5 | -13.6 | -4.50 | -5.09 | -0.01 | -0.02 | -0.06 | -4.27 | 736 | sì |
| 191 | Film Voice Firm | Film Voice | Natural Vocal | Strong | 7.0 | -16.5 | -6.95 | -7.37 | -0.02 | -0.04 | -0.08 | -6.51 | 736 | sì |
| 192 | Film Voice Linear Phase Post | Film Voice | Natural Vocal | Moderate | 4.5 | -13.6 | -4.50 | -5.09 | -0.01 | -0.02 | -0.06 | -4.27 | 736 | sì |
| 193 | Creative Gentle | Creative | Creative | Moderate | 2.5 | -10.6 | -2.56 | -3.77 | -0.05 | -0.02 | -0.09 | -2.19 | 240 | sì |
| 194 | Creative Balanced | Creative | Creative | Moderate | 4.5 | -26.1 | -4.02 | -5.23 | -0.08 | -0.05 | -0.14 | -3.73 | 240 | sì |
| 195 | Creative Firm | Creative | Creative | Strong | 7.0 | -26.6 | -5.05 | -6.80 | -0.11 | -0.07 | -0.17 | -4.68 | 240 | no |
| 196 | Creative Lisp Effect | Creative | Creative | Very strong | 16.0 | -35.3 | -16.00 | -14.49 | -0.18 | -0.13 | -0.23 | -17.53 | 240 | sì |
| 197 | Experimental Gentle | Experimental | Creative | Gentle | 2.5 | -14.6 | -1.40 | -1.38 | -0.02 | -0.03 | -0.02 | -1.47 | 240 | no |
| 198 | Experimental Balanced | Experimental | Creative | Gentle | 4.5 | -15.0 | -1.57 | -1.53 | -0.02 | -0.03 | -0.02 | -1.61 | 240 | no |
| 199 | Experimental Firm | Experimental | Creative | Gentle | 7.0 | -20.0 | -1.91 | -1.89 | -0.02 | -0.04 | -0.02 | -2.00 | 240 | no |
| 200 | Experimental Side Sibilance Only | Experimental | Creative | Gentle | 12.0 | -30.0 | -2.12 | -2.10 | -0.02 | -0.06 | -0.03 | -2.20 | 240 | no |

Riepilogo: obiettivo raggiunto in 186/200 preset. Mediane sulle voci di prova: sibilanti -4.05 dB, fricative -0.03 dB, occlusive -0.04 dB, vocali HF -0.06 dB. Differenza tra voci di prova e taratura: mediana +0.09 dB, dal 10° al 90° percentile -0.60 … +1.35 dB. Soglie da -35.5 a +6.5 dB re voce.
