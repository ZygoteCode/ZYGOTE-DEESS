# ZYGOTE DEESS

**Intelligent de-esser for vocals and speech — VST3 (Windows x64), C++20 / JUCE.**

ZYGOTE DEESS is built on **ZYDA**, the ZYGOTE Intelligent De-Essing Architecture: it classifies what
the high band of a voice contains (sibilant, non-sibilant fricative, stop burst, vowel, breath,
noise), follows each sibilant as an event in time, and reduces sibilance while an
**Intelligibility Guard** keeps the consonants, transients and harmonics that make a voice
natural.

> **Status: in development (pre-release).** The research phase and the first engine are done;
> measurements, presets and the first release are in progress. See the documentation for what is
> measured and what is not.

## Documentation (Italian)

- Research: [competitive analysis](docs/research/competitive_analysis.md),
  [scientific literature](docs/research/scientific_literature.md),
  [user pain points](docs/research/user_pain_points.md),
  [phonetic and acoustic analysis](docs/research/phonetic_acoustic_analysis.md)
- Validation: [benchmark strategy](docs/validation/benchmark_strategy.md),
  [dataset specification](docs/validation/dataset_specification.md)
- [Technical roadmap](docs/architecture/technical_roadmap.md)

## License

GNU Affero General Public License v3.0 (see `LICENSE`). Built with JUCE 9 under its AGPLv3 option;
third-party notices in `THIRD_PARTY_NOTICES.md`.
