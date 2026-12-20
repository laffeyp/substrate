# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Defines `substrate stats`, which prints the last records of a run's sidecar file."""

from __future__ import annotations

from pathlib import Path

import click

from substrate.record.sidecar import read_sidecar

from .utils import console

_SHOWN_RECORDS = 10


@click.command()
@click.argument("root", type=click.Path(exists=True))
@click.option(
    "--sidecar", type=click.Choice(["writer_stats", "diagnostics"]), default="writer_stats"
)
def stats(root: str, sidecar: str) -> None:
    """Print the last ten entries of a sidecar: what a run kept beside its record."""
    path = Path(root) / "sidecar" / f"{sidecar}.jsonl"
    records = read_sidecar(path)
    if not records:
        console.print(f"[empty] no {sidecar} sidecar at {path}")
        return
    click.echo(f"{sidecar}: {len(records)} record(s)")
    for record in records[-_SHOWN_RECORDS:]:
        click.echo("  " + "  ".join(f"{name}={value}" for name, value in sorted(record.items())))
