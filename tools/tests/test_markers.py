# SPDX-FileCopyrightText: 2026 Elad Avron
# SPDX-License-Identifier: GPL-3.0-or-later WITH LicenseRef-AppStore-Exception

from conftest import MakeRepo

from speakeasy_tools.ci.markers import check_markers
from speakeasy_tools.ci.repo import list_files

DECISIONS = "# Decision Log\n### 2. Technology\n#### 2.1 Model delivery\n"


def test_markers_are_reported_outside_markdown(make_repo: MakeRepo) -> None:
    root = make_repo(
        {
            "docs/02-Decisions.md": DECISIONS,
            "app/main.dart": "// TODO: later\nvoid main() {} // FIXME HACK\n",
            "tools/x.py": "AUTODOC = 'XXXL'  # todo in lowercase is not a marker\n",
            "notes.md": "We disallow TODO markers in code.",
        }
    )
    assert [str(f) for f in check_markers(root, list_files(root))] == [
        "app/main.dart:1: TODO marker: no junk or temporary code allowed",
        "app/main.dart:2: FIXME marker: no junk or temporary code allowed",
        "app/main.dart:2: HACK marker: no junk or temporary code allowed",
    ]


def test_temporary_markers_need_an_existing_approval(make_repo: MakeRepo) -> None:
    root = make_repo(
        {
            "docs/02-Decisions.md": DECISIONS,
            "a.dart": "// TEMPORARY(approved: decision 2.1) until upstream fix\n",
            "b.dart": "// TEMPORARY(remove soon)\n",
            "c.dart": "// TEMPORARY(approved: decision 9.9)\n",
        }
    )
    assert [str(f) for f in check_markers(root, list_files(root))] == [
        "b.dart:1: TEMPORARY marker must reference its approval: TEMPORARY(approved: decision N.M)",
        "c.dart:1: TEMPORARY marker references decision 9.9, which is not in docs/02-Decisions.md",
    ]


def test_binary_files_are_skipped(make_repo: MakeRepo) -> None:
    root = make_repo({"docs/02-Decisions.md": DECISIONS})
    (root / "model.onnx").write_bytes(b"\0TODO\0")
    assert check_markers(root, list_files(root)) == []
