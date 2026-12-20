# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests what `substrate install` does with a file, a link and a profile that are already there."""

from pathlib import Path

import pytest
from click.testing import CliRunner

from substrate_command_line import main


@pytest.fixture
def home(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("SHELL", "/bin/sh")
    monkeypatch.setenv("PATH", "/usr/bin:/bin")
    (tmp_path / ".local" / "bin").mkdir(parents=True)
    return tmp_path


def test_a_file_in_the_way_is_left_as_it_is(home: Path) -> None:
    present = home / ".local" / "bin" / "substrate"
    present.write_text("another program\n")

    result = CliRunner().invoke(main, ["install"])

    assert result.exit_code == 1
    assert "exists and is not a link to" in result.stderr
    assert present.read_text() == "another program\n"


def test_a_link_to_an_older_script_is_replaced(home: Path) -> None:
    older = home / "older"
    older.write_text("#!/bin/sh\n")
    link = home / ".local" / "bin" / "substrate"
    link.symlink_to(older)

    result = CliRunner().invoke(main, ["install"])

    assert result.exit_code == 0, result.output
    assert link.resolve() != older.resolve()
    assert f"linked {link} -> {link.readlink()}" in result.stdout


def test_the_line_for_path_starts_on_a_line_of_its_own(home: Path) -> None:
    profile = home / ".profile"
    profile.write_text("export EDITOR=vi")

    result = CliRunner().invoke(main, ["install"])

    first, second = profile.read_text().splitlines()
    assert result.exit_code == 0, result.output
    assert first == "export EDITOR=vi"
    assert second.startswith('export PATH="$HOME/.local/bin:$PATH"')
