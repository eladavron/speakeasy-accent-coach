# SpeakEasy: Accent Coach — Implementation Plan

> Living plan. Every change the owner decides on is recorded in the
> [Revision history](#12-revision-history) at the end of this file.

> [!TIP]
> Unfamiliar technical terms are explained in the [Glossary](./Glossary.md).

---

## Table of contents

- [1. Problem statement & POC goal](#1-problem-statement--poc-goal)
  - [Project principles (non-negotiable, go first in the README)](#project-principles-non-negotiable-go-first-in-the-readme)
  - [Strict engineering rule](#strict-engineering-rule)
- [2. Key decisions](#2-key-decisions)
- [3. Key research findings that shape the architecture](#3-key-research-findings-that-shape-the-architecture)
- [4. Architecture](#4-architecture)
  - [4.1 Layering](#41-layering)
  - [4.2 Accent profiles (the pluggable language/accent selector)](#42-accent-profiles-the-pluggable-languageaccent-selector)
  - [4.3 Key Dart interfaces (sketch; final names may be refined in Phase 2)](#43-key-dart-interfaces-sketch-final-names-may-be-refined-in-phase-2)
  - [4.4 Scoring pipeline (on device)](#44-scoring-pipeline-on-device)
  - [4.5 Model management](#45-model-management)
  - [4.6 Practice loop (POC and final app UX)](#46-practice-loop-poc-and-final-app-ux)
  - [4.7 Hardware requirements & device support](#47-hardware-requirements--device-support)
- [5. Repository layout (target for the POC)](#5-repository-layout-target-for-the-poc)
- [6. Dependency versions](#6-dependency-versions)
- [7. Dev environment (the maintainer's setup; documented as optional)](#7-dev-environment-the-maintainers-setup-documented-as-optional)
  - [7.1 Dev container (.devcontainer/)](#71-dev-container-devcontainer)
  - [7.2 Windows host (documented in docs/dev-setup.md)](#72-windows-host-documented-in-docsdev-setupmd)
  - [7.3 Contributor-agnostic guarantees](#73-contributor-agnostic-guarantees)
  - [7.4 CI/CD & governance automation (GitHub Actions)](#74-cicd--governance-automation-github-actions)
- [8. Test strategy (self-contained, no emulator or device needed)](#8-test-strategy-self-contained-no-emulator-or-device-needed)
- [9. Phased work breakdown](#9-phased-work-breakdown)
  - [Phase 0: Repository bootstrap & documentation (no app code)](#phase-0-repository-bootstrap--documentation-no-app-code)
  - [Phase 1: Feasibility spikes (throwaway spike/\* branches, never merged)](#phase-1-feasibility-spikes-throwaway-spike-branches-never-merged)
  - [Phase 2: Dev container & Flutter scaffold](#phase-2-dev-container--flutter-scaffold)
  - [Phase 3: Audio I/O, VAD, TTS, model management](#phase-3-audio-io-vad-tts-model-management)
  - [Phase 4: Acoustic model, alignment, GOP, calibration](#phase-4-acoustic-model-alignment-gop-calibration)
  - [Phase 5 (POC slice): Word practice loop → v0.1.0-poc](#phase-5-poc-slice-word-practice-loop--v010-poc)
  - [Post-POC roadmap (keeps the final vision in view; each item becomes a new phase in this plan before work starts)](#post-poc-roadmap-keeps-the-final-vision-in-view-each-item-becomes-a-new-phase-in-this-plan-before-work-starts)
- [10. Risks & mitigations](#10-risks--mitigations)
- [11. Rules for the implementing agent](#11-rules-for-the-implementing-agent)
- [12. Revision history](#12-revision-history)

---

## 1. Problem statement & POC goal

Build a FOSS, 100% local and offline-capable pronunciation and accent-stability coach. It starts with
**General American English** and is designed to grow into other languages and accents through
pluggable G2P, acoustic, and TTS engines.

**First goal (POC):** a working loop. The app shows a word (text + IPA, **no audio**), the user says
it unassisted, and the app scores it per phoneme. If the score is below the success threshold, the
app plays the reference pronunciation and the user tries again, until they reach the threshold. A
"Sound it for me" button lets the user hear the reference at any time as a hint. After that the app grows toward the full vision through further
iterations (sentences, passages, local tracking, multilingual support). Nothing built for the POC
should be throwaway.

### Project principles (non-negotiable, go first in the README)
1. **Always FOSS.** Free and open source. No freemium, ads, or payments to us or to third parties.
   No proprietary components; all code is always available to everyone.
2. **Always Transparent.** Full transparency in development, decision-making, and code changes.
   Major prompts, plans, and decisions (with their reasons) are public in `docs/`.
3. **Always local.** Runs fully offline. Models are bundled or downloaded once by the app (at startup
   or from settings). Once installed they work offline, and no user data ever leaves the device.

### Strict engineering rule
No junk, dead, temporary, shim, or migration code. Every line serves the final intended
functionality. Any unavoidable exception must be clearly marked, documented, scheduled for removal,
and **explicitly approved by the owner** (eladavron). The approved Phase 1 spikes live on throwaway
`spike/*` branches that are never merged.

---

## 2. Key decisions

The current form of each project-level decision, referenced elsewhere in this plan by its ID. Later
revisions may change entries here (see §12). The *Source* column links to the entries in the
append-only [decision log](./02-Decisions.md), which records the question, options, decision, and
reason for each.

| # | Topic | Decision | Source |
|---|---|---|---|
| D1 | POC platforms | **Android** (emulated on the Windows host AVD) **+ Linux desktop** (in the WSL dev container via WSLg). iOS and Web come later. | [5.1](./02-Decisions.md#51-poc-platforms) |
| D2 | Model delivery | **Hybrid:** bundle small assets (Silero VAD, CMUdict, content, phone maps, calibration) and download large models (acoustic, TTS) from a pinned manifest with sha256 checks and license info. | [2.1](./02-Decisions.md#21-model-delivery) |
| D3 | State management / DI | **Riverpod, no code generation.** Engines are providers, tests override them with fakes, and `AsyncValue` covers loading, ready, and error states. | [2.2](./02-Decisions.md#22-state-management--dependency-injection) |
| D4 | POC content | Curated **minimal-pair word lists**, bundled as JSON. Every word is in CMUdict and every pair is validated to differ by exactly one phone. | [5.2](./02-Decisions.md#52-poc-word-source) |
| D5 | Pass rule | Word score ≥ threshold (default **80/100**) **AND** every phone ≥ floor (default **50/100**). Both are user-configurable. | [1.1](./02-Decisions.md#11-pass-rule) |
| D6 | Hosting & license | GitHub `eladavron/speakeasy-accent-coach`, licensed **GPL-3.0-or-later + App Store additional permission** (GPLv3 §7) so iOS distribution stays possible. | [3.1](./02-Decisions.md#31-hosting-and-license) |
| D7 | Spikes | Approved as throwaway `spike/*` branches, never merged. The only lasting output is decision-log entries. | [2.3](./02-Decisions.md#23-feasibility-spikes) |
| D8 | Repo layout | Flutter app in `app/`, Python maintainer tooling in `tools/`, docs in `docs/`. | Plan rev 1 |
| D9 | Contributor freedom | The WSL + dev container + Windows AVD stack is documented as *the maintainer's* setup and is **not required**. Nothing in the build or scripts assumes the container. | [Prompt 0.0](./prompts/0.0-Initial.md) |
| D10 | Practice loop order | **Speak first:** no audio before the first attempt; the reference plays on failure or via the "Sound it for me" hint. See [§4.6](#46-practice-loop-poc-and-final-app-ux). | [1.2](./02-Decisions.md#12-practice-loop-order) |
| D11 | Hardware | Recommended minimums, store-level enforcement, and runtime self-checks. See [§4.7](#47-hardware-requirements--device-support). | Plan rev 1 |
| D12 | CI/CD & governance | Required PR checks, an automated principles guard, and a tag/manual release pipeline. See [§7.4](#74-cicd--governance-automation-github-actions). | [3.2](./02-Decisions.md#32-cicd-and-governance), [3.3](./02-Decisions.md#33-lean-ci-governance), [4.16](./02-Decisions.md#416-link-and-numbering-integrity), [4.18](./02-Decisions.md#418-enforced-decision-log-entry-format) |

---

## 3. Key research findings that shape the architecture

1. **`sherpa_onnx`** provides Silero VAD, offline TTS (Kokoro, Piper/VITS, with a `speed`
   parameter), and Android, iOS, Linux, and Web support. It does **not** expose the frame-level
   CTC log-probability matrix that GOP needs. Its forced aligner is Kaldi-GMM, not CTC. Therefore **the
   acoustic model runs through ONNX Runtime directly**, and sherpa is used for VAD and TTS only.
2. **Native library conflict risk.** sherpa bundles `libonnxruntime.so`, and adding a second ORT
   package can produce duplicates or ABI mismatches. Spike S1 settles the strategy (see §9, Phase 1).
3. **Acoustic model:** **ZIPA-small CR-CTC** (`anyspeech/zipa-small-crctc-500k`). It has 64M
   parameters, a **~70.7 MB INT8 ONNX** file, outputs 127 IPA tokens, uses an 80-bin fbank input with
   a 20 ms output frame step, and is licensed **CC-BY-4.0** (attribution required). It is
   multilingual and trained on diverse speakers, so the same model also serves future languages.
   Alternatives: `bookbot/wav2vec2-ljspeech-gruut` (single speaker, poor generalization) and
   `facebook/wav2vec2-*-espeak-cv-ft` (~316 MB INT8, too big for now).
4. **GOP method:** CTC **segmentation-free GOP** (Cao et al., Interspeech 2024; extended in
   arXiv 2507.16838). It scores each phone by comparing the full-sequence CTC likelihood with
   substituted or deleted variants, which avoids trusting a single Viterbi boundary. Candidate
   restriction via phonological clusters (Parikh et al., 2025) keeps longer utterances cheap later.
   Viterbi forced alignment is still computed for timing and visual feedback.
5. **TTS:** Kokoro-82M (Apache-2.0). The sherpa INT8 packages are en-v0_19 at ~103 MB and
   multi-lang v1.0 at ~132 MB. Piper en_US LJSpeech medium INT8 is ~21 MB (dataset is public domain;
   the voice weights' license must be verified). Spike S3 picks the default.
6. **Audio:** `record` (BSD-3, PCM16 streaming on all platforms) for capture. `flutter_soloud`
   (MIT, plays in-memory PCM/WAV on Android, Linux, iOS, and Web, with playback speed control) for
   playback.
7. **Toolchain:** current stable Flutter/Dart with the Android toolchain it recommends. Pinned
   versions for all dependencies are in §6.
8. **Data licenses:** CMUdict is BSD-style (keep its notice). speechocean762 is Apache-2.0
   (Mandarin-L1 speakers only, so calibration may not generalize. Thresholds stay configurable).
9. **WSL ↔ Windows AVD:** use a single **Windows-host ADB server**. The container's ADB client
   reaches it through `ADB_SERVER_SOCKET=tcp:<host>:5037`, and platform-tools versions must match on
   both sides. (`adb connect` is the wrong tool for this.)

---

## 4. Architecture

### 4.1 Layering
```mermaid
flowchart TB
    subgraph UI["UI — features/*"]
        direction LR
        Setup[Model setup] ~~~ Picker[Minimal-pair picker] ~~~ Practice[Practice screen] ~~~ SettingsUI[Settings]
    end

    subgraph State["State — Riverpod providers & Notifiers"]
        direction LR
        PC[PracticeController] ~~~ MSP[ModelStore provider] ~~~ SP[Settings provider] ~~~ EP[Engine providers]
    end

    subgraph Domain["Domain interfaces — engines/*, audio/*, model_store/*"]
        direction LR
        G2P[G2PEngine] ~~~ TTS[TtsEngine] ~~~ VAD[VoiceActivityDetector] ~~~ SE[ScoringEngine] ~~~ AM[AcousticModel] ~~~ REC[AudioRecorder] ~~~ PLY[AudioPlayer] ~~~ MS[ModelStore]
    end

    subgraph Impl["POC implementations"]
        direction LR
        CMU[CmuDictG2PEngine] ~~~ STTS[SherpaTtsEngine] ~~~ SVAD[SherpaSileroVad] ~~~ GOP[CtcGopScoringEngine] ~~~ ZIPA[ZipaAcousticModel] ~~~ RREC[RecordAudioRecorder] ~~~ SPLY[SoloudAudioPlayer] ~~~ MMS[ManifestModelStore]
    end

    UI -->|"watches / calls"| State
    State -->|"depends only on interfaces"| Domain
    Domain -.->|"implemented by"| Impl
```
- UI never touches an implementation directly; it only uses interfaces via providers. Tests
  override the engine providers with fakes.
- `CtcGopScoringEngine` uses an `AcousticModel` (ZIPA in the POC) internally; see §4.4.
- `dart:ffi` and native packages are confined to implementation files, which keeps the later Web
  port (conditional imports) contained.
- Heavy compute (fbank, ORT inference, GOP) runs in a **long-lived worker isolate** that owns the
  ORT session. Sessions can't cross isolates.

### 4.2 Accent profiles (the pluggable language/accent selector)
`AccentProfile` is a plain data record that ties together everything an accent needs:
`id` (`en-US-GA`), display name, `g2pEngineId`, phone inventory (IPA), `ttsVoiceId`,
`acousticModelId`, phone-map asset, calibration asset, and content asset paths. The POC ships one
profile, which keeps the multilingual future a matter of adding data plus engine implementations,
not refactoring.

### 4.3 Key Dart interfaces (sketch; final names may be refined in Phase 2)
```dart
/// A phone in an accent's inventory, represented canonically in IPA.
final class Phone { final String ipa; const Phone(this.ipa); }

enum Stress { none, primary, secondary }
final class PhoneToken { final Phone phone; final Stress stress; }
final class Pronunciation { final List<PhoneToken> phones; final String source; } // e.g. "cmudict"

abstract interface class G2PEngine {
  String get id;
  /// All known pronunciation variants; empty if out-of-vocabulary.
  Future<List<Pronunciation>> pronounce(String word);
}

final class AudioClip { final Float32List samples; final int sampleRate; } // mono

abstract interface class TtsEngine {
  Future<AudioClip> synthesize(String text, {double speed = 1.0});
}

abstract interface class VoiceActivityDetector {
  AudioClip trimSilence(AudioClip clip);
  /// Emits speechStart / speechEnd for hands-free endpointing while recording.
  Stream<VadEvent> watch(Stream<Float32List> pcm16kChunks);
}

/// Frame-level log-posteriors, T x V, over the model's token inventory.
final class Emissions { final Float32List logProbs; final int frames; final int vocab;
                        final int blankId; final Duration frameStep; }

abstract interface class AcousticModel {
  String get id;
  TokenInventory get inventory;
  Future<Emissions> computeEmissions(AudioClip clip16k);
}

final class PhoneAssessment { final PhoneToken expected; final double score; // 0..100
  final double rawGop; final Duration start, end; final Phone? closestCompetitor; }
final class PronunciationAssessment { final double score; final Pronunciation matched;
  final List<PhoneAssessment> phones; }

abstract interface class ScoringEngine {
  Future<PronunciationAssessment> assess({required AudioClip audio,
                                          required List<Pronunciation> expected});
}
```
Pluggability: `ScoringEngine` is the swap point for future GOPT, XLS-R/MMS, or other models.
`CtcGopScoringEngine` is composed of `AcousticModel` + `PhoneMap` + `CtcAligner` + `GopCalculator` +
`ScoreCalibration`.

### 4.4 Scoring pipeline (on device)
1. **Capture** 16 kHz mono PCM16 with `record`, converted to Float32. VAD endpointing auto-stops
   after ~0.8 s of trailing silence (max length 5 s for words). A manual stop is also available.
2. **Trim** leading and trailing silence with Silero VAD, keeping ~100 ms padding.
3. **Frontend:** a Kaldi-compatible 80-bin log-mel fbank implemented in Dart. Parameters must
   exactly match ZIPA's training frontend (read from sherpa `scripts/zipa/test.py` and verified in
   S4). A golden test checks it against Python `kaldi-native-fbank`.
4. **Inference:** ZIPA ONNX runs to produce `Emissions` (log-softmax, 20 ms frames).
5. **Phone map:** each canonical IPA phone of the accent maps to a sequence of one or more ZIPA tokens
   (affricates and diphthongs may span two). Data lives in
   `assets/models/zipa-small/phone_map.en-US-GA.json` and is generated and validated by `tools/`.
6. **For each pronunciation variant**, the variant with the best total log-likelihood is chosen as
   `matched` (this handles CMUdict alternates):
   - **CTC forward** computes $\log P(L \mid X)$ in log space, where $L$ is the expected phone
     sequence and $X$ the audio.
   - **Viterbi forced alignment** (blank-interleaved trellis) gives per-phone frame spans for timing
     and UI.
   - **Segmentation-free GOP** gives each phone $p_i$ a score $\mathrm{LPP}(p_i)$ (formula below the
     list) and its closest competitor $\arg\max_{q \neq p_i} P(L^{i \to q} \mid X)$. The cost is
     $O(N \cdot |C| \cdot T \cdot S)$ for $N$ phones, $T$ frames, and $S$ trellis states, which is
     trivial for words. The candidate set will be restricted (phonological clusters) when sentences
     arrive.
7. **Calibration:** each phone's score is $100 \cdot \sigma(a \cdot \mathrm{LPP}(p_i) + b)$, with
   $(a, b)$ fit by logistic regression on speechocean762 phone-accuracy labels (offline, in
   `tools/eval`). The result ships as `calibration.en-US-GA.json` next to the model. The word score
   is the mean of its phone scores.
8. **Pass rule (D5)** lives in the practice domain, not in the scoring engine.

**GOP formula (step 6):**

$$
\mathrm{LPP}(p_i) = \log P(L \mid X) - \log \sum_{q \in C_i \cup \lbrace \varnothing \rbrace} P(L^{i \to q} \mid X)
$$

$C_i$ is the accent's phone inventory (including $p_i$ itself), $\varnothing$ stands for deletion,
and $L^{i \to q}$ is $L$ with phone $i$ replaced by $q$ (or deleted).

> **Known accuracy caveat to track:** General American allophones such as flapping (`water` → [ɾ])
> are not in CMUdict. That barely matters for POC monosyllables. The sentences tier will add an
> accent-profile **phonological variant rules** step that generates accepted alternates.

### 4.5 Model management
- The bundled `assets/models/manifest.json` describes each downloadable model: `id`, `version`,
  `urls[]` (tried in order, pinned to immutable upstream release or commit URLs), `sha256`,
  `sizeBytes`, `archive` (`none`/`tar.bz2`), `files[]`, `license`, `attribution`, `homepage`.
- `ManifestModelStore` downloads to `<appSupport>/models/<id>/<version>/` via a `.part` file. It
  verifies sha256, extracts in an isolate, and marks the model installed atomically. After that
  there is no network access.
- The setup screen lists the required models with sizes and licenses, asks for consent, then shows
  download progress, retry, and errors.
- Bundled assets: `silero_vad.onnx` (MIT, ~2 MB), CMUdict (pinned commit), content JSON, phone
  maps, and calibration files.
- An in-app **Licenses** screen uses Flutter `LicenseRegistry`, extended with model and data
  licenses (ZIPA CC-BY-4.0 attribution, CMUdict, Kokoro, sherpa-onnx).

### 4.6 Practice loop (POC and final app UX)
**Speak first, listen after failing (owner decision D10).** The first attempt at each word is
*unassisted* so it measures the user's natural accent drift without priming it. This deliberately
replaces the original spec's "listen-before-speak" default. Listen-first returns post-POC only as an
opt-in setting.

```mermaid
stateDiagram-v2
    [*] --> awaitingAttempt: new word
    awaitingAttempt --> recording: Record
    awaitingAttempt --> playingReference: Sound it for me
    playingReference --> awaitingAttempt
    recording --> scoring: speech ended
    scoring --> passed: pass rule met
    scoring --> failed: below threshold
    failed --> playingReference: auto-replay
    passed --> [*]: Next
    note right of awaitingAttempt
        Text + IPA only
        Skip always available
    end note
```
- `PracticeController` (a Riverpod `Notifier`) implements this state machine.
- **New word:** show the word and IPA *without* playing audio. (Post-POC: the opt-in setting
  "Automatically play pronunciation before first attempt" adds an `awaitingAttempt → playingReference`
  transition when a new word appears. It isn't built in the POC.)
- **"Sound it for me"** is always available as a hint. Using it before the first attempt marks
  that attempt as **assisted**. Each attempt records `assisted: bool` so future progress tracking
  can report unassisted first-attempt scores as the natural-drift metric.
- **On fail** (below the D5 threshold): show color-coded IPA phone chips plus a "closest sound"
  hint for weak phones, then **automatically play the reference**. From the 2nd failure onward the
  replay uses the configured slow speed (default 0.75×). Then return to `awaitingAttempt`.
- **On pass:** celebrate and offer *Next*. *Skip* is always available. The attempt count is shown.
- After at least one attempt, "Play my recording" and "Play reference" allow side-by-side
  comparison.
- POC settings (persisted with `shared_preferences`): threshold, phone floor, reference speed, and
  slow replay speed.
- Content flow: the **minimal-pair picker** lists the available minimal-pair sets. Each set
  targets one sound contrast, for example /i/ vs /ɪ/ (*sheep/ship*, *leave/live*). The user picks a
  set and practices its words in sequence.

### 4.7 Hardware requirements & device support
Running models locally limits the supported hardware, mainly through RAM, CPU speed (latency), and
storage. The chosen models are small, so the bar is budget phones from roughly the last 6–7 years,
not flagships.

| Resource | Estimated need (to be measured in S1/S3 and Phase 4) | Why |
|---|---|---|
| CPU/ABI | 64-bit ARM (`arm64-v8a`), plus `x86_64` for emulators and Chromebooks | Google Play already requires 64-bit; dropping 32-bit `armeabi-v7a` halves native-library size and test matrix. |
| RAM | Minimum **3 GB**, recommended **4 GB+** | ZIPA INT8 (~71 MB) + Kokoro INT8 (~100 MB) + ORT arenas + Flutter ≈ 300–500 MB peak. 2 GB devices risk being killed by the OS. |
| Storage | ~**400 MB** free | ~250 MB of models installed + app + temporary archive during download. |
| OS | Android **7.0 (API 24)+** (final value per plugin requirements); iOS per the Flutter minimum when added | Toolchain / plugin minimums. |
| Latency targets | Scoring a word ≤ **1 s**, reference TTS ≤ **1.5 s** on a mid-range 2020 phone | Keeps the loop responsive. Synthesized reference audio is cached per word and speed. |

#### Enforcement
App stores can enforce some requirements, but not all:
- **Google Play:**
  - Enforceable via the manifest and build: `minSdk`, ABIs (Play only serves devices matching the
    app's native libraries), and `<uses-feature android:name="android.hardware.microphone"
    android:required="true">`.
  - In **Play Console → Device catalog**, exclusion rules can filter by **RAM** and
    **System-on-Chip**, or by individual device model.
  - Not enforceable: actual performance. Play has no CPU-speed filter.
- **Apple App Store:** `UIRequiredDeviceCapabilities` supports `arm64` and
  `iphone-ipad-minimum-performance-a12` (A12 chip or newer, roughly iPhone XS / 2018+). There is no
  RAM filter. **Requirements can only be kept or relaxed in later updates, never tightened**, so
  they must be chosen carefully at the first iOS release.
- **F-Droid / GitHub releases / sideloading:** nothing is enforceable at install time.

#### Runtime self-checks (store-independent)
- On the setup screen, check free storage before downloading, and check total RAM (with a warning
  below the minimum).
- After install, run a one-time **benchmark** that scores a bundled fixture clip. If the measured
  latency exceeds the targets, show a clear warning and suggest the "lite" configuration.
- **Lite configuration:** the pluggable `TtsEngine` allows a smaller voice (Piper ~21 MB) for
  low-end devices. It uses the same interfaces with a different `AccentProfile` voice choice, not a
  separate code path.
- Document the minimum and recommended specs in the README. A decision-log entry records the measured
  numbers and the chosen store filters.

---

## 5. Repository layout (target for the POC)
```
speakeasy-accent-coach/
├── .devcontainer/{devcontainer.json, Dockerfile, post-create.sh}
├── .github/
│   ├── workflows/{ci.yml, principles.yml, release.yml}
│   ├── PULL_REQUEST_TEMPLATE.md, dependabot.yml
│   └── copilot-instructions.md   # principles & rules for AI-assisted review/coding
├── REUSE.toml                    # SPDX licensing for files that can't carry headers
├── LICENSE                       # GPL-3.0 full text
├── LICENSE-ADDITIONAL-PERMISSIONS.md   # GPLv3 §7 App Store permission
├── THIRD_PARTY_NOTICES.md        # sherpa-onnx, ORT, ZIPA (CC-BY-4.0), Kokoro/Piper, CMUdict, Silero, etc.
├── README.md  CONTRIBUTING.md
├── docs/
│   ├── 01-Plan.md                # this plan + Revision history
│   ├── 02-Decisions.md           # append-only decision log: question, options, decision, why
│   ├── Glossary.md               # technical terms explained
│   ├── dev-setup.md              # maintainer stack (WSL/devcontainer/Windows AVD) + generic alternatives
│   ├── manual-test-checklist.md  # live E2E checks on AVD + Linux
│   └── prompts/N.M-<Name>.md     # major prompts (N = phase, M = order within phase)
├── app/                          # Flutter app, package `speakeasy`
│   ├── pubspec.yaml              # environment.flutter pins the SDK version (single source of truth)
│   ├── analysis_options.yaml
│   ├── assets/{models/manifest.json, models/vad/, models/zipa-small/, g2p/en-US/, content/en-US/}
│   ├── lib/
│   │   ├── main.dart, app.dart
│   │   ├── core/          # AudioClip, Phone, Pronunciation, AccentProfile, wav codec
│   │   ├── engines/{g2p, tts, vad, acoustic, alignment, scoring}/
│   │   ├── audio/         # recorder + player interfaces & impls
│   │   ├── model_store/   # manifest, downloader, installed-model registry
│   │   ├── content/       # minimal-pair repository
│   │   ├── settings/
│   │   ├── features/{setup, pair_picker, practice}/
│   │   └── providers.dart
│   ├── test/              # mirrors lib/, + test/fixtures/ (wav, emissions, golden JSON)
│   └── android/, linux/   # only these platforms for POC
└── tools/                        # Python maintainer tooling (uv + pyproject; pip also works)
    ├── pyproject.toml, uv.lock
    ├── speakeasy_tools/
    │   ├── content/      # build+validate minimal pairs (YAML source → app JSON)
    │   ├── models/       # manifest generation (sha256/size), phone-map builder/validator
    │   ├── reference/    # numpy reference: fbank, CTC forward/Viterbi, GOP → golden fixtures
    │   ├── eval/         # speechocean762 evaluation + calibration fitting
    │   └── ci/           # principles guard: license allowlist, denylist, network-import guard, permissions, markers
    ├── sources/          # hand-curated inputs (e.g. en-US-GA minimal_pairs.yaml)
    └── tests/
```
**Python/Dart overlap:** Python runs the *offline* calibration and evaluation on
thousands of utterances and generates golden fixtures. Dart runs it *on device*. Golden tests keep
the two in parity. The overlap is intentional.

---

## 6. Dependency versions

Versions were researched on 2026-12-19. Re-verify them at implementation time and record any
changes in the revision history.

| Area | Package / tool | Version |
|---|---|---|
| SDK | Flutter / Dart | 3.50.3 / 3.14.3 |
| Android | JDK / AGP / Gradle / compileSdk / minSdk | 17 / 9.3.1 / 9.5.0 / 36 / 24 (confirm vs plugins) |
| Speech | `sherpa_onnx` | 2.0.4 |
| ONNX | `flutter_onnxruntime` | 1.10.0 (**pending S1**; fallback: own FFI binding) |
| Audio | `record` / `flutter_soloud` | 7.2.0 / 5.6.0 |
| State | `flutter_riverpod` | latest stable 3.x |
| Misc | `path_provider`, `shared_preferences`, `http`, `crypto`, `archive` | latest stable |
| Lints | `flutter_lints` (+ stricter rules) | latest |
| Python | Python / uv / numpy / onnxruntime / kaldi-native-fbank / scikit-learn / datasets / pyyaml / pytest / ruff | 3.14 / latest |
| Models | ZIPA-small CR-CTC INT8, Kokoro INT8 (S3), Silero VAD | pinned by sha256 in manifest |

Torch is not needed for the reference implementations (numpy + ORT). If any model export becomes
necessary it goes in `tools/models/` with CPU-only torch as an optional extra.

---

## 7. Dev environment (the maintainer's setup; documented as optional)

### 7.1 Dev container (`.devcontainer/`)
- **Base:** Ubuntu 24.04. Non-root `vscode` user with UID/GID matching the WSL user.
- **Install:** git, curl, unzip, xz-utils, zip, clang, cmake, ninja-build, pkg-config,
  libgtk-3-dev, liblzma-dev, libstdc++-dev, libpulse (WSLg audio), openjdk-17-jdk, and `uv`.
  Python 3.14 is installed through `uv python install`, at the version in `tools/.python-version`
  (Ubuntu 24.04 ships only 3.12).
- **Flutter:** cloned at the version read from `app/pubspec.yaml` `environment.flutter` (the
  Dockerfile `COPY`s it as the single source of truth).
- **Android SDK:** cmdline-tools, `platforms;android-36`, matching build-tools, the NDK and CMake
  versions required by Flutter/`flutter_soloud`. **platform-tools are downloaded by pinned version**
  (`ARG ANDROID_PLATFORM_TOOLS_VERSION`) so they match the Windows host's.
- **Named volumes** for the pub cache, Gradle cache, and uv cache.
- **devcontainer.json:**
  - `runArgs: ["--network=host"]`.
  - Mounts `/tmp/.X11-unix` and `/mnt/wslg`.
  - `containerEnv`: `DISPLAY`, `WAYLAND_DISPLAY`, `XDG_RUNTIME_DIR=/mnt/wslg/runtime-dir`,
    `PULSE_SERVER=unix:/mnt/wslg/PulseServer`, and
    `ADB_SERVER_SOCKET=${localEnv:SPEAKEASY_ADB_SERVER_SOCKET:tcp:127.0.0.1:5037}`.
  - Extensions: Dart-Code.flutter, ms-python.python, charliermarsh.ruff.
- **post-create.sh:** `flutter precache --android --linux`, `flutter pub get` in `app/`, and
  `uv sync` in `tools/`.

### 7.2 Windows host (documented in `docs/dev-setup.md`)
- Repo lives on the WSL ext4 filesystem (`~/repos/...`), never `/mnt/c`.
- `.wslconfig` uses `networkingMode=mirrored`. With `--network=host`, the container shares WSL's
  namespace, so `127.0.0.1:5037` reaches the Windows ADB server. The fallback is the NAT host IP
  with the ADB server listening on that interface only, plus a scoped firewall rule. Never expose
  ADB to the LAN.
- Windows install: cmdline-tools, **the same platform-tools version**, emulator, and the
  `system-images;android-36;google_apis;x86_64` image. Create an AVD and enable WHPX/Hyper-V.
- Mic: launch the emulator with `-allow-host-audio`, or enable "Virtual microphone uses host audio
  input" in the emulator's Extended Controls.
- Run `adb start-server` on Windows. Verify with `adb devices` and `flutter devices` inside the
  container.
- A physical phone connected to the Windows ADB server works the same way and is recommended for
  realistic mic and performance checks.

### 7.3 Contributor-agnostic guarantees
- Plain `flutter` and `uv`/`pip` commands only. No container-only paths or scripts.
- The README lists generic prerequisites (Flutter, Android SDK, Python 3.14) and points to
  `dev-setup.md` for the maintainer's stack as one option.

### 7.4 CI/CD & governance automation (GitHub Actions)
All workflows use only standard tools, so contributors can run every check locally with the same
commands (documented in `CONTRIBUTING.md`). Third-party actions are pinned by commit SHA.
Dependabot keeps actions, pub, and pip dependencies current.

**PR checks (`.github/workflows/ci.yml`, on `pull_request` and push to `main`; all required to merge):**
- `app`: `dart format --set-exit-if-changed`, `flutter analyze`, and `flutter test` with coverage
  summary. The Flutter version is read from the pubspec.
- `tools`: `ruff check`, `ruff format --check`, and `pytest`.
- `consistency`: regenerated content JSON, phone maps, and the model manifest must equal the
  committed ones.

**Principles and guidelines guard (`.github/workflows/principles.yml`, PRs; required).**
Many of the principles can be checked mechanically:

| Principle / rule | Automated check |
|---|---|
| Always FOSS: dependencies | Dependency **license allowlist**. A `tools/` script resolves the licenses of every pub package (`pubspec.lock` + package metadata) and Python package, then fails on anything outside the GPL-3.0-compatible allowlist (MIT, BSD, Apache-2.0, ISC, Zlib, MPL-2.0, GPL/LGPL-3.0, ...). |
| Always FOSS: no proprietary or tracking SDKs | **Denylist** of packages and Gradle artifacts (Firebase, Google Play Services, analytics, ads, crash reporters, billing/IAP SDKs, ...), checked against `pubspec.lock` and the resolved Android dependency tree. |
| Always FOSS: models and data | Every model manifest entry must have a license in the model-license allowlist (Apache-2.0, MIT, CC-BY-4.0, CC0, public domain, ...), plus attribution and sha256. |
| Always local: no data leaves the device | (a) **Network import guard**: only files under `app/lib/model_store/` may import networking (`package:http`, `dart:io` `HttpClient`, sockets). (b) **Android permission allowlist**: the merged manifest may only contain `RECORD_AUDIO` and `INTERNET` (the latter used solely for model download). |
| Always Transparent: licensing | `reuse lint` (FSFE REUSE spec). Every file has an SPDX license header or a `REUSE.toml` entry. |
| Always Transparent: docs integrity | A `tools/ci` docs check: every relative link and `#anchor` in `docs/` resolves (using GitHub's heading-anchor algorithm), numbered sections and decision-log entries have no gaps, each main doc's table of contents matches its headings, and every decision-log entry follows the log's entry format (questions with their options, decision, why, and affects nested under them, in order). |
| No junk or temporary code | Scan for `TODO`/`FIXME`/`HACK`/`XXX` (disallowed) and for `TEMPORARY(` markers, which must reference an approval (`TEMPORARY(approved: decision N.M)`). Lints for mechanically recognizable junk: ruff `ERA` (commented-out code) and `T20` (stray `print`) in `tools/`; the Dart analyzer's unused-code warnings and `avoid_print` (from `flutter_lints`) in `app/`. |
| Secrets | `gitleaks` scan, plus GitHub secret scanning / push protection enabled in repo settings. |

**What can't be fully automated**, such as whether code is "junk" or a design honors the
principles, is covered by:
- A **PR template** with a principles checklist (FOSS, local-only, no temporary code, docs
  updated, tests added).
- `.github/copilot-instructions.md`, which states the principles and rules, including a concrete
  junk-code checklist, so AI-assisted reviews and coding agents apply them.
- **Automatic Copilot code review** of every pull request to `main` and every new push to it,
  configured with a repository ruleset that also **requires conversation resolution before
  merging**. Every Copilot finding must be fixed or explicitly dismissed; Copilot's verdict itself
  doesn't gate merges, because LLM reviews can miss junk and flag false positives. The owner is the
  final reviewer.

**Release pipeline (`.github/workflows/release.yml`):**
- **Trigger:** push of a `v*` tag (for example `v0.1.0-poc`), or `workflow_dispatch` (manual; can
  build a pre-release from any ref without tagging).
- **Steps:**
  1. Run the full CI and principles checks first.
  2. Build a release-signed Android **APK** (per-ABI splits) and **AAB**, and a **Linux x64
     tarball**. The signing keystore comes from GitHub encrypted secrets, which the owner creates;
     no secrets live in the repo.
  3. Generate a changelog from the commit history (`git-cliff`; commits follow Conventional
     Commits by convention), a **SHA256SUMS** file, and an
     **SBOM** (CycloneDX).
  4. Create a GitHub Release with all artifacts. Tags with a pre-release suffix are marked as
     pre-release.
- **Later (post-POC, each with its own feature doc):** Google Play upload to the internal track
  (Gradle Play Publisher / fastlane), F-Droid metadata and reproducible-build verification (F-Droid
  builds from source itself), and iOS/TestFlight once iOS is added.

---

## 8. Test strategy (self-contained, no emulator or device needed)
- **Dart unit tests:** ARPABET→IPA mapping, CMUdict parsing and variants, content loading and
  validation, WAV codec, fbank vs. Python golden values (tolerance ~1e-3), CTC forward vs.
  brute-force path enumeration on tiny inputs, Viterbi alignment vs. Python golden, GOP vs. Python
  golden, calibration math, pass rule, manifest parsing, and the downloader (fake HTTP client,
  sha mismatch, interrupted download, atomic install).
- **Engine composition tests:** `CtcGopScoringEngine` fed fixture `Emissions` (generated offline by
  `tools/reference` running ZIPA on fixture WAVs), so no ORT is needed in tests.
- **Controller tests:** `PracticeController` state machine with fake engines (handwritten fakes,
  no mocking library) covering: no audio on a new word, hint → assisted flag, pass, fail→auto-replay→retry, slow replay from the 2nd failure, and skip.
- **Widget tests:** setup/download screen, minimal-pair picker, practice screen states, IPA phone chips
  colored by score, and the settings screen.
- **Model-in-the-loop tests** (tagged `model`, skipped unless the model files are present): real ORT
  inference on fixture WAVs against Python-produced emissions.
- **Python:** pytest for the content builder (one-phone-difference validation), phone-map
  validation, the reference algorithms, and manifest generation.
- **Fixture audio licensing:** use speechocean762 clips (Apache-2.0) and/or our own TTS output only.
  Record provenance in `test/fixtures/README.md`.
- **Live E2E** (manual, `docs/manual-test-checklist.md`): Windows AVD mic, Linux/WSLg mic, model
  download, offline mode (airplane mode after install), and the full practice loop.

---

## 9. Phased work breakdown

Each phase has a matching **GitHub Milestone**. Its PRs are assigned to it, and closing it marks the
phase done. Each ends with: all tests green, docs updated (decision-log entries for any
owner decisions, a plan revision entry if the owner changed the plan), conventional commits pushed,
and the owner's review before the next one starts.

### Phase 0: Repository bootstrap & documentation (no app code)
1. `git init`, set remote `https://github.com/eladavron/speakeasy-accent-coach.git`, use the `main`
   branch, and add `.gitignore` (Flutter, Android, Python, IDE) and `.gitattributes` (LF, binary
   assets, Git LFS not needed yet).
2. `LICENSE` (GPL-3.0 text) and `LICENSE-ADDITIONAL-PERMISSIONS.md`, which drafts the GPLv3 §7
   App Store permission. **The owner reviews the wording** (flag: not legal advice). SPDX header
   convention: `GPL-3.0-or-later WITH LicenseRef-AppStore-Exception`.
3. `docs/01-Plan.md` (this plan + Revision history) and `docs/02-Decisions.md` (the decision log,
   seeded with the planning-session decisions).
4. `README.md`, in this order:
   - **Principles & philosophy** (the three principles in §1).
   - Status (pre-POC).
   - Disclaimers: written entirely with AI but designed, reviewed, and tested by an experienced
     software engineer; the author is not a linguist and phonetic accuracy may be limited.
   - How it works (pipeline summary).
   - Getting started (generic prerequisites; the maintainer's stack is optional).
   - Contributing and transparency conventions (`docs/` layout).
   - License.
5. `CONTRIBUTING.md`: the no-junk-code rule, the docs conventions (plan, decision log, prompts), how to run
   tests, and how to run every CI/principles check locally.
6. **Governance & CI foundation** (§7.4), limited to checks that already apply to a docs-only repo:
   - `tools/` Python project (uv, ruff, pytest) with `speakeasy_tools/ci/`: TODO/`TEMPORARY(`
     marker scan and the docs integrity check (links, numbering, TOCs), with pytest coverage.
   - `principles.yml` running REUSE lint, the marker scan, the docs integrity check, and gitleaks.
   - `ci.yml` with the `tools` job.
   - PR template, `dependabot.yml` (github-actions + pip), and
     `.github/copilot-instructions.md`.
   - SPDX headers / `REUSE.toml`.
   - GitHub Milestones for Phases 0–5.
   - Repo settings to apply manually: branch protection on `main` with required
     checks, automatic Copilot code review with required conversation resolution (a ruleset),
     secret scanning, and push protection.
7. The first commit and push happen **after the owner approves** the Phase 0 files.

### Phase 1: Feasibility spikes (throwaway `spike/*` branches, never merged)
- **S1 ORT coexistence.** A minimal Flutter app with `sherpa_onnx` (VAD + TTS) and ZIPA run via
  `flutter_onnxruntime`, on the **x86_64 Windows AVD** and **Linux desktop**.
  - Check: duplicate `libonnxruntime.so` handling (Gradle `pickFirst` on the newer ORT, since the
    ORT C API is backward-compatible), both consumers working at runtime, x86_64 ABI availability
    for all plugins, and the Linux bundle `lib/` collisions.
  - Measure inference latency and peak RAM for a 2 s clip (input to §4.7 and the hardware decision in Phase 5). Also run on
    a physical mid/low-range phone if available, since the x86_64 emulator isn't representative.
  - If it fails, evaluate option B: our own thin `ffigen` binding over `onnxruntime_c_api.h`, using
    sherpa's bundled ORT.
  - Option C, an upstream sherpa-onnx PR exposing CTC log-probs, is noted as the long-term ideal.
  - Output: decision-log entry **ONNX runtime strategy**.
- **S2 Audio I/O.** `record` PCM16 16 kHz mono streaming plus `flutter_soloud` playback, on the AVD
  (host mic routing) and Linux/WSLg (PulseAudio in the container). Output: decision-log entry **audio stack**
  and the container env/mount details confirmed.
- **S3 TTS voice.** Compare Kokoro en-v0_19 INT8, Kokoro multi-lang v1.0 INT8, and Piper LJSpeech
  medium on quality for isolated words, latency and peak RAM (AVD + physical phone if available),
  size, and *verified weight license*. Also decide whether Piper becomes the "lite" voice (§4.7).
  Output: decision-log entry **TTS default**.
- **S4 ZIPA sanity (Python).** Confirm the frontend parameters, frame step, and token inventory.
  Greedy-decode some speechocean762 clips. Draft the en-US-GA IPA→ZIPA token map and check
  coverage. Output: decision-log entry **acoustic model & frontend**.
- Update `docs/01-Plan.md` (versions, decisions) with a revision-history entry. Delete the spike
  branches.

### Phase 2: Dev container & Flutter scaffold
1. `.devcontainer/` per §7.1, and `docs/dev-setup.md` per §7.2. Verify: container builds,
   `adb devices` sees the Windows AVD, and `flutter doctor` is clean for Android and Linux.
2. `flutter create --platforms=android,linux --org com.eladavron --project-name speakeasy app`.
   **The application ID `com.eladavron.speakeasy` (decision 3.12) is permanent once published.**
   Remove the template counter code. Pin the Flutter version in the pubspec. Set Android minSdk
   and compileSdk per the S1 findings.
3. **Claim the application ID on Google Play.** The owner opens a Google Play developer account,
   creates the release signing keystore, and uploads the first build, signed with it, to the
   internal testing track, enrolling the keystore as the Play App Signing key. This reserves the
   application ID, and Google Play, GitHub Releases, and F-Droid builds share one signature, so
   users can switch between them without reinstalling. The keystore never enters the repository.
4. `analysis_options.yaml` (`flutter_lints` + strict casts, inference, and raw types).
5. Core types and engine interfaces (§4.3), `AccentProfile` + the `en-US-GA` profile, provider
   wiring, and the app shell (`ProviderScope`, theme, navigation). Each screen and route is added in
   the phase that implements it, with no placeholder screens. The Phase 2 home screen is the real
   home (active accent profile + navigation hub), which later phases extend.
6. CI: the `app` job in `ci.yml`. Extend the principles guard with the pub **license allowlist**,
   the **proprietary-SDK denylist** (pub + resolved Gradle deps), the **network-import guard**, and
   the **Android permission allowlist** (merged manifest). Add `pub` to Dependabot. Declare
   `android.hardware.microphone` as required, and set ABI filters to arm64-v8a + x86_64.
7. Tests: interface-level unit tests where logic exists, and an app-shell widget test.

### Phase 3: Audio I/O, VAD, TTS, model management
1. `core/wav`: PCM16↔Float32 and WAV encode/decode (+ tests).
2. `RecordAudioRecorder` (stream, 16 kHz mono, permission handling) and `SoloudAudioPlayer` (play an
   `AudioClip`, stop, speed).
3. `SherpaSileroVad` (bundled model): `trimSilence` + `watch` endpointing.
4. `model_store`: manifest schema, downloader (progress, sha256, atomic install, retry), installed
   registry, and setup screen (consent, sizes, licenses, progress, **free-storage and total-RAM
   checks** per §4.7). Manifest entries for the ZIPA and TTS models, generated with real sha256
   values. Add the **model-license allowlist** check on the manifest to the principles guard.
5. `SherpaTtsEngine` with the S3 voice and a speed parameter.
6. **Content:** `tools/sources/en-US-GA/minimal_pairs.yaml`. Start with ~8 contrasts × ~6 pairs:
   /i/–/ɪ/, /æ/–/ɛ/, /θ/–/s/, /ð/–/d/, /v/–/w/, /f/–/v/, /p/–/b/, /l/–/r/, prioritizing high
   functional load and common L1 transfer. The builder validates that both words are in CMUdict
   and differ by exactly one phone (any variant), then emits `app/assets/content/en-US/minimal_pairs.json`.
   Dart `ContentRepository` loads it.
7. **G2P:** bundle CMUdict (pinned commit, notice kept). `CmuDictG2PEngine` parses in an isolate
   and returns all variants with stress. `ArpabetToIpa` uses the General American mapping
   (AH0→ə, AH1/2→ʌ, ER0→ɚ, ER1/2→ɝ, etc.).
8. Minimal-pair picker screen + practice screen v1: shows the word with its IPA (no automatic audio,
   per D10), *Sound it for me*, *Record* with VAD auto-stop, and *Play mine*. All final-feature
   functionality, no debug screens. Scoring plugs in during Phases 4 and 5.
9. Licenses screen with model/data license registration.
10. Tests: per §8. Manual checklist on the AVD and Linux.

### Phase 4: Acoustic model, alignment, GOP, calibration
1. **Phone map:** `tools/models/phone_map.py` generates and validates the en-US-GA IPA→ZIPA token
   map. A Dart test asserts full inventory coverage.
2. **Reference + fixtures:** a numpy reference for fbank (via kaldi-native-fbank), CTC
   forward/Viterbi, and GOP-SF. It runs ZIPA via Python ORT on fixture WAVs and writes golden JSON
   and emission fixtures into `app/test/fixtures/`.
3. **Dart implementations:** `Fbank` (FFT, mel banks, Kaldi options), `ZipaAcousticModel` (worker
   isolate + ORT per the ONNX runtime decision), `CtcAligner` (forward + Viterbi, log space), `GopCalculator`
   (substitution + deletion candidates), `ScoreCalibration`, and `CtcGopScoringEngine`
   (variant selection + aggregation).
4. **Calibration:** `tools/eval` runs the identical pipeline on speechocean762 (Apache-2.0). It fits
   `(a, b)` per accent/model, reports correlation with human phone scores (PCC) in a
   decision-log entry, and emits `calibration.en-US-GA.json`.
5. Tests: per §8, Dart vs. Python golden parity.

### Phase 5 (POC slice): Word practice loop → `v0.1.0-poc`
1. `PracticeController` state machine (§4.6, D10) using the real `ScoringEngine`: speak first,
   hint button with the `assisted` flag, auto-play on fail, slow replay from the 2nd failure.
2. Feedback UI: score badge, IPA phone chips (green ≥ threshold, amber ≥ floor, red < floor),
   closest-sound hint, play reference / play mine, attempt counter, next/skip.
3. Settings screen (threshold, floor, speeds) persisted via `shared_preferences`.
4. **Device benchmark** (§4.7): after model install, score a bundled fixture clip, compare against
   the latency targets, and warn plus offer the lite voice if slow. Record the **hardware
   requirements** decision with measured numbers and the chosen Play/App Store filters. Add minimum and
   recommended specs to the README.
5. Controller and widget tests. Complete the manual E2E checklist on the AVD and Linux, including
   **offline mode after model install**.
6. **Release pipeline** (`release.yml`, §7.4). The owner adds the release signing keystore
   (Phase 2) to GitHub secrets. Dry-run via `workflow_dispatch`.
7. Update the README (status, screenshots) and the plan revision history. Tag `v0.1.0-poc` after
   the owner's sign-off, which triggers the first GitHub Release.

### Post-POC roadmap (keeps the final vision in view; each item becomes a new phase in this plan before work starts)
1. Local progress tracking (SQLite via drift): attempts, per-phone weakness stats, spaced
   repetition, and an **accent-drift trend** built from unassisted first-attempt scores (D10).
   Also the opt-in setting **"Automatically play pronunciation before first attempt"** (default off;
   D10).
2. **Pronunciation hints, stage 1: sound-level hints.** Turn the Phase 5 "closest sound" hint into
   concrete advice on *what* to change, e.g. "You said /s/; for /θ/, put your tongue tip between
   your teeth", or "You dropped the final /t/".
   - An articulatory feature table for every phone (place, manner, voicing; vowel height,
     backness, rounding), bundled as data (e.g. derived from PanPhon, MIT).
   - Hint templates keyed on the feature difference between the expected phone and its closest
     competitor, plus hand-written overrides for common learner contrasts. Hints belong to the
     `AccentProfile`, since advice depends on the target accent.
   - Deletion hints from GOP's deletion candidate.
   - A confidence gate: a hint is shown only when the competitor clearly beats the expected phone,
     because a wrong hint is worse than none.
   - No new models or dependencies; a `tools/` script validates the table and templates.
3. **Sentences tier:**
   - Text normalization (numbers, abbreviations, homographs).
   - Multi-word alignment with word-level aggregation.
   - Connected-speech and allophone variant rules (flapping, reductions, linking).
   - Insertion detection, which also enables insertion hints ("You added a sound after /k/").
   - Candidate restriction for GOP.
4. **Pronunciation hints, stage 2: stress and length hints**, e.g. "Stress the second syllable:
   re-CORD" or "Make the vowel in *sheep* longer".
   - A pitch tracker (e.g. YIN) in Dart, reused by the passages tier.
   - Syllable prominence from loudness, duration, and pitch, compared with CMUdict's lexical stress.
   - Duration hints comparing the user's aligned phone durations with the aligned reference audio.
   - Calibration against speechocean762's word-level stress scores.
5. **Passages tier:** Rainbow/Caterpillar/North Wind passages (verify public-domain status),
   VAD-segmented long-form alignment, F0/duration prosody, and fluency metrics. Feedback drills down
   from passage to sentence, word, and phone. Adds intonation and rhythm hints (e.g. "Your voice
   should rise at the end of the question"), built on the stage 2 prosody features.
6. OOV G2P on device (g2p_en seq2seq ported to ONNX, or Phonetisaurus). User-captured phrases with
   shadowing and waveform/stress comparison.
7. Optional GOPT scoring engine trained on speechocean762.
8. Multilingual and accent expansion: new `AccentProfile`s and Epitran-derived lexicons (generated
   offline in `tools/`). ZIPA already covers many languages. XLS-R/MMS is an option.
9. **Pronunciation hints, stage 3: articulation-quality hints**, e.g. "Open your mouth more" or
   "Less puff of air on the /p/". Needs measurements below the phone level (vowel formants via
   LPC, aspiration/voice-onset time). Research-heavy and noisier; pursued only once stages 1–2 are
   reliable.
10. iOS (respecting the App Store permission) and Web (onnxruntime-web, sherpa WASM).
11. LLM-generated targeted prompts with G2P QA (local models only, per the principles).
12. Optional self-hosted local server mode (from the original spec), low priority.
13. Upstream sherpa-onnx contribution (CTC log-prob API) to remove the separate ORT dependency if
    the ONNX runtime decision chose a workaround.
14. Store distribution: Google Play (internal → production tracks, Device catalog RAM/SoC
    exclusions per the hardware decision), F-Droid (reproducible builds), App Store (capabilities fixed at first
    release, since they can only be relaxed later).

---

## 10. Risks & mitigations

| Risk | Mitigation |
|---|---|
| ORT duplicate or ABI conflict | S1 before any scaffold. Option B (own FFI over sherpa's ORT). Option C upstream. |
| x86_64 emulator perf/mic quality not representative | Also test on a physical phone through the same Windows ADB server. Keep scoring thresholds configurable. |
| GOP calibration from Mandarin-L1 data doesn't generalize | Report PCC in the decision log. Thresholds are user-configurable. Revisit with more data or GOPT. |
| CMUdict lacks GA allophones (flaps, reductions) | Little effect on POC words. Variant rules planned for the sentences tier. |
| Pronunciation hints that are wrong or misleading | Show a hint only when the closest competitor clearly beats the expected phone (confidence gate); calibrate on speechocean762; prefer no hint over a wrong one. |
| Low-end devices too slow or low on RAM | §4.7: store filters where possible, runtime storage/RAM checks, latency benchmark, lite voice. The hardware decision records the measured minimums. |
| Kokoro too slow or large on low-end devices | S3 compares it with Piper. `TtsEngine` is pluggable. Cache synthesized reference audio per word and speed. |
| Model URLs disappear upstream | sha-pinned `urls[]` list. Add our own GitHub release mirror (licenses permit with attribution) if needed. |
| License wording for the App Store exception | Owner review. Not legal advice. Consider consulting FSF/SFC resources. |

---

## 11. Rules for the implementing agent
- Implement **one phase at a time**. Run all self-contained tests before declaring it
  done, and stop for owner review.
- Never add debug-only screens, placeholder implementations, commented-out code, or TODO-driven
  stubs. If something unavoidable is temporary, mark it `// TEMPORARY(approved: decision N.M)`,
  document it, and get explicit owner approval first.
- **Decisions:** whenever you ask the owner to decide something, also ask **why**, saying which
  question each "why" is about. Record decisions in `docs/02-Decisions.md` following its
  [Rules](./02-Decisions.md#rules), and update §2 if a key decision changes.
- **Revisions:** each owner-approved set of plan changes gets one revision-history entry (a short
  summary plus the related decision IDs). Corrections of an agent's mistakes or misunderstandings,
  and formatting-only changes, get no entry.
- The plan describes intent, not progress. Never update it to reflect work already done.
- Every main doc in `docs/` (everything except prompts) has a **Table of contents** at its head.
  Whenever you edit one, update its TOC so it matches the current headings and their link anchors.
- **Link and numbering integrity:** whenever a heading or entry is renamed, renumbered, moved, or
  removed, update every link to it across `docs/`, and keep numbering gap-free. The docs integrity
  check (§7.4) enforces this.
- **Verify doc edits:** after editing a doc, re-read the resulting diff and confirm it follows the
  doc's format, such as the decision log's [entry format](./02-Decisions.md#entry-format). Editing
  tools can silently re-indent text. The docs integrity check (§7.4) enforces the entry format.
- All documents must render fully on **GitHub** first (GitHub Flavored Markdown, GitHub's math and
  Mermaid support). Extra support for specific editors such as VS Code is optional but allowed,
  and never at the expense of GitHub rendering.
- **Progress** is tracked with GitHub Milestones (one per phase; PRs assigned to them).
  Use GitHub Issues only for bugs and ideas, not for plan steps. No project boards.
- **Major prompts** are saved as `docs/prompts/N.M-<Name>.md`, where N is the phase, M the prompt's
  order within that phase, and the name's first word is capitalized like the main docs (e.g.
  `0.0-Initial.md`, the project's initial prompt, or `0.1-Bootstrap.md`). A major prompt is a
  session's initial prompt or any later prompt that introduces a big or important change. Minor
  iterative follow-up prompts are not recorded.
- Detailed planning for a post-POC roadmap item is added inline to this plan as a new phase (with a
  revision entry), never as a separate plan file.
- Each pull request covers one topic and is squash-merged; its title follows Conventional Commits,
  since it becomes the commit message on `main`. Phase and code work always goes through a pull
  request; only small, low-impact changes are pushed directly to `main`, one topic per commit.
  Commits include the `Co-authored-by: Copilot` trailer. Never commit secrets or model binaries
  larger than the bundled small assets.

---

## 12. Revision history
| Rev | Date | Change |
|---|---|---|
| 1 | 2026-12-19 | Initial plan, reviewed and approved by the owner (decisions 1.1–5.2). |
| 2 | 2026-12-26 | Pronunciation hints added to the post-POC roadmap in three stages (sound-level, stress and length, articulation quality), with intonation hints in the passages tier (decision 1.3; §9 roadmap, §10). |
| 3 | 2026-12-26 | Python for `tools/` raised from 3.12 to 3.14 (decision 2.4; §6, §7.1, §7.3). |
| 4 | 2026-12-26 | Junk-code detection beyond markers: automatic Copilot code review with required conversation resolution, a junk-code checklist for reviewers, and junk-code lints (decision 3.8; §7.4, §9 Phase 0). |
| 5 | 2026-12-26 | One topic per pull request, squash-merged, with a Conventional Commits title; phase and code work always goes through a pull request, and only small changes are pushed directly (decisions 3.9, 3.10; §11). |
| 6 | 2026-12-26 | The docs integrity check enforces the decision log's entry format, and agents verify their doc edits against the doc's format (decision 4.18; §7.4, §11). |
| 7 | 2026-12-26 | The application ID is claimed on Google Play in Phase 2, with the owner's release signing key, created then and shared by every distribution channel. CONTRIBUTING no longer has a checklist of the repository settings, which the plan still specifies (decisions 3.11, 4.19; §9 Phases 0, 2, and 5). |
| 8 | 2026-12-26 | Whenever an agent asks the owner why, it says which question the "why" is about (decision 4.20; §11). |
| 9 | 2026-12-26 | The application ID is `com.eladavron.speakeasy`, and the Flutter package is `speakeasy` (decision 3.12; §5, §9 Phase 2). |
