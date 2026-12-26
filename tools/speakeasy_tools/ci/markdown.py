# SPDX-FileCopyrightText: 2026 Elad Avron
# SPDX-License-Identifier: GPL-3.0-or-later WITH LicenseRef-AppStore-Exception
"""Just enough GitHub Flavored Markdown parsing for the docs integrity checks.

Extracts headings (with the anchors GitHub generates for them), explicit HTML anchors, and links,
while ignoring fenced code blocks and inline code.
"""

import re
import unicodedata
from dataclasses import dataclass

_FENCE_RE = re.compile(r"^ {0,3}(`{3,}|~{3,})")
_HEADING_RE = re.compile(r"^ {0,3}(#{1,6})[ \t]+(.*?)(?:[ \t]+#+)?[ \t]*$")
_HTML_ANCHOR_RE = re.compile(r"<a\s+(?:[^>]*\s)?(?:id|name)=\"([^\"]+)\"", re.IGNORECASE)
_CODE_SPAN_RE = re.compile(r"(`+)(.+?)(?<!`)\1(?!`)")
_LINK_TEXT = r"\[((?:[^\[\]]|\[[^\[\]]*\])*)\]"
_LINK_TARGET = r"\((<[^>]*>|[^()\s]*(?:\([^()\s]*\)[^()\s]*)*)(?:\s+\"[^\"]*\")?\)"
_LINK_RE = re.compile(r"!?" + _LINK_TEXT + _LINK_TARGET)
_REFERENCE_DEFINITION_RE = re.compile(r"^ {0,3}\[[^\]]+\]:\s+(<[^>]*>|\S+)")
_HTML_TAG_RE = re.compile(r"<[^>]+>")
_ESCAPE_RE = re.compile(r"\\([!-/:-@\[-`{-~])")
_UNDERSCORE_EMPHASIS_RE = re.compile(r"(?<!\w)_+|_+(?!\w)")
_HEADING_NUMBER_RE = re.compile(
    r"^(?:Phase\s+(?P<phase>\d+)(?=[\s:]|$)|(?P<number>\d+(?:\.\d+)+|\d+(?=\.))\.?(?=\s|$))"
)


@dataclass(frozen=True)
class Heading:
    level: int
    text: str
    """Plain text as rendered by GitHub (formatting removed)."""
    anchor: str
    line: int

    @property
    def number(self) -> tuple[int, ...] | None:
        """The heading's section number, e.g. ``(4, 1)`` for "4.1 Layering" or "Phase 4"."""
        match = _HEADING_NUMBER_RE.match(self.text)
        if match is None:
            return None
        return tuple(int(part) for part in (match["phase"] or match["number"]).split("."))

    @property
    def is_phase(self) -> bool:
        return self.text.startswith("Phase ") and self.number is not None


@dataclass(frozen=True)
class Link:
    target: str
    line: int


@dataclass(frozen=True)
class Document:
    lines: list[str]
    headings: list[Heading]
    links: list[Link]
    anchors: frozenset[str]


def _render_prose(text: str) -> str:
    text = _LINK_RE.sub(lambda m: m[1], text)
    text = _HTML_TAG_RE.sub("", text)
    escaped: list[str] = []

    def protect(match: re.Match[str]) -> str:
        escaped.append(match[1])
        return f"\0{len(escaped) - 1}\0"

    text = _ESCAPE_RE.sub(protect, text)
    text = text.replace("*", "").replace("~", "")
    text = _UNDERSCORE_EMPHASIS_RE.sub("", text)
    return re.sub(r"\0(\d+)\0", lambda m: escaped[int(m[1])], text)


def render_plain(inline: str) -> str:
    """Render inline Markdown to the plain text GitHub displays."""
    parts: list[str] = []
    position = 0
    for match in _CODE_SPAN_RE.finditer(inline):
        parts.append(_render_prose(inline[position : match.start()]))
        parts.append(match[2])
        position = match.end()
    parts.append(_render_prose(inline[position:]))
    return "".join(parts).strip()


def github_slug(text: str) -> str:
    """Anchor GitHub derives from a heading's plain text (the github-slugger algorithm).

    Lowercases, drops everything except letters, marks, numbers, connector punctuation (``_``),
    hyphens, and spaces, then turns each space into a hyphen. Duplicates are handled by
    :func:`parse`.
    """
    kept = (
        char
        for char in text.lower()
        if char in "- " or unicodedata.category(char)[0] in "LMN" or char == "_"
    )
    return "".join(kept).replace(" ", "-")


def _mask_code_spans(line: str) -> str:
    return _CODE_SPAN_RE.sub(lambda m: " " * len(m[0]), line)


def parse(source: str) -> Document:
    lines = source.splitlines()
    headings: list[Heading] = []
    links: list[Link] = []
    anchors: set[str] = set()
    slug_counts: dict[str, int] = {}
    fence: str | None = None

    for number, line in enumerate(lines, start=1):
        fence_match = _FENCE_RE.match(line)
        if fence is not None:
            if fence_match and fence_match[1][0] == fence[0] and len(fence_match[1]) >= len(fence):
                fence = None
            continue
        if fence_match:
            fence = fence_match[1]
            continue

        anchors.update(_HTML_ANCHOR_RE.findall(line))
        heading_match = _HEADING_RE.match(line)
        if heading_match:
            text = render_plain(heading_match[2])
            base = github_slug(text)
            anchor = base
            while anchor in slug_counts:
                slug_counts[base] += 1
                anchor = f"{base}-{slug_counts[base]}"
            slug_counts.setdefault(anchor, 0)
            anchors.add(anchor)
            headings.append(Heading(len(heading_match[1]), text, anchor, number))

        masked = _mask_code_spans(line)
        links.extend(Link(m[2].strip("<>"), number) for m in _LINK_RE.finditer(masked))
        definition = _REFERENCE_DEFINITION_RE.match(masked)
        if definition:
            links.append(Link(definition[1].strip("<>"), number))

    return Document(lines, headings, links, frozenset(anchors))
