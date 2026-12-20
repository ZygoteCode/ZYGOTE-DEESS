# Verifica dei preset di fabbrica

Generato da `Presets/Authoring/factory_presets.py`. 200 preset in 50 categorie. Ogni preset ha una sorgente di riferimento sintetica ed etichettata costruita per la sua categoria (voce, registro, brillantezza, durezza delle sibilanti, microfono, compressione, saturazione, rumore); la soglia è calibrata per bisezione sulla riduzione obiettivo delle sibilanti, poi il preset è misurato sulla stessa sorgente. **Nessun preset è stato verificato all'ascolto.**

Colonne: riduzione misurata sulle sibilanti (obiettivo), variazione sulle fricative non sibilanti, sulle occlusive (burst e aspirazione), sulla banda alta (> 3 kHz) delle vocali. OK = entro max(1 dB, 25 %) dall'obiettivo.

| # | Preset | Categoria | Modo | Intensità | Obiettivo (dB) | Soglia (dB re voce) | Sibilanti | Fricative | Occlusive | Vocali HF | Latenza | OK |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Natural Male Vocal Gentle | Natural Male Vocal | Natural Vocal | Gentle | 2.5 | -44.9 | -2.07 | -0.01 | -0.17 | -0.04 | 240 | sì |
| 2 | Natural Male Vocal Balanced | Natural Male Vocal | Natural Vocal | Moderate | 4.5 | -44.9 | -2.94 | -0.04 | -0.26 | -0.06 | 240 | no |
| 3 | Natural Male Vocal Firm | Natural Male Vocal | Natural Vocal | Moderate | 7.0 | -44.9 | -4.19 | -0.11 | -0.48 | -0.09 | 240 | no |
| 4 | Natural Male Vocal Air Keeper | Natural Male Vocal | Natural Vocal | Moderate | 3.5 | -44.9 | -3.28 | -0.04 | -0.30 | -0.06 | 240 | sì |
| 5 | Natural Female Vocal Gentle | Natural Female Vocal | Natural Vocal | Gentle | 2.5 | -44.9 | -2.40 | -0.00 | -0.13 | -0.00 | 240 | sì |
| 6 | Natural Female Vocal Balanced | Natural Female Vocal | Natural Vocal | Moderate | 4.5 | -44.9 | -3.43 | -0.00 | -0.19 | -0.00 | 240 | sì |
| 7 | Natural Female Vocal Firm | Natural Female Vocal | Natural Vocal | Strong | 7.0 | -44.9 | -4.90 | -0.01 | -0.35 | -0.01 | 240 | no |
| 8 | Natural Female Vocal Air Keeper | Natural Female Vocal | Natural Vocal | Moderate | 3.5 | -25.3 | -3.50 | -0.00 | -0.18 | -0.00 | 240 | sì |
| 9 | Bright Male Vocal Gentle | Bright Male Vocal | Intelligent Hybrid | Moderate | 2.5 | -20.9 | -2.50 | -0.00 | -0.20 | -0.01 | 240 | sì |
| 10 | Bright Male Vocal Balanced | Bright Male Vocal | Intelligent Hybrid | Moderate | 4.5 | -44.9 | -3.72 | -0.01 | -0.38 | -0.03 | 240 | sì |
| 11 | Bright Male Vocal Firm | Bright Male Vocal | Intelligent Hybrid | Strong | 7.0 | -44.9 | -5.02 | -0.01 | -0.62 | -0.05 | 240 | no |
| 12 | Bright Male Vocal Bright Vowel Guard | Bright Male Vocal | Intelligent Hybrid | Moderate | 4.5 | -44.9 | -3.72 | -0.01 | -0.38 | -0.03 | 240 | sì |
| 13 | Bright Female Vocal Gentle | Bright Female Vocal | Intelligent Hybrid | Moderate | 2.5 | -7.4 | -2.50 | -0.08 | -0.02 | -0.00 | 240 | sì |
| 14 | Bright Female Vocal Balanced | Bright Female Vocal | Intelligent Hybrid | Moderate | 4.5 | -18.6 | -4.50 | -0.15 | -0.03 | -0.01 | 240 | sì |
| 15 | Bright Female Vocal Firm | Bright Female Vocal | Intelligent Hybrid | Strong | 7.0 | -44.9 | -6.58 | -0.30 | -0.10 | -0.03 | 240 | sì |
| 16 | Bright Female Vocal Bright Vowel Guard | Bright Female Vocal | Intelligent Hybrid | Moderate | 4.5 | -18.6 | -4.50 | -0.15 | -0.03 | -0.01 | 240 | sì |
| 17 | Dark Male Vocal Gentle | Dark Male Vocal | Natural Vocal | Gentle | 2.5 | -44.9 | -2.39 | -0.00 | -0.08 | -0.02 | 240 | sì |
| 18 | Dark Male Vocal Balanced | Dark Male Vocal | Natural Vocal | Moderate | 4.5 | -44.9 | -3.65 | -0.00 | -0.13 | -0.03 | 240 | sì |
| 19 | Dark Male Vocal Firm | Dark Male Vocal | Natural Vocal | Strong | 7.0 | -44.9 | -5.38 | -0.01 | -0.25 | -0.05 | 240 | sì |
| 20 | Dark Male Vocal SH Focus | Dark Male Vocal | Natural Vocal | Moderate | 4.0 | -44.9 | -3.64 | -0.00 | -0.13 | -0.03 | 240 | sì |
| 21 | Dark Female Vocal Gentle | Dark Female Vocal | Natural Vocal | Gentle | 2.5 | -42.4 | -2.50 | -0.03 | -0.11 | -0.00 | 240 | sì |
| 22 | Dark Female Vocal Balanced | Dark Female Vocal | Natural Vocal | Moderate | 4.5 | -44.9 | -3.23 | -0.05 | -0.17 | -0.01 | 240 | no |
| 23 | Dark Female Vocal Firm | Dark Female Vocal | Natural Vocal | Moderate | 7.0 | -44.9 | -4.46 | -0.11 | -0.32 | -0.02 | 240 | no |
| 24 | Dark Female Vocal SH Focus | Dark Female Vocal | Natural Vocal | Moderate | 4.0 | -44.9 | -3.23 | -0.05 | -0.17 | -0.01 | 240 | sì |
| 25 | Aggressive Sibilance Gentle | Aggressive Sibilance | Intelligent Hybrid | Gentle | 2.5 | -1.3 | -2.49 | -0.01 | -0.05 | -0.03 | 240 | sì |
| 26 | Aggressive Sibilance Balanced | Aggressive Sibilance | Intelligent Hybrid | Strong | 4.5 | -15.1 | -4.50 | -0.02 | -0.11 | -0.09 | 240 | sì |
| 27 | Aggressive Sibilance Firm | Aggressive Sibilance | Intelligent Hybrid | Strong | 7.0 | -44.9 | -6.43 | -0.06 | -0.28 | -0.14 | 240 | sì |
| 28 | Aggressive Sibilance Two-Stage Tamer | Aggressive Sibilance | Intelligent Hybrid | Strong | 8.0 | -44.9 | -5.35 | -0.04 | -0.20 | -0.11 | 240 | no |
| 29 | Soft Sibilance Gentle | Soft Sibilance | Precision Sibilance | Gentle | 2.5 | -44.9 | -1.63 | -0.00 | -0.16 | -0.04 | 240 | sì |
| 30 | Soft Sibilance Balanced | Soft Sibilance | Precision Sibilance | Gentle | 4.5 | -44.9 | -1.93 | -0.01 | -0.21 | -0.06 | 240 | no |
| 31 | Soft Sibilance Firm | Soft Sibilance | Precision Sibilance | Gentle | 7.0 | -44.9 | -2.40 | -0.02 | -0.32 | -0.09 | 240 | no |
| 32 | Soft Sibilance Only The Peaks | Soft Sibilance | Precision Sibilance | Gentle | 2.0 | -44.9 | -1.67 | -0.00 | -0.19 | -0.06 | 240 | sì |
| 33 | Long Sibilance Gentle | Long Sibilance | Singing | Moderate | 2.5 | -13.5 | -2.50 | -0.00 | -0.16 | -0.01 | 240 | sì |
| 34 | Long Sibilance Balanced | Long Sibilance | Singing | Moderate | 4.5 | -42.8 | -4.50 | -0.00 | -0.31 | -0.03 | 240 | sì |
| 35 | Long Sibilance Firm | Long Sibilance | Singing | Strong | 7.0 | -44.9 | -6.19 | -0.00 | -0.47 | -0.07 | 240 | sì |
| 36 | Long Sibilance Sustained S | Long Sibilance | Singing | Strong | 5.0 | -44.9 | -4.58 | -0.01 | -0.39 | -0.11 | 240 | sì |
| 37 | Short Sibilance Gentle | Short Sibilance | Broadcast | Moderate | 2.5 | -4.1 | -2.50 | -0.00 | -0.03 | -0.05 | 240 | sì |
| 38 | Short Sibilance Balanced | Short Sibilance | Broadcast | Strong | 4.5 | -14.9 | -4.50 | -0.00 | -0.10 | -0.12 | 240 | sì |
| 39 | Short Sibilance Firm | Short Sibilance | Broadcast | Strong | 7.0 | -44.9 | -6.74 | -0.00 | -0.30 | -0.27 | 240 | sì |
| 40 | Short Sibilance Snappy | Short Sibilance | Broadcast | Strong | 4.5 | -15.4 | -4.50 | -0.00 | -0.09 | -0.04 | 240 | sì |
| 41 | Strong S Gentle | Strong S | Precision Sibilance | Gentle | 2.5 | -22.4 | -2.50 | -0.02 | -0.08 | -0.04 | 240 | sì |
| 42 | Strong S Balanced | Strong S | Precision Sibilance | Moderate | 4.5 | -44.9 | -3.17 | -0.03 | -0.14 | -0.06 | 240 | no |
| 43 | Strong S Firm | Strong S | Precision Sibilance | Moderate | 7.0 | -44.9 | -3.85 | -0.04 | -0.21 | -0.09 | 240 | no |
| 44 | Strong S Pinpoint S | Strong S | Precision Sibilance | Gentle | 6.0 | -44.9 | -2.41 | -0.02 | -0.11 | -0.04 | 240 | no |
| 45 | Strong SH Gentle | Strong SH | Precision Sibilance | Gentle | 2.5 | -42.4 | -2.50 | -0.01 | -0.08 | -0.06 | 240 | sì |
| 46 | Strong SH Balanced | Strong SH | Precision Sibilance | Moderate | 4.5 | -44.9 | -2.87 | -0.01 | -0.10 | -0.08 | 240 | no |
| 47 | Strong SH Firm | Strong SH | Precision Sibilance | Moderate | 7.0 | -44.9 | -3.61 | -0.02 | -0.16 | -0.11 | 240 | no |
| 48 | Strong SH Pinpoint SH | Strong SH | Precision Sibilance | Gentle | 5.5 | -44.9 | -2.31 | -0.01 | -0.08 | -0.06 | 240 | no |
| 49 | Sibilant Singing Gentle | Sibilant Singing | Singing | Moderate | 2.5 | -12.4 | -2.51 | -0.00 | -0.18 | -0.01 | 240 | sì |
| 50 | Sibilant Singing Balanced | Sibilant Singing | Singing | Moderate | 4.5 | -43.2 | -4.50 | -0.03 | -0.35 | -0.02 | 240 | sì |
| 51 | Sibilant Singing Firm | Sibilant Singing | Singing | Strong | 7.0 | -44.9 | -5.78 | -0.07 | -0.55 | -0.04 | 240 | sì |
| 52 | Sibilant Singing Vibrato Safe | Sibilant Singing | Singing | Strong | 5.0 | -44.9 | -4.52 | -0.03 | -0.35 | -0.02 | 240 | sì |
| 53 | Pop Vocal Gentle | Pop Vocal | Intelligent Hybrid | Moderate | 2.5 | -5.5 | -2.51 | -0.04 | -0.01 | -0.00 | 240 | sì |
| 54 | Pop Vocal Balanced | Pop Vocal | Intelligent Hybrid | Moderate | 4.5 | -14.4 | -4.50 | -0.07 | -0.03 | -0.00 | 240 | sì |
| 55 | Pop Vocal Firm | Pop Vocal | Intelligent Hybrid | Strong | 7.0 | -38.0 | -7.00 | -0.13 | -0.14 | -0.01 | 240 | sì |
| 56 | Pop Vocal Modern Tight | Pop Vocal | Intelligent Hybrid | Strong | 6.5 | -21.0 | -6.50 | -0.10 | -0.06 | -0.01 | 240 | sì |
| 57 | Rock Vocal Gentle | Rock Vocal | Natural Vocal | Gentle | 2.5 | -10.7 | -2.49 | -0.14 | -0.11 | -0.05 | 240 | sì |
| 58 | Rock Vocal Balanced | Rock Vocal | Natural Vocal | Moderate | 4.5 | -23.6 | -4.50 | -0.24 | -0.18 | -0.11 | 240 | sì |
| 59 | Rock Vocal Firm | Rock Vocal | Natural Vocal | Strong | 7.0 | -39.0 | -7.00 | -0.37 | -0.32 | -0.20 | 240 | sì |
| 60 | Rock Vocal Grit Keeper | Rock Vocal | Natural Vocal | Moderate | 4.5 | -27.5 | -4.50 | -0.24 | -0.18 | -0.11 | 240 | sì |
| 61 | Metal Vocal Gentle | Metal Vocal | Wide Control | Moderate | 2.5 | -7.7 | -2.50 | -0.04 | -0.07 | -0.04 | 240 | sì |
| 62 | Metal Vocal Balanced | Metal Vocal | Wide Control | Strong | 4.5 | -23.6 | -4.50 | -0.07 | -0.14 | -0.07 | 240 | sì |
| 63 | Metal Vocal Firm | Metal Vocal | Wide Control | Strong | 7.0 | -44.9 | -6.28 | -0.10 | -0.26 | -0.11 | 240 | sì |
| 64 | Metal Vocal Harsh Screams | Metal Vocal | Wide Control | Strong | 7.0 | -44.9 | -6.93 | -0.27 | -0.32 | -0.15 | 240 | sì |
| 65 | Rap Vocal Gentle | Rap Vocal | Broadcast | Moderate | 2.5 | -5.4 | -2.51 | -0.01 | -0.05 | -0.12 | 240 | sì |
| 66 | Rap Vocal Balanced | Rap Vocal | Broadcast | Moderate | 4.5 | -24.3 | -4.50 | -0.01 | -0.16 | -0.25 | 240 | sì |
| 67 | Rap Vocal Firm | Rap Vocal | Broadcast | Strong | 7.0 | -44.9 | -6.20 | -0.01 | -0.32 | -0.40 | 240 | sì |
| 68 | Rap Vocal Fast Delivery | Rap Vocal | Broadcast | Strong | 5.0 | -43.8 | -5.00 | -0.00 | -0.20 | -0.11 | 240 | sì |
| 69 | Hip-Hop Vocal Gentle | Hip-Hop Vocal | Natural Vocal | Moderate | 2.5 | -4.5 | -2.50 | -0.01 | -0.06 | -0.07 | 240 | sì |
| 70 | Hip-Hop Vocal Balanced | Hip-Hop Vocal | Natural Vocal | Strong | 4.5 | -15.5 | -4.50 | -0.04 | -0.15 | -0.18 | 240 | sì |
| 71 | Hip-Hop Vocal Firm | Hip-Hop Vocal | Natural Vocal | Strong | 7.0 | -34.6 | -7.00 | -0.11 | -0.40 | -0.41 | 240 | sì |
| 72 | Hip-Hop Vocal Punch Keeper | Hip-Hop Vocal | Natural Vocal | Moderate | 4.0 | -12.0 | -4.00 | -0.03 | -0.11 | -0.14 | 240 | sì |
| 73 | R&B Vocal Gentle | R&B Vocal | Singing | Gentle | 2.5 | -21.0 | -2.50 | -0.24 | -0.18 | -0.01 | 240 | sì |
| 74 | R&B Vocal Balanced | R&B Vocal | Singing | Moderate | 4.5 | -44.9 | -4.25 | -0.44 | -0.36 | -0.02 | 240 | sì |
| 75 | R&B Vocal Firm | R&B Vocal | Singing | Strong | 7.0 | -44.9 | -5.88 | -0.71 | -0.58 | -0.04 | 240 | sì |
| 76 | R&B Vocal Silky Runs | R&B Vocal | Singing | Moderate | 4.0 | -34.1 | -4.00 | -0.55 | -0.45 | -0.04 | 240 | sì |
| 77 | EDM Vocal Gentle | EDM Vocal | Intelligent Hybrid | Moderate | 2.5 | -6.7 | -2.51 | -0.01 | -0.19 | -0.07 | 240 | sì |
| 78 | EDM Vocal Balanced | EDM Vocal | Intelligent Hybrid | Strong | 4.5 | -15.8 | -4.50 | -0.03 | -0.41 | -0.14 | 240 | sì |
| 79 | EDM Vocal Firm | EDM Vocal | Intelligent Hybrid | Strong | 7.0 | -44.9 | -6.55 | -0.08 | -0.81 | -0.27 | 240 | sì |
| 80 | EDM Vocal Loud And Bright | EDM Vocal | Intelligent Hybrid | Strong | 7.0 | -44.9 | -6.39 | -0.07 | -0.73 | -0.23 | 240 | sì |
| 81 | Acoustic Vocal Gentle | Acoustic Vocal | Natural Vocal | Gentle | 2.5 | -32.5 | -2.50 | -0.00 | -0.07 | -0.02 | 240 | sì |
| 82 | Acoustic Vocal Balanced | Acoustic Vocal | Natural Vocal | Moderate | 4.5 | -44.9 | -3.94 | -0.00 | -0.12 | -0.02 | 240 | sì |
| 83 | Acoustic Vocal Firm | Acoustic Vocal | Natural Vocal | Strong | 7.0 | -44.9 | -5.93 | -0.01 | -0.21 | -0.04 | 240 | sì |
| 84 | Acoustic Vocal Organic | Acoustic Vocal | Natural Vocal | Moderate | 3.0 | -24.1 | -3.00 | -0.00 | -0.09 | -0.02 | 240 | sì |
| 85 | Intimate Vocal Gentle | Intimate Vocal | Natural Vocal | Gentle | 2.5 | -12.2 | -2.50 | -0.24 | -0.09 | -0.08 | 240 | sì |
| 86 | Intimate Vocal Balanced | Intimate Vocal | Natural Vocal | Strong | 4.5 | -26.7 | -4.50 | -0.39 | -0.21 | -0.20 | 240 | sì |
| 87 | Intimate Vocal Firm | Intimate Vocal | Natural Vocal | Strong | 7.0 | -44.9 | -6.67 | -0.62 | -0.43 | -0.39 | 240 | sì |
| 88 | Intimate Vocal Close Mic | Intimate Vocal | Natural Vocal | Moderate | 4.0 | -21.2 | -4.00 | -0.35 | -0.16 | -0.15 | 240 | sì |
| 89 | Whisper Vocal Gentle | Whisper Vocal | Natural Vocal | Gentle | 2.5 | -6.4 | -2.50 | -0.01 | -0.04 | -0.01 | 240 | sì |
| 90 | Whisper Vocal Balanced | Whisper Vocal | Natural Vocal | Moderate | 4.5 | -44.9 | -4.50 | -0.01 | -0.17 | -0.03 | 240 | sì |
| 91 | Whisper Vocal Firm | Whisper Vocal | Natural Vocal | Strong | 7.0 | -44.9 | -6.11 | -0.03 | -0.30 | -0.05 | 240 | sì |
| 92 | Whisper Vocal Breath Aware | Whisper Vocal | Natural Vocal | Moderate | 2.5 | -5.7 | -2.51 | -0.00 | -0.04 | -0.00 | 240 | sì |
| 93 | Spoken Word Gentle | Spoken Word | Broadcast | Gentle | 2.5 | -6.0 | -2.50 | -0.05 | -0.10 | -0.03 | 240 | sì |
| 94 | Spoken Word Balanced | Spoken Word | Broadcast | Moderate | 4.5 | -19.3 | -4.50 | -0.09 | -0.20 | -0.08 | 240 | sì |
| 95 | Spoken Word Firm | Spoken Word | Broadcast | Strong | 7.0 | -44.9 | -6.63 | -0.17 | -0.45 | -0.18 | 240 | sì |
| 96 | Spoken Word Clarity First | Spoken Word | Broadcast | Moderate | 3.5 | -11.1 | -3.49 | -0.06 | -0.12 | -0.05 | 240 | sì |
| 97 | Podcast Gentle | Podcast | Broadcast | Moderate | 2.5 | -2.8 | -2.50 | -0.01 | -0.07 | -0.00 | 240 | sì |
| 98 | Podcast Balanced | Podcast | Broadcast | Moderate | 4.5 | -9.5 | -4.49 | -0.02 | -0.12 | -0.01 | 240 | sì |
| 99 | Podcast Firm | Podcast | Broadcast | Strong | 7.0 | -19.3 | -7.00 | -0.04 | -0.22 | -0.02 | 240 | sì |
| 100 | Podcast Live Zero Latency | Podcast | Broadcast | Moderate | 4.0 | -8.1 | -4.01 | -0.02 | -0.08 | -0.01 | 0 | sì |
| 101 | Broadcast Gentle | Broadcast | Broadcast | Gentle | 2.5 | -4.5 | -2.50 | -0.01 | -0.09 | -0.10 | 96 | sì |
| 102 | Broadcast Balanced | Broadcast | Broadcast | Moderate | 4.5 | -44.9 | -4.50 | -0.02 | -0.26 | -0.28 | 96 | sì |
| 103 | Broadcast Firm | Broadcast | Broadcast | Strong | 7.0 | -44.9 | -5.53 | -0.02 | -0.38 | -0.38 | 96 | sì |
| 104 | Broadcast On Air | Broadcast | Broadcast | Moderate | 4.5 | -44.9 | -4.41 | -0.02 | -0.18 | -0.28 | 0 | sì |
| 105 | Voiceover Gentle | Voiceover | Broadcast | Moderate | 2.5 | -23.0 | -2.50 | -0.00 | -0.10 | -0.11 | 240 | sì |
| 106 | Voiceover Balanced | Voiceover | Broadcast | Moderate | 4.5 | -44.9 | -3.40 | -0.01 | -0.17 | -0.18 | 240 | sì |
| 107 | Voiceover Firm | Voiceover | Broadcast | Moderate | 7.0 | -44.9 | -4.36 | -0.02 | -0.27 | -0.26 | 240 | no |
| 108 | Voiceover Commercial Polish | Voiceover | Broadcast | Moderate | 6.0 | -44.9 | -4.12 | -0.01 | -0.23 | -0.23 | 240 | no |
| 109 | Audiobook Gentle | Audiobook | Broadcast | Gentle | 2.5 | -15.2 | -2.50 | -0.00 | -0.10 | -0.03 | 240 | sì |
| 110 | Audiobook Balanced | Audiobook | Broadcast | Moderate | 4.5 | -44.9 | -4.33 | -0.00 | -0.27 | -0.07 | 240 | sì |
| 111 | Audiobook Firm | Audiobook | Broadcast | Strong | 7.0 | -44.9 | -5.53 | -0.01 | -0.46 | -0.10 | 240 | sì |
| 112 | Audiobook Long Session Consistency | Audiobook | Broadcast | Moderate | 3.5 | -26.2 | -3.50 | -0.00 | -0.17 | -0.04 | 240 | sì |
| 113 | Streaming Gentle | Streaming | Broadcast | Moderate | 2.5 | -9.6 | -2.51 | -0.04 | -0.04 | -0.08 | 0 | sì |
| 114 | Streaming Balanced | Streaming | Broadcast | Moderate | 4.5 | -25.2 | -4.50 | -0.09 | -0.10 | -0.19 | 0 | sì |
| 115 | Streaming Firm | Streaming | Broadcast | Strong | 7.0 | -44.9 | -6.05 | -0.17 | -0.20 | -0.34 | 0 | sì |
| 116 | Streaming Game Stream Safe | Streaming | Broadcast | Moderate | 4.0 | -21.8 | -4.00 | -0.08 | -0.07 | -0.16 | 0 | sì |
| 117 | Female High Register Gentle | Female High Register | Singing | Gentle | 2.5 | -8.9 | -2.49 | -0.00 | -0.23 | -0.02 | 240 | sì |
| 118 | Female High Register Balanced | Female High Register | Singing | Strong | 4.5 | -19.2 | -4.50 | -0.01 | -0.41 | -0.03 | 240 | sì |
| 119 | Female High Register Firm | Female High Register | Singing | Strong | 7.0 | -35.2 | -7.00 | -0.03 | -0.70 | -0.05 | 240 | sì |
| 120 | Female High Register Head Voice Safe | Female High Register | Singing | Moderate | 4.0 | -15.5 | -4.00 | -0.01 | -0.37 | -0.02 | 240 | sì |
| 121 | Male High Register Gentle | Male High Register | Singing | Gentle | 2.5 | -23.6 | -2.50 | -0.00 | -0.35 | -0.00 | 240 | sì |
| 122 | Male High Register Balanced | Male High Register | Singing | Strong | 4.5 | -35.0 | -4.50 | -0.01 | -0.51 | -0.00 | 240 | sì |
| 123 | Male High Register Firm | Male High Register | Singing | Strong | 7.0 | -39.6 | -7.00 | -0.01 | -0.80 | -0.01 | 240 | sì |
| 124 | Male High Register Belt Safe | Male High Register | Singing | Moderate | 4.0 | -27.0 | -4.00 | -0.01 | -0.46 | -0.00 | 240 | sì |
| 125 | Low Register Gentle | Low Register | Natural Vocal | Gentle | 2.5 | -44.9 | -2.41 | -0.02 | -0.13 | -0.01 | 240 | sì |
| 126 | Low Register Balanced | Low Register | Natural Vocal | Moderate | 4.5 | -44.9 | -3.49 | -0.02 | -0.21 | -0.02 | 240 | sì |
| 127 | Low Register Firm | Low Register | Natural Vocal | Strong | 7.0 | -44.9 | -4.80 | -0.04 | -0.38 | -0.02 | 240 | no |
| 128 | Low Register Deep Voice | Low Register | Natural Vocal | Moderate | 4.0 | -44.9 | -3.49 | -0.02 | -0.21 | -0.02 | 240 | sì |
| 129 | Falsetto Gentle | Falsetto | Singing | Moderate | 2.5 | -20.9 | -2.50 | -0.02 | -0.13 | -0.02 | 240 | sì |
| 130 | Falsetto Balanced | Falsetto | Singing | Strong | 4.5 | -37.1 | -4.50 | -0.04 | -0.21 | -0.04 | 240 | sì |
| 131 | Falsetto Firm | Falsetto | Singing | Strong | 7.0 | -44.9 | -6.77 | -0.06 | -0.32 | -0.08 | 240 | sì |
| 132 | Falsetto Airy Falsetto | Falsetto | Singing | Moderate | 3.0 | -23.1 | -3.00 | -0.02 | -0.15 | -0.03 | 240 | sì |
| 133 | Backing Vocals Gentle | Backing Vocals | Wide Control | Gentle | 2.5 | -3.6 | -2.49 | -0.37 | -0.03 | -0.01 | 240 | sì |
| 134 | Backing Vocals Balanced | Backing Vocals | Wide Control | Strong | 4.5 | -8.1 | -4.51 | -0.65 | -0.09 | -0.01 | 240 | sì |
| 135 | Backing Vocals Firm | Backing Vocals | Wide Control | Strong | 7.0 | -12.0 | -7.00 | -0.92 | -0.18 | -0.01 | 240 | sì |
| 136 | Backing Vocals Tuck Them In | Backing Vocals | Wide Control | Strong | 7.0 | -13.9 | -6.98 | -0.97 | -0.17 | -0.01 | 240 | sì |
| 137 | Choir Gentle | Choir | Wide Control | Moderate | 2.5 | -17.2 | -2.50 | -0.32 | -0.19 | -0.02 | 240 | sì |
| 138 | Choir Balanced | Choir | Wide Control | Moderate | 4.5 | -28.1 | -4.50 | -0.51 | -0.41 | -0.04 | 240 | sì |
| 139 | Choir Firm | Choir | Wide Control | Strong | 7.0 | -44.9 | -6.67 | -0.87 | -0.76 | -0.07 | 240 | sì |
| 140 | Choir Ensemble Smooth | Choir | Wide Control | Strong | 5.0 | -44.9 | -4.90 | -0.75 | -0.71 | -0.13 | 240 | sì |
| 141 | Doubled Vocals Gentle | Doubled Vocals | Intelligent Hybrid | Gentle | 2.5 | -12.0 | -2.50 | -0.00 | -0.02 | -0.01 | 240 | sì |
| 142 | Doubled Vocals Balanced | Doubled Vocals | Intelligent Hybrid | Strong | 4.5 | -24.5 | -4.50 | -0.00 | -0.06 | -0.02 | 240 | sì |
| 143 | Doubled Vocals Firm | Doubled Vocals | Intelligent Hybrid | Strong | 7.0 | -44.9 | -6.91 | -0.02 | -0.16 | -0.04 | 240 | sì |
| 144 | Doubled Vocals Double Lock | Doubled Vocals | Intelligent Hybrid | Strong | 5.5 | -44.9 | -5.16 | -0.01 | -0.09 | -0.03 | 240 | sì |
| 145 | Layered Vocals Gentle | Layered Vocals | Wide Control | Gentle | 2.5 | -44.9 | -1.96 | -0.00 | -0.16 | -0.03 | 240 | sì |
| 146 | Layered Vocals Balanced | Layered Vocals | Wide Control | Moderate | 4.5 | -44.9 | -3.38 | -0.00 | -0.26 | -0.06 | 240 | sì |
| 147 | Layered Vocals Firm | Layered Vocals | Wide Control | Strong | 7.0 | -44.9 | -5.09 | -0.00 | -0.44 | -0.11 | 240 | no |
| 148 | Layered Vocals Stack Control | Layered Vocals | Wide Control | Strong | 7.0 | -44.9 | -4.93 | -0.00 | -0.44 | -0.10 | 240 | no |
| 149 | Compressed Vocals Gentle | Compressed Vocals | Intelligent Hybrid | Moderate | 2.5 | -4.9 | -2.51 | -0.01 | -0.05 | -0.03 | 240 | sì |
| 150 | Compressed Vocals Balanced | Compressed Vocals | Intelligent Hybrid | Strong | 4.5 | -22.1 | -4.50 | -0.03 | -0.19 | -0.09 | 240 | sì |
| 151 | Compressed Vocals Firm | Compressed Vocals | Intelligent Hybrid | Strong | 7.0 | -44.9 | -6.09 | -0.05 | -0.38 | -0.17 | 240 | sì |
| 152 | Compressed Vocals Post-Compressor | Compressed Vocals | Intelligent Hybrid | Strong | 6.5 | -44.9 | -6.16 | -0.04 | -0.34 | -0.14 | 240 | sì |
| 153 | Saturated Vocals Gentle | Saturated Vocals | Wide Control | Gentle | 2.5 | -4.6 | -2.48 | -0.01 | -0.11 | -0.02 | 240 | sì |
| 154 | Saturated Vocals Balanced | Saturated Vocals | Wide Control | Strong | 4.5 | -9.4 | -4.50 | -0.02 | -0.22 | -0.03 | 240 | sì |
| 155 | Saturated Vocals Firm | Saturated Vocals | Wide Control | Strong | 7.0 | -14.5 | -7.02 | -0.08 | -0.39 | -0.05 | 240 | sì |
| 156 | Saturated Vocals Drive Tamer | Saturated Vocals | Wide Control | Strong | 6.0 | -13.4 | -6.01 | -0.06 | -0.32 | -0.05 | 240 | sì |
| 157 | Bright Condenser Recordings Gentle | Bright Condenser Recordings | Intelligent Hybrid | Moderate | 2.5 | -13.0 | -2.50 | -0.01 | -0.08 | -0.02 | 240 | sì |
| 158 | Bright Condenser Recordings Balanced | Bright Condenser Recordings | Intelligent Hybrid | Strong | 4.5 | -35.2 | -4.50 | -0.01 | -0.25 | -0.05 | 240 | sì |
| 159 | Bright Condenser Recordings Firm | Bright Condenser Recordings | Intelligent Hybrid | Strong | 7.0 | -44.9 | -6.31 | -0.02 | -0.44 | -0.08 | 240 | sì |
| 160 | Bright Condenser Recordings Large Diaphragm | Bright Condenser Recordings | Intelligent Hybrid | Strong | 5.0 | -44.9 | -4.79 | -0.01 | -0.27 | -0.05 | 240 | sì |
| 161 | Dynamic Microphone Recordings Gentle | Dynamic Microphone Recordings | Natural Vocal | Moderate | 2.5 | +0.7 | -2.50 | -0.04 | -0.13 | -0.08 | 240 | sì |
| 162 | Dynamic Microphone Recordings Balanced | Dynamic Microphone Recordings | Natural Vocal | Strong | 4.5 | -11.5 | -4.50 | -0.08 | -0.38 | -0.16 | 240 | sì |
| 163 | Dynamic Microphone Recordings Firm | Dynamic Microphone Recordings | Natural Vocal | Strong | 7.0 | -28.0 | -7.00 | -0.22 | -1.01 | -0.32 | 240 | sì |
| 164 | Dynamic Microphone Recordings Broadcast Dynamic | Dynamic Microphone Recordings | Natural Vocal | Moderate | 3.5 | -4.0 | -3.49 | -0.06 | -0.23 | -0.10 | 240 | sì |
| 165 | Harsh Recordings Gentle | Harsh Recordings | Aggressive Repair | Moderate | 2.5 | +7.4 | -2.50 | -0.00 | -0.08 | -0.00 | 240 | sì |
| 166 | Harsh Recordings Balanced | Harsh Recordings | Aggressive Repair | Strong | 4.5 | +2.9 | -4.52 | -0.00 | -0.18 | -0.01 | 240 | sì |
| 167 | Harsh Recordings Firm | Harsh Recordings | Aggressive Repair | Strong | 7.0 | -1.9 | -7.00 | -0.01 | -0.34 | -0.02 | 240 | sì |
| 168 | Harsh Recordings Harsh Room | Harsh Recordings | Aggressive Repair | Very strong | 9.0 | -7.5 | -9.01 | -0.01 | -0.46 | -0.03 | 240 | sì |
| 169 | Vintage Recordings Gentle | Vintage Recordings | Natural Vocal | Gentle | 2.5 | -9.5 | -2.50 | -0.03 | -0.06 | -0.05 | 240 | sì |
| 170 | Vintage Recordings Balanced | Vintage Recordings | Natural Vocal | Moderate | 4.5 | -24.7 | -4.50 | -0.07 | -0.13 | -0.10 | 240 | sì |
| 171 | Vintage Recordings Firm | Vintage Recordings | Natural Vocal | Strong | 7.0 | -44.2 | -7.00 | -0.13 | -0.33 | -0.21 | 240 | sì |
| 172 | Vintage Recordings Archive | Vintage Recordings | Natural Vocal | Moderate | 3.5 | -15.8 | -3.50 | -0.05 | -0.08 | -0.08 | 240 | sì |
| 173 | Repair Gentle | Repair | Aggressive Repair | Moderate | 2.5 | +4.6 | -2.51 | -0.02 | -0.02 | -0.06 | 240 | sì |
| 174 | Repair Balanced | Repair | Aggressive Repair | Moderate | 4.5 | -0.8 | -4.49 | -0.04 | -0.05 | -0.14 | 240 | sì |
| 175 | Repair Firm | Repair | Aggressive Repair | Strong | 7.0 | -8.7 | -7.01 | -0.08 | -0.14 | -0.29 | 240 | sì |
| 176 | Repair Problem Spot | Repair | Aggressive Repair | Strong | 8.0 | -36.9 | -8.00 | -0.12 | -0.33 | -0.43 | 240 | sì |
| 177 | Extreme Repair Gentle | Extreme Repair | Aggressive Repair | Gentle | 2.5 | +4.0 | -2.50 | -0.00 | -0.03 | -0.02 | 736 | sì |
| 178 | Extreme Repair Balanced | Extreme Repair | Aggressive Repair | Strong | 4.5 | -1.2 | -4.51 | -0.00 | -0.11 | -0.05 | 736 | sì |
| 179 | Extreme Repair Firm | Extreme Repair | Aggressive Repair | Strong | 7.0 | -6.6 | -7.01 | -0.00 | -0.23 | -0.10 | 736 | sì |
| 180 | Extreme Repair Last Resort | Extreme Repair | Aggressive Repair | Very strong | 12.0 | -44.9 | -11.68 | -0.00 | -0.67 | -0.27 | 736 | sì |
| 181 | Mix Bus Gentle | Mix Bus | Split-Band | Gentle | 2.5 | -13.1 | -2.50 | -0.03 | -0.09 | -0.00 | 240 | sì |
| 182 | Mix Bus Balanced | Mix Bus | Split-Band | Moderate | 4.5 | -19.8 | -4.49 | -0.05 | -0.20 | -0.01 | 240 | sì |
| 183 | Mix Bus Firm | Mix Bus | Split-Band | Strong | 7.0 | -27.3 | -7.00 | -0.10 | -0.43 | -0.01 | 240 | sì |
| 184 | Mix Bus Master Gentle | Mix Bus | Split-Band | Gentle | 2.0 | -10.9 | -1.99 | -0.03 | -0.05 | -0.00 | 240 | sì |
| 185 | Dialogue Gentle | Dialogue | Broadcast | Gentle | 2.5 | -9.0 | -2.50 | -0.00 | -0.11 | -0.03 | 240 | sì |
| 186 | Dialogue Balanced | Dialogue | Broadcast | Moderate | 4.5 | -44.9 | -4.25 | -0.01 | -0.26 | -0.08 | 240 | sì |
| 187 | Dialogue Firm | Dialogue | Broadcast | Strong | 7.0 | -44.9 | -5.30 | -0.02 | -0.39 | -0.12 | 240 | sì |
| 188 | Dialogue Production Dialogue | Dialogue | Broadcast | Strong | 5.0 | -44.9 | -4.74 | -0.01 | -0.29 | -0.08 | 240 | sì |
| 189 | Film Voice Gentle | Film Voice | Natural Vocal | Moderate | 2.5 | -6.4 | -2.50 | -0.11 | -0.05 | -0.05 | 736 | sì |
| 190 | Film Voice Balanced | Film Voice | Natural Vocal | Strong | 4.5 | -23.3 | -4.50 | -0.17 | -0.13 | -0.10 | 736 | sì |
| 191 | Film Voice Firm | Film Voice | Natural Vocal | Strong | 7.0 | -44.9 | -6.56 | -0.26 | -0.32 | -0.23 | 736 | sì |
| 192 | Film Voice Linear Phase Post | Film Voice | Natural Vocal | Strong | 4.5 | -23.3 | -4.50 | -0.17 | -0.13 | -0.10 | 736 | sì |
| 193 | Creative Gentle | Creative | Creative | Gentle | 2.5 | -12.3 | -2.49 | -0.00 | -0.07 | -0.00 | 240 | sì |
| 194 | Creative Balanced | Creative | Creative | Moderate | 4.5 | -44.9 | -3.87 | -0.02 | -0.26 | -0.03 | 240 | sì |
| 195 | Creative Firm | Creative | Creative | Strong | 7.0 | -44.9 | -4.73 | -0.02 | -0.34 | -0.04 | 240 | no |
| 196 | Creative Lisp Effect | Creative | Creative | Very strong | 16.0 | -44.9 | -13.00 | -0.02 | -0.82 | -0.07 | 240 | sì |
| 197 | Experimental Gentle | Experimental | Creative | Gentle | 2.5 | -44.9 | -1.62 | -0.01 | -0.14 | -0.02 | 240 | sì |
| 198 | Experimental Balanced | Experimental | Creative | Gentle | 4.5 | -44.9 | -1.81 | -0.01 | -0.17 | -0.01 | 240 | no |
| 199 | Experimental Firm | Experimental | Creative | Gentle | 7.0 | -44.9 | -2.09 | -0.01 | -0.21 | -0.02 | 240 | no |
| 200 | Experimental Side Sibilance Only | Experimental | Creative | Gentle | 12.0 | -44.9 | -2.18 | -0.01 | -0.25 | -0.02 | 240 | no |

Riepilogo: obiettivo raggiunto in 176/200 preset. Mediane: sibilanti -4.43 dB, fricative -0.02 dB, occlusive -0.19 dB, vocali HF -0.05 dB. Rapporto mediano tra riduzione delle fricative e delle sibilanti: 0.01.
