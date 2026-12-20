# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Defines `substrate validate`, which checks a topology's declarations without running it."""

from __future__ import annotations

import sys
from typing import NoReturn

import click

from substrate.exceptions import RegistrationError
from substrate.utils import describe_error

from .utils import EXIT_CONFIG, console, load_topology


def _refuse(reason: str) -> NoReturn:
    console.print(f"[FAIL] {reason}")
    sys.exit(EXIT_CONFIG)


@click.command()
@click.option("--topology-module", required=True, help="path/to/module.py:attribute")
def validate(topology_module: str) -> None:
    """Check a topology's declarations, and run nothing.

    Reports a part that listens to an event nothing emits or that no run can drive, a missing
    TerminationPolicy, a wall-clock cooldown, and the count of each part.

    Exit: 0 the topology can run, 64 it is refused."""
    try:
        topology = load_topology(topology_module)
        topology.validate()
        topology.bodies_for_run()
    except click.ClickException as error:
        _refuse(error.message)
    except RegistrationError as error:
        _refuse(describe_error(error))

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
