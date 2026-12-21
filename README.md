# ZYGOTE DEESS

**Intelligent de-esser for vocals and speech — VST3 (Windows x64), C++20 / JUCE.**

ZYGOTE DEESS is built on **ZYDA**, the ZYGOTE Intelligent De-Essing Architecture. It does not just
compress a filtered band: it classifies what the high band of the voice contains (sibilant,
non-sibilant fricative, stop burst, vowel, breath, noise), follows each sibilant as an event in
time, and reduces sibilance while an **Intelligibility Guard** keeps the consonants, transients and
harmonics that make a voice sound natural — and stops before a voice starts to lisp.

Two optional stages go further. The **S Leveler** has no threshold: you choose how loud an S should be
against the voice and it brings every S there, up or down, with one gain each. **De-Whistle** finds the
whistle inside an S and follows it with a narrow cut. Both live on the **EASY** page, with three knobs.

![ZYGOTE DEESS user interface: the EASY page](docs/images/zygote_deess_ui.png)

> **Status: v0.3.0 (early development).** The detector is trained and tested on real voices, and the
> engine is verified by automated tests and by measurements on real speech, real singing and labelled
> synthetic material. It has **not yet** been validated with listening tests, in DAWs, or against
> commercial de-essers. Every number below says what material it comes from.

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

## Features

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
- **De-Whistle** (ZWSE), off by default: up to two narrow cuts that find and follow the resonances
  sticking out of an S. It works with the S Leveler, with the threshold de-esser or alone.
- **10 modes**, each a different engine strategy: Natural Vocal, Precision Sibilance, Wide Control,
  Split-Band, Full-Band, Intelligent Hybrid, Broadcast, Singing, Aggressive Repair, Creative.
- **5 performance modes**, each a different engine with measured latency: Zero Latency, Low
  Latency, Balanced, High Quality (STFT), Ultra (STFT).
- **Stereo**: Linked, Independent, Adaptive Link (follows the coherence of the high band), Mid only,
  Side only, Dual Mono.
- **External sidechain** with blend and sidechain EQ.
- **Listening tools**, all latency-aligned: Output, Input, Removed (delta), Preserved (what the
  guard kept), Sibilance Only, Residual, Detection; **gain-matched A/B**.
- **Sibilance Profile**: adaptive statistics of the voice, Bright / Dark / Strong / Soft / Long /
  Short priors, and a 20-second **LEARN** that stores a Custom profile in the session.
- **212 factory presets**: 200 in 50 categories, calibrated on real voices and verified on others, and
  12 for the S Leveler and De-Whistle.
- **GUI** in the ZYGOTE family style:
  - sibilance timeline (events, probability, per-region reduction, protected consonants, lookahead
    window);
  - frequency display (spectra, detection range, attenuation bands, whistle cuts);
  - analysis panel (class probabilities, consonant vector, descriptors, latency, CPU, profile);
  - an **EASY** page: two switches, three knobs and the last 24 S, as sung and as they leave the plug-in;
  - six more pages with every control; the ones that do nothing with the current switches are dimmed.

![The full set of controls: the DETECTION page](docs/images/zygote_deess_detection.png)

## Measured results

### S Leveler and De-Whistle

Same settings for everyone, on six real speakers never used to design the two stages (459 sibilants,
[report](Research/Reports/leveler_whistle.md)). Levels above 2 kHz against the vowels nearby.

| | Loud and soft S in the same voice (10th–90th percentile) | Median S of the six voices | Long S that whistle |
|---|---|---|---|
| As recorded | 10.6 dB apart | −12.6 … −4.8 dB | 42 % |
| De-esser with a threshold (default) | 8.1 dB | −14.1 … −7.5 dB | 38 % |
| **S Leveler** at −12 dB | **5.8 dB** | **−13.1 … −11.3 dB** | 42 % |
| **S Leveler + De-Whistle**, 10 ms lookahead | 6.0 dB | −13.6 … −11.6 dB | **15 %** |

- One setting suits every voice: the six medians land within 2 dB of each other. As recorded they are 8 dB
  apart, after the threshold de-esser 7.
- Cost on the other sounds, S Leveler against the threshold: /t/ −0.23 dB (−0.15), /f/ /th/ −0.10
  (−0.14), vowels −0.07 (−0.09). /ch/ and /j/ are treated like an S: −2.1 dB (−0.8).
- Singing without consonants (six unseen singers), where nothing should happen: at most 0.02 % of the time
  changes by more than 1 dB, in any configuration.
- The S do not become identical: about 2 dB of error remains, mostly from how loud "the voice" is at any
  moment.

**Nothing changes until you switch them on.** With both stages off — the default, and what every existing
session and preset does — the output is bit-identical to v0.2.0 in all 903 cases of an automatic
comparison: 200 presets, every mode, performance, stereo and listening mode, every control at both ends,
60 random combinations of all the controls, six sample rates, several block sizes
([report](Research/Reports/regression_check.md)).

### Real voices the plug-in has never seen

Six speakers from PTDB-TUG (three women, three men), reading sentences that were never used to train
the detector or to calibrate a preset. Phone labels are automatic, from forced alignment of the
sentence texts, and were [checked in three independent ways](Research/Reports/alignment_check.md).

**Detection** ([report](Research/Reports/classifier_fit.md)). *False positives* = share of the time in
which that sound is called a sibilant.

| Detector | Precision | Recall | F1 | False positives on F, V, TH, H | on stop bursts and clicks | on vowels |
|---|---|---|---|---|---|---|
| **v0.3.0** (same detector as v0.2.0) | **0.952** | **0.834** | **0.889** | 1.1 % | 3.0 % | **0.2 %** |
| v0.1.0 | 0.906 | 0.554 | 0.688 | 0.5 % | 3.2 % | 0.5 % |
| Classic: high band above a threshold re voice (best threshold for this test) | 0.356 | 0.679 | 0.467 | 7.3 % | 22.3 % | 16.2 % |

**Effect on the sound**, default settings ([report](Research/Reports/real_speech_ptdb.md)). Change of the
energy above 2 kHz inside each sound, in dB:

| | /s/ | /z/ | /sh/ | /ch/ /j/ | /t/ | /k/ /p/ | /f/ /th/ | Vowels |
|---|---|---|---|---|---|---|---|---|
| **v0.3.0** (same sound as v0.2.0) | **−3.10** | **−2.66** | **−3.56** | −1.02 | −0.27 | −0.03 | −0.09 | −0.13 |
| v0.1.0 | −1.75 | −1.49 | −1.42 | −0.58 | −0.20 | −0.02 | −0.03 | −0.06 |

**Singing.** On 11 minutes of scales, arpeggios and long notes on vowels by six other singers
(VocalSet), where nothing should happen, false events fall from 15.7 per minute in v0.1.0 to **0.09**.

### Processing at equal work

Every processor is set to the **same 3 dB mean reduction of the sibilants**, then everything else is
measured ([report](Research/Reports/processing_benchmark.md)). Values are dB of energy change.

| Processor | Real voices: F, V, TH, H | Stop bursts | Vowels above 3 kHz | Synthetic voices without sibilants: F, TH, H | Stop bursts |
|---|---|---|---|---|---|
| **ZYDA Natural Vocal** | 0.00 | **−0.10** | **−0.06** | **0.00** | **−0.01** |
| ZYDA Intelligent Hybrid | 0.00 | −0.11 | −0.05 | −0.01 | −0.01 |
| ZYDA, guard switched off (ablation) | 0.00 | −0.18 | −0.08 | −0.67 | −0.09 |
| Classic split-band (high-pass sidechain, LR4 split, 4:1) | +0.01 | −0.62 | −0.31 | −1.32 | −0.65 |
| Classic wide-band (same detector, 4:1) | −0.04 | −0.54 | −0.15 | −0.55 | −0.61 |
| High-band / full-band ratio detector (split-band, 4:1) | −0.04 | −0.93 | −0.49 | −2.25 | −1.07 |

What this shows: for the same work on the sibilants, ZYDA changes stop bursts 5–9 times less and the top
end of the vowels 2–8 times less than the classic designs. On these real voices F and TH are too weak to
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

More lookahead also handles the start of a sibilant better. On the unseen real voices, at a fixed
threshold, the reduction above 3 kHz in the first 10 ms of each sibilant grows from −0.4 dB without
lookahead to −0.8 dB with 5 ms and about −0.9 dB from 10 ms on; over the whole sibilant it goes from
−3.3 to about −3.6 dB.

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

- median change on the unseen voices: sibilants **−3.9 dB**, non-sibilant fricatives −0.07 dB, stop
  bursts −0.07 dB, vowels above 3 kHz −0.15 dB;
- 185 of the 200 presets reach their design target within max(1 dB, 25 %). The others stop earlier,
  because of their narrow or side-only processing or because the Intelligibility Guard holds the
  sibilants at their natural level, and their descriptions state the measured value;
- on the unseen voices the result differs from the calibration by +0.1 dB in the median, and by −0.5
  to +1.4 dB for eight presets out of ten.

**12 presets use the new stages** and have no threshold to calibrate: *S Leveler Natural, Even, Soft,
Present, Podcast, Lead Vocal, Live*, *S Leveler and De-Whistle*, and four for De-Whistle alone or with the
default de-esser ([measurements](docs/presets/leveler_presets.md)).

Presets are not verified by listening.

### CPU

Worst case (Intelligent Hybrid, stage 2 on, adaptive-link stereo, 10 ms lookahead clamped per
mode, alternating vowel-like and sibilant-like material), one core of the development machine,
load at the median block time ([report](Research/Reports/perf.md)):

| Performance | 44.1 kHz | 48 kHz | 96 kHz | 192 kHz |
|---|---|---|---|---|
| Zero Latency | 5.0–5.4 % | 5.2–5.7 % | 8.3–8.7 % | 14.9–15.9 % |
| Balanced | 6.3–6.7 % | 6.5–6.8 % | 7.3–10.1 % | 12.4–12.9 % |
| High Quality (STFT 512) | 7.3–8.8 % | 7.8–9.4 % | 8.0–13.4 % | 14.4–25.3 % |
| Ultra (STFT 1024) | 4.6–7.1 % | 4.8–7.7 % | 7.9–13.6 % | 14.7–35.3 % |

S Leveler and De-Whistle together add less than one point at 48 kHz.

The measurements were taken while other builds were running on the same machine, so treat them as
indicative; the mean and the 99th percentile in the report include that interference. The engine
is not yet optimised (no SIMD, double precision, two full analyses in stereo); a lighter
configuration (mono, no stage 2) costs less.

## Installation (Windows)

1. Download `ZYGOTE-DEESS-v0.3.0-windows-x64-VST3.zip` from
   [Releases](https://github.com/ZygoteCode/ZYGOTE-DEESS/releases).
2. Extract it and copy the whole **`ZYGOTE DEESS.vst3`** folder to
   `C:\Program Files\Common Files\VST3\` (administrator rights required).
3. Rescan plug-ins in your host. The plug-in appears as **ZYGOTE DEESS** by **ZygoteCode**
   (category *Fx | Dynamics*). An optional stereo **sidechain** input is available.

Requirements: Windows 10/11 64-bit and a VST3 host. The binary uses the static MSVC runtime, so no
redistributable is needed. It is not code-signed. A standalone application is also provided.

## Quick start

**The easy way** (EASY page):

1. Insert ZYGOTE DEESS on a vocal track and switch on **S LEVELER**.
2. Set **S LEVEL**: how loud an S should be against the voice. −12 dB is a natural, slightly soft S;
   −8 is brighter, −15 softer. The display shows each S as sung and as it comes out.
3. If the voice becomes too uniform, lower **EVENNESS**. If the S whistle, switch on **DE-WHISTLE** and
   set Lookahead to 10 ms.

**With a threshold** (all the other pages, S LEVELER off):

1. The default mode is **Natural Vocal** with the **Balanced** engine and 5 ms of lookahead.
2. Lower **Threshold** until the timeline shows violet reduction on the sibilants only. Listen to
   **Removed (Delta)** to hear what is taken away.
3. If the voice starts to lisp, raise **Natural Sibilance** or **Intelligibility Guard**. If T/K/F
   get caught, raise **Selectivity** or **Fricative / Transient Protection**.
4. Press **LEARN PROFILE** during 20 s of singing or speech to adapt the detector to the voice.

For live use choose **Zero Latency**; for post-production **High Quality** or **Ultra** (linear phase).

## Building from source

Requirements: Visual Studio 2026 with the C++ workload (MSVC, CMake, Ninja), JUCE 9.0.7 and
Catch2 3.16.1 in `External/` (`scripts\fetch_dependencies.ps1`).

```powershell
.\scripts\build.ps1                # Release build of plug-in, tools and tests, then runs all tests
.\scripts\build.ps1 -NoPlugin      # DSP library, tools and DSP tests only
.\scripts\package_release.ps1      # zips the VST3 and the standalone into dist\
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
  - plug-in integration, sessions of earlier versions, presets, every page of the editor, and hosting of
    the built VST3 through JUCE's VST3 host.
- **Bit-exact comparison with the previous release** (`regression_check.py`): 903 cases.
- **Python research harness** (`Research/Python`) driving the production DSP through
  `zygote_render`: phone labels for real speech, labelled synthetic corpus, classifier fit, effect per
  phone on unseen voices, equal-work benchmark, preset calibration. The recordings are not included:
  the [dataset specification](docs/validation/dataset_specification.md) says where they come from.

```powershell
.venv\Scripts\python.exe Research\Python\align_ptdb.py features      # then: train, align (phone labels)
.venv\Scripts\python.exe Research\Python\check_alignment.py         # three checks of the labels
.venv\Scripts\python.exe Research\Python\fit_classifier.py          # trains ZSCE, writes ClassifierModel.h
.venv\Scripts\python.exe Research\Python\validate_real_speech.py    # effect per phone, against v0.1.0
.venv\Scripts\python.exe Research\Python\benchmark_processing.py    # equal-work benchmark + lookahead
.venv\Scripts\python.exe Research\Python\validate_leveler.py        # S Leveler and De-Whistle on unseen voices
.venv\Scripts\python.exe Research\Python\regression_check.py        # bit-exact against the previous release
.venv\Scripts\python.exe Presets\Authoring\factory_presets.py       # calibrates and verifies the 200 presets
.venv\Scripts\python.exe Presets\Authoring\leveler_presets.py       # the 12 presets of the new stages
```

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
  - [DSP formulation](docs/mathematics/dsp_formulation.md).
- Validation:
  - [benchmark strategy](docs/validation/benchmark_strategy.md);
  - [dataset specification](docs/validation/dataset_specification.md);
  - [preset verification](docs/presets/preset_verification.md).
- Project:
  - [decisions](docs/decisions);
  - [technical roadmap](docs/architecture/technical_roadmap.md);
  - [development log](docs/DEVELOPMENT_LOG.md);
  - [changelog](CHANGELOG.md).

## Known limitations

- **Real material:** the real speech is read English from one microphone, with automatic phone labels;
  other microphones, compression and noise are simulated on it. Sung consonants are still synthetic.
- **Affricates:** /ch/ and /j/ are the hardest sounds, 63 % of them are detected.
- **S Leveler:** needs to hear a vowel before it can compare anything; a raised S brings up the noise
  under it; for the first three S it assumes an average voice.
- **De-Whistle:** needs about 10 ms of S to see a whistle, so it works best with 10 ms of lookahead (15 %
  of the long S still whistle; 29 % with no lookahead). It looks between 2.5 and 12 kHz.
- **Not yet done:** listening tests, DAW tests, pluginval, and comparison with commercial
  de-essers. Presets are verified by measurement, not by listening.
- **Lookahead:** without it, the first milliseconds of a sibilant pass, because the detector needs
  time to be sure. Use 10–30 ms when latency allows.
- **Stage 2:** a narrow refinement around the event peak, not a separate detector.
- **Platform:** Windows x64 VST3 and Standalone only; binaries are not code-signed.
- **Patents:** the research found patents on de-essing techniques (`docs/decisions/0006-patents.md`).
  No legal review has been done.

## Data

The classifier coefficients were fitted, and the presets calibrated, on descriptors computed from
**PTDB-TUG** (Graz University of Technology, ODbL 1.0) and **VocalSet** (Wilkins et al., ISMIR 2018,
CC BY 4.0). No recording or label file is included. Full attributions in `THIRD_PARTY_NOTICES.md`.

## License

GNU Affero General Public License v3.0 (see `LICENSE`). Built with JUCE 9 under its AGPLv3 option;
third-party notices in `THIRD_PARTY_NOTICES.md`. Product names mentioned in the documentation
belong to their owners and are used for comparison only.
