# Libreria dei preset di fabbrica

200 preset in 50 categorie, generati, tarati e verificati da `Presets/Authoring/factory_presets.py` (i testi dei preset sono in inglese, come l'interfaccia). Ogni categoria ha quattro preset con scopi diversi: **Gentle** (tocco leggero, guardia alta), **Balanced** (controllo naturale), **Firm** (controllo deciso, livello naturale più basso) e una variante specifica della categoria (per esempio latenza zero per il podcast, sibilanti lunghe per il canto, doppie sfasate per le voci raddoppiate).

La soglia di ogni preset è tarata per misura: su voci reali per le categorie parlate, metà su voci reali e metà su canto sintetico per quelle cantate, sempre attraverso la catena di ripresa della categoria. L'ultima colonna è la riduzione misurata su **altre** voci reali, mai usate per tarare. Verifica completa: [`preset_verification.md`](preset_verification.md). **Nessun preset è stato verificato all'ascolto.**

Altri 12 preset usano S Leveler e De-Whistle e non hanno soglia: [`leveler_presets.md`](leveler_presets.md).

Campi di ogni preset (spec §10): nome, descrizione, modalità e parametri (inclusi lookahead e range), obiettivo (`intendedResult`), tipologia di sorgente (`intendedSource`), intensità, limitazioni, note operative (soglia e misure).

## Natural Male Vocal

Sorgente: An unprocessed male lead vocal with ordinary sibilance

| Preset | Modo | Performance | Lookahead | Range | Soglia | Intensità | Sibilanti su voci di prova |
|---|---|---|---|---|---|---|---|
| Natural Male Vocal Gentle | Natural Vocal | Balanced | 5 ms | 5 dB | -21.1 dB | Gentle | -2.6 dB |
| Natural Male Vocal Balanced | Natural Vocal | Balanced | 5 ms | 8 dB | -29.6 dB | Moderate | -4.5 dB |
| Natural Male Vocal Firm | Natural Vocal | Balanced | 5 ms | 12 dB | -34.1 dB | Strong | -6.5 dB |
| Natural Male Vocal Air Keeper | Natural Vocal | Balanced | 5 ms | 8 dB | -16.2 dB | Moderate | -3.7 dB |

Limiti: Very bright or very harsh male voices need the Bright or Aggressive categories. Calibrated and verified by measurement, not by listening.

## Natural Female Vocal

Sorgente: An unprocessed female lead vocal with ordinary sibilance

| Preset | Modo | Performance | Lookahead | Range | Soglia | Intensità | Sibilanti su voci di prova |
|---|---|---|---|---|---|---|---|
| Natural Female Vocal Gentle | Natural Vocal | Balanced | 5 ms | 5 dB | -30.1 dB | Gentle | -2.4 dB |
| Natural Female Vocal Balanced | Natural Vocal | Balanced | 5 ms | 8 dB | -34.1 dB | Moderate | -3.7 dB |
| Natural Female Vocal Firm | Natural Vocal | Balanced | 5 ms | 12 dB | -31.5 dB | Strong | -5.2 dB |
| Natural Female Vocal Air Keeper | Natural Vocal | Balanced | 5 ms | 8 dB | -18.8 dB | Moderate | -3.2 dB |

Limiti: Female sibilants sit higher; very bright voices need Bright Female Vocal. Calibrated and verified by measurement, not by listening.

## Bright Male Vocal

Sorgente: A bright male vocal (condenser, presence boost) whose sibilants sit high

| Preset | Modo | Performance | Lookahead | Range | Soglia | Intensità | Sibilanti su voci di prova |
|---|---|---|---|---|---|---|---|
| Bright Male Vocal Gentle | Intelligent Hybrid | Balanced | 5 ms | 5 dB | -13.1 dB | Gentle | -3.0 dB |
| Bright Male Vocal Balanced | Intelligent Hybrid | Balanced | 5 ms | 8 dB | -23.1 dB | Moderate | -4.6 dB |
| Bright Male Vocal Firm | Intelligent Hybrid | Balanced | 5 ms | 12 dB | -29.4 dB | Strong | -6.6 dB |
| Bright Male Vocal Bright Vowel Guard | Intelligent Hybrid | Balanced | 5 ms | 8 dB | -23.2 dB | Moderate | -4.6 dB |

Limiti: On dark voices it reacts late. Calibrated and verified by measurement, not by listening.

## Bright Female Vocal

Sorgente: A bright female vocal with sibilants around 7-10 kHz

| Preset | Modo | Performance | Lookahead | Range | Soglia | Intensità | Sibilanti su voci di prova |
|---|---|---|---|---|---|---|---|
| Bright Female Vocal Gentle | Intelligent Hybrid | Balanced | 5 ms | 5 dB | -11.0 dB | Moderate | -2.9 dB |
| Bright Female Vocal Balanced | Intelligent Hybrid | Balanced | 5 ms | 8 dB | -23.5 dB | Moderate | -4.8 dB |
| Bright Female Vocal Firm | Intelligent Hybrid | Balanced | 5 ms | 12 dB | -32.3 dB | Strong | -7.2 dB |
| Bright Female Vocal Bright Vowel Guard | Intelligent Hybrid | Balanced | 5 ms | 8 dB | -23.5 dB | Moderate | -4.8 dB |

Limiti: On dark or male voices it reacts late. Calibrated and verified by measurement, not by listening.

## Dark Male Vocal

Sorgente: A dark male vocal (dynamic microphone, low sibilant peak)

| Preset | Modo | Performance | Lookahead | Range | Soglia | Intensità | Sibilanti su voci di prova |
|---|---|---|---|---|---|---|---|
| Dark Male Vocal Gentle | Natural Vocal | Balanced | 5 ms | 5 dB | -32.6 dB | Gentle | -2.9 dB |
| Dark Male Vocal Balanced | Natural Vocal | Balanced | 5 ms | 8 dB | -31.3 dB | Moderate | -3.9 dB |
| Dark Male Vocal Firm | Natural Vocal | Balanced | 5 ms | 12 dB | -35.6 dB | Strong | -5.6 dB |
| Dark Male Vocal SH Focus | Natural Vocal | Balanced | 5 ms | 8 dB | -35.4 dB | Moderate | -4.0 dB |

Limiti: Can touch the presence of dark vowels if Brightness is lowered. Calibrated and verified by measurement, not by listening.

## Dark Female Vocal

Sorgente: A dark female vocal with lower-than-usual sibilants

| Preset | Modo | Performance | Lookahead | Range | Soglia | Intensità | Sibilanti su voci di prova |
|---|---|---|---|---|---|---|---|
| Dark Female Vocal Gentle | Natural Vocal | Balanced | 5 ms | 5 dB | -29.2 dB | Gentle | -2.3 dB |
| Dark Female Vocal Balanced | Natural Vocal | Balanced | 5 ms | 8 dB | -28.3 dB | Moderate | -3.3 dB |
| Dark Female Vocal Firm | Natural Vocal | Balanced | 5 ms | 12 dB | -31.9 dB | Strong | -4.8 dB |
| Dark Female Vocal SH Focus | Natural Vocal | Balanced | 5 ms | 8 dB | -31.0 dB | Moderate | -3.4 dB |

Limiti: Bright female voices are under-treated. Calibrated and verified by measurement, not by listening.

## Aggressive Sibilance

Sorgente: A vocal with piercing, loud sibilants

| Preset | Modo | Performance | Lookahead | Range | Soglia | Intensità | Sibilanti su voci di prova |
|---|---|---|---|---|---|---|---|
| Aggressive Sibilance Gentle | Intelligent Hybrid | Balanced | 5 ms | 5 dB | +1.7 dB | Moderate | -2.0 dB |
| Aggressive Sibilance Balanced | Intelligent Hybrid | Balanced | 5 ms | 8 dB | -6.1 dB | Strong | -3.8 dB |
| Aggressive Sibilance Firm | Intelligent Hybrid | Balanced | 5 ms | 12 dB | -19.6 dB | Strong | -6.4 dB |
| Aggressive Sibilance Two-Stage Tamer | Intelligent Hybrid | Balanced | 5 ms | 8 dB | -22.0 dB | Strong | -5.4 dB |

Limiti: Deep settings can start to lisp on soft passages; check with the Preserved listen mode. Calibrated and verified by measurement, not by listening.

## Soft Sibilance

Sorgente: A voice whose sibilance is already moderate

| Preset | Modo | Performance | Lookahead | Range | Soglia | Intensità | Sibilanti su voci di prova |
|---|---|---|---|---|---|---|---|
| Soft Sibilance Gentle | Precision Sibilance | Balanced | 5 ms | 5 dB | -33.1 dB | Gentle | -2.0 dB |
| Soft Sibilance Balanced | Precision Sibilance | Balanced | 5 ms | 8 dB | -29.4 dB | Moderate | -2.4 dB |
| Soft Sibilance Firm | Precision Sibilance | Balanced | 5 ms | 12 dB | -31.2 dB | Moderate | -3.2 dB |
| Soft Sibilance Only The Peaks | Precision Sibilance | Balanced | 5 ms | 8 dB | -23.5 dB | Gentle | -1.9 dB |

Limiti: It will not tame a really harsh voice. Calibrated and verified by measurement, not by listening.

## Long Sibilance

Sorgente: Sustained, long sibilants (held S at phrase ends, slow singing)

| Preset | Modo | Performance | Lookahead | Range | Soglia | Intensità | Sibilanti su voci di prova |
|---|---|---|---|---|---|---|---|
| Long Sibilance Gentle | Singing | Balanced | 5 ms | 5 dB | -13.1 dB | Gentle | -2.7 dB |
| Long Sibilance Balanced | Singing | Balanced | 5 ms | 8 dB | -33.1 dB | Moderate | -4.7 dB |
| Long Sibilance Firm | Singing | Balanced | 5 ms | 12 dB | -30.8 dB | Strong | -6.4 dB |
| Long Sibilance Sustained S | Singing | Balanced | 5 ms | 8 dB | -30.3 dB | Moderate | -4.8 dB |

Limiti: On fast speech the release can feel slow. Calibrated and verified by measurement, not by listening.

## Short Sibilance

Sorgente: Short, intense sibilants in fast speech

| Preset | Modo | Performance | Lookahead | Range | Soglia | Intensità | Sibilanti su voci di prova |
|---|---|---|---|---|---|---|---|
| Short Sibilance Gentle | Broadcast | Balanced | 5 ms | 5 dB | -12.6 dB | Gentle | -2.8 dB |
| Short Sibilance Balanced | Broadcast | Balanced | 5 ms | 8 dB | -29.1 dB | Moderate | -4.2 dB |
| Short Sibilance Firm | Broadcast | Balanced | 5 ms | 12 dB | -30.8 dB | Strong | -5.5 dB |
| Short Sibilance Snappy | Broadcast | Balanced | 5 ms | 8 dB | -31.0 dB | Moderate | -4.2 dB |

Limiti: Long held sibilants are released early. Calibrated and verified by measurement, not by listening.

## Strong S

Sorgente: A voice with a dominant, whistly /s/

| Preset | Modo | Performance | Lookahead | Range | Soglia | Intensità | Sibilanti su voci di prova |
|---|---|---|---|---|---|---|---|
| Strong S Gentle | Precision Sibilance | Balanced | 5 ms | 5 dB | -22.7 dB | Gentle | -2.6 dB |
| Strong S Balanced | Precision Sibilance | Balanced | 5 ms | 8 dB | -28.3 dB | Moderate | -3.4 dB |
| Strong S Firm | Precision Sibilance | Balanced | 5 ms | 12 dB | -30.1 dB | Moderate | -4.3 dB |
| Strong S Pinpoint S | Precision Sibilance | Balanced | 5 ms | 8 dB | -29.1 dB | Gentle | -2.8 dB |

Limiti: Does little for /sh/. Calibrated and verified by measurement, not by listening.

## Strong SH

Sorgente: A voice with heavy /sh/ and /ch/ sounds

| Preset | Modo | Performance | Lookahead | Range | Soglia | Intensità | Sibilanti su voci di prova |
|---|---|---|---|---|---|---|---|
| Strong SH Gentle | Precision Sibilance | Balanced | 5 ms | 5 dB | -12.9 dB | Gentle | -1.8 dB |
| Strong SH Balanced | Precision Sibilance | Balanced | 5 ms | 8 dB | -30.3 dB | Moderate | -2.7 dB |
| Strong SH Firm | Precision Sibilance | Balanced | 5 ms | 12 dB | -30.9 dB | Strong | -3.5 dB |
| Strong SH Pinpoint SH | Precision Sibilance | Balanced | 5 ms | 8 dB | -29.9 dB | Moderate | -2.2 dB |

Limiti: Does little for high /s/. Calibrated and verified by measurement, not by listening.

## Sibilant Singing

Sorgente: A sung vocal with prominent sibilants

| Preset | Modo | Performance | Lookahead | Range | Soglia | Intensità | Sibilanti su voci di prova |
|---|---|---|---|---|---|---|---|
| Sibilant Singing Gentle | Singing | Balanced | 5 ms | 5 dB | -12.8 dB | Gentle | -2.5 dB |
| Sibilant Singing Balanced | Singing | Balanced | 5 ms | 8 dB | -24.5 dB | Moderate | -4.0 dB |
| Sibilant Singing Firm | Singing | Balanced | 5 ms | 12 dB | -30.8 dB | Strong | -5.6 dB |
| Sibilant Singing Vibrato Safe | Singing | Balanced | 5 ms | 8 dB | -32.0 dB | Moderate | -4.2 dB |

Limiti: Spoken passages are treated more gently than by the speech categories. Calibrated and verified by measurement, not by listening.

## Pop Vocal

Sorgente: A modern pop lead vocal (bright, compressed)

| Preset | Modo | Performance | Lookahead | Range | Soglia | Intensità | Sibilanti su voci di prova |
|---|---|---|---|---|---|---|---|
| Pop Vocal Gentle | Intelligent Hybrid | Balanced | 5 ms | 5 dB | -7.4 dB | Moderate | -2.5 dB |
| Pop Vocal Balanced | Intelligent Hybrid | Balanced | 5 ms | 8 dB | -15.0 dB | Moderate | -3.9 dB |
| Pop Vocal Firm | Intelligent Hybrid | Balanced | 5 ms | 12 dB | -23.5 dB | Strong | -5.8 dB |
| Pop Vocal Modern Tight | Intelligent Hybrid | Balanced | 5 ms | 12 dB | -19.0 dB | Strong | -5.9 dB |

Limiti: Aggressive versions trade a little air for control. Calibrated and verified by measurement, not by listening.

## Rock Vocal

Sorgente: A rock lead vocal with some drive

| Preset | Modo | Performance | Lookahead | Range | Soglia | Intensità | Sibilanti su voci di prova |
|---|---|---|---|---|---|---|---|
| Rock Vocal Gentle | Natural Vocal | Balanced | 5 ms | 5 dB | -5.8 dB | Moderate | -1.8 dB |
| Rock Vocal Balanced | Natural Vocal | Balanced | 5 ms | 8 dB | -11.3 dB | Moderate | -3.2 dB |
| Rock Vocal Firm | Natural Vocal | Balanced | 5 ms | 12 dB | -15.3 dB | Strong | -5.2 dB |
| Rock Vocal Grit Keeper | Natural Vocal | Balanced | 5 ms | 8 dB | -12.2 dB | Moderate | -3.2 dB |

Limiti: Very distorted vocals belong in Saturated Vocals. Calibrated and verified by measurement, not by listening.

## Metal Vocal

Sorgente: Harsh, distorted metal vocals

| Preset | Modo | Performance | Lookahead | Range | Soglia | Intensità | Sibilanti su voci di prova |
|---|---|---|---|---|---|---|---|
| Metal Vocal Gentle | Wide Control | Balanced | 5 ms | 5 dB | -4.6 dB | Moderate | -2.7 dB |
| Metal Vocal Balanced | Wide Control | Balanced | 5 ms | 8 dB | -10.6 dB | Strong | -4.2 dB |
| Metal Vocal Firm | Wide Control | Balanced | 5 ms | 12 dB | -15.5 dB | Strong | -6.0 dB |
| Metal Vocal Harsh Screams | Wide Control | Balanced | 5 ms | 14 dB | -16.3 dB | Strong | -6.3 dB |

Limiti: Noisy screams blur the line between sibilance and distortion; expect some top-end loss. Calibrated and verified by measurement, not by listening.

## Rap Vocal

Sorgente: A fast, dense rap vocal

| Preset | Modo | Performance | Lookahead | Range | Soglia | Intensità | Sibilanti su voci di prova |
|---|---|---|---|---|---|---|---|
| Rap Vocal Gentle | Broadcast | Balanced | 5 ms | 5 dB | -3.3 dB | Gentle | -1.4 dB |
| Rap Vocal Balanced | Broadcast | Balanced | 5 ms | 8 dB | -13.1 dB | Moderate | -3.1 dB |
| Rap Vocal Firm | Broadcast | Balanced | 5 ms | 12 dB | -28.4 dB | Strong | -4.9 dB |
| Rap Vocal Fast Delivery | Broadcast | Balanced | 5 ms | 8 dB | -19.3 dB | Strong | -3.5 dB |

Limiti: Very slow, melodic rap may prefer the R&B presets. Calibrated and verified by measurement, not by listening.

## Hip-Hop Vocal

Sorgente: A hip-hop vocal with ordinary sibilance

| Preset | Modo | Performance | Lookahead | Range | Soglia | Intensità | Sibilanti su voci di prova |
|---|---|---|---|---|---|---|---|
| Hip-Hop Vocal Gentle | Natural Vocal | Balanced | 5 ms | 5 dB | -11.0 dB | Gentle | -2.7 dB |
| Hip-Hop Vocal Balanced | Natural Vocal | Balanced | 5 ms | 8 dB | -22.6 dB | Moderate | -4.4 dB |
| Hip-Hop Vocal Firm | Natural Vocal | Balanced | 5 ms | 12 dB | -32.1 dB | Strong | -6.6 dB |
| Hip-Hop Vocal Punch Keeper | Natural Vocal | Balanced | 5 ms | 8 dB | -18.8 dB | Moderate | -4.0 dB |

Limiti: Harsh, bright vocals need the Rap or Aggressive presets. Calibrated and verified by measurement, not by listening.

## R&B Vocal

Sorgente: A smooth R&B vocal with runs and breathy phrases

| Preset | Modo | Performance | Lookahead | Range | Soglia | Intensità | Sibilanti su voci di prova |
|---|---|---|---|---|---|---|---|
| R&B Vocal Gentle | Singing | Balanced | 5 ms | 5 dB | -14.4 dB | Gentle | -2.9 dB |
| R&B Vocal Balanced | Singing | Balanced | 5 ms | 8 dB | -26.7 dB | Moderate | -4.8 dB |
| R&B Vocal Firm | Singing | Balanced | 5 ms | 12 dB | -31.5 dB | Strong | -6.8 dB |
| R&B Vocal Silky Runs | Singing | Balanced | 5 ms | 8 dB | -19.2 dB | Moderate | -4.3 dB |

Limiti: Breathy, whispered lines are treated very lightly. Calibrated and verified by measurement, not by listening.

## EDM Vocal

Sorgente: A bright, heavily compressed EDM topline

| Preset | Modo | Performance | Lookahead | Range | Soglia | Intensità | Sibilanti su voci di prova |
|---|---|---|---|---|---|---|---|
| EDM Vocal Gentle | Intelligent Hybrid | Balanced | 5 ms | 5 dB | -3.9 dB | Moderate | -2.2 dB |
| EDM Vocal Balanced | Intelligent Hybrid | Balanced | 5 ms | 8 dB | -10.0 dB | Strong | -3.6 dB |
| EDM Vocal Firm | Intelligent Hybrid | Balanced | 5 ms | 12 dB | -17.0 dB | Strong | -5.3 dB |
| EDM Vocal Loud And Bright | Intelligent Hybrid | Balanced | 5 ms | 14 dB | -20.0 dB | Strong | -5.2 dB |

Limiti: Very deep settings can dull the air band. Calibrated and verified by measurement, not by listening.

## Acoustic Vocal

Sorgente: A natural acoustic vocal

| Preset | Modo | Performance | Lookahead | Range | Soglia | Intensità | Sibilanti su voci di prova |
|---|---|---|---|---|---|---|---|
| Acoustic Vocal Gentle | Natural Vocal | Balanced | 5 ms | 5 dB | -13.0 dB | Gentle | -1.9 dB |
| Acoustic Vocal Balanced | Natural Vocal | Balanced | 5 ms | 8 dB | -21.9 dB | Moderate | -3.3 dB |
| Acoustic Vocal Firm | Natural Vocal | Balanced | 5 ms | 12 dB | -23.0 dB | Strong | -4.7 dB |
| Acoustic Vocal Organic | Natural Vocal | Balanced | 5 ms | 8 dB | -12.0 dB | Moderate | -2.4 dB |

Limiti: Loud, harsh voices need more. Calibrated and verified by measurement, not by listening.

## Intimate Vocal

Sorgente: A close, soft, intimate vocal

| Preset | Modo | Performance | Lookahead | Range | Soglia | Intensità | Sibilanti su voci di prova |
|---|---|---|---|---|---|---|---|
| Intimate Vocal Gentle | Natural Vocal | Balanced | 5 ms | 5 dB | -14.7 dB | Gentle | -3.0 dB |
| Intimate Vocal Balanced | Natural Vocal | Balanced | 5 ms | 8 dB | -34.3 dB | Moderate | -5.3 dB |
| Intimate Vocal Firm | Natural Vocal | Balanced | 5 ms | 12 dB | -30.5 dB | Strong | -7.3 dB |
| Intimate Vocal Close Mic | Natural Vocal | Balanced | 5 ms | 8 dB | -25.8 dB | Moderate | -4.9 dB |

Limiti: Loud deliveries are better served by Natural presets. Calibrated and verified by measurement, not by listening.

## Whisper Vocal

Sorgente: Whispered vocals (no voicing, much breath)

| Preset | Modo | Performance | Lookahead | Range | Soglia | Intensità | Sibilanti su voci di prova |
|---|---|---|---|---|---|---|---|
| Whisper Vocal Gentle | Natural Vocal | Balanced | 5 ms | 5 dB | -29.7 dB | Gentle | -2.5 dB |
| Whisper Vocal Balanced | Natural Vocal | Balanced | 5 ms | 8 dB | -33.5 dB | Moderate | -3.9 dB |
| Whisper Vocal Firm | Natural Vocal | Balanced | 5 ms | 12 dB | -33.2 dB | Strong | -5.7 dB |
| Whisper Vocal Breath Aware | Natural Vocal | Balanced | 5 ms | 8 dB | -16.4 dB | Gentle | -2.7 dB |

Limiti: Whispered speech lacks the voicing cue: detection is less certain, so these presets stay gentle. Calibrated and verified by measurement, not by listening.

## Spoken Word

Sorgente: Spoken word performance

| Preset | Modo | Performance | Lookahead | Range | Soglia | Intensità | Sibilanti su voci di prova |
|---|---|---|---|---|---|---|---|
| Spoken Word Gentle | Broadcast | Balanced | 5 ms | 5 dB | -10.4 dB | Moderate | -2.8 dB |
| Spoken Word Balanced | Broadcast | Balanced | 5 ms | 8 dB | -18.5 dB | Moderate | -4.0 dB |
| Spoken Word Firm | Broadcast | Balanced | 5 ms | 12 dB | -30.1 dB | Strong | -5.7 dB |
| Spoken Word Clarity First | Broadcast | Balanced | 5 ms | 8 dB | -13.4 dB | Moderate | -3.4 dB |

Limiti: Music beds behind the voice are not considered. Calibrated and verified by measurement, not by listening.

## Podcast

Sorgente: Podcast speech recorded on common microphones

| Preset | Modo | Performance | Lookahead | Range | Soglia | Intensità | Sibilanti su voci di prova |
|---|---|---|---|---|---|---|---|
| Podcast Gentle | Broadcast | Balanced | 5 ms | 5 dB | -8.8 dB | Gentle | -1.8 dB |
| Podcast Balanced | Broadcast | Balanced | 5 ms | 8 dB | -17.8 dB | Moderate | -3.0 dB |
| Podcast Firm | Broadcast | Balanced | 5 ms | 12 dB | -31.4 dB | Strong | -4.6 dB |
| Podcast Live Zero Latency | Broadcast | Zero Latency | Off | 8 dB | -16.0 dB | Moderate | -2.6 dB |

Limiti: Zero-latency variants cannot see an onset coming, so the first milliseconds of an S pass. Calibrated and verified by measurement, not by listening.

## Broadcast

Sorgente: Broadcast speech through a compressed chain

| Preset | Modo | Performance | Lookahead | Range | Soglia | Intensità | Sibilanti su voci di prova |
|---|---|---|---|---|---|---|---|
| Broadcast Gentle | Broadcast | Low Latency | 2 ms | 5 dB | -5.4 dB | Gentle | -2.0 dB |
| Broadcast Balanced | Broadcast | Low Latency | 2 ms | 8 dB | -15.0 dB | Moderate | -3.4 dB |
| Broadcast Firm | Broadcast | Low Latency | 2 ms | 12 dB | -32.1 dB | Strong | -5.3 dB |
| Broadcast On Air | Broadcast | Zero Latency | Off | 8 dB | -18.1 dB | Moderate | -3.5 dB |

Limiti: Long reverberant rooms are not addressed. Calibrated and verified by measurement, not by listening.

## Voiceover

Sorgente: Voiceover recorded close on a condenser

| Preset | Modo | Performance | Lookahead | Range | Soglia | Intensità | Sibilanti su voci di prova |
|---|---|---|---|---|---|---|---|
| Voiceover Gentle | Broadcast | Balanced | 5 ms | 5 dB | -14.6 dB | Gentle | -3.2 dB |
| Voiceover Balanced | Broadcast | Balanced | 5 ms | 8 dB | -34.6 dB | Moderate | -5.0 dB |
| Voiceover Firm | Broadcast | Balanced | 5 ms | 12 dB | -32.0 dB | Strong | -6.8 dB |
| Voiceover Commercial Polish | Broadcast | Balanced | 5 ms | 10 dB | -29.8 dB | Strong | -6.9 dB |

Limiti: Very soft reads may need a lower threshold. Calibrated and verified by measurement, not by listening.

## Audiobook

Sorgente: Long-form narration

| Preset | Modo | Performance | Lookahead | Range | Soglia | Intensità | Sibilanti su voci di prova |
|---|---|---|---|---|---|---|---|
| Audiobook Gentle | Broadcast | Balanced | 5 ms | 5 dB | -25.8 dB | Gentle | -3.1 dB |
| Audiobook Balanced | Broadcast | Balanced | 5 ms | 8 dB | -28.6 dB | Moderate | -3.9 dB |
| Audiobook Firm | Broadcast | Balanced | 5 ms | 12 dB | -32.7 dB | Strong | -5.3 dB |
| Audiobook Long Session Consistency | Broadcast | Balanced | 5 ms | 8 dB | -29.4 dB | Moderate | -3.5 dB |

Limiti: Character voices with unusual timbre may need adjusting. Calibrated and verified by measurement, not by listening.

## Streaming

Sorgente: Live streaming speech with background noise

| Preset | Modo | Performance | Lookahead | Range | Soglia | Intensità | Sibilanti su voci di prova |
|---|---|---|---|---|---|---|---|
| Streaming Gentle | Broadcast | Zero Latency | Off | 5 dB | -11.0 dB | Moderate | -2.6 dB |
| Streaming Balanced | Broadcast | Zero Latency | Off | 8 dB | -24.4 dB | Moderate | -4.1 dB |
| Streaming Firm | Broadcast | Zero Latency | Off | 12 dB | -31.0 dB | Strong | -5.4 dB |
| Streaming Game Stream Safe | Broadcast | Zero Latency | Off | 8 dB | -22.4 dB | Moderate | -3.8 dB |

Limiti: The zero-latency engine misses the very start of each S. Calibrated and verified by measurement, not by listening.

## Female High Register

Sorgente: A female voice singing in a high register

| Preset | Modo | Performance | Lookahead | Range | Soglia | Intensità | Sibilanti su voci di prova |
|---|---|---|---|---|---|---|---|
| Female High Register Gentle | Singing | Balanced | 5 ms | 5 dB | -7.3 dB | Gentle | -2.9 dB |
| Female High Register Balanced | Singing | Balanced | 5 ms | 8 dB | -15.0 dB | Moderate | -4.8 dB |
| Female High Register Firm | Singing | Balanced | 5 ms | 12 dB | -22.8 dB | Strong | -7.1 dB |
| Female High Register Head Voice Safe | Singing | Balanced | 5 ms | 8 dB | -12.3 dB | Moderate | -4.5 dB |

Limiti: Low passages are treated as standard singing. Calibrated and verified by measurement, not by listening.

## Male High Register

Sorgente: A male voice singing high (belting, tenor range)

| Preset | Modo | Performance | Lookahead | Range | Soglia | Intensità | Sibilanti su voci di prova |
|---|---|---|---|---|---|---|---|
| Male High Register Gentle | Singing | Balanced | 5 ms | 5 dB | -11.0 dB | Gentle | -2.7 dB |
| Male High Register Balanced | Singing | Balanced | 5 ms | 8 dB | -17.1 dB | Moderate | -3.9 dB |
| Male High Register Firm | Singing | Balanced | 5 ms | 12 dB | -21.4 dB | Strong | -5.3 dB |
| Male High Register Belt Safe | Singing | Balanced | 5 ms | 8 dB | -15.0 dB | Moderate | -3.7 dB |

Limiti: Dark low singing is under-treated. Calibrated and verified by measurement, not by listening.

## Low Register

Sorgente: A deep, low-register voice

| Preset | Modo | Performance | Lookahead | Range | Soglia | Intensità | Sibilanti su voci di prova |
|---|---|---|---|---|---|---|---|
| Low Register Gentle | Natural Vocal | Balanced | 5 ms | 5 dB | -26.9 dB | Gentle | -2.3 dB |
| Low Register Balanced | Natural Vocal | Balanced | 5 ms | 8 dB | -29.4 dB | Moderate | -3.2 dB |
| Low Register Firm | Natural Vocal | Balanced | 5 ms | 12 dB | -31.6 dB | Strong | -4.6 dB |
| Low Register Deep Voice | Natural Vocal | Balanced | 5 ms | 8 dB | -27.9 dB | Moderate | -3.2 dB |

Limiti: Bright voices are under-treated. Calibrated and verified by measurement, not by listening.

## Falsetto

Sorgente: Falsetto singing (breathy, harmonically sparse)

| Preset | Modo | Performance | Lookahead | Range | Soglia | Intensità | Sibilanti su voci di prova |
|---|---|---|---|---|---|---|---|
| Falsetto Gentle | Singing | Balanced | 5 ms | 5 dB | -12.9 dB | Gentle | -3.0 dB |
| Falsetto Balanced | Singing | Balanced | 5 ms | 8 dB | -19.1 dB | Moderate | -4.4 dB |
| Falsetto Firm | Singing | Balanced | 5 ms | 12 dB | -22.9 dB | Strong | -6.1 dB |
| Falsetto Airy Falsetto | Singing | Balanced | 5 ms | 8 dB | -14.3 dB | Moderate | -3.4 dB |

Limiti: Breath noise can be mistaken for sibilance at low Selectivity. Calibrated and verified by measurement, not by listening.

## Backing Vocals

Sorgente: Backing vocals that should sit behind the lead

| Preset | Modo | Performance | Lookahead | Range | Soglia | Intensità | Sibilanti su voci di prova |
|---|---|---|---|---|---|---|---|
| Backing Vocals Gentle | Wide Control | Balanced | 5 ms | 5 dB | -5.0 dB | Moderate | -2.5 dB |
| Backing Vocals Balanced | Wide Control | Balanced | 5 ms | 8 dB | -9.2 dB | Moderate | -4.3 dB |
| Backing Vocals Firm | Wide Control | Balanced | 5 ms | 12 dB | -13.8 dB | Strong | -6.9 dB |
| Backing Vocals Tuck Them In | Wide Control | Balanced | 5 ms | 12 dB | -16.9 dB | Strong | -6.5 dB |

Limiti: Too much on a lead vocal. Calibrated and verified by measurement, not by listening.

## Choir

Sorgente: Choirs and ensembles (sibilants smeared in time)

| Preset | Modo | Performance | Lookahead | Range | Soglia | Intensità | Sibilanti su voci di prova |
|---|---|---|---|---|---|---|---|
| Choir Gentle | Wide Control | Balanced | 5 ms | 5 dB | -13.2 dB | Gentle | -2.0 dB |
| Choir Balanced | Wide Control | Balanced | 5 ms | 8 dB | -18.3 dB | Moderate | -3.5 dB |
| Choir Firm | Wide Control | Balanced | 5 ms | 12 dB | -22.0 dB | Strong | -5.5 dB |
| Choir Ensemble Smooth | Wide Control | Balanced | 5 ms | 8 dB | -20.9 dB | Strong | -3.9 dB |

Limiti: Single voices are better served by the vocal categories. Calibrated and verified by measurement, not by listening.

## Doubled Vocals

Sorgente: Double-tracked vocals panned left and right

| Preset | Modo | Performance | Lookahead | Range | Soglia | Intensità | Sibilanti su voci di prova |
|---|---|---|---|---|---|---|---|
| Doubled Vocals Gentle | Intelligent Hybrid | Balanced | 5 ms | 5 dB | -11.0 dB | Moderate | -2.7 dB |
| Doubled Vocals Balanced | Intelligent Hybrid | Balanced | 5 ms | 8 dB | -19.0 dB | Moderate | -4.2 dB |
| Doubled Vocals Firm | Intelligent Hybrid | Balanced | 5 ms | 12 dB | -29.0 dB | Strong | -6.2 dB |
| Doubled Vocals Double Lock | Intelligent Hybrid | Balanced | 5 ms | 8 dB | -29.8 dB | Strong | -4.6 dB |

Limiti: On a mono lead the stereo options do nothing. Calibrated and verified by measurement, not by listening.

## Layered Vocals

Sorgente: Stacked vocal layers

| Preset | Modo | Performance | Lookahead | Range | Soglia | Intensità | Sibilanti su voci di prova |
|---|---|---|---|---|---|---|---|
| Layered Vocals Gentle | Wide Control | Balanced | 5 ms | 5 dB | -20.0 dB | Gentle | -2.5 dB |
| Layered Vocals Balanced | Wide Control | Balanced | 5 ms | 8 dB | -28.0 dB | Moderate | -4.1 dB |
| Layered Vocals Firm | Wide Control | Balanced | 5 ms | 12 dB | -26.5 dB | Strong | -5.9 dB |
| Layered Vocals Stack Control | Wide Control | Balanced | 5 ms | 12 dB | -26.9 dB | Strong | -6.9 dB |

Limiti: A single lead does not need this much. Calibrated and verified by measurement, not by listening.

## Compressed Vocals

Sorgente: Vocals after heavy compression (sibilance brought up)

| Preset | Modo | Performance | Lookahead | Range | Soglia | Intensità | Sibilanti su voci di prova |
|---|---|---|---|---|---|---|---|
| Compressed Vocals Gentle | Intelligent Hybrid | Balanced | 5 ms | 5 dB | -5.0 dB | Moderate | -2.8 dB |
| Compressed Vocals Balanced | Intelligent Hybrid | Balanced | 5 ms | 8 dB | -15.0 dB | Strong | -4.5 dB |
| Compressed Vocals Firm | Intelligent Hybrid | Balanced | 5 ms | 12 dB | -30.1 dB | Strong | -6.4 dB |
| Compressed Vocals Post-Compressor | Intelligent Hybrid | Balanced | 5 ms | 12 dB | -24.0 dB | Strong | -6.5 dB |

Limiti: It does not undo the compressor; place it after the compressor. Calibrated and verified by measurement, not by listening.

## Saturated Vocals

Sorgente: Saturated or distorted vocals

| Preset | Modo | Performance | Lookahead | Range | Soglia | Intensità | Sibilanti su voci di prova |
|---|---|---|---|---|---|---|---|
| Saturated Vocals Gentle | Wide Control | Balanced | 5 ms | 5 dB | -5.2 dB | Gentle | -2.6 dB |
| Saturated Vocals Balanced | Wide Control | Balanced | 5 ms | 8 dB | -11.1 dB | Strong | -4.3 dB |
| Saturated Vocals Firm | Wide Control | Balanced | 5 ms | 12 dB | -15.6 dB | Strong | -6.2 dB |
| Saturated Vocals Drive Tamer | Wide Control | Balanced | 5 ms | 12 dB | -13.3 dB | Strong | -5.4 dB |

Limiti: Saturation adds noise to every sound: expect some top-end loss. Calibrated and verified by measurement, not by listening.

## Bright Condenser Recordings

Sorgente: Recordings on bright condenser microphones

| Preset | Modo | Performance | Lookahead | Range | Soglia | Intensità | Sibilanti su voci di prova |
|---|---|---|---|---|---|---|---|
| Bright Condenser Recordings Gentle | Intelligent Hybrid | Balanced | 5 ms | 5 dB | -7.5 dB | Gentle | -2.2 dB |
| Bright Condenser Recordings Balanced | Intelligent Hybrid | Balanced | 5 ms | 8 dB | -15.0 dB | Moderate | -3.7 dB |
| Bright Condenser Recordings Firm | Intelligent Hybrid | Balanced | 5 ms | 12 dB | -23.0 dB | Strong | -5.5 dB |
| Bright Condenser Recordings Large Diaphragm | Intelligent Hybrid | Balanced | 5 ms | 8 dB | -20.1 dB | Strong | -3.9 dB |

Limiti: Dark microphones are under-treated. Calibrated and verified by measurement, not by listening.

## Dynamic Microphone Recordings

Sorgente: Recordings on dynamic microphones (top end rolled off)

| Preset | Modo | Performance | Lookahead | Range | Soglia | Intensità | Sibilanti su voci di prova |
|---|---|---|---|---|---|---|---|
| Dynamic Microphone Recordings Gentle | Natural Vocal | Balanced | 5 ms | 5 dB | -14.6 dB | Gentle | -2.2 dB |
| Dynamic Microphone Recordings Balanced | Natural Vocal | Balanced | 5 ms | 8 dB | -20.7 dB | Moderate | -3.6 dB |
| Dynamic Microphone Recordings Firm | Natural Vocal | Balanced | 5 ms | 12 dB | -23.5 dB | Strong | -5.4 dB |
| Dynamic Microphone Recordings Broadcast Dynamic | Natural Vocal | Balanced | 5 ms | 8 dB | -13.5 dB | Moderate | -2.9 dB |

Limiti: Condenser recordings need more. Calibrated and verified by measurement, not by listening.

## Harsh Recordings

Sorgente: Harsh-sounding recordings with piercing sibilance

| Preset | Modo | Performance | Lookahead | Range | Soglia | Intensità | Sibilanti su voci di prova |
|---|---|---|---|---|---|---|---|
| Harsh Recordings Gentle | Aggressive Repair | Balanced | 5 ms | 5 dB | +6.1 dB | Gentle | -2.8 dB |
| Harsh Recordings Balanced | Aggressive Repair | Balanced | 5 ms | 8 dB | +0.7 dB | Moderate | -4.7 dB |
| Harsh Recordings Firm | Aggressive Repair | Balanced | 5 ms | 12 dB | -6.5 dB | Strong | -7.7 dB |
| Harsh Recordings Harsh Room | Aggressive Repair | Balanced | 5 ms | 16 dB | -30.8 dB | Very strong | -10.3 dB |

Limiti: The deepest settings can lisp; listen to the Preserved signal. Calibrated and verified by measurement, not by listening.

## Vintage Recordings

Sorgente: Band-limited vintage or archive recordings

| Preset | Modo | Performance | Lookahead | Range | Soglia | Intensità | Sibilanti su voci di prova |
|---|---|---|---|---|---|---|---|
| Vintage Recordings Gentle | Natural Vocal | Balanced | 5 ms | 5 dB | -7.3 dB | Moderate | -1.8 dB |
| Vintage Recordings Balanced | Natural Vocal | Balanced | 5 ms | 8 dB | -19.8 dB | Moderate | -3.5 dB |
| Vintage Recordings Firm | Natural Vocal | Balanced | 5 ms | 12 dB | -30.5 dB | Strong | -5.6 dB |
| Vintage Recordings Archive | Natural Vocal | Balanced | 5 ms | 8 dB | -10.7 dB | Moderate | -2.5 dB |

Limiti: Tape hiss above the voice is not reduced by a de-esser. Calibrated and verified by measurement, not by listening.

## Repair

Sorgente: Recordings with problematic sibilance

| Preset | Modo | Performance | Lookahead | Range | Soglia | Intensità | Sibilanti su voci di prova |
|---|---|---|---|---|---|---|---|
| Repair Gentle | Aggressive Repair | Balanced | 5 ms | 5 dB | +4.2 dB | Gentle | -2.1 dB |
| Repair Balanced | Aggressive Repair | Balanced | 5 ms | 8 dB | -2.1 dB | Strong | -3.9 dB |
| Repair Firm | Aggressive Repair | Balanced | 5 ms | 12 dB | -7.4 dB | Strong | -5.9 dB |
| Repair Problem Spot | Aggressive Repair | Balanced | 5 ms | 14 dB | -20.1 dB | Very strong | -7.5 dB |

Limiti: Repair settings are too strong for normal material. Calibrated and verified by measurement, not by listening.

## Extreme Repair

Sorgente: Severely damaged sibilance (piercing, clipped, over-compressed)

| Preset | Modo | Performance | Lookahead | Range | Soglia | Intensità | Sibilanti su voci di prova |
|---|---|---|---|---|---|---|---|
| Extreme Repair Gentle | Aggressive Repair | High Quality | 10 ms | 5 dB | +3.2 dB | Moderate | -2.9 dB |
| Extreme Repair Balanced | Aggressive Repair | High Quality | 10 ms | 8 dB | -1.6 dB | Moderate | -4.7 dB |
| Extreme Repair Firm | Aggressive Repair | High Quality | 10 ms | 12 dB | -6.9 dB | Strong | -6.7 dB |
| Extreme Repair Last Resort | Aggressive Repair | High Quality | 10 ms | 20 dB | -33.7 dB | Very strong | -9.4 dB |

Limiti: Very strong reduction; expect audible changes, check consonants. Calibrated and verified by measurement, not by listening.

## Mix Bus

Sorgente: A full mix or vocal bus (cymbals and other high content present)

| Preset | Modo | Performance | Lookahead | Range | Soglia | Intensità | Sibilanti su voci di prova |
|---|---|---|---|---|---|---|---|
| Mix Bus Gentle | Split-Band | Balanced | 5 ms | 5 dB | -11.0 dB | Gentle | -2.1 dB |
| Mix Bus Balanced | Split-Band | Balanced | 5 ms | 8 dB | -17.0 dB | Moderate | -3.5 dB |
| Mix Bus Firm | Split-Band | Balanced | 5 ms | 12 dB | -21.4 dB | Strong | -5.3 dB |
| Mix Bus Master Gentle | Split-Band | Balanced | 5 ms | 4 dB | -10.0 dB | Gentle | -1.7 dB |

Limiti: Cymbals and hi-hats can trigger it; keep it gentle. Calibrated and verified by measurement, not by listening.

## Dialogue

Sorgente: Film and TV dialogue

| Preset | Modo | Performance | Lookahead | Range | Soglia | Intensità | Sibilanti su voci di prova |
|---|---|---|---|---|---|---|---|
| Dialogue Gentle | Broadcast | Balanced | 5 ms | 5 dB | -11.0 dB | Moderate | -2.7 dB |
| Dialogue Balanced | Broadcast | Balanced | 5 ms | 8 dB | -32.1 dB | Moderate | -4.4 dB |
| Dialogue Firm | Broadcast | Balanced | 5 ms | 12 dB | -30.7 dB | Strong | -5.7 dB |
| Dialogue Production Dialogue | Broadcast | Balanced | 5 ms | 8 dB | -26.2 dB | Strong | -5.0 dB |

Limiti: Lavalier rustle is not addressed. Calibrated and verified by measurement, not by listening.

## Film Voice

Sorgente: Voice for film post-production

| Preset | Modo | Performance | Lookahead | Range | Soglia | Intensità | Sibilanti su voci di prova |
|---|---|---|---|---|---|---|---|
| Film Voice Gentle | Natural Vocal | High Quality | 10 ms | 5 dB | -10.6 dB | Moderate | -3.1 dB |
| Film Voice Balanced | Natural Vocal | High Quality | 10 ms | 8 dB | -15.5 dB | Moderate | -4.9 dB |
| Film Voice Firm | Natural Vocal | High Quality | 10 ms | 12 dB | -19.5 dB | Strong | -7.4 dB |
| Film Voice Linear Phase Post | Natural Vocal | High Quality | 10 ms | 8 dB | -15.5 dB | Moderate | -4.9 dB |

Limiti: The High Quality engine adds latency. Calibrated and verified by measurement, not by listening.

## Creative

Sorgente: Creative processing of vocals

| Preset | Modo | Performance | Lookahead | Range | Soglia | Intensità | Sibilanti su voci di prova |
|---|---|---|---|---|---|---|---|
| Creative Gentle | Creative | Balanced | 5 ms | 5 dB | -11.0 dB | Moderate | -3.7 dB |
| Creative Balanced | Creative | Balanced | 5 ms | 8 dB | -26.8 dB | Moderate | -5.1 dB |
| Creative Firm | Creative | Balanced | 5 ms | 12 dB | -26.8 dB | Strong | -6.7 dB |
| Creative Lisp Effect | Creative | Balanced | 5 ms | 30 dB | -35.2 dB | Very strong | -14.0 dB |

Limiti: These settings deliberately damage sibilants. Calibrated and verified by measurement, not by listening.

## Experimental

Sorgente: Experimental processing

| Preset | Modo | Performance | Lookahead | Range | Soglia | Intensità | Sibilanti su voci di prova |
|---|---|---|---|---|---|---|---|
| Experimental Gentle | Creative | Balanced | 5 ms | 5 dB | -14.7 dB | Gentle | -1.3 dB |
| Experimental Balanced | Creative | Balanced | 5 ms | 8 dB | -15.0 dB | Gentle | -1.5 dB |
| Experimental Firm | Creative | Balanced | 5 ms | 12 dB | -20.0 dB | Gentle | -1.8 dB |
| Experimental Side Sibilance Only | Creative | Balanced | 5 ms | 24 dB | -30.0 dB | Gentle | -2.1 dB |

Limiti: Results depend strongly on the material. Calibrated and verified by measurement, not by listening.

