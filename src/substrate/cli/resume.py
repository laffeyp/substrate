# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Defines `substrate resume`, which continues a paused run on its existing record."""

from __future__ import annotations

import asyncio
import sys
from collections.abc import Coroutine
from pathlib import Path
from typing import Any

import click

from substrate.topology.run_result import RunResult
from substrate.topology.runtime import Runtime
from substrate.topology.topology import Initial, Topology

from .utils import (
    EXIT_CODES,
    console,
    exit_on_failure,
    follow_run,
    load_attribute,
    load_topology,
    tail_option,
    topology_module_option,
    verbose_option,
)


def _make_input(reference: str) -> object:
    factory = load_attribute(reference)
    if not callable(factory):
        raise click.ClickException(f"{reference} is not a function")
    return factory()


def _resume(topology: Topology, record_root: Path, given: object) -> Coroutine[Any, Any, RunResult]:
    if isinstance(given, Initial):
        return topology.resume(record_root, given)
    return Runtime(record_root, persistent=True).resume(topology, resume_event=given)


@click.command()
@click.argument("root", type=click.Path(exists=True))
@topology_module_option
@click.option(
    "--input",
    "input_reference",
    required=True,
    help="path/to/module.py:function, with no arguments: it returns the Initial to go on with, "
    "or, in the deprecated form, an external event",
)
@tail_option
@verbose_option
def resume(
    *, root: str, topology_module: str | None, input_reference: str, tail: bool, verbose: bool
) -> None:
    """Go on with a paused run, in the record it has at ROOT.

    The topology is the one the paused run used. The command takes the record's lock, folds the
    Views over the events already there, starts the Producer that --input gives, and writes on
    from the last seq until the run ends or pauses again.

    Exit: 0 finalised, 1 failed, 2 paused, 64 config, 65 lock contention, 130 SIGINT."""
    record_root = Path(root)
    with exit_on_failure(record_root):
        topology = load_topology(topology_module)
        running = _resume(topology, record_root, _make_input(input_reference))
        if tail:
            running = follow_run(running, record_root, lifecycle=verbose)
        result = asyncio.run(running)
    click.echo(result.record_root)
    console.print(f"[{result.status}] {result.record_root}")
    sys.exit(EXIT_CODES[result.status])
