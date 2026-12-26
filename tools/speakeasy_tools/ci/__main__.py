# SPDX-FileCopyrightText: 2026 Elad Avron
# SPDX-License-Identifier: GPL-3.0-or-later WITH LicenseRef-AppStore-Exception
"""Command-line entry point: ``speakeasy-ci {markers,docs}``."""

import argparse
import sys
from collections.abc import Callable
from pathlib import Path

from speakeasy_tools.ci.docs import check_docs
from speakeasy_tools.ci.markers import check_markers
from speakeasy_tools.ci.repo import Finding, list_files, repo_root

CHECKS: dict[str, tuple[Callable[[Path, list[str]], list[Finding]], str]] = {
    "markers": (check_markers, "scan for junk-code markers and unapproved TEMPORARY markers"),
    "docs": (check_docs, "check doc links and anchors, numbering, and tables of contents"),
}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="speakeasy-ci", description="SpeakEasy principles and guidelines checks."
    )
    parser.add_argument(
        "--root",
        type=Path,
        help="repository to check (default: the Git repository containing the current directory)",
    )
    commands = parser.add_subparsers(dest="check", required=True)
    for name, (_, help_text) in CHECKS.items():
        commands.add_parser(name, help=help_text)
    args = parser.parse_args(argv)

    root = repo_root(args.root or Path.cwd())
    check, _ = CHECKS[args.check]
    findings = check(root, list_files(root))
    for finding in findings:
        print(finding)
    print(f"{args.check}: {len(findings)} problem(s)", file=sys.stderr)
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
