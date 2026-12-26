# SPDX-FileCopyrightText: 2026 Elad Avron
# SPDX-License-Identifier: GPL-3.0-or-later WITH LicenseRef-AppStore-Exception
"""Docs integrity check: links and anchors, gap-free numbering, and tables of contents.

- Every relative link in every Markdown file must point to a file or directory in the repository,
  and every ``#anchor`` into a Markdown file must match one of its headings (using GitHub's
  anchor algorithm) or explicit HTML anchors.
- In the main docs (``docs/*.md``; prompts are excluded), numbered headings ("1.", "4.1",
  "Phase 0") must be gap-free among their siblings, start at 0 or 1, and dotted numbers must
  extend their parent section's number.
- Each main doc must have a "Table of contents" section listing exactly its level-2 and level-3
  headings, in order, nested by two spaces per level, with matching text and anchors.
"""

import difflib
import posixpath
import re
from pathlib import Path, PurePosixPath
from urllib.parse import unquote

from speakeasy_tools.ci.markdown import Document, Heading, parse, render_plain
from speakeasy_tools.ci.repo import Finding

TOC_TITLE = "Table of contents"
TOC_LEVELS = (2, 3)
_TOC_ENTRY_RE = re.compile(r"^(?P<indent> *)[-*+] +\[(?P<text>.*)\]\(#(?P<anchor>[^)\s]*)\)\s*$")
_THEMATIC_BREAK_RE = re.compile(r"^ {0,3}([-*_])(?: *\1){2,} *$")
_EXTERNAL_RE = re.compile(r"^(?:[a-zA-Z][a-zA-Z0-9+.-]*:|//)")


def is_main_doc(path: str) -> bool:
    return PurePosixPath(path).parent == PurePosixPath("docs") and path.endswith(".md")


def _directories(files: list[str]) -> set[str]:
    return {str(parent) for path in files for parent in PurePosixPath(path).parents}


def _check_links(
    path: str, doc: Document, docs: dict[str, Document], files: set[str], dirs: set[str]
) -> list[Finding]:
    findings: list[Finding] = []
    for link in doc.links:
        if not link.target or _EXTERNAL_RE.match(link.target):
            continue
        target_path, _, anchor = link.target.partition("#")
        target_path, anchor = unquote(target_path), unquote(anchor)
        resolved = path
        if target_path:
            base = "" if target_path.startswith("/") else posixpath.dirname(path)
            resolved = posixpath.normpath(posixpath.join(base, target_path.lstrip("/")))
            if resolved == ".." or resolved.startswith("../"):
                findings.append(
                    Finding(path, link.line, f"link leaves the repository: {link.target}")
                )
                continue
            if resolved not in files and resolved not in dirs:
                findings.append(Finding(path, link.line, f"broken link: {link.target}"))
                continue
        if anchor and resolved in docs and anchor not in docs[resolved].anchors:
            findings.append(Finding(path, link.line, f"missing anchor: {link.target}"))
    return findings


def _check_numbering(path: str, doc: Document) -> list[Finding]:
    findings: list[Finding] = []
    groups: dict[tuple[int, int, bool], list[Heading]] = {}
    stack: list[tuple[int, Heading]] = []

    for index, heading in enumerate(doc.headings):
        while stack and stack[-1][1].level >= heading.level:
            stack.pop()
        parent_index, parent = stack[-1] if stack else (-1, None)
        stack.append((index, heading))
        number = heading.number
        if number is None:
            continue
        if len(number) > 1:
            parent_number = parent.number if parent else None
            if parent_number != number[:-1]:
                findings.append(
                    Finding(
                        path,
                        heading.line,
                        f'"{heading.text}" is numbered {_dotted(number)} but its parent section '
                        f"is numbered {_dotted(parent_number) if parent_number else '(none)'}",
                    )
                )
        groups.setdefault((parent_index, heading.level, heading.is_phase), []).append(heading)

    for siblings in groups.values():
        expected: int | None = None
        for heading in siblings:
            last = heading.number[-1] if heading.number else 0
            if expected is None:
                if last not in (0, 1):
                    findings.append(
                        Finding(path, heading.line, f'numbering starts at {last}: "{heading.text}"')
                    )
            elif last != expected:
                findings.append(
                    Finding(
                        path,
                        heading.line,
                        f'numbering gap: expected {expected}, found {last}: "{heading.text}"',
                    )
                )
            expected = last + 1
    return findings


def _dotted(number: tuple[int, ...]) -> str:
    return ".".join(str(part) for part in number)


def _check_toc(path: str, doc: Document) -> list[Finding]:
    toc = next((h for h in doc.headings if h.text == TOC_TITLE and h.level == 2), None)
    if toc is None:
        return [Finding(path, 1, f'main doc has no "## {TOC_TITLE}" section')]

    end = next((h.line for h in doc.headings if h.line > toc.line), len(doc.lines) + 1)
    findings: list[Finding] = []
    actual: list[tuple[int, str, str]] = []
    actual_lines: list[int] = []
    for number in range(toc.line + 1, end):
        line = doc.lines[number - 1]
        if not line.strip() or _THEMATIC_BREAK_RE.match(line):
            continue
        entry = _TOC_ENTRY_RE.match(line)
        if entry is None:
            findings.append(
                Finding(path, number, f"unexpected line in the table of contents: {line}")
            )
            continue
        depth = len(entry["indent"]) // 2
        actual.append((depth, " ".join(render_plain(entry["text"]).split()), entry["anchor"]))
        actual_lines.append(number)

    expected = [
        (h.level - TOC_LEVELS[0], " ".join(h.text.split()), h.anchor)
        for h in doc.headings
        if h.level in TOC_LEVELS and h is not toc
    ]

    matcher = difflib.SequenceMatcher(a=expected, b=actual, autojunk=False)
    for tag, e_start, e_end, a_start, a_end in matcher.get_opcodes():
        if tag == "equal":
            continue
        line = actual_lines[a_start] if a_start < len(actual_lines) else end - 1
        findings.extend(
            Finding(path, line, f"table of contents lacks heading: {_toc_entry(entry)}")
            for entry in expected[e_start:e_end]
        )
        findings.extend(
            Finding(path, number, f"entry matches no heading at its position: {_toc_entry(entry)}")
            for entry, number in zip(
                actual[a_start:a_end], actual_lines[a_start:a_end], strict=True
            )
        )
    return findings


def _toc_entry(entry: tuple[int, str, str]) -> str:
    depth, text, anchor = entry
    return f"{'  ' * depth}- [{text}](#{anchor})"


def check_docs(root: Path, files: list[str]) -> list[Finding]:
    markdown_files = [
        path for path in files if path.endswith(".md") and not (root / path).is_symlink()
    ]
    docs = {path: parse((root / path).read_text(encoding="utf-8")) for path in markdown_files}
    file_set, dirs = set(files), _directories(files)

    findings: list[Finding] = []
    for path, doc in docs.items():
        findings += _check_links(path, doc, docs, file_set, dirs)
        if is_main_doc(path):
            findings += _check_toc(path, doc)
            findings += _check_numbering(path, doc)
    return findings
