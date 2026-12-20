# Changelog

All notable changes to ZYGOTE DEESS are documented here. Versions follow
[Semantic Versioning](https://semver.org/); while the major version is 0 the software is in initial
development and parameters or presets may still change.

## [0.1.0] — 2026-12-20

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

### Known limitations
- The classifier is trained on synthetic material. On real speech it finds the expected sibilants
  but also produces some extra events on clicks and stop releases. Real phone-labelled speech is
  the next step.
- No listening tests, no DAW tests, no comparison with commercial de-essers yet. Presets are
  verified by measurement, not by listening.
- Windows x64 VST3 and Standalone only; binaries are not code-signed.
