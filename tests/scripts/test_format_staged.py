# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests what `scripts/format_staged.sh` does to the Python files staged for a commit."""

import ast
import os
import shutil
import subprocess
from pathlib import Path

import pytest

KERNEL = Path(__file__).parents[2]
WORDS = "word " * 30
COMMENT = f"""# {WORDS}
# and the paragraph goes on.
"""
SOURCE = f'''"""{WORDS}

- {WORDS}
"""

{COMMENT}MODEL_TEXT = "{WORDS}"
'''


def _run(root, *command):
    environment = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
    return subprocess.run(
        command, cwd=root, env=environment, stdout=subprocess.PIPE, text=True, check=True
    ).stdout


def _stage(root):
    _run(root, "git", "init", "-q")
    shutil.copy(KERNEL / "pyproject.toml", root)
    file = root / "long.py"
    file.write_text(SOURCE)
    _run(root, "git", "add", ".")
    return file


def _format(root):
    _run(root, "bash", str(KERNEL / "scripts" / "format_staged.sh"))


def _staged(root):
    return _run(root, "git", "show", ":long.py")


@pytest.fixture(scope="module")
def formatted(tmp_path_factory):
    root = tmp_path_factory.mktemp("repository")
    _stage(root)
    _format(root)
    return root


def test_the_formatted_file_is_staged_again(formatted):
    assert _staged(formatted) == (formatted / "long.py").read_text() != SOURCE


def test_the_docstring_at_the_top_is_wrapped_and_keeps_its_words(formatted):
    docstring = ast.get_docstring(ast.parse(_staged(formatted)), clean=False)

    assert all(len(line) <= 100 for line in docstring.splitlines())
    assert "\n- word" in docstring
    assert "\n  word" in docstring
    assert docstring.split() == ast.get_docstring(ast.parse(SOURCE), clean=False).split()


def test_a_comment_below_the_top_goes_and_nothing_else_does(formatted):
    assert _staged(formatted).split() == SOURCE.replace(COMMENT, "").split()


def test_a_long_string_stays_as_it_is(formatted):
    over = [line for line in _staged(formatted).splitlines() if len(line) > 100]

    assert over == [f'MODEL_TEXT = "{WORDS}"']


def test_a_partly_staged_file_is_left_alone(tmp_path):
    file = _stage(tmp_path)
    file.write_text(SOURCE + "LATER = 1\n")

    _format(tmp_path)

    assert _staged(tmp_path) == SOURCE
    assert file.read_text() == SOURCE + "LATER = 1\n"
