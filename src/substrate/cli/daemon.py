# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""`substrate daemon` and the daemon lifecycle helpers."""

from __future__ import annotations

import sys
from pathlib import Path

import click

from substrate.cli import _daemon as daemon_client
from . import main
from ._common import (
    EXIT_CONFIG,
    _config_path_default,
    _err,
    _load_config,
)


def _daemon_server_path() -> str | None:
    section = _load_config().get("daemon", {})
    if not isinstance(section, dict):
        return None
    path = section.get("server_path")
    if not path or not isinstance(path, str):
        return None
    return path


def _double_fork_daemon(server_path: str) -> None:
    import os as _os

    pid = _os.fork()
    if pid != 0:
        _os.waitpid(pid, 0)
        return
    _os.setsid()
    pid2 = _os.fork()
    if pid2 != 0:
        _os._exit(0)
    devnull = _os.open(_os.devnull, _os.O_RDWR)
    _os.dup2(devnull, 0)
    _os.dup2(devnull, 1)
    _os.dup2(devnull, 2)
    _os.execv(sys.executable, [sys.executable, server_path])  # noqa: S606 — the daemon replaces this process


def _ensure_daemon_running() -> None:

    if daemon_client.is_running(timeout=1.0):
        return
    server_path = _daemon_server_path()
    if not server_path:
        _err.print(
            "[config] daemon not running and [daemon] server_path is empty in "
            f"{_config_path_default()} — set it to the absolute path of "
            "substrate-ui/server.py, or start the daemon manually."
        )
        raise SystemExit(EXIT_CONFIG)
    if not Path(server_path).exists():
        _err.print(f"[config] [daemon] server_path {server_path!r} does not exist")
        raise SystemExit(EXIT_CONFIG)
    _double_fork_daemon(server_path)
    import time as _time

    for _ in range(30):
        if daemon_client.is_running(timeout=0.5):
            return
        _time.sleep(0.1)
    _err.print("[config] daemon failed to start; try `substrate daemon --foreground`")
    raise SystemExit(EXIT_CONFIG)


@main.command()
@click.option("--foreground", is_flag=True, help="run the daemon in the foreground (blocks)")
def daemon(foreground: bool) -> None:
    """Start the substrate daemon. Reads `[daemon] server_path` from
    `~/.substrate/config.toml` for the executable path. `--foreground`
    execs into the daemon process; without it, the CLI double-forks and
    exits after the child is up.
    """
    server_path = _daemon_server_path()
    if not server_path:
        _err.print(
            f"[config] [daemon] server_path not set in {_config_path_default()}; "
            "set it to the absolute path of substrate-ui/server.py"
        )
        raise SystemExit(EXIT_CONFIG)
    if not Path(server_path).exists():
        _err.print(f"[config] [daemon] server_path {server_path!r} does not exist")
        raise SystemExit(EXIT_CONFIG)
    if foreground:
        import os as _os

        _os.execv(sys.executable, [sys.executable, server_path])  # noqa: S606 — foreground daemon replaces the CLI
    _double_fork_daemon(server_path)
    _err.print(f"[daemon] launched {server_path}")
