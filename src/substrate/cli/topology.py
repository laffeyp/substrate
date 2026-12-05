# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""`substrate topology` group."""

from __future__ import annotations

import click

from substrate import topologies as bundled
from . import main


@main.group()
def topology() -> None:
    """The bundled topology registry (runnable via `substrate run --topology <name>`)."""


@topology.command("list")
def topology_list() -> None:
    """List bundled topology names, one per line. Discoverability for the --topology flag."""
    names: list[str]
    try:
        # dynamic import keeps the CLI's static surface substrate.api-only (F-API-6).
        names = bundled.names()
    except Exception:  # noqa: BLE001 - bundled topologies are optional
        names = []
    for name in names:
        click.echo(name)
