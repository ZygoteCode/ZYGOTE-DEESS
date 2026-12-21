# Preset S Leveler e De-Whistle

12 preset (201–212), generati e misurati da `Presets/Authoring/leveler_presets.py`. Si aggiungono ai 200 di [`preset_library.md`](preset_library.md), rimasti identici (entrambi gli stadi spenti). Non c'è una soglia da tarare: il livello voluto è l'impostazione stessa, uguale per ogni voce.

Misure su 364 sibilanti di 6 voci reali mai usate per addestrare il rilevatore né per progettare i due stadi (F03, M03, F06, M06, F09, M09), come registrate; livelli sopra 2 kHz rispetto alle vocali vicine. *Dentro una voce*: distanza tra il 10° e il 90° percentile. **Nessun preset è stato verificato all'ascolto.**

| # | Preset | S Level | Evenness | Lift | De-Whistle | Motore | Dentro una voce (dB) | Mediane delle voci (dB) | S che fischiano | S | /f th/ | /t/ | vocali |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 201 | S Leveler Natural | -11 dB | 65 % | 2 dB | — | Natural Vocal, Balanced, 10 ms | 10.5 → 7.0 | -12.6 … -10.4 | 41 % → 41 % | -2.7 | -0.11 | -0.21 | -0.07 |
| 202 | S Leveler Even | -12 dB | 100 % | 3 dB | — | Natural Vocal, Balanced, 10 ms | 10.5 → 5.6 | -13.4 … -11.6 | 41 % → 40 % | -3.5 | -0.14 | -0.26 | -0.08 |
| 203 | S Leveler Soft | -15 dB | 100 % | 2 dB | — | Natural Vocal, Balanced, 10 ms | 10.5 → 5.6 | -15.3 … -14.2 | 41 % → 39 % | -5.7 | -0.18 | -0.41 | -0.12 |
| 204 | S Leveler Present | -7 dB | 100 % | 6 dB | — | Natural Vocal, Balanced, 10 ms | 10.5 → 6.7 | -10.0 … -7.2 | 41 % → 40 % | +0.3 | -0.03 | +0.00 | +0.01 |
| 205 | S Leveler and De-Whistle | -12 dB | 100 % | 3 dB | 100 % | Natural Vocal, Balanced, 10 ms | 10.5 → 5.7 | -13.6 … -11.6 | 41 % → 15 % | -3.9 | -0.10 | -0.29 | -0.07 |
| 206 | S Leveler Podcast | -13 dB | 100 % | 4 dB | 100 % | Broadcast, Balanced, 10 ms | 10.5 → 5.2 | -14.3 … -12.5 | 41 % → 15 % | -4.5 | -0.11 | -0.35 | -0.08 |
| 207 | S Leveler Lead Vocal | -12 dB | 80 % | 2 dB | 60 % | Singing, Balanced, 10 ms | 10.5 → 6.3 | -13.3 … -11.3 | 41 % → 18 % | -3.8 | -0.12 | -0.27 | -0.08 |
| 208 | S Leveler Live | -12 dB | 100 % | 2 dB | — | Natural Vocal, Zero Latency, Off | 10.5 → 6.2 | -13.0 … -10.4 | 41 % → 41 % | -3.0 | -0.14 | -0.14 | -0.08 |
| 209 | De-Whistle Only | — | — | — | 100 % | Natural Vocal, Balanced, 10 ms | 10.5 → 10.0 | -13.0 … -5.1 | 41 % → 15 % | -1.4 | -0.01 | -0.11 | -0.01 |
| 210 | De-Whistle and De-Ess | — | — | — | 100 % | Natural Vocal, Balanced, 10 ms | 10.5 → 7.8 | -14.6 … -8.2 | 41 % → 13 % | -3.8 | -0.16 | -0.26 | -0.10 |
| 211 | De-Whistle Gentle | — | — | — | 50 % | Natural Vocal, Balanced, 10 ms | 10.5 → 10.0 | -12.9 … -5.0 | 41 % → 20 % | -1.0 | -0.01 | -0.07 | -0.00 |
| 212 | De-Whistle Live | — | — | — | 100 % | Natural Vocal, Zero Latency, Off | 10.5 → 9.9 | -12.8 … -5.0 | 41 % → 30 % | -0.7 | -0.02 | -0.03 | -0.01 |

## Per chi sono e limiti

- **S Leveler Natural** — Any voice, spoken or sung, that has to keep its own way of speaking. The loudest S stay a little louder than the others, on purpose; S Leveler Even removes more of the difference.
- **S Leveler Even** — Any voice whose S jump out at random, or several voices that must match. Very soft S are raised by 3 dB at most, together with the noise under them.
- **S Leveler Soft** — Bright or heavily compressed voices, and voices that will be brightened later. Two or three dB lower than this and an S starts to sound like TH.
- **S Leveler Present** — Dark, distant or lisping voices whose S get lost. Raises the noise under the soft S by up to 6 dB; needs a clean recording.
- **S Leveler and De-Whistle** — Any voice; the place to start from on the EASY page. 10 ms of latency; for monitoring use S Leveler Live.
- **S Leveler Podcast** — Podcast and interview voices, one instance per speaker with the same setting. One instance on a mix of several speakers follows whoever speaks.
- **S Leveler Lead Vocal** — Sung lead vocal, before or after the compressor. The real singing available for the measurements contains vowels only, so the figures come from speech.
- **S Leveler Live** — Live voice and monitoring while recording. Without lookahead the first milliseconds of a loud S pass before the gain arrives.
- **De-Whistle Only** — A voice that whistles on S and needs no other de-essing. Whistles below 2.5 kHz or above 12 kHz are out of reach.
- **De-Whistle and De-Ess** — A voice whose S are both too loud and whistling. The threshold is the default one: a much softer or harsher voice needs its own, or the S Leveler.
- **De-Whistle Gentle** — A voice with a slight whistle that belongs to its character. A strong whistle stays audible.
- **De-Whistle Live** — Live voice and monitoring while recording. Without lookahead the first milliseconds of a whistle pass before the cut opens: about half as effective as De-Whistle Only.
