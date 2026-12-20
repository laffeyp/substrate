# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Defines `substrate install`, which links the command into ~/.local/bin and adds that to PATH."""

from __future__ import annotations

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
