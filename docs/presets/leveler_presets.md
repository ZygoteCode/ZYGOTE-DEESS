# Preset S Leveler, De-Whistle e motori neurali

25 preset (201–225), generati e misurati da `Presets/Authoring/leveler_presets.py`. Si aggiungono ai 200 di [`preset_library.md`](preset_library.md), rimasti identici (entrambi gli stadi spenti, motore Classic). Non c'è una soglia da tarare: il livello voluto è l'impostazione stessa, uguale per ogni voce; quelli con i motori Neural e Studio e una soglia partono da un valore che va bene per quasi tutte.

Misure su 364 sibilanti di 6 voci reali mai usate per addestrare il rilevatore né per progettare i due stadi (F03, M03, F06, M06, F09, M09), come registrate; livelli sopra 2 kHz rispetto alle vocali vicine. *Dentro una voce*: distanza tra il 10° e il 90° percentile. **Nessun preset è stato verificato all'ascolto.**

| # | Preset | S Level | Evenness | Lift | De-Whistle | Motore | Dentro una voce (dB) | Mediane delle voci (dB) | S che fischiano | S | /f th/ | /t/ | vocali |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 201 | S Leveler Natural | -11 dB | 65 % | 2 dB | — | Natural Vocal, Balanced, 10 ms | 10.5 → 7.0 | -12.6 … -10.5 | 41 % → 41 % | -2.7 | -0.11 | -0.19 | -0.07 |
| 202 | S Leveler Even | -12 dB | 100 % | 3 dB | — | Natural Vocal, Balanced, 10 ms | 10.5 → 5.8 | -13.4 … -11.7 | 41 % → 40 % | -3.6 | -0.14 | -0.23 | -0.08 |
| 203 | S Leveler Soft | -15 dB | 100 % | 2 dB | — | Natural Vocal, Balanced, 10 ms | 10.5 → 5.6 | -15.3 … -14.2 | 41 % → 40 % | -5.7 | -0.18 | -0.37 | -0.12 |
| 204 | S Leveler Present | -7 dB | 100 % | 6 dB | — | Natural Vocal, Balanced, 10 ms | 10.5 → 6.8 | -9.7 … -7.2 | 41 % → 40 % | +0.3 | -0.03 | +0.01 | +0.01 |
| 205 | S Leveler and De-Whistle | -12 dB | 100 % | 3 dB | 100 % | Natural Vocal, Balanced, 10 ms | 10.5 → 5.7 | -13.6 … -11.7 | 41 % → 15 % | -3.9 | -0.10 | -0.27 | -0.07 |
| 206 | S Leveler Podcast | -13 dB | 100 % | 4 dB | 100 % | Broadcast, Balanced, 10 ms | 10.5 → 5.3 | -14.4 … -12.5 | 41 % → 14 % | -4.6 | -0.11 | -0.31 | -0.08 |
| 207 | S Leveler Lead Vocal | -12 dB | 80 % | 2 dB | 60 % | Singing, Balanced, 10 ms | 10.5 → 6.3 | -13.5 … -11.5 | 41 % → 18 % | -3.8 | -0.12 | -0.26 | -0.09 |
| 208 | S Leveler Live | -12 dB | 100 % | 2 dB | — | Natural Vocal, Zero Latency, Off | 10.5 → 6.2 | -12.9 … -10.5 | 41 % → 41 % | -3.0 | -0.14 | -0.11 | -0.07 |
| 209 | De-Whistle Only | — | — | — | 100 % | Natural Vocal, Balanced, 10 ms | 10.5 → 10.0 | -13.0 … -5.1 | 41 % → 15 % | -1.4 | -0.01 | -0.11 | -0.01 |
| 210 | De-Whistle and De-Ess | — | — | — | 100 % | Natural Vocal, Balanced, 10 ms | 10.5 → 7.6 | -14.7 … -8.5 | 41 % → 13 % | -4.1 | -0.05 | -0.23 | -0.03 |
| 211 | De-Whistle Gentle | — | — | — | 50 % | Natural Vocal, Balanced, 10 ms | 10.5 → 10.0 | -12.9 … -5.0 | 41 % → 20 % | -1.0 | -0.01 | -0.07 | -0.00 |
| 212 | De-Whistle Live | — | — | — | 100 % | Natural Vocal, Zero Latency, Off | 10.5 → 9.9 | -12.8 … -5.0 | 41 % → 30 % | -0.7 | -0.02 | -0.03 | -0.01 |
| 213 | S Leveler Post Production | -12 dB | 100 % | 3 dB | 100 % | Natural Vocal, Balanced, 10 ms | 10.5 → 5.8 | -13.4 … -11.7 | 41 % → 15 % | -3.7 | -0.10 | -0.19 | -0.05 |
| 214 | S Leveler Dialogue Post | -13 dB | 100 % | 3 dB | 100 % | Broadcast, Balanced, 10 ms | 10.5 → 5.4 | -14.1 … -12.5 | 41 % → 16 % | -4.3 | -0.11 | -0.22 | -0.06 |
| 215 | S Leveler Vocal Post | -12 dB | 85 % | 2 dB | 70 % | Singing, Balanced, 10 ms | 10.5 → 6.1 | -13.3 … -11.5 | 41 % → 17 % | -3.7 | -0.10 | -0.20 | -0.05 |
| 216 | Neural Vocal Gentle | — | — | — | — | Natural Vocal, Balanced, 5 ms | 10.5 → 8.0 | -12.9 … -7.5 | 41 % → 40 % | -1.9 | -0.01 | -0.00 | -0.01 |
| 217 | Neural Vocal Natural | — | — | — | — | Natural Vocal, Balanced, 5 ms | 10.5 → 7.5 | -14.1 … -8.9 | 41 % → 41 % | -3.4 | -0.01 | -0.00 | -0.02 |
| 218 | Neural Vocal Firm | — | — | — | — | Natural Vocal, Balanced, 5 ms | 10.5 → 7.5 | -16.9 … -10.5 | 41 % → 40 % | -5.6 | -0.01 | -0.01 | -0.03 |
| 219 | Neural Live | — | — | — | — | Natural Vocal, Zero Latency, Off | 10.5 → 7.8 | -13.9 … -8.6 | 41 % → 41 % | -3.2 | -0.02 | -0.00 | -0.02 |
| 220 | Neural Podcast | — | — | — | — | Broadcast, Balanced, 5 ms | 10.5 → 8.2 | -14.8 … -9.3 | 41 % → 40 % | -3.9 | -0.01 | -0.00 | -0.03 |
| 221 | Neural S Leveler | -12 dB | 100 % | 3 dB | 100 % | Natural Vocal, Balanced, 10 ms | 10.5 → 5.1 | -13.5 … -11.8 | 41 % → 15 % | -3.6 | -0.02 | -0.02 | -0.03 |
| 222 | Studio Vocal Natural | — | — | — | — | Natural Vocal, Balanced, 5 ms | 10.5 → 6.7 | -14.0 … -9.4 | 41 % → 40 % | -3.6 | -0.00 | -0.01 | -0.03 |
| 223 | Studio Vocal Firm | — | — | — | — | Natural Vocal, Balanced, 5 ms | 10.5 → 6.6 | -16.6 … -11.5 | 41 % → 39 % | -5.9 | -0.00 | -0.01 | -0.04 |
| 224 | Studio Dialogue | — | — | — | — | Broadcast, Balanced, 5 ms | 10.5 → 7.7 | -15.0 … -9.4 | 41 % → 40 % | -4.2 | -0.00 | -0.01 | -0.03 |
| 225 | Studio S Leveler | -12 dB | 100 % | 3 dB | 100 % | Natural Vocal, Balanced, 10 ms | 10.5 → 4.7 | -12.8 … -11.7 | 41 % → 15 % | -3.3 | -0.01 | -0.06 | -0.04 |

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
- **S Leveler Post Production** — Mixing and post-production of any voice, when 300 ms of latency do not matter. 300 ms of latency: not for live use or monitoring while recording.
- **S Leveler Dialogue Post** — Dialogue editing and mixing, one instance per character or per microphone. 300 ms of latency; a mix of several voices is levelled as one voice.
- **S Leveler Vocal Post** — Lead vocal at mixdown, after the compressor. 300 ms of latency; the real singing available for the measurements contains vowels only.
- **Neural Vocal Gentle** — Any voice, spoken or sung, that needs little. A whistle inside an S stays as it is: add De-Whistle.
- **Neural Vocal Natural** — Any voice, spoken or sung; the place to start from with the Neural engine. A whistle inside an S stays as it is: add De-Whistle.
- **Neural Vocal Firm** — Bright, close or compressed voices with a strong S. For a voice whose S are loud and soft at random the S Leveler is the better tool.
- **Neural Live** — Live voice and monitoring while recording. After digital silence the first 10 ms of an S pass: nothing tells it from a T yet.
- **Neural Podcast** — Podcast, interview and voice-over, one instance per speaker. One instance on a mix of several speakers follows whoever speaks.
- **Neural S Leveler** — Any voice whose S jump out at random. 10 ms of latency; very soft S are raised by 3 dB at most.
- **Studio Vocal Natural** — Any voice at mixdown; the place to start from with the Studio engine. About 170 ms of latency: not for live use or monitoring while recording.
- **Studio Vocal Firm** — Bright, close or compressed voices with a strong S, at mixdown. About 170 ms of latency: not for live use or monitoring while recording.
- **Studio Dialogue** — Dialogue editing and mixing, one instance per character or per microphone. About 170 ms of latency; a mix of several voices is treated as one voice.
- **Studio S Leveler** — Mixing and post-production of any voice whose S jump out at random. About 170 ms of latency; very soft S are raised by 3 dB at most.
