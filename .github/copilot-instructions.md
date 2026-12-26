# Copilot instructions for SpeakEasy: Accent Coach

SpeakEasy is a free, open-source, fully local pronunciation and accent-stability coach (Flutter
app in `app/`, Python maintainer tooling in `tools/`, docs in `docs/`). Read
[docs/01-Plan.md](../docs/01-Plan.md) (especially §11, *Rules for the implementing agent*) and
[docs/02-Decisions.md](../docs/02-Decisions.md) before coding or reviewing.

## Principles (non-negotiable)

1. **Always FOSS.** No freemium, ads, payments, or proprietary components. Every dependency,
   model, and dataset must have a license compatible with GPL-3.0.
2. **Always Transparent.** Owner decisions, with their reasons, go in `docs/02-Decisions.md`.
   Plan changes get a revision entry, and major prompts are saved in `docs/prompts/`.
3. **Always local.** The app works offline, and no user data ever leaves the device. Only
   `app/lib/model_store/` may use the network, and only to download models.

## Engineering rules

- No junk, dead, temporary, shim, migration, placeholder, or debug-only code, and no TODO-style
  markers. An unavoidable exception needs explicit owner approval, recorded in the decision log,
  and is marked `TEMPORARY(approved: decision N.M)`.
- Roadmap work implements one plan phase at a time and stops for the owner's review. The plan
  describes intent, not progress: never update it to reflect finished work. Other contributions
  (bug fixes, features) need no plan entry; larger or architectural changes are agreed on in an
  issue first.
- When asking the owner to decide something, also ask why, saying which question each "why" is
  about, and record both in the decision log following its rules.
- Every main doc in `docs/` has a table of contents matching its headings. Keep links, anchors,
  and numbering intact and gap-free, and make sure docs render fully on GitHub.
- After editing a doc, re-read the resulting diff and confirm it follows the doc's format, such as
  the decision log's entry format. Editing tools can silently re-indent text.
- Every file is REUSE-compliant: an SPDX header
  (`GPL-3.0-or-later WITH LicenseRef-AppStore-Exception`) or a `REUSE.toml` entry.
- Each pull request covers one topic and is squash-merged; its title follows Conventional Commits,
  since it becomes the commit message on `main`. Phase and code work always goes through a pull
  request; small, low-impact changes (such as docs-only fixes) are pushed directly to `main`, by
  the owner or by an agent working for them, one topic per commit. Commits include the
  `Co-authored-by: Copilot` trailer. Never commit secrets or large model binaries.

## Reviewing

Flag any change that breaks a principle or rule above: new network access outside the model
store, telemetry, analytics or proprietary SDKs, dependencies with incompatible licenses,
temporary or dead code, missing tests, or docs (plan, decision log, tables of contents) that
weren't updated.

Apart from marked code, commented-out code, and stray prints, junk or temporary code can't be
detected mechanically, so look for it actively. Flag, with a short explanation:

- Unused or unreachable code: functions, classes, parameters, fields, imports, branches, or
  settings nothing uses.
- Commented-out code, and debug-only code such as stray prints, logging, or test hooks in
  production code.
- Stubs and placeholders: hardcoded or fake return values, `UnimplementedError`, empty handlers,
  placeholder screens or text.
- Code described as temporary ("for now", "workaround", "quick fix", "until ...") without a
  `TEMPORARY(approved: decision N.M)` marker, and compatibility or migration shims.
- Speculative generality: abstractions, options, or feature flags the change itself doesn't need.
- Duplicated logic that should reuse existing code.
- Swallowed errors, and skipped or disabled tests.

Every comment must be resolved before merging, so only flag real problems. The owner is the
final reviewer.
