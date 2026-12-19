# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Defines `substrate validate`, which checks a topology's declarations without running it."""

from __future__ import annotations

import sys

import click

from substrate.topology.topology import Topology

from . import main
from .utils import (
    EXIT_CONFIG,
    _err,
    _load_attr,
)


@main.command()
@click.option(
    "--topology-module", "topology_module", required=True, help="path/to/module.py:attribute"
)
def validate(topology_module: str) -> None:
    """Static topology lint (F-CLI-3): undeclared event-kind references and parts no run can drive,
    a missing TerminationPolicy, wall-clock cooldown flags, and a counts summary. Runs nothing.
    Exit 0 (clean) / 64 (the topology is refused)."""
    try:
        topology: Topology = _load_attr(topology_module)
        topology.validate()
        topology.bodies_for_run()
    except click.ClickException as exc:
        _err.print(f"[FAIL] {exc.message}")
        sys.exit(EXIT_CONFIG)
    except Exception as exc:  # noqa: BLE001 — the CLI's top level: any failure becomes an [FAIL] line and an exit code
        _err.print(f"[FAIL] {type(exc).__name__}: {exc}")
        sys.exit(EXIT_CONFIG)

    click.echo(
        f"{len(topology.producers)} Producer kinds, {len(topology.triggers)} Triggers, "
        f"{len(topology.routes)} Routes, {len(topology.views)} Views, "
        f"{0 if topology.termination is None else 1} TerminationPolicy."
    )
    if topology.has_wall_clock_cooldown:
        click.echo('1+ WallClock cooldown registered -> replay ceiling = "3b".')
    if topology.termination is None:
        click.echo("note: no TerminationPolicy registered -> the run defaults to quiescence.")
    click.echo("[OK] Topology validates.")
