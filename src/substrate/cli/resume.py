# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""`substrate resume`."""

from __future__ import annotations

import asyncio
import sys
from pathlib import Path

import click

from substrate.kernel.errors import BusLockedError, UnsupportedPlatformError
from substrate.kernel.runtime import Runtime
from substrate.kernel.registration import RegistrationError

from . import main
from ._common import (
    EXIT_CONFIG,
    EXIT_FAILED,
    EXIT_LOCKED,
    EXIT_OK,
    EXIT_PAUSED,
    EXIT_SIGINT,
    _err,
    _load_attr,
    _load_topology,
    _resume_maybe_tailing,
)


@main.command()
@click.argument("root", type=click.Path(exists=True))
@click.option("--topology", "topology_name", help="bundled topology name")
@click.option(
    "--topology-module",
    "topology_module",
    help="path/to/module.py:func — EXECUTES that module as code with your privileges "
    "(no sandbox); only point it at code you trust",
)
@click.option(
    "--input",
    "input_spec",
    required=True,
    help="resume event factory: path/to/module.py:func (zero-arg callable -> the external "
    "resume event Struct a resume Trigger subscribes to)",
)
@click.option(
    "--tail", "tail_live", is_flag=True, help="stream events to stderr while the run progresses"
)
@click.option(
    "--verbose", is_flag=True, help="with --tail, also stream substrate.* lifecycle events"
)
def resume(
    root: str,
    topology_name: str | None,
    topology_module: str | None,
    input_spec: str,
    tail_live: bool,
    verbose: bool,
) -> None:
    """Resume a paused persistent-bus run (F-TERM-3 / F-CLI; design §6).

    Reattaches to the EXISTING record at <root> (re-acquires the exclusive lock, restores
    next_seq from the log tail, refolds the registered Views over the record), appends the
    external resume event so the resume Trigger fires the continuation Producer, and drives
    to the next terminal — appending on the SAME seq sequence as the paused run.

    The topology is re-resolved fresh (same factory the paused run used). Exit: 0 finalised,
    1 failed, 2 paused (paused again), 64 config, 65 lock contention, 130 SIGINT."""
    record_root = Path(root)
    spec = topology_module or topology_name
    if not spec:
        _err.print("[config] one of --topology or --topology-module is required")
        click.echo(str(record_root))
        sys.exit(EXIT_CONFIG)
    try:
        topology = _load_topology(spec)
        event_factory = _load_attr(input_spec) if ":" in input_spec else None
        if event_factory is None:
            raise click.ClickException(
                f"--input must be a path/to/module.py:func reference, got {input_spec!r}"
            )
        resume_event = event_factory()
    except click.ClickException as exc:
        _err.print(f"[config] {exc.message}")
        click.echo(str(record_root))
        sys.exit(EXIT_CONFIG)

    # resume is a persistent-bus operation by construction (it reattaches to an existing,
    # lock-guarded record) — the runtime enforces persistent=True for resume().
    rt = Runtime(record_root, persistent=True)
    try:
        result = asyncio.run(
            _resume_maybe_tailing(rt, topology, resume_event, record_root, tail_live, verbose)
        )
    except KeyboardInterrupt:
        click.echo(str(record_root))
        sys.exit(EXIT_SIGINT)
    except BusLockedError as exc:
        _err.print(f"[lock] {exc}")
        click.echo(str(record_root))
        sys.exit(EXIT_LOCKED)
    except (RegistrationError, UnsupportedPlatformError) as exc:
        _err.print(f"[config] {type(exc).__name__}: {exc}")
        click.echo(str(record_root))
        sys.exit(EXIT_CONFIG)
    click.echo(result.record_root)
    code = {"finalised": EXIT_OK, "failed": EXIT_FAILED, "paused": EXIT_PAUSED}[result.status]
    _err.print(f"[{result.status}] {result.record_root}")
    sys.exit(code)
