# Changelog

All notable changes to ZYGOTE DEESS are documented here. Versions follow
[Semantic Versioning](https://semver.org/); while the major version is 0 the software is in initial
development and parameters or presets may still change.

## [0.6.0] — 2026-12-25

Neural networks of its own hear every S coming: the first 10 ms are treated like the rest.

> **Upgrading from 0.5.0:** nothing changes until you choose it. The new **Engine** selector opens on *Classic*, the engine of
> 0.5.0, bit for bit (940 cases out of 940); sessions and presets made with an earlier version open with it.

### Added
- **Engine** (top row). *Classic*: the engine of 0.5.0. *Neural*: a small network trained by this project on real voices, which also
  expects how loud each S will be and treats it evenly from its first millisecond, at any latency, Zero Latency included. *Studio*: a
  larger one that hears every S to its end before it is treated, with about 170 ms of latency, for mixing, post-production and
  mastering (in Zero and Low Latency it works as Neural).
- With Neural and Studio the threshold, ratio, knee, range, modes and protections keep their meaning, and the threshold means the same
  with every engine: the network only says what it hears and how sure it is, and the reduction follows from it in closed form. The sound
  passes only through the filters it always did.
- **Listen Ahead** with Neural or Studio uses the larger network too.
- Ten presets: *Neural Vocal Gentle, Natural, Firm*, *Neural Live*, *Neural Podcast*, *Neural S Leveler*, *Studio Vocal Natural, Firm*,
  *Studio Dialogue*, *Studio S Leveler*.

### Changed
- With Neural and Studio, **De-Whistle** cuts only while a sibilant sounds: the peaks of an /f/ or of a breathy /t/ are left alone.

### Fixed
- The timeline and the analysis panel show an S while it leaves the plug-in. With a long latency (Listen Ahead) they showed it as soon
  as it came in, 300 ms before its reduction.
- With the S Leveler, a second offline render without reloading the plug-in could differ from the first in the first milliseconds, by
  0.00002 of full scale at most: its shelf kept the corner frequency of the last S.

### Measured
- On six voices and six singers never used to train, choose or tune anything ([Neural](Research/Reports/engine_neural.md),
  [Studio](Research/Reports/engine_studio.md)): of the 109 measures that can get better or worse against 0.5.0, Neural makes 55 better, 49 the
  same, 5 worse; Studio 59, 44 and 6. With the default settings the first 10 ms of an S go from −0.97 to −3.01 dB (Studio −3.48), /f/ /th/ from
  −0.055 to −0.021 (−0.001), /t/ from −0.058 to −0.067 (−0.050).
- Worse than Classic: /t/ at Zero Latency (−0.059 dB instead of −0.034), whistling S in High Quality with Neural (39 % instead of 37), vowels with
  Studio (−0.088 instead of −0.062), and the level of different voices with the S Leveler at 0 and 5 ms (1 dB further apart).
  Classic stays the default for this reason.
- Drums alone ([50 songs](Research/Reports/music.md)): taken for sibilance 0.8 % of the time by Neural and Studio, 11.4 % by Classic.
- Against eight other de-essers and resonance suppressors at equal work, on six unseen voices ([report](Research/Reports/rivals.md)): in the first
  10 ms of an S, where 0.5.0 lost, Studio takes more than any of them (−2.12 dB; the best of the others −1.87), Neural −1.83 with 5 ms of
  latency and −1.41 with none. /t/ stays at −0.09 dB against −0.23 to −1.56, /f/ /th/ at −0.01 against −0.07 to −0.94.
- In REAPER, eight set-ups, the new engines, Zero Latency and automation included: equal to the offline renderer within rounding, latency
  compensated, also after saving and reopening the project ([report](Research/Reports/reaper.md)).
- The CPU cost of the new engines was not measured; it is higher than that of Classic.

## [0.5.0] — 2026-12-22

Every S heard to its end, cleaner first milliseconds, surround, undo and A/B.

> **Upgrading from 0.4.0:** the default sound changes a little, on purpose: the first milliseconds of a
> sibilant are treated more like the rest of it. On voices never used in the design,
> 5 of the 99 measures that can get better or worse are better than in 0.4.0 and none is worse. Sessions keep
> their settings; the 200 presets were recalibrated. Everything new is off until you choose it.

### Added
- **Listen Ahead** (EASY page, with the S Leveler): 300 ms of latency in exchange for one exact gain per S. The
  S Leveler hears every S to its end, and the voice after it, before the S leaves the plug-in; the first
  milliseconds of each S get the same gain as the rest, and an S is raised only when it is surely an S. For
  mixing and post-production. On unseen voices, against the S Leveler and De-Whistle alone: loud and soft S 6.2 dB
  apart instead of 6.5, 12 % of the long S whistling instead of 19 %, /f/ /th/ −0.08 dB instead of −0.12.
- **Undo / redo** (Ctrl+Z, Ctrl+Shift+Z or Ctrl+Y) and **A/B compare** with copy between slots; a preset load
  and an A/B switch are one step each, and both slots are saved with the session.
- **Surround up to 9.1.6**: each pair of mirrored speakers is treated as a stereo pair, the centre as a mono
  voice, the LFE is only delayed.
- **Draggable detection band**: the edges of the band can be moved in the frequency display; a double click
  puts an edge back to its default.
- Three presets for Listen Ahead: *S Leveler Post Production*, *S Leveler Dialogue Post*, *S Leveler Vocal Post*.

### Changed
- **The first milliseconds of a sibilant.** Inside an event, a rising request now takes from the start the
  level it reaches a lookahead later, instead of its own: the soft start of an S is no longer reduced less
  than the rest. Before the event nothing changes. On unseen voices, with the default settings, the first 10 ms go
  from −0.78 to −0.97 dB (High Quality: −0.79 to −0.98) and no other sound changes beyond the noise margin.
- **Less work for the same sound.** A mono voice on a stereo track, the most common case, is analysed once
  instead of twice, and the engine rests on silence. High Quality and Ultra compute their mask only when it is
  needed. None of this changes a bit of the output. CPU load was not measured again for this version.

### Removed
- The standalone application: ZYGOTE DEESS is a VST3 plug-in only.

### Fixed
- Settings loaded with a session apply from the first sample, without a fade, and the result of a render no
  longer depends on how many silent blocks the host sends before it.
- When the host stops the plug-in and starts it again, nothing heard before the stop comes out, and an offline
  render gives the same file whatever was played before it.
- A block larger than the size the host announced is processed like any other; it used to pass untreated and
  without the latency.

### Measured
- Against eight other de-essers and resonance suppressors at equal work, on six unseen voices
  ([report](Research/Reports/rivals.md)): still the cleanest on consonants (/t/ −0.07 dB against −0.23 to −1.56);
  with Listen Ahead the most even S inside a voice (7.0 dB, the best of the others 7.3) and the fewest whistles
  (10 % of the long S, the best of the others 18 %). It still loses on the first 10 ms of a sibilant.
- In REAPER, five set-ups, automation included: equal to the offline renderer within rounding, latency
  compensated, also after saving and reopening the project ([report](Research/Reports/reaper.md)).
- 186 of the 200 calibrated presets reach their target (185 in 0.4.0).

## [0.4.0] — 2026-12-22

Measured against the de-essers on the market, then improved where it lost, without making anything worse.

> **Upgrading from 0.3.0:** the sound changes a little, on purpose: the reduction no longer spills into the
> vowel after a sibilant, and clear sibilants are caught sooner. Measured on voices never used in the
> design, 27 measures are better than in 0.3.0 and none is worse. The 200 presets were recalibrated.

### Compared
- **Eight other processors at equal work** (nine settings), run in the same offline host: FabFilter Pro-DS, iZotope RX 12 De-ess (classic and spectral), iZotope Nectar 4 DeEsser,
  oeksound soothe2, Accusonus ERA 6 De-Esser, IK Multimedia De Esser, TDR Nova and Airwindows DeEss. Each one is set to
  remove 3 dB from the sibilants of the same calibration voices, then measured on six other voices.

| At equal work, six unseen voices | ZYGOTE DEESS 0.4.0 | the others |
|---|---|---|
| /t/ | −0.08 dB | −0.23 … −1.56 dB |
| /f/ /th/ | −0.04 dB | −0.07 … −0.94 dB |
| Vowels above 3 kHz | −0.05 dB | −0.03 … −1.40 dB |
| Median S of the six voices, with the S Leveler | within 2.1 dB | within 4.5 … 10.9 dB |
| Long S that whistle, with De-Whistle | 14 % | 18 … 39 % |
| S pushed below −17 dB (lisping) | 0 % | 0 … 11 % |
| First 10 ms of a sibilant | −0.50 dB (5 ms of latency) | −0.30 … −1.87 dB (0–43 ms) |
| CPU, one core | 6.5 % | 0.6 … 12.3 % |

ZYGOTE DEESS is the cleanest on the consonants, keeps the vowels as the best do, pushes no sibilant into
lisping, and with the S Leveler gives by far the most even sibilants across voices. It still loses on the
first milliseconds of a sibilant (seven of the other nine reduce more there; the classic ones react at once
to any burst of treble, which is also what costs them on /t/) and on CPU against the classic designs. sonible
smart:deess (licence not active in the host) and the Waves shells (they do not load) are not included.
Full table and settings: `Research/Reports/rivals.md`.

### Changed
- **The reduction no longer spills into the vowel after a sibilant.** Once the audio leaving the plug-in is
  4–10 dB below the top of the sibilant, the release gets up to 30 times faster. The attack and the sibilant
  itself are untouched.
- **Sibilants are caught sooner.** Clear evidence (a high sibilance probability, no sign of a stop burst) no
  longer waits for the 15 ms duration ramp; stop bursts still do. The S Leveler steps aside while a stop
  burst sounds (/st/, /ts/).
- **1.37 times less CPU** on real speech with the default settings: 4.8 % of a core at 48 kHz instead of 6.6 %
  (1.31 times less in Zero Latency, 1.26 with the S Leveler and De-Whistle, 1.14 in High Quality), and faster in
  every mode at 48, 96 and 192 kHz. Part of
  it changes no bit at all: integer divisions out of the ring buffers, two bands per SSE2 instruction, several
  sums side by side. Part of it lets a finished release reach exactly zero, so a gain of 1 is no longer
  computed.
- All 200 presets recalibrated on the new engine.

### Measured on six voices never used in the design (12 sentences each), against 0.3.0
| Default settings | 0.3.0 | 0.4.0 |
|---|---|---|
| Sibilants /s z sh/ (the work) | −3.00 dB | −3.04 dB |
| First 10 ms of a sibilant | −0.63 dB | −0.78 dB |
| /t/ | −0.14 dB | −0.05 dB |
| /f/ /th/ | −0.16 dB | −0.05 dB |
| Vowels above 3 kHz | −0.17 dB | −0.06 dB |

With the S Leveler the first 10 ms of a sibilant go from −1.44 to −1.79 dB, and the six voices end up closer
together. Singing without consonants is unchanged (0.00 % of the time changed by more than 1 dB).
Full report: `Research/Reports/no_regression.md`: of the 99 measures that can get better or worse, 27 are
better, 72 the same, none is worse (10 more only record how much work is done).

**Real songs** (50 MUSDB18 test songs, with their stems): on the full mix, time reduced by more than 1 dB
without a sung sibilant (cymbals, hi-hats, instruments) falls from 0.19 % to 0.12 % by default and from 1.11 %
to 0.73 % with *Mix Bus Firm*.

**A real compressor** (FabFilter Pro-C 2, 4:1) brings the sibilants 5.5 dB closer to the vowels. Put
ZYGOTE DEESS after it: with the S Leveler they end up at the level asked for. On a reverb send (FabFilter
Pro-R 2) it lowers the reverb return above 4 kHz by 2.6 dB (3.1 with the S Leveler).

### Added
- `zygote_host`, an offline VST3 host, and `benchmark_rivals.py`.
- `quality_gate.py`: every measure against the previous release, direction and noise margin included.
- `validate_music.py` (real songs, bus and master), `validate_ensembles.py` (compressor, reverb, doubles and
  choirs), `zygote_profile` (where the CPU goes).

### Known limitations
- /ch/ and /j/: their frication is treated, their release burst is not. It is acoustically a /t/, and catching
  it would hit the /t/ twice as often.
- Doubles and choirs: the detector is cautious, because one singer's S falls on another singer's vowel.
  *Doubled Vocals* presets catch about 20 % of the sibilant time of a double, a whole choir about 2 %.
- Drums alone (without a voice) are taken for sibilance about 11 % of the time (−0.5 dB above 2 kHz).
- Measured, not verified by listening.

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
