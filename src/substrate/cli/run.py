# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Defines `substrate run`, which runs a topology from a module and writes its run record."""

from __future__ import annotations

import asyncio
import sys
import uuid
from pathlib import Path
from typing import Any

import click

from substrate.event.kinds import RESERVED_PREFIX
from substrate.exceptions import BusLockedError, RegistrationError, UnsupportedPlatformError
from substrate.record.record_reader import read_record
from substrate.runtime.execution import Runtime

from . import main
from .utils import (
    EXIT_CONFIG,
    EXIT_FAILED,
    EXIT_LOCKED,
    EXIT_OK,
    EXIT_PAUSED,
    EXIT_SIGINT,
    FAILURE_KINDS,
    _drive_maybe_tailing,
    _err,
    _load_attr,
)


def _failure_summary(root: Path) -> tuple[dict[str, int], int]:
    counts: dict[str, int] = {}
    for env in read_record(root):
        kind = str(env.get("kind", ""))
        if kind in FAILURE_KINDS:
            short = kind.removeprefix(RESERVED_PREFIX)
            counts[short] = counts.get(short, 0) + 1
    return counts, sum(counts.values())


async def _run_maybe_tailing(
    rt: Any, topology: Any, record_root: Path, tail_live: bool, verbose: bool
) -> Any:
    return await _drive_maybe_tailing(rt.run(topology), record_root, tail_live, verbose)


@main.command()
@click.option(
    "--topology-module",
    "topology_module",
    help="path/to/module.py:attribute — EXECUTES that module as code with your privileges "
    "(no sandbox); only point it at code you trust",
)
@click.option("--root", "root", default=None, help="record root (default: ./runs/<run-id>)")
@click.option("--persistent", is_flag=True, help="persistent-bus mode (exclusive lock)")
@click.option("--writer-stats", is_flag=True, help="emit the off-bus writer_stats sidecar")
@click.option("--diagnostics", is_flag=True, help="emit the off-bus diagnostics sidecar")
@click.option(
    "--tail", "tail_live", is_flag=True, help="stream events to stderr while the run progresses"
)
@click.option(
    "--verbose", is_flag=True, help="with --tail, also stream substrate.* lifecycle events"
)
@click.option(
    "--strict", is_flag=True, help="exit nonzero if any Producer/input/predicate failure occurred"
)
def run(
    topology_module: str | None,
    root: str | None,
    persistent: bool,
    writer_stats: bool,
    diagnostics: bool,
    tail_live: bool,
    verbose: bool,
    strict: bool,
) -> None:
    """Run a topology to a run record (F-CLI-1). Prints the record root to stdout on every
    exit. Exit: 0 finalised, 1 failed, 2 paused, 64 config, 65 lock contention, 130 SIGINT.

    --tail streams events to stderr as the run progresses (default: application events
    only; add --verbose for substrate.* lifecycle events too) over the read-only attach
    follower (F-PERS-4) — the run record is the source of truth, never the runtime's
    internals."""
    spec = topology_module
    if not spec:
        _err.print("[config] --topology-module is required")
        sys.exit(EXIT_CONFIG)
    record_root = Path(root) if root else Path("runs") / str(uuid.uuid4())
    try:
        topology = _load_attr(spec)
    except click.ClickException as exc:
        _err.print(f"[config] {exc.message}")
        click.echo(str(record_root))
        sys.exit(EXIT_CONFIG)

    rt = Runtime(
        record_root, persistent=persistent, writer_stats=writer_stats, diagnostics=diagnostics
    )
    try:
        result = asyncio.run(_run_maybe_tailing(rt, topology, record_root, tail_live, verbose))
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
    fail_counts, fail_total = _failure_summary(record_root)
    if fail_total:
        summary = ", ".join(f"{n} {k}" for k, n in sorted(fail_counts.items()))
        _err.print(f"[{result.status}] {result.record_root}  WARNING: {summary} (read the record)")
        if strict and code == EXIT_OK:
            code = EXIT_FAILED
    else:
        _err.print(f"[{result.status}] {result.record_root}")
    sys.exit(code)
