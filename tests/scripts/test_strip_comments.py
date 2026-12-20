# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""`scripts/strip_comments.py` leaves the top of a file, tool instructions, and the code."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest

KERNEL = Path(__file__).parents[2]
TYPESCRIPT = KERNEL.parent / "substrate-ui" / "node_modules" / "typescript"

PYTHON = '''# SPDX-License-Identifier: X
"""What the file is."""

import os  # noqa: F401 - read by the shell

# a note
LIMIT = 3  # another note


@group.command()
def verb() -> None:
    """The help a person reads."""


class Part:
    """What a part is."""

    size = "# not a comment"
    """What size is."""

    def run(self) -> None:
        """What it does."""
'''
PYTHON_LEFT = '''# SPDX-License-Identifier: X
"""What the file is."""

import os  # noqa: F401 - read by the shell

LIMIT = 3


@group.command()
def verb() -> None:
    """The help a person reads."""


class Part:

    size = "# not a comment"

    def run(self) -> None:
        pass
'''
SCRIPT = """// SPDX-License-Identifier: X
// What the file is.

import { a } from "./a";

/** What it draws. */
export const Draw = () => (
  <p>
    {/* a note */}
    words // on the page
  </p>
);
// eslint-disable-next-line no-console -- the one log
console.log(a, "// not a comment"); // a note
"""
SCRIPT_LEFT = """// SPDX-License-Identifier: X
// What the file is.

import { a } from "./a";

export const Draw = () => (
  <p>
    words // on the page
  </p>
);
// eslint-disable-next-line no-console -- the one log
console.log(a, "// not a comment");
"""


def _strip(root: Path, *arguments: str) -> subprocess.CompletedProcess[str]:
    command = [sys.executable, str(KERNEL / "scripts" / "strip_comments.py"), *arguments]
    return subprocess.run(command, cwd=root, capture_output=True, text=True)


def test_python_keeps_its_top_its_help_and_its_code(tmp_path: Path) -> None:
    file = tmp_path / "part.py"
    file.write_text(PYTHON)

    assert _strip(tmp_path, "part.py").returncode == 0

    assert file.read_text() == PYTHON_LEFT


def test_a_check_names_the_file_that_holds_a_comment_and_leaves_it(tmp_path: Path) -> None:
    file = tmp_path / "part.py"
    file.write_text(PYTHON)

    checked = _strip(tmp_path, "--check", "part.py")

    assert checked.returncode == 1
    assert checked.stdout == "part.py: holds a comment below the top of the file\n"
    assert file.read_text() == PYTHON


def test_a_check_passes_a_stripped_file(tmp_path: Path) -> None:
    (tmp_path / "part.py").write_text(PYTHON_LEFT)

    assert _strip(tmp_path, "--check", "part.py").returncode == 0


@pytest.mark.skipif(not TYPESCRIPT.exists(), reason="needs substrate-ui's node_modules")
def test_typescript_keeps_its_top_its_page_text_and_its_code(tmp_path: Path) -> None:
    (tmp_path / "package.json").write_text("{}")
    (tmp_path / "node_modules").mkdir()
    (tmp_path / "node_modules" / "typescript").symlink_to(TYPESCRIPT)
    file = tmp_path / "draw.tsx"
    file.write_text(SCRIPT)
    assert _strip(tmp_path, "draw.tsx").returncode == 0
    assert file.read_text() == SCRIPT_LEFT


def test_generated_files_are_left_alone(tmp_path: Path) -> None:
    file = tmp_path / "signals_gen.py"
    file.write_text(PYTHON)
    assert _strip(tmp_path, "signals_gen.py").returncode == 0
    assert file.read_text() == PYTHON
