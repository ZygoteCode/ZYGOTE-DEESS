# Libreria dei preset di fabbrica

200 preset in 50 categorie, generati, calibrati e verificati da `Presets/Authoring/factory_presets.py` (i testi dei preset sono in inglese, come l'interfaccia). Ogni categoria ha quattro preset con scopi diversi: **Gentle** (tocco leggero, guardia alta), **Balanced** (controllo naturale), **Firm** (controllo deciso, livello naturale più basso) e una variante specifica della categoria (per esempio latenza zero per il podcast, sibilanti lunghe per il canto, doppie sfasate per le voci raddoppiate). La soglia di ogni preset è calibrata per misura sulla sorgente di riferimento della sua categoria; l'intensità indicata è quella misurata. Verifica completa: [`preset_verification.md`](preset_verification.md). **Nessun preset è stato verificato all'ascolto.**

Campi di ogni preset (spec §10): nome, descrizione, modalità e parametri (inclusi lookahead e range), obiettivo (`intendedResult`), tipologia di sorgente (`intendedSource`), intensità, limitazioni, note operative (soglia calibrata e misure).

## Natural Male Vocal

Sorgente: An unprocessed male lead vocal with ordinary sibilance

| Preset | Modo | Performance | Lookahead | Range | Intensità | Note |
|---|---|---|---|---|---|---|
| Natural Male Vocal Gentle | Natural Vocal | Balanced | 5 ms | 5 dB | Gentle | sibilanti -2.1 dB |
| Natural Male Vocal Balanced | Natural Vocal | Balanced | 5 ms | 8 dB | Moderate | sibilanti -2.9 dB |
| Natural Male Vocal Firm | Natural Vocal | Balanced | 5 ms | 12 dB | Moderate | sibilanti -4.2 dB |
| Natural Male Vocal Air Keeper | Natural Vocal | Balanced | 5 ms | 8 dB | Moderate | sibilanti -3.3 dB |

Limiti: Very bright or very harsh male voices need the Bright or Aggressive categories. Calibrated and verified by measurement on synthetic material, not by listening.

## Natural Female Vocal

Sorgente: An unprocessed female lead vocal with ordinary sibilance

| Preset | Modo | Performance | Lookahead | Range | Intensità | Note |
|---|---|---|---|---|---|---|
| Natural Female Vocal Gentle | Natural Vocal | Balanced | 5 ms | 5 dB | Gentle | sibilanti -2.4 dB |
| Natural Female Vocal Balanced | Natural Vocal | Balanced | 5 ms | 8 dB | Moderate | sibilanti -3.4 dB |
| Natural Female Vocal Firm | Natural Vocal | Balanced | 5 ms | 12 dB | Strong | sibilanti -4.9 dB |
| Natural Female Vocal Air Keeper | Natural Vocal | Balanced | 5 ms | 8 dB | Moderate | sibilanti -3.5 dB |

Limiti: Female sibilants sit higher; very bright voices need Bright Female Vocal. Calibrated and verified by measurement on synthetic material, not by listening.

## Bright Male Vocal

Sorgente: A bright male vocal (condenser, presence boost) whose sibilants sit high

| Preset | Modo | Performance | Lookahead | Range | Intensità | Note |
|---|---|---|---|---|---|---|
| Bright Male Vocal Gentle | Intelligent Hybrid | Balanced | 5 ms | 5 dB | Moderate | sibilanti -2.5 dB |
| Bright Male Vocal Balanced | Intelligent Hybrid | Balanced | 5 ms | 8 dB | Moderate | sibilanti -3.7 dB |
| Bright Male Vocal Firm | Intelligent Hybrid | Balanced | 5 ms | 12 dB | Strong | sibilanti -5.0 dB |
| Bright Male Vocal Bright Vowel Guard | Intelligent Hybrid | Balanced | 5 ms | 8 dB | Moderate | sibilanti -3.7 dB |

Limiti: On dark voices it reacts late. Calibrated and verified by measurement on synthetic material, not by listening.

## Bright Female Vocal

Sorgente: A bright female vocal with sibilants around 7-10 kHz

| Preset | Modo | Performance | Lookahead | Range | Intensità | Note |
|---|---|---|---|---|---|---|
| Bright Female Vocal Gentle | Intelligent Hybrid | Balanced | 5 ms | 5 dB | Moderate | sibilanti -2.5 dB |
| Bright Female Vocal Balanced | Intelligent Hybrid | Balanced | 5 ms | 8 dB | Moderate | sibilanti -4.5 dB |
| Bright Female Vocal Firm | Intelligent Hybrid | Balanced | 5 ms | 12 dB | Strong | sibilanti -6.6 dB |
| Bright Female Vocal Bright Vowel Guard | Intelligent Hybrid | Balanced | 5 ms | 8 dB | Moderate | sibilanti -4.5 dB |

Limiti: On dark or male voices it reacts late. Calibrated and verified by measurement on synthetic material, not by listening.

## Dark Male Vocal

Sorgente: A dark male vocal (dynamic microphone, low sibilant peak)

| Preset | Modo | Performance | Lookahead | Range | Intensità | Note |
|---|---|---|---|---|---|---|
| Dark Male Vocal Gentle | Natural Vocal | Balanced | 5 ms | 5 dB | Gentle | sibilanti -2.4 dB |
| Dark Male Vocal Balanced | Natural Vocal | Balanced | 5 ms | 8 dB | Moderate | sibilanti -3.6 dB |
| Dark Male Vocal Firm | Natural Vocal | Balanced | 5 ms | 12 dB | Strong | sibilanti -5.4 dB |
| Dark Male Vocal SH Focus | Natural Vocal | Balanced | 5 ms | 8 dB | Moderate | sibilanti -3.6 dB |

Limiti: Can touch the presence of dark vowels if Brightness is lowered. Calibrated and verified by measurement on synthetic material, not by listening.

## Dark Female Vocal

Sorgente: A dark female vocal with lower-than-usual sibilants

| Preset | Modo | Performance | Lookahead | Range | Intensità | Note |
|---|---|---|---|---|---|---|
| Dark Female Vocal Gentle | Natural Vocal | Balanced | 5 ms | 5 dB | Gentle | sibilanti -2.5 dB |
| Dark Female Vocal Balanced | Natural Vocal | Balanced | 5 ms | 8 dB | Moderate | sibilanti -3.2 dB |
| Dark Female Vocal Firm | Natural Vocal | Balanced | 5 ms | 12 dB | Moderate | sibilanti -4.5 dB |
| Dark Female Vocal SH Focus | Natural Vocal | Balanced | 5 ms | 8 dB | Moderate | sibilanti -3.2 dB |

Limiti: Bright female voices are under-treated. Calibrated and verified by measurement on synthetic material, not by listening.

## Aggressive Sibilance

Sorgente: A vocal with piercing, loud sibilants

| Preset | Modo | Performance | Lookahead | Range | Intensità | Note |
|---|---|---|---|---|---|---|
| Aggressive Sibilance Gentle | Intelligent Hybrid | Balanced | 5 ms | 5 dB | Gentle | sibilanti -2.5 dB |
| Aggressive Sibilance Balanced | Intelligent Hybrid | Balanced | 5 ms | 8 dB | Strong | sibilanti -4.5 dB |
| Aggressive Sibilance Firm | Intelligent Hybrid | Balanced | 5 ms | 12 dB | Strong | sibilanti -6.4 dB |
| Aggressive Sibilance Two-Stage Tamer | Intelligent Hybrid | Balanced | 5 ms | 8 dB | Strong | sibilanti -5.4 dB |

Limiti: Deep settings can start to lisp on soft passages; check with the Preserved listen mode. Calibrated and verified by measurement on synthetic material, not by listening.

## Soft Sibilance

Sorgente: A voice whose sibilance is already moderate

| Preset | Modo | Performance | Lookahead | Range | Intensità | Note |
|---|---|---|---|---|---|---|
| Soft Sibilance Gentle | Precision Sibilance | Balanced | 5 ms | 5 dB | Gentle | sibilanti -1.6 dB |
| Soft Sibilance Balanced | Precision Sibilance | Balanced | 5 ms | 8 dB | Gentle | sibilanti -1.9 dB |
| Soft Sibilance Firm | Precision Sibilance | Balanced | 5 ms | 12 dB | Gentle | sibilanti -2.4 dB |
| Soft Sibilance Only The Peaks | Precision Sibilance | Balanced | 5 ms | 8 dB | Gentle | sibilanti -1.7 dB |

Limiti: It will not tame a really harsh voice. Calibrated and verified by measurement on synthetic material, not by listening.

## Long Sibilance

Sorgente: Sustained, long sibilants (held S at phrase ends, slow singing)

| Preset | Modo | Performance | Lookahead | Range | Intensità | Note |
|---|---|---|---|---|---|---|
| Long Sibilance Gentle | Singing | Balanced | 5 ms | 5 dB | Moderate | sibilanti -2.5 dB |
| Long Sibilance Balanced | Singing | Balanced | 5 ms | 8 dB | Moderate | sibilanti -4.5 dB |
| Long Sibilance Firm | Singing | Balanced | 5 ms | 12 dB | Strong | sibilanti -6.2 dB |
| Long Sibilance Sustained S | Singing | Balanced | 5 ms | 8 dB | Strong | sibilanti -4.6 dB |

Limiti: On fast speech the release can feel slow. Calibrated and verified by measurement on synthetic material, not by listening.

## Short Sibilance

Sorgente: Short, intense sibilants in fast speech

| Preset | Modo | Performance | Lookahead | Range | Intensità | Note |
|---|---|---|---|---|---|---|
| Short Sibilance Gentle | Broadcast | Balanced | 5 ms | 5 dB | Moderate | sibilanti -2.5 dB |
| Short Sibilance Balanced | Broadcast | Balanced | 5 ms | 8 dB | Strong | sibilanti -4.5 dB |
| Short Sibilance Firm | Broadcast | Balanced | 5 ms | 12 dB | Strong | sibilanti -6.7 dB |
| Short Sibilance Snappy | Broadcast | Balanced | 5 ms | 8 dB | Strong | sibilanti -4.5 dB |

Limiti: Long held sibilants are released early. Calibrated and verified by measurement on synthetic material, not by listening.

## Strong S

Sorgente: A voice with a dominant, whistly /s/

| Preset | Modo | Performance | Lookahead | Range | Intensità | Note |
|---|---|---|---|---|---|---|
| Strong S Gentle | Precision Sibilance | Balanced | 5 ms | 5 dB | Gentle | sibilanti -2.5 dB |
| Strong S Balanced | Precision Sibilance | Balanced | 5 ms | 8 dB | Moderate | sibilanti -3.2 dB |
| Strong S Firm | Precision Sibilance | Balanced | 5 ms | 12 dB | Moderate | sibilanti -3.9 dB |
| Strong S Pinpoint S | Precision Sibilance | Balanced | 5 ms | 8 dB | Gentle | sibilanti -2.4 dB |

Limiti: Does little for /sh/. Calibrated and verified by measurement on synthetic material, not by listening.

## Strong SH

Sorgente: A voice with heavy /sh/ and /ch/ sounds

| Preset | Modo | Performance | Lookahead | Range | Intensità | Note |
|---|---|---|---|---|---|---|
| Strong SH Gentle | Precision Sibilance | Balanced | 5 ms | 5 dB | Gentle | sibilanti -2.5 dB |
| Strong SH Balanced | Precision Sibilance | Balanced | 5 ms | 8 dB | Moderate | sibilanti -2.9 dB |
| Strong SH Firm | Precision Sibilance | Balanced | 5 ms | 12 dB | Moderate | sibilanti -3.6 dB |
| Strong SH Pinpoint SH | Precision Sibilance | Balanced | 5 ms | 8 dB | Gentle | sibilanti -2.3 dB |

Limiti: Does little for high /s/. Calibrated and verified by measurement on synthetic material, not by listening.

## Sibilant Singing

Sorgente: A sung vocal with prominent sibilants

| Preset | Modo | Performance | Lookahead | Range | Intensità | Note |
|---|---|---|---|---|---|---|
| Sibilant Singing Gentle | Singing | Balanced | 5 ms | 5 dB | Moderate | sibilanti -2.5 dB |
| Sibilant Singing Balanced | Singing | Balanced | 5 ms | 8 dB | Moderate | sibilanti -4.5 dB |
| Sibilant Singing Firm | Singing | Balanced | 5 ms | 12 dB | Strong | sibilanti -5.8 dB |
| Sibilant Singing Vibrato Safe | Singing | Balanced | 5 ms | 8 dB | Strong | sibilanti -4.5 dB |

Limiti: Spoken passages are treated more gently than by the speech categories. Calibrated and verified by measurement on synthetic material, not by listening.

## Pop Vocal

Sorgente: A modern pop lead vocal (bright, compressed)

| Preset | Modo | Performance | Lookahead | Range | Intensità | Note |
|---|---|---|---|---|---|---|
| Pop Vocal Gentle | Intelligent Hybrid | Balanced | 5 ms | 5 dB | Moderate | sibilanti -2.5 dB |
| Pop Vocal Balanced | Intelligent Hybrid | Balanced | 5 ms | 8 dB | Moderate | sibilanti -4.5 dB |
| Pop Vocal Firm | Intelligent Hybrid | Balanced | 5 ms | 12 dB | Strong | sibilanti -7.0 dB |
| Pop Vocal Modern Tight | Intelligent Hybrid | Balanced | 5 ms | 12 dB | Strong | sibilanti -6.5 dB |

Limiti: Aggressive versions trade a little air for control. Calibrated and verified by measurement on synthetic material, not by listening.

## Rock Vocal

Sorgente: A rock lead vocal with some drive

| Preset | Modo | Performance | Lookahead | Range | Intensità | Note |
|---|---|---|---|---|---|---|
| Rock Vocal Gentle | Natural Vocal | Balanced | 5 ms | 5 dB | Gentle | sibilanti -2.5 dB |
| Rock Vocal Balanced | Natural Vocal | Balanced | 5 ms | 8 dB | Moderate | sibilanti -4.5 dB |
| Rock Vocal Firm | Natural Vocal | Balanced | 5 ms | 12 dB | Strong | sibilanti -7.0 dB |
| Rock Vocal Grit Keeper | Natural Vocal | Balanced | 5 ms | 8 dB | Moderate | sibilanti -4.5 dB |

Limiti: Very distorted vocals belong in Saturated Vocals. Calibrated and verified by measurement on synthetic material, not by listening.

## Metal Vocal

Sorgente: Harsh, distorted metal vocals

| Preset | Modo | Performance | Lookahead | Range | Intensità | Note |
|---|---|---|---|---|---|---|
| Metal Vocal Gentle | Wide Control | Balanced | 5 ms | 5 dB | Moderate | sibilanti -2.5 dB |
| Metal Vocal Balanced | Wide Control | Balanced | 5 ms | 8 dB | Strong | sibilanti -4.5 dB |
| Metal Vocal Firm | Wide Control | Balanced | 5 ms | 12 dB | Strong | sibilanti -6.3 dB |
| Metal Vocal Harsh Screams | Wide Control | Balanced | 5 ms | 14 dB | Strong | sibilanti -6.9 dB |

Limiti: Noisy screams blur the line between sibilance and distortion; expect some top-end loss. Calibrated and verified by measurement on synthetic material, not by listening.

## Rap Vocal

Sorgente: A fast, dense rap vocal

| Preset | Modo | Performance | Lookahead | Range | Intensità | Note |
|---|---|---|---|---|---|---|
| Rap Vocal Gentle | Broadcast | Balanced | 5 ms | 5 dB | Moderate | sibilanti -2.5 dB |
| Rap Vocal Balanced | Broadcast | Balanced | 5 ms | 8 dB | Moderate | sibilanti -4.5 dB |
| Rap Vocal Firm | Broadcast | Balanced | 5 ms | 12 dB | Strong | sibilanti -6.2 dB |
| Rap Vocal Fast Delivery | Broadcast | Balanced | 5 ms | 8 dB | Strong | sibilanti -5.0 dB |

Limiti: Very slow, melodic rap may prefer the R&B presets. Calibrated and verified by measurement on synthetic material, not by listening.

## Hip-Hop Vocal

Sorgente: A hip-hop vocal with ordinary sibilance

| Preset | Modo | Performance | Lookahead | Range | Intensità | Note |
|---|---|---|---|---|---|---|
| Hip-Hop Vocal Gentle | Natural Vocal | Balanced | 5 ms | 5 dB | Moderate | sibilanti -2.5 dB |
| Hip-Hop Vocal Balanced | Natural Vocal | Balanced | 5 ms | 8 dB | Strong | sibilanti -4.5 dB |
| Hip-Hop Vocal Firm | Natural Vocal | Balanced | 5 ms | 12 dB | Strong | sibilanti -7.0 dB |
| Hip-Hop Vocal Punch Keeper | Natural Vocal | Balanced | 5 ms | 8 dB | Moderate | sibilanti -4.0 dB |

Limiti: Harsh, bright vocals need the Rap or Aggressive presets. Calibrated and verified by measurement on synthetic material, not by listening.

## R&B Vocal

Sorgente: A smooth R&B vocal with runs and breathy phrases

| Preset | Modo | Performance | Lookahead | Range | Intensità | Note |
|---|---|---|---|---|---|---|
| R&B Vocal Gentle | Singing | Balanced | 5 ms | 5 dB | Gentle | sibilanti -2.5 dB |
| R&B Vocal Balanced | Singing | Balanced | 5 ms | 8 dB | Moderate | sibilanti -4.3 dB |
| R&B Vocal Firm | Singing | Balanced | 5 ms | 12 dB | Strong | sibilanti -5.9 dB |
| R&B Vocal Silky Runs | Singing | Balanced | 5 ms | 8 dB | Moderate | sibilanti -4.0 dB |

Limiti: Breathy, whispered lines are treated very lightly. Calibrated and verified by measurement on synthetic material, not by listening.

## EDM Vocal

Sorgente: A bright, heavily compressed EDM topline

| Preset | Modo | Performance | Lookahead | Range | Intensità | Note |
|---|---|---|---|---|---|---|
| EDM Vocal Gentle | Intelligent Hybrid | Balanced | 5 ms | 5 dB | Moderate | sibilanti -2.5 dB |
| EDM Vocal Balanced | Intelligent Hybrid | Balanced | 5 ms | 8 dB | Strong | sibilanti -4.5 dB |
| EDM Vocal Firm | Intelligent Hybrid | Balanced | 5 ms | 12 dB | Strong | sibilanti -6.6 dB |
| EDM Vocal Loud And Bright | Intelligent Hybrid | Balanced | 5 ms | 14 dB | Strong | sibilanti -6.4 dB |

Limiti: Very deep settings can dull the air band. Calibrated and verified by measurement on synthetic material, not by listening.

## Acoustic Vocal

Sorgente: A natural acoustic vocal

| Preset | Modo | Performance | Lookahead | Range | Intensità | Note |
|---|---|---|---|---|---|---|
| Acoustic Vocal Gentle | Natural Vocal | Balanced | 5 ms | 5 dB | Gentle | sibilanti -2.5 dB |
| Acoustic Vocal Balanced | Natural Vocal | Balanced | 5 ms | 8 dB | Moderate | sibilanti -3.9 dB |
| Acoustic Vocal Firm | Natural Vocal | Balanced | 5 ms | 12 dB | Strong | sibilanti -5.9 dB |
| Acoustic Vocal Organic | Natural Vocal | Balanced | 5 ms | 8 dB | Moderate | sibilanti -3.0 dB |

Limiti: Loud, harsh voices need more. Calibrated and verified by measurement on synthetic material, not by listening.

## Intimate Vocal

Sorgente: A close, soft, intimate vocal

| Preset | Modo | Performance | Lookahead | Range | Intensità | Note |
|---|---|---|---|---|---|---|
| Intimate Vocal Gentle | Natural Vocal | Balanced | 5 ms | 5 dB | Gentle | sibilanti -2.5 dB |
| Intimate Vocal Balanced | Natural Vocal | Balanced | 5 ms | 8 dB | Strong | sibilanti -4.5 dB |
| Intimate Vocal Firm | Natural Vocal | Balanced | 5 ms | 12 dB | Strong | sibilanti -6.7 dB |
| Intimate Vocal Close Mic | Natural Vocal | Balanced | 5 ms | 8 dB | Moderate | sibilanti -4.0 dB |

Limiti: Loud deliveries are better served by Natural presets. Calibrated and verified by measurement on synthetic material, not by listening.

## Whisper Vocal

Sorgente: Whispered vocals (no voicing, much breath)

| Preset | Modo | Performance | Lookahead | Range | Intensità | Note |
|---|---|---|---|---|---|---|
| Whisper Vocal Gentle | Natural Vocal | Balanced | 5 ms | 5 dB | Gentle | sibilanti -2.5 dB |
| Whisper Vocal Balanced | Natural Vocal | Balanced | 5 ms | 8 dB | Moderate | sibilanti -4.5 dB |
| Whisper Vocal Firm | Natural Vocal | Balanced | 5 ms | 12 dB | Strong | sibilanti -6.1 dB |
| Whisper Vocal Breath Aware | Natural Vocal | Balanced | 5 ms | 8 dB | Moderate | sibilanti -2.5 dB |

Limiti: Whispered speech lacks the voicing cue: detection is less certain, so these presets stay gentle. Calibrated and verified by measurement on synthetic material, not by listening.

## Spoken Word

Sorgente: Spoken word performance

| Preset | Modo | Performance | Lookahead | Range | Intensità | Note |
|---|---|---|---|---|---|---|
| Spoken Word Gentle | Broadcast | Balanced | 5 ms | 5 dB | Gentle | sibilanti -2.5 dB |
| Spoken Word Balanced | Broadcast | Balanced | 5 ms | 8 dB | Moderate | sibilanti -4.5 dB |
| Spoken Word Firm | Broadcast | Balanced | 5 ms | 12 dB | Strong | sibilanti -6.6 dB |
| Spoken Word Clarity First | Broadcast | Balanced | 5 ms | 8 dB | Moderate | sibilanti -3.5 dB |

Limiti: Music beds behind the voice are not considered. Calibrated and verified by measurement on synthetic material, not by listening.

## Podcast

Sorgente: Podcast speech recorded on common microphones

| Preset | Modo | Performance | Lookahead | Range | Intensità | Note |
|---|---|---|---|---|---|---|
| Podcast Gentle | Broadcast | Balanced | 5 ms | 5 dB | Moderate | sibilanti -2.5 dB |
| Podcast Balanced | Broadcast | Balanced | 5 ms | 8 dB | Moderate | sibilanti -4.5 dB |
| Podcast Firm | Broadcast | Balanced | 5 ms | 12 dB | Strong | sibilanti -7.0 dB |
| Podcast Live Zero Latency | Broadcast | Zero Latency | Off | 8 dB | Moderate | sibilanti -4.0 dB |

Limiti: Zero-latency variants cannot see an onset coming, so the first milliseconds of an S pass. Calibrated and verified by measurement on synthetic material, not by listening.

## Broadcast

Sorgente: Broadcast speech through a compressed chain

| Preset | Modo | Performance | Lookahead | Range | Intensità | Note |
|---|---|---|---|---|---|---|
| Broadcast Gentle | Broadcast | Low Latency | 2 ms | 5 dB | Gentle | sibilanti -2.5 dB |
| Broadcast Balanced | Broadcast | Low Latency | 2 ms | 8 dB | Moderate | sibilanti -4.5 dB |
| Broadcast Firm | Broadcast | Low Latency | 2 ms | 12 dB | Strong | sibilanti -5.5 dB |
| Broadcast On Air | Broadcast | Zero Latency | Off | 8 dB | Moderate | sibilanti -4.4 dB |

Limiti: Long reverberant rooms are not addressed. Calibrated and verified by measurement on synthetic material, not by listening.

## Voiceover

Sorgente: Voiceover recorded close on a condenser

| Preset | Modo | Performance | Lookahead | Range | Intensità | Note |
|---|---|---|---|---|---|---|
| Voiceover Gentle | Broadcast | Balanced | 5 ms | 5 dB | Moderate | sibilanti -2.5 dB |
| Voiceover Balanced | Broadcast | Balanced | 5 ms | 8 dB | Moderate | sibilanti -3.4 dB |
| Voiceover Firm | Broadcast | Balanced | 5 ms | 12 dB | Moderate | sibilanti -4.4 dB |
| Voiceover Commercial Polish | Broadcast | Balanced | 5 ms | 10 dB | Moderate | sibilanti -4.1 dB |

Limiti: Very soft reads may need a lower threshold. Calibrated and verified by measurement on synthetic material, not by listening.

## Audiobook

Sorgente: Long-form narration

| Preset | Modo | Performance | Lookahead | Range | Intensità | Note |
|---|---|---|---|---|---|---|
| Audiobook Gentle | Broadcast | Balanced | 5 ms | 5 dB | Gentle | sibilanti -2.5 dB |
| Audiobook Balanced | Broadcast | Balanced | 5 ms | 8 dB | Moderate | sibilanti -4.3 dB |
| Audiobook Firm | Broadcast | Balanced | 5 ms | 12 dB | Strong | sibilanti -5.5 dB |
| Audiobook Long Session Consistency | Broadcast | Balanced | 5 ms | 8 dB | Moderate | sibilanti -3.5 dB |

Limiti: Character voices with unusual timbre may need adjusting. Calibrated and verified by measurement on synthetic material, not by listening.

## Streaming

Sorgente: Live streaming speech with background noise

| Preset | Modo | Performance | Lookahead | Range | Intensità | Note |
|---|---|---|---|---|---|---|
| Streaming Gentle | Broadcast | Zero Latency | Off | 5 dB | Moderate | sibilanti -2.5 dB |
| Streaming Balanced | Broadcast | Zero Latency | Off | 8 dB | Moderate | sibilanti -4.5 dB |
| Streaming Firm | Broadcast | Zero Latency | Off | 12 dB | Strong | sibilanti -6.0 dB |
| Streaming Game Stream Safe | Broadcast | Zero Latency | Off | 8 dB | Moderate | sibilanti -4.0 dB |

Limiti: The zero-latency engine misses the very start of each S. Calibrated and verified by measurement on synthetic material, not by listening.

## Female High Register

Sorgente: A female voice singing in a high register

| Preset | Modo | Performance | Lookahead | Range | Intensità | Note |
|---|---|---|---|---|---|---|
| Female High Register Gentle | Singing | Balanced | 5 ms | 5 dB | Gentle | sibilanti -2.5 dB |
| Female High Register Balanced | Singing | Balanced | 5 ms | 8 dB | Strong | sibilanti -4.5 dB |
| Female High Register Firm | Singing | Balanced | 5 ms | 12 dB | Strong | sibilanti -7.0 dB |
| Female High Register Head Voice Safe | Singing | Balanced | 5 ms | 8 dB | Moderate | sibilanti -4.0 dB |

Limiti: Low passages are treated as standard singing. Calibrated and verified by measurement on synthetic material, not by listening.

## Male High Register

Sorgente: A male voice singing high (belting, tenor range)

| Preset | Modo | Performance | Lookahead | Range | Intensità | Note |
|---|---|---|---|---|---|---|
| Male High Register Gentle | Singing | Balanced | 5 ms | 5 dB | Gentle | sibilanti -2.5 dB |
| Male High Register Balanced | Singing | Balanced | 5 ms | 8 dB | Strong | sibilanti -4.5 dB |
| Male High Register Firm | Singing | Balanced | 5 ms | 12 dB | Strong | sibilanti -7.0 dB |
| Male High Register Belt Safe | Singing | Balanced | 5 ms | 8 dB | Moderate | sibilanti -4.0 dB |

Limiti: Dark low singing is under-treated. Calibrated and verified by measurement on synthetic material, not by listening.

## Low Register

Sorgente: A deep, low-register voice

| Preset | Modo | Performance | Lookahead | Range | Intensità | Note |
|---|---|---|---|---|---|---|
| Low Register Gentle | Natural Vocal | Balanced | 5 ms | 5 dB | Gentle | sibilanti -2.4 dB |
| Low Register Balanced | Natural Vocal | Balanced | 5 ms | 8 dB | Moderate | sibilanti -3.5 dB |
| Low Register Firm | Natural Vocal | Balanced | 5 ms | 12 dB | Strong | sibilanti -4.8 dB |
| Low Register Deep Voice | Natural Vocal | Balanced | 5 ms | 8 dB | Moderate | sibilanti -3.5 dB |

Limiti: Bright voices are under-treated. Calibrated and verified by measurement on synthetic material, not by listening.

## Falsetto

Sorgente: Falsetto singing (breathy, harmonically sparse)

| Preset | Modo | Performance | Lookahead | Range | Intensità | Note |
|---|---|---|---|---|---|---|
| Falsetto Gentle | Singing | Balanced | 5 ms | 5 dB | Moderate | sibilanti -2.5 dB |
| Falsetto Balanced | Singing | Balanced | 5 ms | 8 dB | Strong | sibilanti -4.5 dB |
| Falsetto Firm | Singing | Balanced | 5 ms | 12 dB | Strong | sibilanti -6.8 dB |
| Falsetto Airy Falsetto | Singing | Balanced | 5 ms | 8 dB | Moderate | sibilanti -3.0 dB |

Limiti: Breath noise can be mistaken for sibilance at low Selectivity. Calibrated and verified by measurement on synthetic material, not by listening.

## Backing Vocals

Sorgente: Backing vocals that should sit behind the lead

| Preset | Modo | Performance | Lookahead | Range | Intensità | Note |
|---|---|---|---|---|---|---|
| Backing Vocals Gentle | Wide Control | Balanced | 5 ms | 5 dB | Gentle | sibilanti -2.5 dB |
| Backing Vocals Balanced | Wide Control | Balanced | 5 ms | 8 dB | Strong | sibilanti -4.5 dB |
| Backing Vocals Firm | Wide Control | Balanced | 5 ms | 12 dB | Strong | sibilanti -7.0 dB |
| Backing Vocals Tuck Them In | Wide Control | Balanced | 5 ms | 12 dB | Strong | sibilanti -7.0 dB |

Limiti: Too much on a lead vocal. Calibrated and verified by measurement on synthetic material, not by listening.

## Choir

Sorgente: Choirs and ensembles (sibilants smeared in time)

| Preset | Modo | Performance | Lookahead | Range | Intensità | Note |
|---|---|---|---|---|---|---|
| Choir Gentle | Wide Control | Balanced | 5 ms | 5 dB | Moderate | sibilanti -2.5 dB |
| Choir Balanced | Wide Control | Balanced | 5 ms | 8 dB | Moderate | sibilanti -4.5 dB |
| Choir Firm | Wide Control | Balanced | 5 ms | 12 dB | Strong | sibilanti -6.7 dB |
| Choir Ensemble Smooth | Wide Control | Balanced | 5 ms | 8 dB | Strong | sibilanti -4.9 dB |

Limiti: Single voices are better served by the vocal categories. Calibrated and verified by measurement on synthetic material, not by listening.

## Doubled Vocals

Sorgente: Double-tracked vocals panned left and right

| Preset | Modo | Performance | Lookahead | Range | Intensità | Note |
|---|---|---|---|---|---|---|
| Doubled Vocals Gentle | Intelligent Hybrid | Balanced | 5 ms | 5 dB | Gentle | sibilanti -2.5 dB |
| Doubled Vocals Balanced | Intelligent Hybrid | Balanced | 5 ms | 8 dB | Strong | sibilanti -4.5 dB |
| Doubled Vocals Firm | Intelligent Hybrid | Balanced | 5 ms | 12 dB | Strong | sibilanti -6.9 dB |
| Doubled Vocals Double Lock | Intelligent Hybrid | Balanced | 5 ms | 8 dB | Strong | sibilanti -5.2 dB |

Limiti: On a mono lead the stereo options do nothing. Calibrated and verified by measurement on synthetic material, not by listening.

## Layered Vocals

Sorgente: Stacked vocal layers

| Preset | Modo | Performance | Lookahead | Range | Intensità | Note |
|---|---|---|---|---|---|---|
| Layered Vocals Gentle | Wide Control | Balanced | 5 ms | 5 dB | Gentle | sibilanti -2.0 dB |
| Layered Vocals Balanced | Wide Control | Balanced | 5 ms | 8 dB | Moderate | sibilanti -3.4 dB |
| Layered Vocals Firm | Wide Control | Balanced | 5 ms | 12 dB | Strong | sibilanti -5.1 dB |
| Layered Vocals Stack Control | Wide Control | Balanced | 5 ms | 12 dB | Strong | sibilanti -4.9 dB |

Limiti: A single lead does not need this much. Calibrated and verified by measurement on synthetic material, not by listening.

## Compressed Vocals

Sorgente: Vocals after heavy compression (sibilance brought up)

| Preset | Modo | Performance | Lookahead | Range | Intensità | Note |
|---|---|---|---|---|---|---|
| Compressed Vocals Gentle | Intelligent Hybrid | Balanced | 5 ms | 5 dB | Moderate | sibilanti -2.5 dB |
| Compressed Vocals Balanced | Intelligent Hybrid | Balanced | 5 ms | 8 dB | Strong | sibilanti -4.5 dB |
| Compressed Vocals Firm | Intelligent Hybrid | Balanced | 5 ms | 12 dB | Strong | sibilanti -6.1 dB |
| Compressed Vocals Post-Compressor | Intelligent Hybrid | Balanced | 5 ms | 12 dB | Strong | sibilanti -6.2 dB |

Limiti: It does not undo the compressor; place it after the compressor. Calibrated and verified by measurement on synthetic material, not by listening.

## Saturated Vocals

Sorgente: Saturated or distorted vocals

| Preset | Modo | Performance | Lookahead | Range | Intensità | Note |
|---|---|---|---|---|---|---|
| Saturated Vocals Gentle | Wide Control | Balanced | 5 ms | 5 dB | Gentle | sibilanti -2.5 dB |
| Saturated Vocals Balanced | Wide Control | Balanced | 5 ms | 8 dB | Strong | sibilanti -4.5 dB |
| Saturated Vocals Firm | Wide Control | Balanced | 5 ms | 12 dB | Strong | sibilanti -7.0 dB |
| Saturated Vocals Drive Tamer | Wide Control | Balanced | 5 ms | 12 dB | Strong | sibilanti -6.0 dB |

Limiti: Saturation adds noise to every sound: expect some top-end loss. Calibrated and verified by measurement on synthetic material, not by listening.

## Bright Condenser Recordings

Sorgente: Recordings on bright condenser microphones

| Preset | Modo | Performance | Lookahead | Range | Intensità | Note |
|---|---|---|---|---|---|---|
| Bright Condenser Recordings Gentle | Intelligent Hybrid | Balanced | 5 ms | 5 dB | Moderate | sibilanti -2.5 dB |
| Bright Condenser Recordings Balanced | Intelligent Hybrid | Balanced | 5 ms | 8 dB | Strong | sibilanti -4.5 dB |
| Bright Condenser Recordings Firm | Intelligent Hybrid | Balanced | 5 ms | 12 dB | Strong | sibilanti -6.3 dB |
| Bright Condenser Recordings Large Diaphragm | Intelligent Hybrid | Balanced | 5 ms | 8 dB | Strong | sibilanti -4.8 dB |

Limiti: Dark microphones are under-treated. Calibrated and verified by measurement on synthetic material, not by listening.

## Dynamic Microphone Recordings

Sorgente: Recordings on dynamic microphones (top end rolled off)

| Preset | Modo | Performance | Lookahead | Range | Intensità | Note |
|---|---|---|---|---|---|---|
| Dynamic Microphone Recordings Gentle | Natural Vocal | Balanced | 5 ms | 5 dB | Moderate | sibilanti -2.5 dB |
| Dynamic Microphone Recordings Balanced | Natural Vocal | Balanced | 5 ms | 8 dB | Strong | sibilanti -4.5 dB |
| Dynamic Microphone Recordings Firm | Natural Vocal | Balanced | 5 ms | 12 dB | Strong | sibilanti -7.0 dB |
| Dynamic Microphone Recordings Broadcast Dynamic | Natural Vocal | Balanced | 5 ms | 8 dB | Moderate | sibilanti -3.5 dB |

Limiti: Condenser recordings need more. Calibrated and verified by measurement on synthetic material, not by listening.

## Harsh Recordings

Sorgente: Harsh-sounding recordings with piercing sibilance

| Preset | Modo | Performance | Lookahead | Range | Intensità | Note |
|---|---|---|---|---|---|---|
| Harsh Recordings Gentle | Aggressive Repair | Balanced | 5 ms | 5 dB | Moderate | sibilanti -2.5 dB |
| Harsh Recordings Balanced | Aggressive Repair | Balanced | 5 ms | 8 dB | Strong | sibilanti -4.5 dB |
| Harsh Recordings Firm | Aggressive Repair | Balanced | 5 ms | 12 dB | Strong | sibilanti -7.0 dB |
| Harsh Recordings Harsh Room | Aggressive Repair | Balanced | 5 ms | 16 dB | Very strong | sibilanti -9.0 dB |

Limiti: The deepest settings can lisp; listen to the Preserved signal. Calibrated and verified by measurement on synthetic material, not by listening.

## Vintage Recordings

Sorgente: Band-limited vintage or archive recordings

| Preset | Modo | Performance | Lookahead | Range | Intensità | Note |
|---|---|---|---|---|---|---|
| Vintage Recordings Gentle | Natural Vocal | Balanced | 5 ms | 5 dB | Gentle | sibilanti -2.5 dB |
| Vintage Recordings Balanced | Natural Vocal | Balanced | 5 ms | 8 dB | Moderate | sibilanti -4.5 dB |
| Vintage Recordings Firm | Natural Vocal | Balanced | 5 ms | 12 dB | Strong | sibilanti -7.0 dB |
| Vintage Recordings Archive | Natural Vocal | Balanced | 5 ms | 8 dB | Moderate | sibilanti -3.5 dB |

Limiti: Tape hiss above the voice is not reduced by a de-esser. Calibrated and verified by measurement on synthetic material, not by listening.

## Repair

Sorgente: Recordings with problematic sibilance

| Preset | Modo | Performance | Lookahead | Range | Intensità | Note |
|---|---|---|---|---|---|---|
| Repair Gentle | Aggressive Repair | Balanced | 5 ms | 5 dB | Moderate | sibilanti -2.5 dB |
| Repair Balanced | Aggressive Repair | Balanced | 5 ms | 8 dB | Moderate | sibilanti -4.5 dB |
| Repair Firm | Aggressive Repair | Balanced | 5 ms | 12 dB | Strong | sibilanti -7.0 dB |
| Repair Problem Spot | Aggressive Repair | Balanced | 5 ms | 14 dB | Strong | sibilanti -8.0 dB |

Limiti: Repair settings are too strong for normal material. Calibrated and verified by measurement on synthetic material, not by listening.

## Extreme Repair

Sorgente: Severely damaged sibilance (piercing, clipped, over-compressed)

| Preset | Modo | Performance | Lookahead | Range | Intensità | Note |
|---|---|---|---|---|---|---|
| Extreme Repair Gentle | Aggressive Repair | High Quality | 10 ms | 5 dB | Gentle | sibilanti -2.5 dB |
| Extreme Repair Balanced | Aggressive Repair | High Quality | 10 ms | 8 dB | Strong | sibilanti -4.5 dB |
| Extreme Repair Firm | Aggressive Repair | High Quality | 10 ms | 12 dB | Strong | sibilanti -7.0 dB |
| Extreme Repair Last Resort | Aggressive Repair | High Quality | 10 ms | 20 dB | Very strong | sibilanti -11.7 dB |

Limiti: Very strong reduction; expect audible changes, check consonants. Calibrated and verified by measurement on synthetic material, not by listening.

## Mix Bus

Sorgente: A full mix or vocal bus (cymbals and other high content present)

| Preset | Modo | Performance | Lookahead | Range | Intensità | Note |
|---|---|---|---|---|---|---|
| Mix Bus Gentle | Split-Band | Balanced | 5 ms | 5 dB | Gentle | sibilanti -2.5 dB |
| Mix Bus Balanced | Split-Band | Balanced | 5 ms | 8 dB | Moderate | sibilanti -4.5 dB |
| Mix Bus Firm | Split-Band | Balanced | 5 ms | 12 dB | Strong | sibilanti -7.0 dB |
| Mix Bus Master Gentle | Split-Band | Balanced | 5 ms | 4 dB | Gentle | sibilanti -2.0 dB |

Limiti: Cymbals and hi-hats can trigger it; keep it gentle. Calibrated and verified by measurement on synthetic material, not by listening.

## Dialogue

Sorgente: Film and TV dialogue

| Preset | Modo | Performance | Lookahead | Range | Intensità | Note |
|---|---|---|---|---|---|---|
| Dialogue Gentle | Broadcast | Balanced | 5 ms | 5 dB | Gentle | sibilanti -2.5 dB |
| Dialogue Balanced | Broadcast | Balanced | 5 ms | 8 dB | Moderate | sibilanti -4.3 dB |
| Dialogue Firm | Broadcast | Balanced | 5 ms | 12 dB | Strong | sibilanti -5.3 dB |
| Dialogue Production Dialogue | Broadcast | Balanced | 5 ms | 8 dB | Strong | sibilanti -4.7 dB |

Limiti: Lavalier rustle is not addressed. Calibrated and verified by measurement on synthetic material, not by listening.

## Film Voice

Sorgente: Voice for film post-production

| Preset | Modo | Performance | Lookahead | Range | Intensità | Note |
|---|---|---|---|---|---|---|
| Film Voice Gentle | Natural Vocal | High Quality | 10 ms | 5 dB | Moderate | sibilanti -2.5 dB |
| Film Voice Balanced | Natural Vocal | High Quality | 10 ms | 8 dB | Strong | sibilanti -4.5 dB |
| Film Voice Firm | Natural Vocal | High Quality | 10 ms | 12 dB | Strong | sibilanti -6.6 dB |
| Film Voice Linear Phase Post | Natural Vocal | High Quality | 10 ms | 8 dB | Strong | sibilanti -4.5 dB |

Limiti: The High Quality engine adds latency. Calibrated and verified by measurement on synthetic material, not by listening.

## Creative

Sorgente: Creative processing of vocals

| Preset | Modo | Performance | Lookahead | Range | Intensità | Note |
|---|---|---|---|---|---|---|
| Creative Gentle | Creative | Balanced | 5 ms | 5 dB | Gentle | sibilanti -2.5 dB |
| Creative Balanced | Creative | Balanced | 5 ms | 8 dB | Moderate | sibilanti -3.9 dB |
| Creative Firm | Creative | Balanced | 5 ms | 12 dB | Strong | sibilanti -4.7 dB |
| Creative Lisp Effect | Creative | Balanced | 5 ms | 30 dB | Very strong | sibilanti -13.0 dB |

Limiti: These settings deliberately damage sibilants. Calibrated and verified by measurement on synthetic material, not by listening.

## Experimental

Sorgente: Experimental processing

| Preset | Modo | Performance | Lookahead | Range | Intensità | Note |
|---|---|---|---|---|---|---|
| Experimental Gentle | Creative | Balanced | 5 ms | 5 dB | Gentle | sibilanti -1.6 dB |
| Experimental Balanced | Creative | Balanced | 5 ms | 8 dB | Gentle | sibilanti -1.8 dB |
| Experimental Firm | Creative | Balanced | 5 ms | 12 dB | Gentle | sibilanti -2.1 dB |
| Experimental Side Sibilance Only | Creative | Balanced | 5 ms | 24 dB | Gentle | sibilanti -2.2 dB |

Limiti: Results depend strongly on the material. Calibrated and verified by measurement on synthetic material, not by listening.

