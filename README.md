# ZYGOTE DEESS

**Intelligent de-esser for vocals and speech — VST3 (Windows x64), C++20 / JUCE.**

ZYGOTE DEESS is built on **ZYDA**, the ZYGOTE Intelligent De-Essing Architecture. It does not just
compress a filtered band: it classifies what the high band of the voice contains (sibilant,
non-sibilant fricative, stop burst, vowel, breath, noise), follows each sibilant as an event in
time, and reduces sibilance while an **Intelligibility Guard** keeps the consonants, transients and
harmonics that make a voice sound natural — and stops before a voice starts to lisp.

Two optional stages go further. The **S Leveler** has no threshold: you choose how loud an S should be
against the voice and it brings every S there, up or down, with one gain each. **De-Whistle** finds the
whistle inside an S and follows it with a narrow cut. Both live on the **EASY** page, with three knobs. For
mixing and post-production, **Listen Ahead** hears every S to its end before deciding its gain.

New in 0.6.0, the **Engine** selector decides who finds the sibilants:

| Engine | What it is | Latency | For |
|---|---|---|---|
| **Classic** (default) | the engine of 0.5.0, unchanged to the last bit | from 0 | existing sessions and presets |
| **Neural** | a small neural network of our own, trained on real voices. It knows within milliseconds that an S has begun and how loud all of it will be, so the first 10 ms are treated like the rest | the same as Classic, 0 included | live use, recording, mixing |
| **Studio** | a larger network that hears every S to its end before it is treated | about 170 ms | mixing, post-production, mastering |

The networks never touch the sound. They say *what* they hear and *how sure* they are; the reduction follows from your threshold,
ratio, range and protections in closed form ([formulation](docs/mathematics/neural_formulation.md), in Italian). They run inside
the plug-in on the CPU: nothing to install, nothing sent anywhere.

![ZYGOTE DEESS user interface: the EASY page](docs/images/zygote_deess_ui.png)

> **Status: v0.6.0 (early development).** Every engine is verified by automated tests, by measurements on real speech,
> singing, songs and choirs, and against eight other de-essers and resonance suppressors at equal work. It has **not yet** been
> validated with listening tests, and the CPU cost of the Neural and Studio engines has not been measured.
> Every number below says what material it comes from.

---

## Why another de-esser

The problems audio engineers report most with de-essers are **lisping**, a **threshold dilemma**
(too low lisps, too high lets the S back) and **dull vocals**, followed by **false triggers on T, K,
F and SH** and sibilance that returns after compression ([research](docs/research/user_pain_points.md)).
Their common root is a level threshold on one filtered band, with no limit on how far a sibilant is
pushed. ZYDA addresses them by design:

| Problem | ZYDA's answer |
|---|---|
| Lisping, over-reduction | **Intelligibility Guard**: the reduction minimises an intervention cost and saturates near a *natural sibilance* level relative to the voice |
| Threshold dilemma, level changes, compression before the de-esser | Threshold **relative to the running voice level** (absolute mode available) |
| T, K, F, SH, breaths caught | Multi-feature **classifier** (spectral moments, sibilance index, voicing, duration, level re voice) plus fricative / transient / harmonic protection |
| Dull vocals | Vocal Brightness protection; reductions sit on the energy of the sibilant; no reduction carried into vowels |
| Short events | **Lookahead** that anticipates the event's confidence (0–30 ms, reported to the host) and keeps stop bursts out of the ramp |
| A threshold to set again for every voice; loud and soft S in the same take | **S Leveler** (optional): a wanted level instead of a threshold, one gain per S |
| S that whistle | **De-Whistle** (optional): narrow cuts that follow the whistle, only while the S lasts |
| The first milliseconds of an S pass before the de-esser reacts | **Neural** and **Studio** engines (optional): the level of the whole S is expected from its first milliseconds |

## Features

- **Engine**: *Classic*, *Neural* or *Studio*, see above. **ZNSE** holds the two networks (dilated convolutions, 286,000 and
  749,000 parameters, one answer per millisecond), trained by this project in 22 minutes 36 seconds on one RTX 2060. Every
  answer is a probability and a distribution of the level of the whole sibilant, with one output for each latency.
- **ZYDA engine** (JUCE-independent C++20):
  - **ZSCE**: zero-latency 4th-order third-octave analysis and a six-class classifier trained
    offline on real speech, synthetic voices and real singing (734 coefficients, with deterministic
    literature-based rules as reference).
  - **ZTPE**: sibilant events with phases and duration-based confidence.
  - **ZCFM**: consonant vector.
  - **ZIG**: Intelligibility Guard, a closed-form minimiser of the intervention cost.
  - **ZDCE**: /s/ and /sh/ regions weighted by their energy, relative threshold, stage 2.
  - **ZLPE**: lookahead with event anticipation.
  - **ZSSE/ZRPE**: IIR dynamic cuts that follow the sibilant, bit-exact at unity gain; dynamic
    shelf; wide band; linear-phase STFT spectral engine that protects the harmonics of the voice;
    hybrid.
- **S Leveler** (ZSLE), off by default: takes the place of the threshold. It measures each S against the
  voice around it, predicts its level from the first milliseconds, and applies one gain to all of it.
  *S Level*, *Evenness* (how much of the natural difference goes) and *Lift Soft S* (how far a soft S may
  be raised).
- **Listen Ahead**, off by default: with 300 ms of latency the S Leveler hears each S to its end, and the voice
  after it, and gives it one exact gain, first milliseconds included.
- **De-Whistle** (ZWSE), off by default: up to two narrow cuts that find and follow the resonances
  sticking out of an S. It works with the S Leveler, with the threshold de-esser or alone.
- **10 modes**, each a different engine strategy: Natural Vocal, Precision Sibilance, Wide Control,
  Split-Band, Full-Band, Intelligent Hybrid, Broadcast, Singing, Aggressive Repair, Creative.
- **5 performance modes**, each a different engine with measured latency: Zero Latency, Low
  Latency, Balanced, High Quality (STFT), Ultra (STFT).
- **Stereo**: Linked, Independent, Adaptive Link (follows the coherence of the high band), Mid only,
  Side only, Dual Mono.
- **Surround up to 9.1.6**: every pair of mirrored speakers works like a stereo track, the centre like a mono
  voice, the LFE is only delayed.
- **External sidechain** with blend and sidechain EQ.
- **Listening tools**, all latency-aligned: Output, Input, Removed (delta), Preserved (what the
  guard kept), Sibilance Only, Residual, Detection; **gain match** for honest comparisons.
- **Undo / redo and A/B**: every edit is one step, two complete settings to compare and copy, both saved with
  the session.
- **Sibilance Profile**: adaptive statistics of the voice, Bright / Dark / Strong / Soft / Long /
  Short priors, and a 20-second **LEARN** that stores a Custom profile in the session.
- **225 factory presets**: 200 in 50 categories, calibrated on real voices and verified on others,
  15 for the S Leveler, Listen Ahead and De-Whistle, and 10 for the Neural and Studio engines.
- **GUI** in the ZYGOTE family style:
  - sibilance timeline (events, probability, per-region reduction, protected consonants, lookahead
    window);
  - frequency display (spectra, attenuation bands, whistle cuts) with a detection range that can be dragged;
  - analysis panel (class probabilities, consonant vector, descriptors, latency, CPU, profile);
  - an **EASY** page: two switches, three knobs, Listen Ahead and the last 24 S, as sung and as they leave the
    plug-in;
  - six more pages with every control; the ones that do nothing with the current switches are dimmed.

![The full set of controls with the Neural engine: the DETECTION page](docs/images/zygote_deess_detection.png)

## Measured results

### Against the de-essers on the market

Every processor gets the **same job**: its main control is searched until it removes 3 dB from the sibilants
of four calibration voices; then everything else is measured on six **other** real voices (198 sibilants).
All of them run as VST3 plug-ins in the same offline host, in stereo at 48 kHz, every other control at its
default ([report and settings](Research/Reports/rivals.md)). Values in dB above 2 kHz (vowels above 3 kHz).
*Start against the rest*: rms difference, S by S, between what its first 10 ms lose and what the rest of it loses. *Median S*: the
median level of the sibilants of each of the six voices against its vowels. **Not a listening test.**

| Processor | Sibilants | /t/ | /f th/ | Vowels | First 10 ms | Start against the rest | Loud and soft S in a voice, distance | Median S of the six voices | S pushed below −17 dB | Long S that whistle | Latency |
|---|---|---|---|---|---|---|---|---|---|---|---|
| As recorded | 0 | 0 | 0 | 0 | 0 | 0 | 10.7 | −13.2 … −5.5 | 0 % | 39 % | — |
| **ZYGOTE DEESS, Classic** (default) | −2.17 | **−0.07** | −0.04 | −0.05 | −0.56 | 2.60 | 7.9 | −13.6 … −8.9 | 0 % | 35 % | 5 ms |
| **ZYGOTE DEESS, Neural** | −2.50 | −0.09 | **−0.01** | −0.04 | −1.83 | 1.70 | 7.4 | −13.9 … −9.5 | 0 % | 39 % | 5 ms |
| **ZYGOTE DEESS, Neural**, Zero Latency | −2.49 | −0.09 | **−0.01** | −0.03 | −1.41 | 1.96 | 7.8 | −14.0 … −9.0 | 0 % | 38 % | **0 ms** |
| **ZYGOTE DEESS, Neural**, lookahead 15 ms | −2.57 | −0.09 | **−0.01** | −0.05 | **−1.88** | **1.54** | 7.0 | −14.1 … −9.9 | 0 % | 38 % | 15 ms |
| **ZYGOTE DEESS, Studio** | −2.51 | −0.08 | **0.00** | −0.04 | **−2.12** | **1.24** | **6.8** | −13.8 … −10.0 | 0.5 % | 39 % | 166 ms |
| **ZYGOTE DEESS, Neural, S Leveler + De-Whistle** | −1.44 | **−0.04** | −0.01 | −0.04 | −0.86 | 1.94 | **6.5** | −11.8 … −9.1 | 0.5 % | **13 %** | 5 ms |
| **ZYGOTE DEESS, Studio, S Leveler + De-Whistle** | −1.18 | **−0.01** | +0.05 | −0.05 | −1.14 | 1.46 | **6.4** | **−11.1 … −9.9** | 0.5 % | **10 %** | 166 ms |
| FabFilter Pro-DS | −2.73 | −0.35 | −0.56 | −0.03 | −1.27 | 2.71 | 10.5 | −17.0 … −7.0 | 10 % | 37 % | 15 ms |
| iZotope RX 12 De-ess | −2.41 | −0.89 | −0.94 | −0.04 | −0.95 | 2.17 | 10.4 | −15.6 … −6.9 | 6 % | 37 % | 15 ms |
| iZotope RX 12 De-ess, Spectral | −2.12 | −0.70 | −0.08 | −0.19 | −0.30 | 3.20 | 7.3 | −13.6 … −9.1 | 0 % | 37 % | 0 ms |
| oeksound soothe2 | −2.78 | −1.56 | −0.48 | −1.40 | −1.59 | 1.70 | 9.0 | −14.1 … −8.0 | 3 % | 18 % | 43 ms |
| iZotope Nectar 4 DeEsser | −2.38 | −0.87 | −0.92 | −0.03 | −0.94 | 2.15 | 10.4 | −15.6 … −6.9 | 6 % | 37 % | 15 ms |
| Accusonus ERA 6 De-Esser | −2.77 | −0.78 | −0.73 | −0.05 | −1.87 | 2.05 | 11.4 | −17.5 … −8.4 | 11 % | 30 % | 43 ms |
| IK Multimedia De Esser | −1.70 | −0.55 | −0.67 | −0.20 | −0.82 | 1.75 | 9.4 | −16.5 … −5.6 | 4 % | 39 % | 0.3 ms |
| TDR Nova (band 4 as a de-esser) | −2.13 | −0.60 | −0.24 | −0.59 | −0.68 | 2.13 | 8.3 | −15.0 … −7.5 | 0 % | 39 % | 4 ms |
| Airwindows DeEss | −1.34 | −0.23 | −0.07 | −0.12 | −0.37 | 2.48 | 8.2 | −13.7 … −5.9 | 0 % | 38 % | 0 ms |

- **The first 10 ms of an S**, where 0.5.0 lost: with **Studio** −2.12 dB, more than any other processor in the table; with **Neural**
  −1.83 at 5 ms of latency and −1.41 with none at all. Only ERA 6 (−1.87) goes further than Neural at 5 ms, with 43 ms of latency; at the
  15 ms of Pro-DS and RX Neural passes it too (−1.88).
- **One gain for the whole S.** The start of an S differs from the rest of the same S by 1.2 dB with Studio and 1.5–2.0 with Neural (the others
  1.7 to 3.2).
- **The cleanest on consonants:** /t/ −0.07 to −0.09 dB against −0.23 to −1.56 for the other nine settings, /f/ /th/ −0.00 to −0.01 with
  the new engines against −0.07 to −0.94, /k/ /p/ −0.00 against −0.05 to −0.57. On the vowels −0.03 to −0.05, in line with the best (−0.03).
- **No lisping:** with the default settings no sibilant is pushed below −17 dB against the vowels, with Studio 0.5 % (Pro-DS 10 %, ERA 11 %).
- **The most even S.** Inside one voice loud and soft S end up 6.8 dB apart with Studio and 6.4 with the S Leveler (RX 12 Spectral 7.3, the
  others 8.2 to 11.4); the six voices within 1.2 dB of each other with Studio and the S Leveler (4.5 to 10.9 for the others).
- **The fewest whistles** with De-Whistle: 10–13 % of the long sibilants (soothe2 18 %, the rest 30–39 %).
- **Where it still loses.** Without De-Whistle a whistling S keeps its whistle: 38–39 % with Neural and Studio, as in the recordings; soothe2, a
  resonance suppressor, leaves 18 %.
- sonible smart:deess did not process in this host (licence not active) and the Waves shells could not be
  loaded; they are not in the table.

### S Leveler and De-Whistle

With the **Classic** engine, same settings for everyone, on six real speakers never used to design the two stages (459 sibilants,
[report](Research/Reports/leveler_whistle.md)). Levels above 2 kHz against the vowels nearby.

| | Loud and soft S in the same voice (10th–90th percentile) | Median S of the six voices | Long S that whistle |
|---|---|---|---|
| As recorded | 10.6 dB apart | −12.6 … −4.8 dB | 42 % |
| De-esser with a threshold (default) | 8.0 dB | −14.1 … −7.7 dB | 38 % |
| **S Leveler** at −12 dB | **5.9 dB** | **−13.1 … −11.4 dB** | 43 % |
| **S Leveler, Listen Ahead** | **5.5 dB** | −13.4 … −11.5 dB | 42 % |
| **S Leveler + De-Whistle**, 10 ms lookahead | 6.0 dB | −13.6 … −11.8 dB | **15 %** |
| **S Leveler + De-Whistle, Listen Ahead** | 6.0 dB | −13.4 … −11.6 dB | 16 % |

- One setting suits every voice: the six medians land within 2 dB of each other. As recorded they are 8 dB
  apart, after the threshold de-esser 6.4.
- Cost on the other sounds, S Leveler against the threshold: /t/ −0.21 dB (−0.11), /f/ /th/ −0.10
  (−0.04), vowels −0.07 (−0.03). /ch/ and /j/ are treated like an S: −2.0 dB (−0.9). Listen Ahead costs less:
  /t/ −0.15, vowels −0.05, /ch/ and /j/ −1.7.
- Singing without consonants (six unseen singers), where nothing should happen: at most 0.02 % of the time
  changes by more than 1 dB, in any configuration.
- The S do not become identical: about 2 dB of error remains, mostly from how loud "the voice" is at any
  moment.

### Neural and Studio against Classic

Six voices and six singers never used to train, choose or tune anything, 12 sentences per voice, six settings; every measure with
its direction and noise margin ([Neural](Research/Reports/engine_neural.md), [Studio](Research/Reports/engine_studio.md)). Of the
109 measures that can get better or worse, **Neural makes 55 better, 49 the same and 5 worse; Studio 59, 44 and 6**.

| Default settings; dB, except where stated | Classic | Neural | Studio |
|---|---|---|---|
| First 10 ms of a sibilant | −0.97 | **−3.01** | **−3.48** |
| Energy of the sibilants reduced by 1 dB or more | 73 % | 82 % | **87 %** |
| All of the sibilant | −3.24 | −4.06 | −4.18 |
| /t/ | −0.058 | −0.067 | −0.050 |
| /f/ /th/ | −0.055 | −0.021 | **−0.001** |
| Vowels above 3 kHz | −0.062 | −0.055 | −0.088 |
| Loud and soft S in the same voice, distance | 7.3 | 7.1 | **6.1** |
| Median S of the six voices, distance | 6.2 | 5.1 | 5.1 |
| Long S that whistle | 36 % | 37 % | 38 % |
| *S Leveler + De-Whistle:* loud and soft S, distance | 6.5 | 5.7 | **5.3** |
| *S Leveler + De-Whistle:* /t/ | −0.153 | **−0.039** | −0.047 |
| *S Leveler + De-Whistle:* long S that whistle | 19 % | 15 % | **13 %** |

- **Where they are worse than Classic.** Neural: /t/ at Zero Latency (−0.059 dB instead of −0.034), whistling S in High Quality
  (39 % instead of 37), and with the S Leveler at 0 and 5 ms the six voices end up 1 dB further apart. At the default settings nothing.
  Studio: vowels (−0.088 instead of −0.062) and whistling S (38 % instead of 36). That is why **Classic stays the default**; the
  choice is yours, and each engine has its presets.
- **Hard conditions** (four other voices: noise, rooms, codecs' cut-offs, compression, clipping, hum, gates, music, 32 to 192 kHz):
  Neural and Studio keep their grip where Classic loses it. With pink noise 20 dB below the voice the S lose 2.6 dB instead of 3.0;
  with Classic 1.3.
- **Classic is bit-identical to 0.5.0** in 940 cases out of 940 ([report](Research/Reports/regression_check.md)). Sessions and presets
  made with an earlier version open with it.

### Real voices the plug-in has never seen

Six speakers from PTDB-TUG (three women, three men), reading sentences that were never used to train
the detector or to calibrate a preset. Phone labels are automatic, from forced alignment of the
sentence texts, and were [checked in three independent ways](Research/Reports/alignment_check.md).

**Detection** ([report](Research/Reports/classifier_fit.md)). *False positives* = share of the time in
which that sound is called a sibilant.

| Detector | Precision | Recall | F1 | False positives on F, V, TH, H | on stop bursts and clicks | on vowels |
|---|---|---|---|---|---|---|
| **Classic engine** (same detector since v0.2.0) | **0.952** | **0.834** | **0.889** | 1.1 % | 3.0 % | **0.2 %** |
| v0.1.0 | 0.906 | 0.554 | 0.688 | 0.5 % | 3.2 % | 0.5 % |
| Classic: high band above a threshold re voice (best threshold for this test) | 0.356 | 0.679 | 0.467 | 7.3 % | 22.3 % | 16.2 % |

**Effect on the sound**, default settings ([report](Research/Reports/real_speech_ptdb.md)). Change of the
energy above 2 kHz inside each sound, in dB:

| | /s/ | /z/ | /sh/ | /ch/ /j/ | /t/ | /k/ /p/ | /f/ /th/ | Vowels |
|---|---|---|---|---|---|---|---|---|
| **Classic engine**, as in v0.5.0 | **−3.29** | **−2.89** | **−3.78** | −1.13 | −0.20 | **−0.00** | **−0.04** | **−0.03** |
| v0.4.0 | −3.10 | −2.68 | −3.58 | −1.00 | −0.18 | −0.00 | −0.04 | −0.03 |
| v0.3.0 (same as v0.2.0) | −3.10 | −2.66 | −3.56 | −1.02 | −0.27 | −0.03 | −0.09 | −0.13 |
| v0.1.0 | −1.75 | −1.49 | −1.42 | −0.58 | −0.20 | −0.02 | −0.03 | −0.06 |

**Singing.** On 11 minutes of scales, arpeggios and long notes on vowels by six other singers
(VocalSet), where nothing should happen, false events fall from 15.7 per minute in v0.1.0 to **0.09**.

### Processing at equal work

Every processor is set to the **same 3 dB mean reduction of the sibilants**, then everything else is
measured ([report](Research/Reports/processing_benchmark.md)). Values are dB of energy change.

| Processor | Real voices: F, V, TH, H | Stop bursts | Vowels above 3 kHz | Synthetic voices without sibilants: F, TH, H | Stop bursts |
|---|---|---|---|---|---|
| **ZYDA Natural Vocal** | 0.00 | **−0.08** | **−0.02** | **0.00** | **−0.01** |
| ZYDA Intelligent Hybrid | 0.00 | −0.09 | −0.03 | 0.00 | −0.01 |
| ZYDA, guard switched off (ablation) | 0.00 | −0.16 | −0.05 | −0.64 | −0.08 |
| Classic split-band (high-pass sidechain, LR4 split, 4:1) | +0.01 | −0.62 | −0.31 | −1.32 | −0.65 |
| Classic wide-band (same detector, 4:1) | −0.04 | −0.54 | −0.15 | −0.55 | −0.61 |
| High-band / full-band ratio detector (split-band, 4:1) | −0.04 | −0.93 | −0.49 | −2.25 | −1.07 |

What this shows: for the same work on the sibilants, ZYDA changes stop bursts by −0.08 dB against −0.54 to
−0.93 dB for the classic designs, and the top of the vowels by −0.02 dB against −0.15 to −0.49 dB. On these real voices F and TH are too weak to
trigger anyone; the difference there appears on the harder synthetic material. The classic processors
are reference designs implemented in this repository, **not** commercial products.

### Lookahead

The reported latency equals the latency measured with an impulse in every performance mode at
44.1, 48, 88.2, 96, 176.4 and 192 kHz (automated test). **Zero Latency is 0 samples.**

| Performance | Latency at 48 kHz (default 5 ms lookahead) |
|---|---|
| Zero Latency | 0 |
| Low Latency | 240 samples (5 ms) |
| Balanced | 240 samples (5 ms) |
| High Quality | 512 samples with Hybrid / Spectral processing or linear phase (STFT 512; the lookahead fits in its half window), else 240 |
| Ultra | 1024 samples with Hybrid / Spectral processing or linear phase (STFT 1024), else 240 |
| Balanced, High Quality, Ultra with the **Studio** engine | 7968, 8224, 8480 samples (166, 171, 177 ms), whatever the Lookahead |
| Any, with the S Leveler and Listen Ahead | 14400 samples (300 ms) |

The Neural engine has the latency of Classic in every mode.

With Classic, more lookahead also handles the start of a sibilant better. On the unseen real voices, at a fixed
threshold, the reduction above 3 kHz in the first 10 ms of each sibilant grows from −0.6 dB without
lookahead to −1.1 dB with 5 ms, −1.3 dB with 10 ms and −1.7 dB with 30 ms (0.4.0: −0.6, −0.9 and −1.0 dB up to
10 ms); over the whole sibilant it goes from −3.2 to about −3.9 dB.

### Presets

**200 presets in 50 categories** (natural, bright and dark male/female voices, aggressive / soft /
long / short sibilance, strong S and SH, pop, rock, metal, rap, hip-hop, R&B, EDM, acoustic,
intimate, whisper, spoken word, podcast, broadcast, voiceover, audiobook, streaming, high and low
registers, falsetto, backing, choir, doubled and layered vocals, compressed, saturated, condenser,
dynamic, harsh, vintage, repair, extreme repair, mix bus, dialogue, film, creative, experimental).
Each category has four presets with different purposes: Gentle, Balanced, Firm and a
category-specific one, for example *Podcast Live Zero Latency* or *Long Sibilance Sustained S*.

Every threshold is **calibrated by measurement on real voices**: four speakers, passed through the
recording chain of the category (louder or softer sibilants, brightness, microphone, compression,
saturation, noise). Singing categories use half real voices and half synthetic singing, because there
is no labelled real singing with consonants here. Every preset is then verified on **other real
voices** ([catalogue](docs/presets/preset_library.md),
[verification](docs/presets/preset_verification.md)):

- median change on the unseen voices: sibilants **−4.05 dB**, non-sibilant fricatives −0.03 dB, stop
  bursts −0.04 dB, vowels above 3 kHz −0.06 dB;
- 186 of the 200 presets reach their design target within max(1 dB, 25 %). The others stop earlier,
  because of their narrow or side-only processing or because the Intelligibility Guard holds the
  sibilants at their natural level, and their descriptions state the measured value;
- on the unseen voices the result differs from the calibration by +0.1 dB in the median, and by −0.6
  to +1.4 dB for eight presets out of ten.

**15 presets use the optional stages** and have no threshold to calibrate: *S Leveler Natural, Even, Soft,
Present, Podcast, Lead Vocal, Live*, *S Leveler and De-Whistle*, three with Listen Ahead (*Post Production,
Dialogue Post, Vocal Post*), and four for De-Whistle alone or with the default de-esser
([measurements](docs/presets/leveler_presets.md)).

**10 presets use the new engines**: *Neural Vocal Gentle, Natural, Firm*, *Neural Live*, *Neural Podcast*, *Neural S Leveler*,
*Studio Vocal Natural, Firm*, *Studio Dialogue*, *Studio S Leveler* (same measurements). The other 215 keep the Classic engine.

Presets are not verified by listening.

### Buses, masters, doubles and choirs

- **Real songs** (50 MUSDB18 test songs with their stems, [report](Research/Reports/music.md)). *False*: time reduced by more
  than 1 dB while nobody sings a sibilant (cymbals, hi-hats, instruments). *Work*: mean reduction during the sung sibilants.

  | | Classic | Neural | Studio |
  |---|---|---|---|
  | Drums alone, taken for sibilance | 11.4 % of the time | **0.8 %** | **0.8 %** |
  | Drums alone, change above 2 kHz | −0.53 dB | **−0.02 dB** | **−0.01 dB** |
  | Full mix, default: false / work | 0.13 % / 0.42 dB | 0.17 % / 0.83 dB | **0.10 % / 0.90 dB** |
  | Full mix, *Mix Bus Firm*: false / work | 0.70 % / 1.20 dB | 0.25 % / 1.68 dB | **0.21 % / 1.88 dB** |
- **Real compressor** (FabFilter Pro-C 2, 4:1, [report](Research/Reports/ensembles.md)): it brings the
  sibilants 5.5 dB closer to the vowels. After it, the S Leveler puts them back at the level asked for
  (−11.4 dB for −12).
- **Real reverb** (FabFilter Pro-R 2, 100 % wet): ZYGOTE DEESS on the send lowers the reverb return above
  4 kHz by 2.7 dB (3.1 with the S Leveler).
- **Real doubles and choirs** (Choral Singing Dataset, one track per singer), where one singer's S falls on another singer's
  vowel. Share of the sibilant time treated by the preset *Choir Balanced*: Classic 23 % of a double, 17 % of a section of four,
  2 % of a whole choir; with the Neural engine **60, 53 and 20 %**. Away from the sibilants at most 0.14 % of the time is touched.

### CPU

**Not measured for the Neural and Studio engines.** They cost more than Classic: about 123 and 324 million multiplications for each
second of sound and each voice analysed, on top of the filters. If a session is short of CPU, use Classic there.

The figures below are those of 0.4.0 ([report](Research/Reports/perf.md)); since then Classic does less work for the same sound (a
mono voice on a stereo track is analysed once instead of twice, silence costs almost nothing): 4.8 % of a core on real speech, in stereo at
48 kHz, with the default settings. Classic de-essers use less than 1 %; ZYGOTE DEESS analyses the whole voice spectrum
continuously, in double precision.

Worst case with 0.4.0 (Intelligent Hybrid, stage 2 on, adaptive-link stereo, 10 ms lookahead clamped per mode,
vowel-like tones alternating with sibilant-like noise), real-time load of one core:

| Performance | 48 kHz | 96 kHz | 192 kHz |
|---|---|---|---|
| Zero Latency | 4.7 % | 7.7 % | 13.5 % |
| Balanced | 5.6 % | 8.8 % | 18.8 % |
| High Quality (STFT 512) | 10.5 % | 19.5 % | 35.9 % |
| Ultra (STFT 1024) | 10.4 % | 20.3 % | 38.0 % |

## Installation (Windows)

1. Download `ZYGOTE-DEESS-v0.6.0-windows-x64-VST3.zip` from
   [Releases](https://github.com/ZygoteCode/ZYGOTE-DEESS/releases).
2. Extract it and copy the whole **`ZYGOTE DEESS.vst3`** folder to
   `C:\Program Files\Common Files\VST3\` (administrator rights required).
3. Rescan plug-ins in your host. The plug-in appears as **ZYGOTE DEESS** by **ZygoteCode**
   (category *Fx | Dynamics*). An optional stereo **sidechain** input is available.

Requirements: Windows 10/11 64-bit and a VST3 host. The binary uses the static MSVC runtime, so no
redistributable is needed. It is not code-signed.

## Quick start

**The easy way** (EASY page):

1. Insert ZYGOTE DEESS on a vocal track and switch on **S LEVELER**.
2. Set **S LEVEL**: how loud an S should be against the voice. −12 dB is a natural, slightly soft S;
   −8 is brighter, −15 softer. The display shows each S as sung and as it comes out.
3. If the voice becomes too uniform, lower **EVENNESS**. If the S whistle, switch on **DE-WHISTLE** and
   set Lookahead to 10 ms.
4. Mixing or in post-production, where latency does not matter, set **LISTEN AHEAD** to 300 ms: every S is
   heard to its end before it gets its gain. Keep it off for live use and while recording.

**With a threshold** (all the other pages, S LEVELER off):

1. The default mode is **Natural Vocal** with the **Balanced** engine and 5 ms of lookahead.
2. Lower **Threshold** until the timeline shows violet reduction on the sibilants only. Listen to
   **Removed (Delta)** to hear what is taken away.
3. If the voice starts to lisp, raise **Natural Sibilance** or **Intelligibility Guard**. If T/K/F
   get caught, raise **Selectivity** or **Fricative / Transient Protection**.
4. Press **LEARN PROFILE** during 20 s of singing or speech to adapt the detector to the voice.

For live use choose **Zero Latency**; for post-production **High Quality** or **Ultra** (linear phase).

**Which engine?** Try **Neural** first on a new session, at any latency, and **Studio** when mixing or in post-production; the threshold means
the same with all three, so you can switch while you listen. Stay on **Classic** for a session you have already approved, or when the CPU is
short. A whistle inside an S needs **De-Whistle** with every engine.

**UNDO**, **REDO** (Ctrl+Z, Ctrl+Shift+Z), **A**, **B** and **A>B** are in the header. The edges of the detection
band can be dragged in the frequency display; a double click puts an edge back to its default.

**After a compressor.** A compressor brings the sibilants closer to the vowels (5.5 dB with FabFilter
Pro-C 2 at 4:1 on real voices). Put ZYGOTE DEESS after it: there the S Leveler brings them to the level asked
for (−11.4 dB for −12). Before it, the compressor undoes most of the work (−6.0 dB).

## Building from source

Requirements: Visual Studio 2026 with the C++ workload (MSVC, CMake, Ninja), JUCE 9.0.7 and
Catch2 3.16.1 in `External/` (`scripts\fetch_dependencies.ps1`).

```powershell
.\scripts\build.ps1                # Release build of plug-in, tools and tests, then runs all tests
.\scripts\build.ps1 -NoPlugin      # DSP library, tools and DSP tests only
.\scripts\package_release.ps1      # zips the VST3 into dist\
```

## Testing and measurement

- **Automated tests** (Catch2), covering:
  - analysis against analytic signals;
  - the guard against brute-force minimisation;
  - lookahead alignment and event anticipation;
  - STFT reconstruction (< −200 dB error);
  - bit-exact transparency of the IIR paths;
  - latency measured in 5 modes × 6 sample rates;
  - the C++ classifier against the offline fit, and the errors that real voices revealed;
  - zero allocations in the audio callback, block-size invariance, NaN robustness, de-essing
    behaviour;
  - S Leveler and De-Whistle: the level asked for, one gain per sibilant, a sliding whistle removed,
    vowels left bit-identical, silent switching, no change of latency, every parameter at random while
    playing;
  - two equal channels analysed once with the same output to the last bit, silence, surround layouts;
  - Neural and Studio: the C++ networks against the answers of the training, the decision against numerical integration, every
    sample rate, noise gates, long pauses, block sizes, no allocation;
  - plug-in integration, undo and A/B, sessions of earlier versions, presets, every page of the editor, and
    hosting of the built VST3 through JUCE's VST3 host.
- **A real DAW** (`reaper_test.py`): REAPER renders a voice through the plug-in, on a hidden desktop, and the
  result is compared with the offline renderer sample by sample, also after saving and reopening the project
  ([report](Research/Reports/reaper.md)).
- **Measure-by-measure comparison with the previous release** (`quality_gate.py`), each measure with its
  direction and noise margin; and a **bit-exact** one for changes that must not change the sound
  (`regression_check.py`, 940 cases).
- **Neural engines**: plug-in against PyTorch on 200 real recordings, every millisecond, every latency (`neural_same.py`), every
  mode at equal work (`neural_modes.py`), and 25 kinds of damaged or difficult recordings (`neural_stress.py`).
- **Other de-essers at equal work** (`benchmark_rivals.py`), through an offline VST3 host (`zygote_host`).
- **Python research harness** (`Research/Python`) driving the production DSP through
  `zygote_render`: phone labels for real speech, labelled synthetic corpus, classifier fit, effect per
  phone on unseen voices, equal-work benchmark, preset calibration. The recordings are not included:
  the [dataset specification](docs/validation/dataset_specification.md) says where they come from.

```powershell
.venv\Scripts\python.exe Research\Python\align_ptdb.py features      # then: train, align (phone labels)
.venv\Scripts\python.exe Research\Python\check_alignment.py         # three checks of the labels
.venv\Scripts\python.exe Research\Python\fit_classifier.py          # trains ZSCE, writes ClassifierModel.h
.venv\Scripts\python.exe Research\Python\validate_real_speech.py    # effect per phone, against the previous release
.venv\Scripts\python.exe Research\Python\benchmark_processing.py    # equal-work benchmark + lookahead
.venv\Scripts\python.exe Research\Python\validate_leveler.py        # S Leveler and De-Whistle on unseen voices
.venv\Scripts\python.exe Research\Python\regression_check.py        # bit-exact against the previous release
.venv\Scripts\python.exe Research\Python\quality_gate.py --test     # every measure against the previous release
.venv\Scripts\python.exe Research\Python\benchmark_rivals.py        # other de-essers at equal work (VST3 host)
.venv\Scripts\python.exe Research\Python\validate_music.py --report # real songs: buses and masters
.venv\Scripts\python.exe Research\Python\validate_ensembles.py      # compressor, reverb, doubles, choirs
.venv\Scripts\python.exe Research\Python\reaper_test.py             # the plug-in inside REAPER, hidden
.venv\Scripts\python.exe Presets\Authoring\factory_presets.py       # calibrates and verifies the 200 presets
.venv\Scripts\python.exe Presets\Authoring\leveler_presets.py       # the 25 presets of the optional stages and the new engines
```

Training the networks needs a Python with PyTorch and an NVIDIA card; every step is described in the
[formulation](docs/mathematics/neural_formulation.md) (§7, §8).

## Documentation (Italian)

- Research:
  - [competitive analysis](docs/research/competitive_analysis.md) (11 products);
  - [scientific literature](docs/research/scientific_literature.md);
  - [user pain points](docs/research/user_pain_points.md);
  - [phonetic and acoustic analysis](docs/research/phonetic_acoustic_analysis.md);
  - [full research report](<docs/research/reports/Sibilanti concorrenti scienza e fonici.md>).
- Architecture and mathematics:
  - [ZYDA architecture](docs/architecture/zyda_architecture.md);
  - [S Leveler](docs/architecture/sibilance_leveler.md) and [De-Whistle](docs/architecture/whistle_suppressor.md);
  - [lookahead engine](docs/architecture/lookahead_engine.md);
  - [consonant preservation](docs/architecture/consonant_preservation.md);
  - [DSP formulation](docs/mathematics/dsp_formulation.md);
  - [neural engines: formulation, training, results](docs/mathematics/neural_formulation.md), with the
    [research](docs/research/neural_research.md) behind them and the [decision](docs/decisions/0018-neural-engine.md).
- Validation:
  - [benchmark strategy](docs/validation/benchmark_strategy.md);
  - [dataset specification](docs/validation/dataset_specification.md);
  - [preset verification](docs/presets/preset_verification.md);
  - reports: [rivals](Research/Reports/rivals.md), [Neural](Research/Reports/engine_neural.md) and
    [Studio](Research/Reports/engine_studio.md) against 0.5.0, [Classic, bit for bit](Research/Reports/regression_check.md),
    [songs](Research/Reports/music.md), [compressor, reverb, choirs](Research/Reports/ensembles.md),
    [REAPER](Research/Reports/reaper.md), [CPU](Research/Reports/perf.md).
- Project:
  - [decisions](docs/decisions);
  - [technical roadmap](docs/architecture/technical_roadmap.md);
  - [development log](docs/DEVELOPMENT_LOG.md);
  - [changelog](CHANGELOG.md).

## Known limitations

- **Real material:** the real speech is read English from one microphone, with automatic phone labels;
  other microphones, compression and noise are simulated on it. Sung consonants are still synthetic.
- **CPU of the Neural and Studio engines:** not measured; they cost more than Classic.
- **Whistles inside an S:** with one gain for the whole S (Neural, Studio, S Leveler) its spectrum stays as recorded, whistle
  included. Switch on De-Whistle: on unseen voices 13–15 % of the long S still whistle, instead of 37–38.
- **After digital silence** (a noise gate, a pause cut by hand), the first 10 ms of an S pass with the Neural engine: nothing yet tells
  it from a /t/. The rest is treated; Studio treats it from the start in part.
- **A voice that suddenly becomes much softer** (30 dB) is followed after about 15 s by Neural and Studio, which take it for the room
  at first.
- **Affricates:** the frication of /ch/ and /j/ is treated, their release burst is not: it is acoustically a /t/. At the default settings
  they lose 1.3 dB with Classic, 1.8 with Neural, 2.2 with Studio, against 3.2–4.2 for an S.
- **Doubles and choirs:** the Classic engine is cautious there, see above; use Neural, or process the voices before summing them.
- **Drums alone** are taken for sibilance about 11 % of the time by the Classic engine, 0.8 % by the others.
- **S Leveler:** needs to hear a vowel before it can compare anything; a raised S brings up the noise
  under it; for the first three S it assumes an average voice.
- **De-Whistle:** needs about 10 ms of S to see a whistle, so it works best with 10 ms of lookahead or the Studio engine. It looks
  between 2.5 and 12 kHz.
- **Listen Ahead:** 300 ms of latency, so not for live use or while recording. Shorter times were measured and
  made the voices less even, so there is only one.
- **Not yet done:** listening tests; DAWs other than REAPER. Presets are verified by measurement, not by
  listening.
- **Lookahead with the Classic engine:** without it, the first milliseconds of a sibilant pass, because the detector needs
  time to be sure. Use 10–30 ms when latency allows, or the Neural engine.
- **Stage 2:** a narrow refinement around the event peak, not a separate detector.
- **Platform:** Windows x64 VST3 only; the binary is not code-signed.
- **Patents:** the research found patents on de-essing techniques (`docs/decisions/0006-patents.md`).
  No legal review has been done.

## Data

The classifier coefficients were fitted, and the presets calibrated, on descriptors computed from
**PTDB-TUG** (Graz University of Technology, ODbL 1.0) and **VocalSet** (Wilkins et al., ISMIR 2018,
CC BY 4.0). Measurements also use the **MUSDB18 7-second excerpts** (SiSEC 2018, CC BY 4.0) and the
**Choral Singing Dataset** (Cuesta et al. 2018, CC BY-NC 4.0), neither of which trained anything.

The networks were trained by this project on the band levels, not the sound, of PTDB-TUG, VocalSet, **CSTR VCTK** 0.92 (CC BY 4.0),
the **TSP Speech Database** (BSD style), **LibriVox** readings in 17 languages (public domain) and noises under CC0 from the
**DNS Challenge** and **FSD50K**. The voices and singers of the final reports were never used for training, choosing or tuning.

No recording or label file is included. Full attributions in `THIRD_PARTY_NOTICES.md`.

## License

GNU Affero General Public License v3.0 (see `LICENSE`). Built with JUCE 9 under its AGPLv3 option;
third-party notices in `THIRD_PARTY_NOTICES.md`. Product names mentioned in the documentation
belong to their owners and are used for comparison only.
