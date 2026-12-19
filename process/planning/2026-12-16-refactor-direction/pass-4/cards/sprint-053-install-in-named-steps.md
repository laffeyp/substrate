---
id: 053
status: pending
phase: 4
pass_kind: functional
---

# Sprint 053 — `substrate install` in named steps

## scope

`cli/install.py` finds the script, links it, asks whether the folder is on PATH and adds it to a shell's profile, in one function each. `tests/cli/test_install.py` covers a file that is in the way, a link to an older script, and a profile whose last line has no end, which no test covers.

## prerequisites

- 044 (registers the command)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate/cli/install.py`
- `tests/cli/test_main_module.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- A file at `~/.local/bin/substrate` that is not a link to the script is never changed.
- A profile gets its line once.

## artifact contract

### Files created

- `tests/cli/test_install.py`

### Files modified

- `src/substrate/cli/install.py`

### Edits

**`src/substrate/cli/install.py`**, lines 7–90, the rest of the file. Old:

```python
import os
import sys
import sysconfig
from pathlib import Path

import click

from . import main

_INSTALL_MARK = "# added by `substrate install`"


def _installed_script() -> Path | None:
    folders = [sysconfig.get_path("scripts")]
    try:
        folders.append(sysconfig.get_path("scripts", sysconfig.get_preferred_scheme("user")))
    except (KeyError, AttributeError):
        pass
    folders.append(str(Path(sys.executable).parent))
    for folder in folders:
        script = Path(folder) / "substrate"
        if script.is_file():
            return script
    return None


def _profiles(home: Path) -> list[Path]:
    shell = Path(os.environ.get("SHELL", "")).name
    if shell == "zsh":
        return [home / ".zshrc", home / ".zprofile"]
    if shell == "bash":
        return [home / ".bashrc", home / ".bash_profile"]
    if shell == "fish":
        return [home / ".config" / "fish" / "conf.d" / "substrate.fish"]
    return [home / ".profile"]


@main.command("install")
def install_command() -> None:
    """Put the `substrate` command on PATH. Run once after `pip3 install substrate-kernel`, as
    `python3 -m substrate install`."""
    if os.name == "nt":
        raise click.ClickException("substrate install supports macOS and Linux")
    script = _installed_script()
    if script is None:
        raise click.ClickException(
            f"no substrate script found for {sys.executable}; install with pip3 install substrate-kernel"
        )
    home = Path.home()
    bin_dir = home / ".local" / "bin"
    link = bin_dir / "substrate"
    bin_dir.mkdir(parents=True, exist_ok=True)
    if link.is_symlink() or not link.exists():
        if link.is_symlink() and link.resolve() != script.resolve():
            link.unlink()
        if not link.is_symlink():
            link.symlink_to(script)
    elif link.resolve() != script.resolve():
        raise click.ClickException(
            f"{link} exists and is not a link to {script}; remove it and rerun"
        )
    click.echo(f"linked {link} -> {script}")
    on_path = any(
        Path(p).expanduser().resolve() == bin_dir.resolve()
        for p in os.environ.get("PATH", "").split(os.pathsep)
        if p
    )
    if on_path:
        click.echo("substrate is ready: substrate conformance")
        return
    for profile in _profiles(home):
        line = (
            f"fish_add_path $HOME/.local/bin  {_INSTALL_MARK}\n"
            if profile.suffix == ".fish"
            else f'export PATH="$HOME/.local/bin:$PATH"  {_INSTALL_MARK}\n'
        )
        text = profile.read_text(encoding="utf-8") if profile.exists() else ""
        if _INSTALL_MARK in text:
            continue
        profile.parent.mkdir(parents=True, exist_ok=True)
        with profile.open("a", encoding="utf-8") as fh:
            fh.write(("\n" if text and not text.endswith("\n") else "") + line)
        click.echo(f"added {bin_dir} to PATH in {profile}")
    click.echo("open a new terminal, then: substrate conformance")
```

New:

```python
import os
import sys
import sysconfig
from pathlib import Path

import click

_INSTALL_MARK = "# added by `substrate install`"

_OTHER_PROFILES = (".profile",)
_PROFILES: dict[str, tuple[str, ...]] = {
    "zsh": (".zshrc", ".zprofile"),
    "bash": (".bashrc", ".bash_profile"),
    "fish": (".config/fish/conf.d/substrate.fish",),
}


def _installed_script() -> Path | None:
    folders = (
        sysconfig.get_path("scripts"),
        sysconfig.get_path("scripts", sysconfig.get_preferred_scheme("user")),
        Path(sys.executable).parent,
    )
    scripts = (Path(folder) / "substrate" for folder in folders)
    return next((script for script in scripts if script.is_file()), None)


def _link(link: Path, script: Path) -> None:
    if link.resolve() == script.resolve():
        return
    if link.is_symlink():
        link.unlink()
    elif link.exists():
        raise click.ClickException(
            f"{link} exists and is not a link to {script}; remove it and rerun"
        )
    link.parent.mkdir(parents=True, exist_ok=True)
    link.symlink_to(script)


def _is_on_path(folder: Path, search_path: str) -> bool:
    entries = (entry for entry in search_path.split(os.pathsep) if entry)
    return folder.resolve() in (Path(entry).expanduser().resolve() for entry in entries)


def _profiles(home: Path, shell: str) -> list[Path]:
    return [home / name for name in _PROFILES.get(Path(shell).name, _OTHER_PROFILES)]


def _path_line(profile: Path) -> str:
    if profile.suffix == ".fish":
        return f"fish_add_path $HOME/.local/bin  {_INSTALL_MARK}\n"
    return f'export PATH="$HOME/.local/bin:$PATH"  {_INSTALL_MARK}\n'


def _add_to_profile(profile: Path, folder: Path) -> None:
    text = profile.read_text(encoding="utf-8") if profile.exists() else ""
    if _INSTALL_MARK in text:
        return
    line_end = "\n" if text and not text.endswith("\n") else ""
    profile.parent.mkdir(parents=True, exist_ok=True)
    with profile.open("a", encoding="utf-8") as file:
        file.write(f"{line_end}{_path_line(profile)}")
    click.echo(f"added {folder} to PATH in {profile}")


@click.command("install")
def install_command() -> None:
    """Put the `substrate` command on PATH. Run once after `pip3 install substrate-kernel`, as
    `python3 -m substrate install`."""
    if os.name == "nt":
        raise click.ClickException("substrate install supports macOS and Linux")
    script = _installed_script()
    if script is None:
        raise click.ClickException(
            f"no substrate script found for {sys.executable}; "
            f"install with pip3 install substrate-kernel"
        )
    home = Path.home()
    folder = home / ".local" / "bin"
    link = folder / "substrate"
    _link(link, script)
    click.echo(f"linked {link} -> {script}")
    if _is_on_path(folder, os.environ.get("PATH", "")):
        click.echo("substrate is ready: substrate conformance")
        return
    for profile in _profiles(home, os.environ.get("SHELL", "")):
        _add_to_profile(profile, folder)
    click.echo("open a new terminal, then: substrate conformance")
```

**`tests/cli/test_install.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests what `substrate install` does with a file, a link and a profile that are already there."""

from pathlib import Path

import pytest
from click.testing import CliRunner

from substrate.cli import main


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
```

### Content assertions

- `sh -c '! grep -nE "from \. import main|AttributeError" src/substrate/cli/install.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/cli/install.py tests/cli/test_install.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/cli/install.py tests/cli/test_install.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select ANN401,SLF001,FBT001 src/substrate/cli/install.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/cli/test_install.py tests/cli/test_main_module.py tests/test_structure.py` returns 0

## observation contract

None; the card changes no line the command prints and no file it writes.

## rules

- 13: which profiles a shell reads is a table, not a chain of tests.
- 14: the command names the steps, and each step is a function at one level.
- 18: the shell and the search path are read from the environment in the command and handed to the functions that decide.
- 19: the `except` that dropped an error goes. `sysconfig.get_preferred_scheme` is in Python since 3.10 and the project needs 3.12; its documentation gives a name that `get_path` takes.

## done criteria

Each step of `substrate install` can be read alone, and the command does what it did.

## notes

`_installed_script` keeps its name: `tests/cli/test_main_module.py` replaces it, because it finds a file outside the project. The new tests use the script that the environment has installed, which `uv` puts beside the interpreter.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
