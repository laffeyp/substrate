# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Defines `substrate run`, which runs a topology from a module and writes its run record."""

from __future__ import annotations

import asyncio
import sys
import uuid
from collections import Counter
from collections.abc import Iterable
from pathlib import Path
from typing import Any

import click

from substrate.event.kinds import RESERVED_PREFIX
from substrate.record.record_reader import read_record
from substrate.topology.run_result import RunResult

from .utils import (
    EXIT_CODES,
    EXIT_FAILED,
    EXIT_OK,
    FAILURE_KINDS,
    console,
    exit_on_failure,
    follow_run,
    load_topology,
    tail_option,
    topology_module_option,
    verbose_option,
)


def _count_failures(frames: Iterable[dict[str, Any]]) -> Counter[str]:
    return Counter(
        frame["kind"].removeprefix(RESERVED_PREFIX)
        for frame in frames
        if frame["kind"] in FAILURE_KINDS
    )


def _describe_outcome(result: RunResult, failures: Counter[str]) -> str:
    line = f"[{result.status}] {result.record_root}"
    if not failures:
        return line
    summary = ", ".join(f"{count} {kind}" for kind, count in sorted(failures.items()))
    return f"{line}  WARNING: {summary} (read the record)"


@click.command()
@topology_module_option
@click.option("--root", default=None, help="record root (default: ./runs/<run-id>)")
@click.option("--persistent", is_flag=True, help="persistent-bus mode (exclusive lock)")
@click.option("--writer-stats", is_flag=True, help="emit the off-bus writer_stats sidecar")
@click.option("--diagnostics", is_flag=True, help="emit the off-bus diagnostics sidecar")
@tail_option
@verbose_option
@click.option(
    "--strict", is_flag=True, help="exit nonzero if any Producer/input/predicate failure occurred"
)
def run(
    *,
    topology_module: str | None,
    root: str | None,
    persistent: bool,
    writer_stats: bool,
    diagnostics: bool,
    tail: bool,
    verbose: bool,
    strict: bool,
) -> None:
    """Run a topology into a run record, and print the record's root to stdout.

    Exit: 0 finalised, 1 failed, 2 paused, 64 config, 65 lock contention, 130 SIGINT.

    --tail streams the application's events to stderr as they are written to the record;
    --verbose adds the substrate.* lifecycle events."""
    record_root = Path(root) if root else Path("runs") / str(uuid.uuid4())
    with exit_on_failure(record_root):
        running = load_topology(topology_module).run(
            record_root, persistent=persistent, writer_stats=writer_stats, diagnostics=diagnostics
        )
        if tail:
            running = follow_run(running, record_root, lifecycle=verbose)
        result = asyncio.run(running)
    click.echo(result.record_root)
    failures = _count_failures(read_record(record_root))
    console.print(_describe_outcome(result, failures))
    code = EXIT_CODES[result.status]
    sys.exit(EXIT_FAILED if strict and failures and code == EXIT_OK else code)
