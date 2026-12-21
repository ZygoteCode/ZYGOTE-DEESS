# Changelog

All notable changes to ZYGOTE DEESS are documented here. Versions follow
[Semantic Versioning](https://semver.org/); while the major version is 0 the software is in initial
development and parameters or presets may still change.

## [0.3.0] — 2026-12-21

Every S at the level you choose, without its whistle: two optional stages and a page with three knobs.

> **Upgrading from 0.2.0:** nothing changes until you switch the new stages on. Existing sessions and
> presets open with both off, and with both off the output is bit-identical to 0.2.0.

### Added
- **S Leveler** (off by default). A de-esser with a threshold treats every voice differently and leaves
  loud and soft S far apart. The S Leveler takes the place of the threshold: choose how loud an S should
  be against the voice (**S Level**) and each one gets a single gain that brings it there, as an engineer
  does by hand. **Evenness** keeps some of the natural difference; **Lift Soft S** limits how far a soft S
  is raised.
- **De-Whistle** (off by default). Nearly half of the long S of real voices contain a narrow whistle that
  a de-esser lowers together with everything else, so it still sticks out. De-Whistle finds up to two of
  them and follows them with narrow cuts, only while the S lasts. **Whistle** sets how much of it goes.
- **EASY page**, the first one: two switches, three knobs, and a display of the last 24 S as sung and as
  they leave the plug-in.
- **12 presets** for the new stages (201–212). The 200 existing ones are unchanged.
- The timeline shows what the S Leveler lowers and raises; the frequency display shows its shelf and the
  whistle cuts.

### Changed
- The editor opens on the EASY page the first time, then on the page last used in the session.
- Controls that do nothing with the current switches are dimmed, and their tooltip says why.

### Measured
Six real speakers never used to design the new stages, same settings for all:

| | Loud and soft S in the same voice | Median S of the six voices | Long S that whistle |
|---|---|---|---|
| As recorded | 10.6 dB apart | −12.6 … −4.8 dB | 42 % |
| 0.2.0, default | 8.1 dB | −14.1 … −7.5 dB | 38 % |
| S Leveler at −12 dB | 5.8 dB | −13.1 … −11.3 dB | 42 % |
| S Leveler + De-Whistle, 10 ms lookahead | 6.0 dB | −13.6 … −11.6 dB | 15 % |

- Cost on the other sounds: about that of the threshold de-esser (/t/ −0.23 dB, /f/ /th/ −0.10, vowels
  −0.07). /ch/ and /j/ are treated like an S (−2.1 dB).
- Singing without consonants, six unseen singers: at most 0.02 % of the time changes by more than 1 dB.
- **No regression:** 903 cases (200 presets, every mode and performance, every control at both ends, 60
  random combinations, six sample rates, several block sizes) are bit-identical to 0.2.0 with the new
  stages off. Same latency, no measurable change of CPU load; both stages on add less than one point at
  48 kHz.

### Known limitations
- The S Leveler needs to hear a vowel first, and a raised S brings up the noise under it.
- De-Whistle needs about 10 ms to see a whistle: use 10 ms of lookahead. It looks between 2.5 and 12 kHz.
- Measured, not verified by listening. DAW tests, pluginval and comparison with commercial de-essers are
  still to do.

## [0.2.0] — 2026-12-21

Trained, corrected and calibrated on real voices.

> **Upgrading from 0.1.0:** with the same settings the de-esser now works harder, because it catches
> the sibilants it used to miss. On real voices the default settings remove about 3 dB from an /s/;
> 0.1.0 removed about 1.6 dB. In existing sessions, raise **Threshold** if the result is too strong.

### Changed
- **Sibilance classifier retrained on real speech.** 0.1.0 was trained on synthetic voices only and
  missed 45 % of the sibilant frames of real speakers.
  - Training material: real speech with phone labels (PTDB-TUG, 14 speakers), synthetic voices, and
    real singing on vowels (VocalSet, 14 singers).
  - The model now also sees 8 ms and 30 ms averages of six descriptors and has 16 non-linear units.
    It is still tiny: 734 coefficients, no dependency, no added latency.
- **The reduction follows the energy of the sibilant, not its peak.** Real /s/ sounds are broad and
  their peak jumps between the /sh/ and /s/ regions, so neither region received the full reduction.
  Wide cuts now sit on the energy centre of their region.
- **Faster confirmation of sibilants:** *Event Duration* now defaults to 15 ms (was 25 ms).
- **High Quality and Ultra:** harmonic protection now acts only while the voice is voiced. It used to
  protect the whistling resonances of unvoiced sibilants.
- **All 200 factory presets recalibrated on real voices**, through the recording chain of their
  category, and verified on other real voices.

### Fixed
- Loud, bright sung vowels (belting, forte) no longer trigger the de-esser: from 15.7 to 0.09 false
  events per minute on singers never used in training.
- The legend of the sibilance timeline is readable while the plug-in is reducing.

### Measured
On 6 real speakers and sentences never used in training or calibration (automatic phone labels):

| Sibilant detection | 0.1.0 | 0.2.0 |
|---|---|---|
| Precision | 0.906 | 0.952 |
| Recall | 0.554 | 0.834 |
| F1 | 0.688 | 0.889 |

| Change above 2 kHz, default settings (dB) | 0.1.0 | 0.2.0 |
|---|---|---|
| /s/ | −1.75 | −3.10 |
| /z/ | −1.49 | −2.66 |
| /sh/ | −1.42 | −3.56 |
| /t/ | −0.20 | −0.27 |
| /f/, /th/ | −0.03 | −0.09 |
| Vowels | −0.06 | −0.13 |

At the same 3 dB of work on the sibilants, stop bursts change by −0.10 dB; the classic split-band,
wide-band and ratio designs implemented in this repository change them by −0.54 to −0.93 dB on the
same voices. Presets on unseen voices: median −3.9 dB on sibilants, −0.07 dB on fricatives and stop
bursts; 185 of 200 reach their design target (176 in 0.1.0, on synthetic voices).

### Added
- Research tools: forced alignment of the sentence texts (`align_ptdb.py`) with three independent
  checks of the labels, and a per-phone comparison with the previous release
  (`validate_real_speech.py`).
- Tests: the C++ classifier matches the offline fit, belted vowels are not sibilants, broad sibilants
  are reduced in both regions, whistling sibilants are reduced in the STFT modes.

### Known limitations
- Real speech is read English from one microphone; other recording chains are simulated. Sung
  consonants are still synthetic.
- /ch/ and /j/ are the hardest sounds: 63 % of them are detected.
- Listening tests, DAW tests, pluginval and comparison with commercial de-essers are still to do.

## [0.1.0] — 2026-12-21

First public release (early development).

### Added
- **ZYDA engine** (ZYGOTE Intelligent De-Essing Architecture), JUCE-independent C++20:
  - **ZSCE**: zero-latency analysis on a 4th-order third-octave filterbank (125 Hz–16 kHz).
    Descriptors: spectral moments, flatness, sibilance index, /s/–/sh/ balance, zero-crossing rate,
    YIN voicing, onset, level relative to the voice, noise floor, run length.
  - **ZSCE classifier**: classifies the high band into six acoustic classes (sibilant, non-sibilant
    fricative, voiced, stop burst, breath, silence). It is a multinomial logistic model trained
    offline on labelled material, with deterministic literature-based rules as a reference.
  - **ZTPE**: sibilant events with hysteresis, persistence, phases and duration-based confidence.
  - **ZCFM**: consonant vector.
  - **ZIG (Intelligibility Guard)**: the reduction minimises an intervention cost. The cost combines
    residual sibilance, pushing the sibilant below its natural level, and altering fricatives,
    transients and harmonics; it is solved in closed form.
  - **ZDCE**: separate /s/ and /sh/ regions, a threshold relative to the voice level, soft knee,
    range, maximum reduction, adaptive reduction, stage 2 residual refinement.
  - **ZLPE**: lookahead (0–30 ms, Auto) that is reported to the host and aligns reduction, ramps
    and transient protection with the delayed audio.
  - **ZSSE/ZRPE**:
    - zero-latency IIR dynamic cuts that follow the sibilant peak (bit-exact at unity gain), plus
      split-band and wide-band;
    - a linear-phase STFT spectral engine with harmonic protection (High Quality / Ultra);
    - hybrid processing.
- **10 de-essing modes** (Natural Vocal, Precision Sibilance, Wide Control, Split-Band, Full-Band,
  Intelligent Hybrid, Broadcast, Singing, Aggressive Repair, Creative) that change the engine logic.
- **5 performance modes**: Zero Latency (0 samples, measured), Low Latency, Balanced, High Quality
  (STFT 512) and Ultra (STFT 1024).
- **Stereo modes**: Linked, Independent, Adaptive Link, Mid Only, Side Only, Dual Mono.
- **External sidechain** with blend, sidechain EQ and sidechain listening.
- **Listening tools**, all latency-aligned: Output, Input, Removed (delta), Preserved (what the
  guard kept), Sibilance Only, Residual, Detection. Also gain-matched A/B (Auto Gain).
- **Sibilance Profile** with adaptive statistics of the voice and a 20 s LEARN mode (Custom
  profile saved with the session).
- **GUI** in the ZYGOTE COMP visual style:
  - sibilance timeline (events, probability, per-region reduction, protected consonants, lookahead
    window);
  - frequency display (spectra, detection range, attenuation bands);
  - analysis panel (class probabilities, consonant vector, descriptors, latency, CPU, profile);
  - six control pages.
- **200 factory presets** in 50 categories. Each threshold is calibrated by measurement on a
  reference source for its category, and each preset is verified on sibilants, fricatives, stop
  bursts and the vowel high band.
- **Research and validation**:
  - competitive, scientific and user-complaint research (Italian documentation);
  - labelled synthetic corpus;
  - classifier fit report;
  - real-speech check on PTDB-TUG;
  - equal-work processing benchmark against classic de-essers;
  - lookahead study, preset verification, CPU report.
- **Tests**: unit and integration (Catch2), including latency measured at 6 sample rates × 5
  performance modes, bit-exact transparency, zero allocations, block-size invariance, guard versus
  brute-force minimisation, STFT reconstruction, and hosting of the built VST3.

### Measured (labelled synthetic material unless stated)
- Classifier, held-out test set: sibilant precision 0.984, recall 0.967, F1 0.975. False positives
  are 0.1 % on non-sibilant fricatives and 1.4 % on stop bursts. A classic "high band above a
  threshold" detector scores F1 0.681, with 23.4 % and 17.9 % false positives.
- Real speech (PTDB-TUG, 20 speakers, sentences SA1/SA2): 4.95 confident events per SA1 sentence
  (4 sibilants expected) and 1.45 per SA2 (1 expected).
- Equal work (3 dB sibilant reduction on ordinary voices), compared with the classic split-band,
  wide-band and ratio-detector designs implemented in this repository:

  | Change (dB) | ZYDA | Classic designs |
  |---|---|---|
  | Non-sibilant fricatives | −0.01 | −0.35 to −1.28 |
  | Stop bursts | −0.19 | −1.00 to −1.55 |
  | Sentences without sibilants: fricatives | 0.00 | −0.55 to −2.25 |
  | Sentences without sibilants: stop bursts | −0.08 | −0.61 to −1.07 |

- Presets (200): median change of −4.43 dB on sibilants, −0.02 dB on fricatives, −0.19 dB on stop
  bursts, −0.05 dB on the vowel high band.
- CPU (worst case, stereo, at the median): about 4.4–4.8 % of one core in Zero Latency at 48 kHz,
  5.4–6.2 % in Balanced, 6–13 % in the STFT modes, on a shared development machine.

### Known limitations
- The classifier is trained on synthetic material. On real speech it finds the expected sibilants
  but also produces some extra events on clicks and stop releases. Real phone-labelled speech is
  the next step.
- No listening tests, no DAW tests, no comparison with commercial de-essers yet. Presets are
  verified by measurement, not by listening.
- Windows x64 VST3 and Standalone only; binaries are not code-signed.
