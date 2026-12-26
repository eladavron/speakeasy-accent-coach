# SPDX-FileCopyrightText: 2026 Elad Avron
# SPDX-License-Identifier: GPL-3.0-or-later WITH LicenseRef-AppStore-Exception

import pytest

from speakeasy_tools.ci.markdown import parse


@pytest.mark.parametrize(
    ("heading", "anchor"),
    [
        ("Linguistics & phonetics", "linguistics--phonetics"),
        (
            "Phase 5 (POC slice): Word practice loop → `v0.1.0-poc`",
            "phase-5-poc-slice-word-practice-loop--v010-poc",
        ),
        ("7.1 Dev container (`.devcontainer/`)", "71-dev-container-devcontainer"),
        ("Throwaway `spike/*` branches", "throwaway-spike-branches"),
        ("~~1.1 Old **bold** _rule_~~", "11-old-bold-rule"),
        ("The `__init__` and snake_case", "the-__init__-and-snake_case"),
        ("[Linked](./x.md) Ünïcode", "linked-ünïcode"),
    ],
)
def test_heading_anchor_follows_github(heading: str, anchor: str) -> None:
    assert parse(f"# {heading}").headings[0].anchor == anchor


def test_duplicate_headings_get_numbered_anchors() -> None:
    doc = parse("# Notes\n## Notes\n### Notes-1\n## Notes")
    assert [h.anchor for h in doc.headings] == ["notes", "notes-1", "notes-1-1", "notes-2"]


def test_code_is_ignored_and_html_anchors_are_collected() -> None:
    doc = parse(
        '<a id="custom"></a>\n'
        "```md\n# Not a heading\n[not](a-link.md)\n```\n"
        "Text `[not](a-link.md)` and [real](real.md).\n"
        "[ref]: <ref target.md>\n"
    )
    assert doc.headings == []
    assert "custom" in doc.anchors
    assert [link.target for link in doc.links] == ["real.md", "ref target.md"]


@pytest.mark.parametrize(
    ("heading", "number"),
    [
        ("1. Problem statement", (1,)),
        ("4.1 Layering", (4, 1)),
        ("Phase 0: Bootstrap", (0,)),
        ("Phase 5 (POC slice)", (5,)),
        ("2026 roadmap", None),
        ("Phases overview", None),
    ],
)
def test_heading_number(heading: str, number: tuple[int, ...] | None) -> None:
    assert parse(f"## {heading}").headings[0].number == number
