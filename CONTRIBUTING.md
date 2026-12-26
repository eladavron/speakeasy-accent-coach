# Contributing to SpeakEasy: Accent Coach

Thanks for helping! This project has a few firm rules. They exist to keep it free, local, and
transparent for the long run.

## Ground rules

- **The [principles](README.md#principles--philosophy) are non-negotiable.** Always FOSS, Always
  Transparent, Always local. A change that conflicts with them won't be merged.
- **No junk code.** No dead, temporary, shim, migration, placeholder, commented-out, or debug-only
  code, and no `TODO`/`FIXME`/`HACK`/`XXX` markers. Every line must serve the final intended
  functionality. If something temporary is truly unavoidable, the owner must approve it
  explicitly first. The approval is recorded in the decision log, and the code is marked
  `TEMPORARY(approved: decision N.M)` with a link to that decision. CI enforces the markers and
  lints for commented-out code and stray prints. Copilot code review also checks every pull
  request for junk code, and its comments must be resolved before merging.
- **No plan needed for contributions.** The [plan](docs/01-Plan.md#9-phased-work-breakdown) guides
  the maintainer's roadmap work, phase by phase. Your contributions don't have to go through it:
  - **Bug fixes, small features, docs, and content:** just open a pull request.
  - **Larger or architectural changes** (new dependencies, models, or datasets, network access,
    or changes to the architecture or engine interfaces): open an issue first so we can agree on
    the approach before you invest the effort.
- **Tests come with the change.** New or changed behavior comes with tests that run without an
  emulator, a device, or downloaded models (see [plan §8](docs/01-Plan.md#8-test-strategy-self-contained-no-emulator-or-device-needed)).

## Documentation conventions

| Document | Purpose and rules |
|---|---|
| [`docs/01-Plan.md`](docs/01-Plan.md) | The living plan. It describes intent, not progress, so it is never updated to mark work done. Each owner-approved set of plan changes gets one entry in its revision history. |
| [`docs/02-Decisions.md`](docs/02-Decisions.md) | The append-only decision log. Every owner decision, with the question, the options, and **why**. Follow its [rules](docs/02-Decisions.md#rules). |
| [`docs/Glossary.md`](docs/Glossary.md) | Technical terms explained for non-specialists. |
| `docs/prompts/N.M-<Name>.md` | Major prompts, verbatim: a session's initial prompt, or any prompt that introduces a big change. N is the phase and M the prompt's order within it. |

- Every main doc in `docs/` (everything except prompts) starts with a **Table of contents** that
  lists its `##` and `###` headings in order, nested by two spaces per level.
- When a heading or entry is renamed, renumbered, moved, or removed, update every link to it.
  Numbering stays gap-free.
- Docs must render fully on GitHub (GitHub Flavored Markdown, math, and Mermaid diagrams).
- The docs integrity check enforces the tables of contents, links, anchors, numbering, and the
  decision log's [entry format](docs/02-Decisions.md#entry-format).

## Development setup

Use whatever OS, editor, and tools you like. The project only relies on standard commands. The
maintainer's own setup (WSL 2, a dev container, and a Windows-hosted Android emulator) is
described in [plan §7](docs/01-Plan.md#7-dev-environment-the-maintainers-setup-documented-as-optional)
as one option.

For the Python tooling in `tools/` you need Python 3.14 and either:

- [uv](https://docs.astral.sh/uv/) (recommended): `uv sync --project tools`, or
- pip 25.1 or later:
  `python3.14 -m venv tools/.venv && tools/.venv/bin/pip install -e tools --group tools/pyproject.toml:dev`.
  Activate `tools/.venv` and drop the `uv run --project tools` prefix from the commands below.

## Running tests and checks locally

CI runs these same commands (adding uv's `--locked` flag). Run them from the repository root
before opening a pull request:

| Check | Command |
|---|---|
| Python lint | `uv run --project tools ruff check tools` |
| Python formatting | `uv run --project tools ruff format --check tools` |
| Python tests | `uv run --project tools pytest tools` |
| REUSE licensing | `uv run --project tools reuse lint` |
| Junk-code markers | `uv run --project tools speakeasy-ci markers` |
| Docs integrity | `uv run --project tools speakeasy-ci docs` |
| Secrets | `gitleaks git --redact` ([install gitleaks](https://github.com/gitleaks/gitleaks#installing)) |

To scan staged changes for secrets before committing, run
`gitleaks git --pre-commit --staged --redact`.

## Commits and pull requests

- **One topic per pull request.** Pull requests are squash-merged, so each one becomes a single
  commit on `main`. Split unrelated changes into separate pull requests. Inside a pull request,
  commit however you like: review fixes can simply be new commits.
- **Maintainer exception:** the maintainer may push small, low-impact changes (such as docs-only
  fixes) directly to `main`, one topic per commit. Phase and code work goes through pull requests
  like everyone else's, so it gets Copilot review and CI before merging.
- The pull request title follows [Conventional Commits](https://www.conventionalcommits.org/)
  (`feat:`, `fix:`, `docs:`, `ci:`, ...), because it becomes the commit message on `main`; the
  maintainer may adjust it when merging. AI-assisted work includes a `Co-authored-by:` trailer for
  the assistant in its commits, which carries over into the squashed commit.
- Never commit secrets, signing keys, or model binaries (only the small bundled assets).
- Fill in the pull-request checklist.
- Roadmap progress is tracked with one GitHub Milestone per plan phase; PRs implementing a phase
  are assigned to it. Issues are for bugs and ideas (including proposals for larger changes), and
  there are no project boards.

## Licensing and copyright

- The project is licensed under `GPL-3.0-or-later WITH LicenseRef-AppStore-Exception`: the
  [GPL](LICENSE) plus an [App Store permission](LICENSE-ADDITIONAL-PERMISSIONS.md). By
  contributing, you license your contribution under the same terms (inbound = outbound). There is
  no CLA.
- **You keep the copyright on your contributions.** Add your own line, e.g.
  `SPDX-FileCopyrightText: 2026 Your Name`, to each file you create or substantially change, next
  to the existing ones. Files without a header comment (such as Markdown) are listed in
  [`REUSE.toml`](REUSE.toml); you may add your own header comment to them as well.
- Every file must be [REUSE](https://reuse.software/)-compliant: an SPDX header like the one
  below, or an entry in `REUSE.toml` for files that can't carry one.

  ```text
  SPDX-FileCopyrightText: 2026 Your Name
  SPDX-License-Identifier: GPL-3.0-or-later WITH LicenseRef-AppStore-Exception
  ```

- New dependencies, models, and data must have licenses compatible with GPL-3.0.

## Repository settings (maintainer)

These GitHub settings can't live in the repository, so the maintainer applies them by hand:

1. **Pull requests** (Settings → General): allow only **squash merging**, with the default commit
   message set to **Pull request title and commit details** (keeps `Co-authored-by:` trailers).
2. **Branch ruleset on `main`:**
   - Require a pull request, with squash as the only allowed merge method, and require these
     status checks to pass: `tools`, `REUSE licensing`, `No junk-code markers`, `Docs integrity`,
     and `Secrets scan`. Later phases add their own required checks.
   - Require conversation resolution before merging.
   - Add the **Repository admin** role to the bypass list, for the maintainer's direct pushes of
     small changes (see [Commits and pull requests](#commits-and-pull-requests)).
   - Automatically request Copilot code review, with **Review new pushes** enabled. Copilot
     follows [`.github/copilot-instructions.md`](.github/copilot-instructions.md). Pull requests
     from contributors without Copilot access aren't reviewed automatically; the maintainer
     requests the review manually.
3. **Secret scanning** and **push protection** (Settings → Advanced Security).
4. **Dependabot** alerts and security updates.
