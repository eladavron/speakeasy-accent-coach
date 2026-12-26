# SPDX-FileCopyrightText: 2026 Elad Avron
# SPDX-License-Identifier: GPL-3.0-or-later WITH LicenseRef-AppStore-Exception

from pathlib import Path

import pytest
from conftest import MakeRepo

from speakeasy_tools.ci.docs import check_docs
from speakeasy_tools.ci.repo import list_files

VALID_DOC = """\
# Plan

## Table of contents

- [1. Intro](#1-intro)
  - [1.1 Scope](#11-scope)
- [2. Phases](#2-phases)
  - [Phase 0: Bootstrap](#phase-0-bootstrap)
  - [Phase 1: Spikes](#phase-1-spikes)

---

## 1. Intro
### 1.1 Scope
#### Detail (not in the TOC)
## 2. Phases
### Phase 0: Bootstrap
### Phase 1: Spikes
"""


def _check(root: Path) -> list[str]:
    return [str(finding) for finding in check_docs(root, list_files(root))]


def test_valid_docs_pass(make_repo: MakeRepo) -> None:
    root = make_repo(
        {
            "docs/01-Plan.md": VALID_DOC,
            "docs/prompts/0.0-Initial.md": "No TOC needed. [Plan](../01-Plan.md#phase-1-spikes)",
            "README.md": "[Scope](docs/01-Plan.md#11-scope) [docs](docs/) [web](https://x.org/a)",
        }
    )
    assert _check(root) == []


def test_broken_links_and_anchors_are_reported(make_repo: MakeRepo) -> None:
    root = make_repo(
        {
            "docs/01-Plan.md": VALID_DOC,
            "README.md": (
                "[a](docs/missing.md) [b](docs/01-Plan.md#nope) [c](#nowhere) [d](../outside.md)"
            ),
        }
    )
    assert _check(root) == [
        "README.md:1: broken link: docs/missing.md",
        "README.md:1: missing anchor: docs/01-Plan.md#nope",
        "README.md:1: missing anchor: #nowhere",
        "README.md:1: link leaves the repository: ../outside.md",
    ]


def test_ignored_files_are_not_valid_link_targets(make_repo: MakeRepo) -> None:
    root = make_repo(
        {".gitignore": "build/\n", "build/out.txt": "", "README.md": "[o](build/out.txt)"}
    )
    assert _check(root) == ["README.md:1: broken link: build/out.txt"]


def test_numbering_gaps_and_parent_mismatches_are_reported(make_repo: MakeRepo) -> None:
    doc = (
        VALID_DOC.replace("### Phase 1: Spikes", "### Phase 2: Spikes")
        .replace("[Phase 1: Spikes](#phase-1-spikes)", "[Phase 2: Spikes](#phase-2-spikes)")
        .replace("### 1.1 Scope", "### 3.1 Scope")
        .replace("[1.1 Scope](#11-scope)", "[3.1 Scope](#31-scope)")
    )
    root = make_repo({"docs/01-Plan.md": doc})
    assert _check(root) == [
        'docs/01-Plan.md:14: "3.1 Scope" is numbered 3.1 but its parent section is numbered 1',
        'docs/01-Plan.md:18: numbering gap: expected 1, found 2: "Phase 2: Spikes"',
    ]


def test_toc_mismatches_are_reported(make_repo: MakeRepo) -> None:
    doc = VALID_DOC.replace("  - [1.1 Scope](#11-scope)\n", "").replace(
        "- [2. Phases](#2-phases)", "- [2. Stages](#2-phases)"
    )
    root = make_repo({"docs/01-Plan.md": doc, "docs/Glossary.md": "# Glossary\n## Terms\n"})
    assert _check(root) == [
        "docs/01-Plan.md:6: table of contents lacks heading:   - [1.1 Scope](#11-scope)",
        "docs/01-Plan.md:6: table of contents lacks heading: - [2. Phases](#2-phases)",
        "docs/01-Plan.md:6: entry matches no heading at its position: - [2. Stages](#2-phases)",
        'docs/Glossary.md:1: main doc has no "## Table of contents" section',
    ]


VALID_LOG = """\
# Decision Log

## Table of contents

- [Decisions](#decisions)
  - [1. Product](#1-product)

## Decisions

### 1. Product

#### 1.1 Pass rule
- **Date:** 2026-12-19
- **Origin:** Agent question
- **Questions:**
  - How is "good enough" decided, in a question long enough
    to wrap?
    - **Options:**
      - Word score and phoneme floor
      - **Score:** word score only
    - **Decision:** Word score and phoneme floor.
    - **Why:** It matches intuition.
  - **Configuration:** should it be configurable?
    - **Decision:** Yes.
    - **Why:** No reason recorded.
    - **Affects:** [Decisions](#decisions).
- **Resulting Decisions:**
  - **Decision:** A.
  - **Why:** B.
  - **Decision:** C.
  - **Why:** D.
  - **Affects:** [Decisions](#decisions).
"""


def test_valid_decision_log_passes(make_repo: MakeRepo) -> None:
    root = make_repo({"docs/02-Decisions.md": VALID_LOG})
    assert _check(root) == []


@pytest.mark.parametrize(
    ("old", "new", "finding"),
    [
        (
            "    - **Options:**\n      - Word score and phoneme floor\n"
            "      - **Score:** word score only\n",
            "  - **Options:**\n    - Word score and phoneme floor\n"
            "    - **Score:** word score only\n",
            "18: **Options:** is not where the entry format puts it",
        ),
        ("    to wrap?", "  to wrap?", "17: wrapped line is not indented under its list item"),
        (
            "    - **Why:** No reason recorded.\n",
            "",
            "23: question needs [Options,] Decision, Why[, Affects], in that order; "
            "found: Decision, Affects",
        ),
        (
            "- **Origin:** Agent question\n",
            "",
            "12: entry needs Date, Origin, then Questions and/or Resulting Decisions; "
            "found: Date, Questions, Resulting Decisions",
        ),
        (
            VALID_LOG[VALID_LOG.index("- **Questions:**") :],
            "",
            "12: entry needs Date, Origin, then Questions and/or Resulting Decisions; "
            "found: Date, Origin",
        ),
        (
            VALID_LOG[
                VALID_LOG.index("  - How is") : VALID_LOG.index("- **Resulting Decisions:**")
            ],
            "",
            "12: entry's Questions section has no question",
        ),
        (
            "#### 1.1 Pass rule",
            "##### 1.1 Pass rule",
            '12: "1.1 Pass rule" must be a category (###) or an entry (####) heading',
        ),
    ],
    ids=[
        "flattened-question",
        "unindented-wrap",
        "missing-why",
        "missing-origin",
        "no-decisions",
        "empty-questions",
        "wrong-heading-level",
    ],
)
def test_decision_log_entry_format_violations_are_reported(
    make_repo: MakeRepo, old: str, new: str, finding: str
) -> None:
    root = make_repo({"docs/02-Decisions.md": VALID_LOG.replace(old, new)})
    assert _check(root) == [f"docs/02-Decisions.md:{finding}"]
