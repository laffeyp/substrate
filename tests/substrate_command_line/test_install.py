# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests what `substrate install` links and writes, and what it does with what is already there."""

import sysconfig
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


def test_the_command_is_linked_to_the_installed_script(home: Path) -> None:
    result = CliRunner().invoke(main, ["install"])

    link = home / ".local" / "bin" / "substrate"
    assert result.exit_code == 0, result.output
    assert link.is_symlink()
    assert link.resolve() == (Path(sysconfig.get_path("scripts")) / "substrate").resolve()


def test_a_second_install_changes_nothing(home: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("SHELL", "/bin/zsh")
    first = CliRunner().invoke(main, ["install"])
    assert first.exit_code == 0, first.output
    link = home / ".local" / "bin" / "substrate"
    linked = link.readlink()

    result = CliRunner().invoke(main, ["install"])

    assert result.exit_code == 0, result.output
    assert link.readlink() == linked
    assert "open a new terminal" in result.stdout
    for profile in (".zshrc", ".zprofile"):
        assert (home / profile).read_text().count("substrate install") == 1


def test_a_folder_that_is_on_path_needs_no_line_in_a_profile(
    home: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("SHELL", "/bin/zsh")
    monkeypatch.setenv("PATH", f"{home / '.local' / 'bin'}:/usr/bin")

    result = CliRunner().invoke(main, ["install"])

    assert result.exit_code == 0, result.output
    assert "substrate is ready" in result.stdout
    assert not (home / ".zshrc").exists()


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
