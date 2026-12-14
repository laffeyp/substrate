# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""A commit's staged Python files are wrapped and staged again by `scripts/format_staged.sh`."""

from __future__ import annotations

import ast
import os
import shutil
import subprocess
from pathlib import Path

KERNEL = Path(__file__).parents[2]
WORDS = "word " * 30
SOURCE = f'''"""{WORDS}

- {WORDS}
"""

# {WORDS}
# and the paragraph goes on.
MODEL_TEXT = "{WORDS}"
'''


def _git(root: Path, *arguments: str) -> str:
    environment = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
    return subprocess.run(
        ["git", *arguments], cwd=root, env=environment, capture_output=True, text=True, check=True
    ).stdout


def _format_staged(root: Path) -> None:
    environment = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
    script = KERNEL / "scripts" / "format_staged.sh"
    subprocess.run(["bash", str(script)], cwd=root, env=environment, check=True)


def _repository(root: Path) -> Path:
    _git(root, "init", "-q")
    shutil.copy(KERNEL / "pyproject.toml", root)
    file = root / "long.py"
    file.write_text(SOURCE)
    _git(root, "add", ".")
    return file


def test_the_top_docstring_wraps_other_comments_go_and_strings_stay(tmp_path: Path) -> None:
    file = _repository(tmp_path)
    _format_staged(tmp_path)
    staged = _git(tmp_path, "show", ":long.py")
    assert staged == file.read_text()
    over = [line for line in staged.splitlines() if len(line) > 100]
    assert over == [f'MODEL_TEXT = "{WORDS}"']
    top, text = SOURCE.split('"""\n\n# ')
    assert staged.split() == f'{top}""" MODEL_TEXT = "{WORDS}"'.split()
    assert "and the paragraph goes on" in text
    docstring = ast.get_docstring(ast.parse(staged), clean=False) or ""
    assert "\n- word" in docstring and "\n  word" in docstring


def test_a_partly_staged_file_is_left_alone(tmp_path: Path) -> None:
    file = _repository(tmp_path)
    file.write_text(SOURCE + "LATER = 1\n")
    _format_staged(tmp_path)
    assert _git(tmp_path, "show", ":long.py") == SOURCE
    assert file.read_text() == SOURCE + "LATER = 1\n"
