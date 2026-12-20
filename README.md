# ZYGOTE DEESS

**Intelligent de-esser for vocals and speech — VST3 (Windows x64), C++20 / JUCE.**

ZYGOTE DEESS is built on **ZYDA**, the ZYGOTE Intelligent De-Essing Architecture. It does not just
compress a filtered band: it classifies what the high band of the voice contains (sibilant,
non-sibilant fricative, stop burst, vowel, breath, noise), follows each sibilant as an event in
time, and reduces sibilance while an **Intelligibility Guard** keeps the consonants, transients and
harmonics that make a voice sound natural — and stops before a voice starts to lisp.

![ZYGOTE DEESS user interface](docs/images/zygote_deess_ui.png)

> **Status: v0.1.0 (early development).** The engine is verified by automated tests and by
> measurements on labelled synthetic material and on real speech (PTDB-TUG). It has **not yet**
> been validated with listening tests, in DAWs, or against commercial de-essers. Every number below
> says what material it comes from.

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
| Dull vocals | Vocal Brightness protection; reductions follow the sibilant peak; no reduction carried into vowels |
| Short events | **Lookahead** that anticipates the event's confidence (0–30 ms, reported to the host) and keeps stop bursts out of the ramp |

## Features

- **ZYDA engine** (JUCE-independent C++20):
  - **ZSCE**: zero-latency 4th-order third-octave analysis. A six-class classifier (multinomial
    logistic regression trained offline, with deterministic literature-based rules as reference).
  - **ZTPE**: sibilant events with phases and duration-based confidence.
  - **ZCFM**: consonant vector.
  - **ZIG**: Intelligibility Guard, a closed-form minimiser of the intervention cost.
  - **ZDCE**: /s/ and /sh/ regions, relative threshold, stage 2.
  - **ZLPE**: lookahead with event anticipation.
  - **ZSSE/ZRPE**: IIR dynamic cuts that follow the sibilant peak, bit-exact at unity gain; dynamic
    shelf; wide band; linear-phase STFT spectral engine with harmonic protection; hybrid.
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
- **200 factory presets** in 50 categories, each calibrated and verified by measurement.
- **GUI** in the ZYGOTE family style:
  - sibilance timeline (events, probability, per-region reduction, protected consonants, lookahead
    window);
  - frequency display (spectra, detection range, attenuation bands);
  - analysis panel (class probabilities, consonant vector, descriptors, latency, CPU, profile);
  - six control pages.

![Preservation page](docs/images/zygote_deess_preservation.png)

## Measured results

### Detection (classifier)

Labelled synthetic corpus, rendered through the production analysis, train and test with
disjoint seeds, speakers and recording chains (1.33 M training rows, 0.51 M test rows,
[report](Research/Reports/classifier_fit.md)). *False positives* = share of frames of a non-sibilant
class called sibilant.

| Detector | Precision | Recall | F1 | False positives on F/TH/H | on stop bursts | on vowels |
|---|---|---|---|---|---|---|
| **ZSCE (learned)** | **0.984** | **0.967** | **0.975** | **0.1 %** | **1.4 %** | **0.1 %** |
| ZSCE (rules) | 0.960 | 0.827 | 0.889 | 1.7 % | 6.8 % | 0.1 % |
| Classic: high band above a threshold re voice (best F1) | 0.649 | 0.715 | 0.681 | 23.4 % | 17.9 % | 7.0 % |

**Real speech** (PTDB-TUG, 20 speakers reading TIMIT sentences SA1 and SA2,
[report](Research/Reports/real_speech_ptdb.md)): the classifier was trained on synthetic material
only. On these sentences it produces **4.95 confident events per SA1 sentence (4 sibilants
expected)** and **1.45 per SA2 (1 expected)**. The sentence count is exact in 48 % of the files and
within ±1 in 70 %. Spectrogram review shows the expected sibilants detected; the extra events come
from lip clicks and stop releases. Frame-level scores against semi-automatic labels are reported
too, but those labels are weak and the scores are lower bounds. Real phone-labelled training data
is the main next step.

### Processing at equal work

Every processor is calibrated to the **same 3 dB mean reduction of the sibilants** on ordinary
voices (category A), then measured on the three categories of the specification. The material is
synthetic and labelled ([report](Research/Reports/processing_benchmark.md)). Category C contains
sentences **without sibilants**, rich in F, TH, H, T, K and P: everything a de-esser should leave
alone. Values are dB of energy change.

| Processor | A: fricatives | A: stop bursts | B (harsh voices): sibilants | B: fricatives | C: fricatives | C: stop bursts |
|---|---|---|---|---|---|---|
| **ZYDA Natural Vocal** | **−0.01** | **−0.19** | −4.75 | **−0.05** | **0.00** | **−0.08** |
| ZYDA Intelligent Hybrid | −0.01 | −0.20 | −4.39 | −0.04 | 0.00 | −0.08 |
| ZYDA, guard switched off (ablation) | −0.06 | −0.29 | −4.62 | −0.30 | −0.29 | −0.28 |
| Classic split-band (high-pass sidechain, LR4 split, 4:1) | −0.48 | −1.00 | −6.48 | −2.79 | −1.31 | −0.64 |
| Classic wide-band (same detector, 4:1) | −0.35 | −1.03 | −11.61 | −3.60 | −0.55 | −0.61 |
| High-band / full-band ratio detector (split-band, 4:1) | −1.28 | −1.55 | −4.24 | −2.37 | −2.25 | −1.07 |

What this shows: at the same sibilant reduction, ZYDA leaves non-sibilant fricatives and stop
bursts **5–100 times less altered** than the classic designs implemented in this repository. Most
of the gain comes from detection; the guard roughly divides the remaining collateral damage by
five. On harsh voices ZYDA reduces more than on ordinary ones, but stops near the natural
sibilance level instead of following the level of the S down. These are reference designs
implemented here, **not** commercial products, and the material is synthetic.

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

More lookahead also means better onset handling: in the benchmark the reduction of the first 10 ms
of each sibilant grows from −0.17 dB (off) to −0.87 dB (30 ms), and on the whole sibilant from
−2.86 to −3.47 dB at a fixed threshold.

### Presets

**200 presets in 50 categories** (natural, bright and dark male/female voices, aggressive / soft /
long / short sibilance, strong S and SH, pop, rock, metal, rap, hip-hop, R&B, EDM, acoustic,
intimate, whisper, spoken word, podcast, broadcast, voiceover, audiobook, streaming, high and low
registers, falsetto, backing, choir, doubled and layered vocals, compressed, saturated, condenser,
dynamic, harsh, vintage, repair, extreme repair, mix bus, dialogue, film, creative, experimental).
Each category has four presets with different purposes: Gentle, Balanced, Firm and a
category-specific one, for example *Podcast Live Zero Latency* or *Long Sibilance Sustained S*.

Every threshold is **calibrated by measurement**: a bisection on a labelled reference source built
for the category (voice, register, brightness, sibilance severity, microphone, compression,
saturation, noise). Every preset is then verified on that source
([catalogue](docs/presets/preset_library.md), [verification](docs/presets/preset_verification.md)).
Over the 200 presets the median changes are: sibilants **−4.43 dB**, non-sibilant fricatives
**−0.02 dB**, stop bursts **−0.19 dB**, vowel high band **−0.05 dB**. 176 of the 200 presets reach
their design target within max(1 dB, 25 %). The others stop earlier, mostly because the
Intelligibility Guard holds the sibilants at their natural level, and their descriptions state the
measured value. Presets are not verified by listening.

### CPU

Worst case (Intelligent Hybrid, stage 2 on, adaptive-link stereo, 10 ms lookahead clamped per
mode, alternating vowel-like and sibilant-like material), one core of the development machine,
load at the median block time ([report](Research/Reports/perf.md)):

| Performance | 44.1 kHz | 48 kHz | 96 kHz | 192 kHz |
|---|---|---|---|---|
| Zero Latency | 4.0–4.7 % | 4.4–4.8 % | 7.3–8.0 % | 13.7–14.7 % |
| Balanced | 5.2–5.7 % | 5.4–6.2 % | 9.9–10.4 % | 19.2–20.9 % |
| High Quality (STFT 512) | 11.2–12.1 % | 12.4–13.3 % | 12.2–20.6 % | 22.5–35.1 % |
| Ultra (STFT 1024) | 5.9–8.4 % | 6.3–8.6 % | 11.5–17.9 % | 21.7–36.0 % |

The measurements were taken while other builds were running on the same machine, so treat them as
indicative; the mean and the 99th percentile in the report include that interference. The engine
is not yet optimised (no SIMD, double precision, two full analyses in stereo); a lighter
configuration (mono, no stage 2) costs less.

## Installation (Windows)

1. Download `ZYGOTE-DEESS-v0.1.0-windows-x64-VST3.zip` from
   [Releases](https://github.com/ZygoteCode/ZYGOTE-DEESS/releases).
2. Extract it and copy the whole **`ZYGOTE DEESS.vst3`** folder to
   `C:\Program Files\Common Files\VST3\` (administrator rights required).
3. Rescan plug-ins in your host. The plug-in appears as **ZYGOTE DEESS** by **ZygoteCode**
   (category *Fx | Dynamics*). An optional stereo **sidechain** input is available.

Requirements: Windows 10/11 64-bit and a VST3 host. The binary uses the static MSVC runtime, so no
redistributable is needed. It is not code-signed. A standalone application is also provided.

## Quick start

1. Insert ZYGOTE DEESS on a vocal track. The default mode is **Natural Vocal** with the
   **Balanced** engine and 5 ms of lookahead.
2. Lower **Threshold** until the timeline shows violet reduction on the sibilants only. Listen to
   **Removed (Delta)** to hear what is taken away.
3. If the voice starts to lisp, raise **Natural Sibilance** or **Intelligibility Guard**. If T/K/F
   get caught, raise **Selectivity** or **Fricative / Transient Protection**.
4. Press **LEARN PROFILE** during 20 s of singing or speech to adapt the detector to the voice.
5. For live use choose **Zero Latency**; for post-production **High Quality** or **Ultra**
   (linear phase).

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
  - zero allocations in the audio callback, block-size invariance, NaN robustness, de-essing
    behaviour;
  - plug-in integration, presets, and hosting of the built VST3 through JUCE's VST3 host.
- **Python research harness** (`Research/Python`) driving the production DSP through
  `zygote_render`: labelled synthetic corpus, classifier fit, real-speech check, equal-work
  benchmark, preset calibration.

```powershell
.venv\Scripts\python.exe Research\Python\fit_classifier.py          # trains ZSCE, writes ClassifierModel.h
.venv\Scripts\python.exe Research\Python\validate_real_speech.py    # PTDB-TUG check (local dataset)
.venv\Scripts\python.exe Research\Python\benchmark_processing.py    # equal-work benchmark + lookahead
.venv\Scripts\python.exe Presets\Authoring\factory_presets.py       # calibrates and verifies the presets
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

- **Classifier:** trained on synthetic material. On real speech it finds the expected sibilants
  but also reacts to some lip clicks and stop releases. Real phone-labelled speech and recordings
  are needed to retrain and validate it.
- **Not yet done:** listening tests, DAW tests, pluginval, and comparison with commercial
  de-essers. Presets are verified by measurement, not by listening.
- **Lookahead:** without it, the first milliseconds of a sibilant pass, because the event
  confidence needs time to build. Use 10–30 ms when latency allows.
- **Stage 2:** a narrow refinement around the event peak, not a separate detector.
- **Platform:** Windows x64 VST3 and Standalone only; binaries are not code-signed.
- **Patents:** the research found patents on de-essing techniques (`docs/decisions/0006-patents.md`).
  No legal review has been done.

## License

GNU Affero General Public License v3.0 (see `LICENSE`). Built with JUCE 9 under its AGPLv3 option;
third-party notices in `THIRD_PARTY_NOTICES.md`. Product names mentioned in the documentation
belong to their owners and are used for comparison only.
