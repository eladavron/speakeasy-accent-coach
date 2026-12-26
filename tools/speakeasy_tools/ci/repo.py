# SPDX-FileCopyrightText: 2026 Elad Avron
# SPDX-License-Identifier: GPL-3.0-or-later WITH LicenseRef-AppStore-Exception
"""Repository access shared by the checks."""

import subprocess
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Finding:
    """A single check failure, reported as ``path:line: message``."""

    path: str
    line: int
    message: str

    def __str__(self) -> str:
        return f"{self.path}:{self.line}: {self.message}"


def _git(root: Path, *args: str) -> str:
    return subprocess.run(
        ["git", *args], cwd=root, capture_output=True, check=True, text=True
    ).stdout


def repo_root(start: Path) -> Path:
    """Return the top-level directory of the Git repository containing ``start``."""
    return Path(_git(start, "rev-parse", "--show-toplevel").strip())


def list_files(root: Path) -> list[str]:
    """List the repository's files (including symlinks) as POSIX paths relative to ``root``.

    Includes tracked and untracked files but not Git-ignored ones, so local runs check the same
    files CI will see once they are committed.
    """
    output = _git(root, "ls-files", "--cached", "--others", "--exclude-standard", "-z")
    return sorted({path for path in output.split("\0") if path and (root / path).is_file()})
