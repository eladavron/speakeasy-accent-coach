# SPDX-FileCopyrightText: 2026 Elad Avron
# SPDX-License-Identifier: GPL-3.0-or-later WITH LicenseRef-AppStore-Exception
"""Marker scan enforcing the no-junk-code rule.

Fails on TODO, FIXME, HACK, and XXX markers anywhere in non-Markdown files. Temporary code is
allowed only with an explicit owner approval recorded in the decision log, marked as
``TEMPORARY(approved: decision N.M)`` where ``N.M`` is an existing decision-log entry. Markdown
is documentation, which may discuss these markers, so it is not scanned.
"""

import re
from pathlib import Path

from speakeasy_tools.ci.markdown import parse
from speakeasy_tools.ci.repo import Finding

DECISION_LOG = "docs/02-Decisions.md"
# The scanner and its tests necessarily spell out the markers they look for.
EXEMPT_FILES = frozenset({"tools/speakeasy_tools/ci/markers.py", "tools/tests/test_markers.py"})

_MARKER_RE = re.compile(r"\b(TODO|FIXME|HACK|XXX)\b")
_TEMPORARY_RE = re.compile(r"\bTEMPORARY\(")
_APPROVED_RE = re.compile(r"TEMPORARY\(approved: decision (\d+\.\d+)\)")


def _decision_ids(root: Path) -> set[str]:
    log = root / DECISION_LOG
    if not log.is_file():
        return set()
    return {
        ".".join(map(str, heading.number))
        for heading in parse(log.read_text(encoding="utf-8")).headings
        if heading.level == 4 and heading.number and len(heading.number) == 2
    }


def check_markers(root: Path, files: list[str]) -> list[Finding]:
    decisions = _decision_ids(root)
    findings: list[Finding] = []
    for path in files:
        full = root / path
        if path.endswith(".md") or path in EXEMPT_FILES or full.is_symlink():
            continue
        data = full.read_bytes()
        if b"\0" in data:
            continue
        for number, line in enumerate(data.decode("utf-8", "replace").splitlines(), start=1):
            findings.extend(
                Finding(path, number, f"{match[1]} marker: no junk or temporary code allowed")
                for match in _MARKER_RE.finditer(line)
            )
            for match in _TEMPORARY_RE.finditer(line):
                approved = _APPROVED_RE.match(line, match.start())
                if approved is None:
                    findings.append(
                        Finding(
                            path,
                            number,
                            "TEMPORARY marker must reference its approval: "
                            "TEMPORARY(approved: decision N.M)",
                        )
                    )
                elif approved[1] not in decisions:
                    findings.append(
                        Finding(
                            path,
                            number,
                            f"TEMPORARY marker references decision {approved[1]}, "
                            f"which is not in {DECISION_LOG}",
                        )
                    )
    return findings
