# Decision Log

Record of every project decision the owner (eladavron) makes: what was asked, the options, the
decision, and **why**. The current state of each key decision is summarized in
[01-Plan.md §2](./01-Plan.md#2-key-decisions).

## Table of contents

- [Rules](#rules)
- [Entry format](#entry-format)
- [Decisions](#decisions)
  - [1. Product & UX](#1-product--ux)
  - [2. Technology & Architecture](#2-technology--architecture)
  - [3. Project, Licensing & Engineering Process](#3-project-licensing--engineering-process)
  - [4. Documentation & Decision Process](#4-documentation--decision-process)
  - [5. POC](#5-poc)

## Rules

- Each entry records its **origin** (an owner request or an agent question), the **questions** the
  agent asked, and the resulting **decisions**. Owner requests are paraphrased. Questions the
  owner asks, and explanations given in reply, are not recorded.
- Decisions that arise from the same owner request or agent question share one entry.
- Every decision sits next to the question that produced it: a decision that answers a question is
  nested under that question. Decisions that came straight from an owner request, without a
  question, go under **Resulting Decisions**.
- List **Options** only when there were real alternatives to choose between, not for yes/no or
  "pick any of these" questions.
- Every decision has its own **Why**. If the owner gives no reason, record "No reason recorded."
- Don't log local-only decisions: ones with no lasting effect on the project, such as decisions
  about the agent's working session or temporary working arrangements, or corrections of the
  agent's mistakes.
- Entries are grouped into the categories below and numbered `category.entry` (e.g. `1.2`). The
  log is append-only: a new entry goes at the end of its category with the next number in that
  category. The category set is fixed; adding or changing a category is itself an owner decision.
- Categories: 1. Product & UX (final-product behavior); 2. Technology & Architecture;
  3. Project, Licensing & Engineering Process; 4. Documentation & Decision Process; 5. POC
  (decisions that apply only to the POC).
- Past entries are never edited, except to supply missing reasons and context, improve phrasing,
  correct spelling and grammar, or mark them as superseded.
- Each decision lists what it **Affects**: links to the doc sections it changed (omitted if none).
- A changed decision gets a new entry whose decision names the entry it supersedes ("Supersedes
  N.M" in its **Affects**). The superseded decision is struck through, with a link to the overriding entry:
  `~~old decision~~ Superseded by [N.M](#anchor).` If every decision in an entry is superseded,
  its title is struck through too.
- Keep the **Table of contents** (sections and categories) current whenever they change.

## Entry format

```
#### N.M Title
- **Date:** YYYY-MM-DD
- **Origin:** Owner request: <short paraphrase>
  (or) Agent question
- **Questions:** (every question the agent asked; omit if none)
  - <question>
    - **Options:** (only if there were real alternatives)
      - <option>
    - **Decision:** <what the owner decided>
    - **Why:** <owner's reason>
    - **Affects:** <links to affected docs sections; "Supersedes N.M" when applicable; omit if none>
- **Resulting Decisions:** (decisions made without a question; omit if none)
  - **Decision:** <what the owner decided>
  - **Why:** <owner's reason>
  - **Affects:** <links to affected docs sections; "Supersedes N.M" when applicable; omit if none>
```

---

## Decisions

### 1. Product & UX

#### 1.1 Pass rule
- **Date:** 2026-12-19
- **Origin:** Agent question
- **Questions:**
  - How is "good enough" pronunciation decided?
    - **Options:**
      - Word score ≥ threshold AND no phoneme below a floor
      - Word score only
    - **Decision:** Word score ≥ configurable threshold (default 80/100) AND no phoneme below a floor
      (default 50/100).
    - **Why:** It matches the owner's intuition of what "good enough" means.
    - **Affects:** [Plan §2, D5 (Pass rule)](./01-Plan.md#2-key-decisions).

#### 1.2 Practice loop order
- **Date:** 2026-12-19
- **Origin:** Owner request: show a new word without sounding it, so the user's first attempt is
  unassisted, with a hint button and an opt-in auto-play setting later.
- **Resulting Decisions:**
  - **Decision:** A new word shows text and IPA only, with no audio. A "Sound it for me" button is
    always available as a hint. The reference pronunciation plays automatically only after a failed
    attempt. An opt-in setting, "Automatically play pronunciation before first attempt", comes after
    the POC.
  - **Why:** The first attempt should be unassisted to measure the user's natural accent drift
    without priming it.
  - **Affects:** [Plan §2, D10 (Practice loop order)](./01-Plan.md#2-key-decisions); [Plan §4.6 (Practice loop)](./01-Plan.md#46-practice-loop-poc-and-final-app-ux).

#### 1.3 Pronunciation hints
- **Date:** 2026-12-26
- **Origin:** Owner request: give users hints on how to improve their pronunciation (e.g. "put
  more stress on the second vowel"), placed and staged on the roadmap as the agent sees fit.
- **Resulting Decisions:**
  - **Decision:** The app gives concrete pronunciation hints, staged on the post-POC roadmap:
    sound-level hints right after progress tracking; stress and length hints after the sentences
    tier; intonation hints with the passages tier; articulation-quality hints later. Hints only
    appear when the scoring is confident.
  - **Why:** To help users figure out *what* they're doing wrong and improve their pronunciation
    with more specific instructions than just "it sounds like this".
  - **Affects:** [Plan §9, Post-POC roadmap](./01-Plan.md#post-poc-roadmap-keeps-the-final-vision-in-view-each-item-becomes-a-new-phase-in-this-plan-before-work-starts); [Plan §10 (Risks & mitigations)](./01-Plan.md#10-risks--mitigations).

### 2. Technology & Architecture

#### 2.1 Model delivery
- **Date:** 2026-12-19
- **Origin:** Agent question
- **Questions:**
  - How should models be delivered?
    - **Options:**
      - Download on first launch from a pinned manifest
      - Bundle everything in the APK
      - Bundle small models and download large ones
    - **Decision:** Hybrid: bundle small models, download large ones.
    - **Why:** To reduce the package's initial size.
    - **Affects:** [Plan §2, D2 (Model delivery)](./01-Plan.md#2-key-decisions); [Plan §4.5 (Model management)](./01-Plan.md#45-model-management).

#### 2.2 State management / dependency injection
- **Date:** 2026-12-19
- **Origin:** Agent question
- **Questions:**
  - Which state management / dependency injection approach?
    - **Options:**
      - Riverpod (no codegen)
      - Provider + ChangeNotifier
      - Bloc/Cubit
      - Plain Flutter (`ValueNotifier` + constructor injection)
    - **Decision:** Riverpod, without code generation.
    - **Why:** It seemed the least code-complex option.
    - **Affects:** [Plan §2, D3 (State management / DI)](./01-Plan.md#2-key-decisions).

#### 2.3 Feasibility spikes
- **Date:** 2026-12-19
- **Origin:** Agent question
- **Questions:**
  - May the agent run short, throwaway feasibility spikes before the real scaffold?
    They test ONNX Runtime coexistence with sherpa-onnx, audio I/O under WSLg, and the ZIPA acoustic
    model. Spike code lives on `spike/*` branches that are never merged and are deleted afterwards.
    - **Decision:** Approved.
    - **Why:** It seemed like a good idea.
    - **Affects:** [Plan §2, D7 (Spikes)](./01-Plan.md#2-key-decisions); [Plan §9, Phase 1](./01-Plan.md#phase-1-feasibility-spikes-throwaway-spike-branches-never-merged).

### 3. Project, Licensing & Engineering Process

#### 3.1 Hosting and license
- **Date:** 2026-12-19
- **Origin:** Agent question
- **Questions:**
  - Where is the repo hosted, and under which license?
    - **Options:**
      - GitHub, MIT
      - GitHub, Apache-2.0
      - GitHub, GPL-3.0
      - GitHub, GPL-3.0 + App Store exception
      - GitHub, AGPL-3.0
    - **Decision:** `https://github.com/eladavron/speakeasy-accent-coach`, licensed GPL-3.0-or-later +
      App Store additional permission (GPLv3 §7).
    - **Why:** To make sure nobody can take the project and monetize it.
    - **Affects:** [Plan §2, D6 (Hosting & license)](./01-Plan.md#2-key-decisions).

#### 3.2 CI/CD and governance
- **Date:** 2026-12-19
- **Origin:** Owner request: add GitHub workflows for PR tests and linters, automated checks that
  PRs comply with the project's principles and guidelines, and build/release pipelines.
- **Resulting Decisions:**
  - **Decision:** GitHub workflows for tests and linters on PRs, automated checks that PRs comply
    with the project's principles and guidelines, and build/release pipelines triggered by tags or
    manually.
  - **Why:** To maintain the project's quality and integrity.
  - **Affects:** [Plan §2, D12 (CI/CD & governance)](./01-Plan.md#2-key-decisions); [Plan §7.4 (CI/CD & governance automation)](./01-Plan.md#74-cicd--governance-automation-github-actions).

#### 3.3 Lean CI governance
- **Date:** 2026-12-19
- **Origin:** Agent question, following the owner's request to avoid over-engineering
  ([4.5](#45-lean-documentation-and-progress-tracking))
- **Questions:**
  - Should the CI include `CODEOWNERS`, a docs-change rule (code changes must also
    change `docs/`), and a PR-title format check?
    - **Decision:** None of them.
    - **Why:** To simplify delivery and reduce overhead for what is essentially a solo project (for
      now).
    - **Affects:** [Plan §2, D12 (CI/CD & governance)](./01-Plan.md#2-key-decisions); [Plan §7.4 (CI/CD & governance automation)](./01-Plan.md#74-cicd--governance-automation-github-actions); [Plan §9, Phase 0](./01-Plan.md#phase-0-repository-bootstrap--documentation-no-app-code).

#### 3.4 Transparency as its own principle
- **Date:** 2026-12-19
- **Origin:** Owner request: make transparency its own principle, separate from "Always FOSS".
- **Resulting Decisions:**
  - **Decision:** The original prompt's "Always FOSS" tenet, which also covered transparency, is
    stated as two principles: "Always FOSS" and "Always Transparent". With "Always local", the
    project has three principles. The original prompt stays unchanged as a historical record.
  - **Why:** Transparency is important enough, and has its own implications, to be its own
    principle.
  - **Affects:** [Plan §1 (Project principles)](./01-Plan.md#project-principles-non-negotiable-go-first-in-the-readme); [Plan §7.4 (CI/CD & governance automation)](./01-Plan.md#74-cicd--governance-automation-github-actions); [Plan §9, Phase 0](./01-Plan.md#phase-0-repository-bootstrap--documentation-no-app-code).

### 4. Documentation & Decision Process

#### 4.1 Diagrams
- **Date:** 2026-12-19
- **Origin:** Owner request: use Mermaid charts for diagrams.
- **Resulting Decisions:**
  - **Decision:** Diagrams in the docs are Mermaid charts, not plaintext arrow diagrams.
  - **Why:** They look better.
  - **Affects:** [Plan §4.1 (Layering)](./01-Plan.md#41-layering); [Plan §4.6 (Practice loop)](./01-Plan.md#46-practice-loop-poc-and-final-app-ux).

#### 4.2 Revision-history policy
- **Date:** 2026-12-19
- **Origin:** Owner request: don't create plan revisions for corrections of the agent's mistakes.
- **Resulting Decisions:**
  - **Decision:** A plan revision entry is created only for changes the owner decides on.
    Corrections of the agent's mistakes or misunderstandings are folded into the current revision.
  - **Why:** Revisions should reflect changes the owner decided on compared to previous revisions or
    decisions, not corrections of the agent's mistakes or misunderstandings.
  - **Affects:** [Plan §11 (Rules for the implementing agent)](./01-Plan.md#11-rules-for-the-implementing-agent); [Plan §12 (Revision history)](./01-Plan.md#12-revision-history).

#### 4.3 Recorded content of decision records
- **Date:** 2026-12-19
- **Origin:** Owner request: record only the agent's questions and the owner's decisions, not the
  owner's own questions.
- **Resulting Decisions:**
  - **Decision:** Decision records don't include questions the owner asks or explanations given in
    reply.
  - **Why:** To avoid filling the record with the owner's own misunderstandings and knowledge gaps,
    and keep it strictly functional.
  - **Affects:** [Plan §11 (Rules for the implementing agent)](./01-Plan.md#11-rules-for-the-implementing-agent); [This log's rules](#rules).

#### 4.4 The plan describes intent, not progress
- **Date:** 2026-12-19
- **Origin:** Owner request: don't update the plan with work that has already been done.
- **Resulting Decisions:**
  - **Decision:** The plan is not updated to reflect work already done. Phase steps keep stating
    what should happen, as originally planned.
  - **Why:** Starting to implement a phase doesn't change its original plan.
  - **Affects:** [Plan §9 (Phased work breakdown)](./01-Plan.md#9-phased-work-breakdown); [Plan §11 (Rules for the implementing agent)](./01-Plan.md#11-rules-for-the-implementing-agent).

#### 4.5 Lean documentation and progress tracking
- **Date:** 2026-12-19
- **Origin:** Owner request: avoid over-engineering the documentation and tracking for a
  single-person project.
- **Questions:**
  - Use one decision log instead of a file per decision (ADRs), GitHub Milestones
    per phase for progress, Issues only for bugs and ideas, and no project boards?
    - **Decision:** Yes: one decision log instead of ADRs, GitHub Milestones (one per phase) for
      progress with PRs assigned to them, Issues only for bugs and ideas, and no project boards.
    - **Why:** Avoid over-engineering and overkill for what is a single-person project.
    - **Affects:** [Plan §5 (Repository layout)](./01-Plan.md#5-repository-layout-target-for-the-poc); [Plan §9 (Phased work breakdown)](./01-Plan.md#9-phased-work-breakdown); [Plan §11 (Rules for the implementing agent)](./01-Plan.md#11-rules-for-the-implementing-agent).

#### 4.6 Always ask why
- **Date:** 2026-12-19
- **Origin:** Owner request: whenever the agent asks the owner to decide something, also ask why.
- **Resulting Decisions:**
  - **Decision:** Whenever an agent asks the owner to decide something, it also asks why, and
    records the reason in this log.
  - **Why:** So that decision tracking captures the "why" as well as the "what".
  - **Affects:** [Plan §11 (Rules for the implementing agent)](./01-Plan.md#11-rules-for-the-implementing-agent); [This log's rules](#rules).

#### 4.7 Allowed edits to past entries
- **Date:** 2026-12-19
- **Origin:** Owner request: allow editing past entries for missing reasons, phrasing, spelling,
  and grammar.
- **Resulting Decisions:**
  - **Decision:** Past entries may be edited to supply missing reasons and context, improve
    phrasing, or correct spelling and grammar. Any other change requires a new entry.
  - **Why:** To reduce decision spam for non-functional or unimportant edits.
  - **Affects:** [Plan §11 (Rules for the implementing agent)](./01-Plan.md#11-rules-for-the-implementing-agent); [This log's rules](#rules).

#### 4.8 Strike through superseded entries
- **Date:** 2026-12-19
- **Origin:** Owner request: strike through superseded decisions, with a link to the overriding
  decision.
- **Resulting Decisions:**
  - **Decision:** When a decision is superseded, it is struck through, with a link to the overriding
    entry.
  - **Why:** To make it clear, when reading through the log, which decisions still stand, which
    don't, and why.
  - **Affects:** [Plan §11 (Rules for the implementing agent)](./01-Plan.md#11-rules-for-the-implementing-agent); [This log's rules](#rules). Extends [4.7](#47-allowed-edits-to-past-entries): marking an entry as superseded is an allowed edit.

#### 4.9 Prompt files and phase numbering
- **Date:** 2026-12-19
- **Origin:** Owner request: store prompts more simply than per-feature folders, e.g. in
  `docs/prompts/`, with the initial prompt among them.
- **Questions:**
  - Which prompt layout?
    - **Options:**
      - `docs/prompts/NN-<Name>.md` (sequential numbering)
      - `docs/phases/phase-N/prompt.md`
      - Top-level numbered docs such as `docs/03-Phase-0-Prompt.md`
    - **Decision:** The first option, numbered by phase: major prompts are saved as
      `docs/prompts/N.M-<Name>.md`, where N is the phase and M the prompt's order within the phase.
      The initial prompt is `docs/prompts/0.0-Initial.md`.
    - **Why:** To keep the numbering representative of the phases while keeping chronological order.
    - **Affects:** [Plan §5 (Repository layout)](./01-Plan.md#5-repository-layout-target-for-the-poc); [Plan §11 (Rules for the implementing agent)](./01-Plan.md#11-rules-for-the-implementing-agent).
  - Should detailed plans for big future features be expanded inside `01-Plan.md` or
    kept as separate plan files?
    - **Options:**
      - Expand inside `01-Plan.md`
      - Separate plan files
    - **Decision:** Expand inside `01-Plan.md`, as new phases.
    - **Why:** To reduce file spam.
    - **Affects:** [Plan §9 (Phased work breakdown)](./01-Plan.md#9-phased-work-breakdown); [Plan §11 (Rules for the implementing agent)](./01-Plan.md#11-rules-for-the-implementing-agent).
  - How should the plan's stages be named and numbered, since they also number the
    prompt files?
    - **Options:**
      - Phases 0–1 followed by Milestones M1–M4, with prefixed IDs in prompt names (`P0.0`, `M1.0`,
        ...)
      - Phases 0–5 throughout
      - Plain numbers for prompt files only
    - **Decision:** All stages are Phases 0–5.
    - **Why:** "Milestones" are points in time, not actual phases.
    - **Affects:** [Plan §9 (Phased work breakdown)](./01-Plan.md#9-phased-work-breakdown).
  - Should prompt numbers be zero-padded (`0.01`) so files sort correctly past 9
    prompts per phase?
    - **Decision:** No padding. Only major prompts are recorded: a session's initial prompt, or any
      later prompt that introduces a big or important change.
    - **Why:** Only major prompts are recorded, so each phase has few.
    - **Affects:** [Plan §11 (Rules for the implementing agent)](./01-Plan.md#11-rules-for-the-implementing-agent).

#### 4.10 Table of contents in every main doc
- **Date:** 2026-12-19
- **Origin:** Owner request: add a table of contents to every main doc (everything except prompts).
- **Resulting Decisions:**
  - **Decision:** Every main doc has a table of contents at its head, kept current whenever the doc
    is edited.
  - **Why:** To keep navigation easy for humans in every main doc.
  - **Affects:** [Plan §11 (Rules for the implementing agent)](./01-Plan.md#11-rules-for-the-implementing-agent); [Plan Table of contents](./01-Plan.md#table-of-contents); [Glossary](./Glossary.md).

#### 4.11 Decision log grouped by category
- **Date:** 2026-12-19
- **Origin:** Owner request: group the decision log by category rather than by session, numbered
  `category.entry`, with POC decisions in their own category.
- **Questions:**
  - Use these categories, in this order: Product & UX; POC; Technology &
    Architecture; Project, Licensing & Engineering Process; Documentation & Decision Process?
    - **Decision:** Yes, but with POC last: Product & UX; Technology & Architecture; Project,
      Licensing & Engineering Process; Documentation & Decision Process; POC.
    - **Why:** No reason recorded.
    - **Affects:** [This log's rules](#rules).
- **Resulting Decisions:**
  - **Decision:** Entries are grouped into fixed categories, numbered `category.entry` (e.g. `1.2`).
  - **Why:** To make the decisions more contextual and easier to navigate for humans.
  - **Affects:** [This log's rules](#rules); [Plan §2 (Key decisions)](./01-Plan.md#2-key-decisions); [Plan §11 (Rules for the implementing agent)](./01-Plan.md#11-rules-for-the-implementing-agent).
  - **Decision:** POC-only decisions get their own category, separate from final-product decisions.
  - **Why:** The POC is not the final product, so its decisions may differ slightly from the design
    of the final product.
  - **Affects:** [This log's rules](#rules); [5. POC](#5-poc).

#### 4.12 GitHub-first rendering
- **Date:** 2026-12-19
- **Origin:** Owner request: all documents must render fully on GitHub; editor-specific support is
  optional.
- **Resulting Decisions:**
  - **Decision:** All documents must render fully on GitHub first. Support for specific editors or
    platforms (such as VS Code) is optional but allowed.
  - **Why:** To make sure the docs are easily readable on GitHub, where the code is hosted.
  - **Affects:** [Plan §11 (Rules for the implementing agent)](./01-Plan.md#11-rules-for-the-implementing-agent).

#### 4.13 Glossary as its own document
- **Date:** 2026-12-19
- **Origin:** Owner request: explain the plan's technical terms in a glossary, in its own document.
- **Resulting Decisions:**
  - **Decision:** A glossary explains the docs' technical terms, mostly from linguistics and speech
    analysis and synthesis. It is its own unnumbered document, `docs/Glossary.md`, linked from the
    head of the plan.
  - **Why:** Some terms are unclear to a non-specialist reader and easy to misread (e.g. "phone" as
    a cellphone rather than a speech sound). As a separate document it keeps the plan focused.
  - **Affects:** [Glossary](./Glossary.md); [Plan header](./01-Plan.md).

#### 4.14 Local-only decisions are not logged
- **Date:** 2026-12-19
- **Origin:** Owner request: don't log decisions that only matter locally.
- **Resulting Decisions:**
  - **Decision:** Decisions with no lasting effect on the project, such as ones about the agent's
    working session or temporary working arrangements, are not logged.
  - **Why:** They are of little or no interest to the project.
  - **Affects:** [This log's rules](#rules).

#### 4.15 Plan revision granularity
- **Date:** 2026-12-19
- **Origin:** Owner request: reduce revision-history spam by grouping plan changes.
- **Questions:**
  - How granular should the plan's revision history be?
    - **Options:**
      - One revision per owner-approved change set
      - One revision per commit that touches the plan
      - No revision history
    - **Decision:** One revision per owner-approved change set, with a short summary and the related
      decision IDs. Edit-level detail is left to git.
    - **Why:** To reduce history spam while keeping changes easy to read without digging into git.
    - **Affects:** [Plan §11 (Rules for the implementing agent)](./01-Plan.md#11-rules-for-the-implementing-agent); [Plan §12 (Revision history)](./01-Plan.md#12-revision-history).

#### 4.16 Link and numbering integrity
- **Date:** 2026-12-19
- **Origin:** Owner request: doc links must not break when items are renumbered or moved, numbering
  must have no gaps, and this should be enforced automatically if possible.
- **Questions:**
  - Add a rule for link and numbering integrity?
    - **Decision:** Yes: whenever a heading or entry is renamed, renumbered, moved, or removed,
      every link to it is updated and numbering stays gap-free.
    - **Why:** To make sure documents don't break.
    - **Affects:** [Plan §11 (Rules for the implementing agent)](./01-Plan.md#11-rules-for-the-implementing-agent).
  - Add a docs integrity check (links and anchors, numbering continuity, tables of
    contents matching headings) to Phase 0's CI?
    - **Decision:** Yes: the principles guard validates every relative link and `#anchor` in
      `docs/`, checks that numbering has no gaps, and checks that each main doc's table of contents
      matches its headings, locally and in CI from Phase 0.
    - **Why:** To make sure link and numbering mistakes aren't missed accidentally.
    - **Affects:** [Plan §7.4 (CI/CD & governance automation)](./01-Plan.md#74-cicd--governance-automation-github-actions); [Plan §9, Phase 0](./01-Plan.md#phase-0-repository-bootstrap--documentation-no-app-code).
  - Give decision-log entries stable anchors that don't depend on their titles (e.g.
    `<a id="d3.3"></a>`)?
    - **Decision:** No; entries keep GitHub's default heading anchors.
    - **Why:** Stable anchors are unnecessary given the CI check.

### 5. POC

#### 5.1 POC platforms
- **Date:** 2026-12-19
- **Origin:** Agent question
- **Questions:**
  - Which platforms must the POC run on?
    - **Options:**
      - Android only
      - Android + Linux desktop
      - Android + iOS
    - **Decision:** Android + WSL-based Linux desktop. Android runs on an emulator on the Windows host
      for this POC.
    - **Why:** No reason recorded.
    - **Affects:** [Plan §2, D1 (POC platforms)](./01-Plan.md#2-key-decisions).

#### 5.2 POC word source
- **Date:** 2026-12-19
- **Origin:** Agent question
- **Questions:**
  - Where do the POC's practice words come from?
    - **Options:**
      - Curated minimal-pair lists
      - Random high-frequency words
      - Free text entry
    - **Decision:** Curated minimal-pair word lists (bundled JSON, all words in CMUdict).
    - **Why:** At least for the POC, content must be consistent so that the effect of later iterations
      is easier to evaluate.
    - **Affects:** [Plan §2, D4 (POC content)](./01-Plan.md#2-key-decisions).
