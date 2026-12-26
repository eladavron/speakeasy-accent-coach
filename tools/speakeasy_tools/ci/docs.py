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
- Each decision-log entry (a level-4 heading; the Decisions section holds only category and entry
  headings) must follow the log's entry format: Date and Origin, then Questions and/or Resulting
  Decisions, with Options, Decision, Why, and Affects nested under the question they answer, in
  that order, and wrapped lines indented under their list item.
"""

import difflib
import posixpath
import re
from itertools import takewhile
from pathlib import Path, PurePosixPath
from urllib.parse import unquote

from speakeasy_tools.ci.markdown import Document, Heading, parse, render_plain
from speakeasy_tools.ci.repo import Finding

TOC_TITLE = "Table of contents"
TOC_LEVELS = (2, 3)
_TOC_ENTRY_RE = re.compile(r"^(?P<indent> *)[-*+] +\[(?P<text>.*)\]\(#(?P<anchor>[^)\s]*)\)\s*$")
_THEMATIC_BREAK_RE = re.compile(r"^ {0,3}([-*_])(?: *\1){2,} *$")
_EXTERNAL_RE = re.compile(r"^(?:[a-zA-Z][a-zA-Z0-9+.-]*:|//)")

DECISION_LOG = "docs/02-Decisions.md"
DECISIONS_TITLE = "Decisions"
_ENTRY_SECTIONS = ("Date", "Origin", "Questions", "Resulting Decisions")
_DECISION_FIELDS = ("Options", "Decision", "Why", "Affects")
_ENTRY_ITEM_RE = re.compile(
    rf"^(?P<indent> *)- (?:\*\*(?P<label>{'|'.join(_ENTRY_SECTIONS + _DECISION_FIELDS)}):\*\*)?"
)
_ENTRY_SECTIONS_RE = re.compile(
    r"Date Origin (Questions (Resulting Decisions )?|Resulting Decisions )"
)
_QUESTION_FIELDS_RE = re.compile(r"(Options )?Decision Why (Affects )?")
_RESULTING_FIELDS_RE = re.compile(r"(Decision Why (Affects )?)+")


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


def _check_decision_log(path: str, doc: Document) -> list[Finding]:
    start = next((h.line for h in doc.headings if h.level == 2 and h.text == DECISIONS_TITLE), None)
    if start is None:
        return [Finding(path, 1, f'decision log has no "## {DECISIONS_TITLE}" section')]
    headings = list(takewhile(lambda h: h.level > 2, (h for h in doc.headings if h.line > start)))
    section_end = next(
        (h.line for h in doc.headings if h.line > start and h.level <= 2), len(doc.lines) + 1
    )
    findings: list[Finding] = []
    for index, heading in enumerate(headings):
        if heading.level == 3:
            continue
        if heading.level != 4:
            findings.append(
                Finding(
                    path,
                    heading.line,
                    f'"{heading.text}" must be a category (###) or an entry (####) heading',
                )
            )
            continue
        end = headings[index + 1].line if index + 1 < len(headings) else section_end
        finding = _check_entry(path, doc.lines, heading, end)
        if finding is not None:
            findings.append(finding)
    return findings


def _check_entry(path: str, lines: list[str], heading: Heading, end: int) -> Finding | None:
    """Return the first place where the entry departs from the entry format, if any."""
    sections: list[str] = []
    groups: list[tuple[int, str, list[str]]] = []
    content_indent: int | None = None

    for number in range(heading.line + 1, end):
        line = lines[number - 1]
        if not line.strip():
            continue
        item = _ENTRY_ITEM_RE.match(line)
        if item is None:
            if content_indent is None or len(line) - len(line.lstrip(" ")) < content_indent:
                return Finding(path, number, "wrapped line is not indented under its list item")
            continue
        indent, label = len(item["indent"]), item["label"]
        content_indent = indent + 2
        if not _place_item(number, indent, label, sections, groups):
            item_name = f"**{label}:**" if label else "list item"
            return Finding(path, number, f"{item_name} is not where the entry format puts it")

    if not _ENTRY_SECTIONS_RE.fullmatch(_sequence(sections)):
        return Finding(
            path,
            heading.line,
            "entry needs Date, Origin, then Questions and/or Resulting Decisions; "
            f"found: {', '.join(sections) or 'nothing'}",
        )
    if "Questions" in sections and not any(kind == "question" for _, kind, _ in groups):
        return Finding(path, heading.line, "entry's Questions section has no question")
    for number, kind, fields in groups:
        pattern = _QUESTION_FIELDS_RE if kind == "question" else _RESULTING_FIELDS_RE
        if not pattern.fullmatch(_sequence(fields)):
            expected = (
                "[Options,] Decision, Why[, Affects]"
                if kind == "question"
                else "Decision, Why[, Affects] for each decision"
            )
            return Finding(
                path,
                number,
                f"{kind} needs {expected}, in that order; found: {', '.join(fields) or 'nothing'}",
            )
    return None


def _place_item(
    number: int,
    indent: int,
    label: str | None,
    sections: list[str],
    groups: list[tuple[int, str, list[str]]],
) -> bool:
    """Record an entry's list item where the entry format puts it; False if it fits nowhere."""
    if indent == 0:
        if label not in _ENTRY_SECTIONS:
            return False
        sections.append(label)
        if label == "Resulting Decisions":
            groups.append((number, label, []))
        return True
    section = sections[-1] if sections else None
    fields = groups[-1][2] if groups else []
    if section == "Questions" and indent == 2 and label is None:
        groups.append((number, "question", []))
        return True
    if section == "Questions" and indent == 6 and label is None:
        return fields[-1:] == ["Options"]
    if groups and (
        (section == "Questions" and indent == 4 and label in _DECISION_FIELDS)
        or (section == "Resulting Decisions" and indent == 2 and label in _DECISION_FIELDS[1:])
    ):
        fields.append(label)
        return True
    return False


def _sequence(labels: list[str]) -> str:
    return "".join(f"{label} " for label in labels)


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
        if path == DECISION_LOG:
            findings += _check_decision_log(path, doc)
    return findings
