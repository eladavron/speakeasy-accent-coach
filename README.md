# SpeakEasy: Accent Coach

A free, open-source pronunciation and accent coach that runs entirely on your device. It is built
for advanced speakers who want to stabilize and maintain a target accent, even under the cognitive
load of a workday. It starts with **General American English** and is designed to grow into other
languages and accents.

## Principles & philosophy

These principles are non-negotiable and guide every decision in the project.

1. **Always FOSS.** Free and open source. No freemium, no ads, and no payments, either to us or to
   third parties. No proprietary components: all of the code is always available to everyone.
2. **Always Transparent.** Development, decision-making, and code changes happen in the open. The
   major prompts, plans, and decisions behind every feature, with the reasons for them, are public
   in [`docs/`](docs/).
3. **Always local.** The app runs fully offline. Models are either bundled with the app or
   downloaded once by the app itself. Once they're installed everything works offline, and no user
   data ever leaves your device.

## Status

**Pre-POC.** The repository, documentation, and governance tooling are in place. The app itself
doesn't exist yet. The first milestone is a proof of concept for single words: the app shows a
word, you say it, it scores your pronunciation sound by sound, and it plays the correct
pronunciation until you reach the success threshold. See the
[implementation plan](docs/01-Plan.md#9-phased-work-breakdown) for the roadmap.

## Disclaimers

- **Written with AI, engineered by a human.** The code was written entirely with AI, but it was
  thoroughly designed, reviewed, and tested by its author, an experienced software engineer.
- **Not a linguist.** The author is not a linguist. The app's phonetic accuracy may have
  limitations, and its scores are guidance, not an expert assessment.

## How it works

Many speech apps use speech recognition (e.g. Whisper), which silently "auto-corrects" a
mispronounced word into the word you meant. SpeakEasy doesn't. It already knows what you were
asked to say, and measures how well each sound matches it:

```mermaid
flowchart LR
    Mic[Record 16 kHz audio] --> VAD[Trim silence]
    VAD --> AM[Acoustic model: per-frame sound probabilities]
    Word[Target word] --> G2P[Pronunciation dictionary: expected sounds]
    AM --> GOP[Alignment + Goodness of Pronunciation]
    G2P --> GOP
    GOP --> Score[Score per sound + overall]
    Score --> TTS[Play the reference pronunciation if needed]
```

All of this runs on your device, using open models through ONNX Runtime and
[sherpa-onnx](https://github.com/k2-fsa/sherpa-onnx). The
[plan](docs/01-Plan.md#4-architecture) describes the architecture, and the
[glossary](docs/Glossary.md) explains the terms.

## Getting started

There is no app to build yet. The repository currently contains the documentation and the Python
maintainer tooling in [`tools/`](tools/). Generic prerequisites:

- [Python](https://www.python.org/) 3.14 and [uv](https://docs.astral.sh/uv/) (plain `pip` works
  too) for `tools/`.
- Later: [Flutter](https://flutter.dev/) and the Android SDK for the app.

[CONTRIBUTING.md](CONTRIBUTING.md#running-tests-and-checks-locally) explains how to run every test
and check locally.

The maintainer works in WSL 2 with a dev container and an Android emulator on the Windows host (see
[plan §7](docs/01-Plan.md#7-dev-environment-the-maintainers-setup-documented-as-optional)). That's
just one option and **not a requirement**: the project only uses standard `flutter`, `uv`, and
`pip` commands, so use whatever OS, editor, and setup you like.

## Contributing & transparency

Contributions are welcome. Please read [CONTRIBUTING.md](CONTRIBUTING.md) first. Everything about
how the project is planned and decided lives in [`docs/`](docs/):

| Document | Contents |
|---|---|
| [`docs/01-Plan.md`](docs/01-Plan.md) | The implementation plan and its revision history. |
| [`docs/02-Decisions.md`](docs/02-Decisions.md) | Every project decision: the question, the options, the decision, and why. |
| [`docs/Glossary.md`](docs/Glossary.md) | Linguistics and speech-technology terms explained. |
| [`docs/prompts/`](docs/prompts/) | The major AI prompts that drove each phase, verbatim. |

## License

Copyright © 2026 Elad Avron and contributors; each contributor owns the copyright on their
contributions.

SpeakEasy: Accent Coach is licensed under the [GNU General Public License v3.0 or later](LICENSE),
with an [additional permission](LICENSE-ADDITIONAL-PERMISSIONS.md) (GPLv3 §7) that allows
distribution through app stores, as long as the app is free of charge (no price, ads, or in-app
purchases) and its source stays freely available
(SPDX: `GPL-3.0-or-later WITH LicenseRef-AppStore-Exception`). Third-party models and data keep
their own licenses. The project follows the [REUSE](https://reuse.software/) specification.
