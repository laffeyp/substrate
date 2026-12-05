# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""`substrate stats`."""

from __future__ import annotations

from pathlib import Path

import click

from substrate.kernel.log.sidecar import read_sidecar

from . import main
from ._common import (
    _err,
)


@main.command()
@click.argument("root", type=click.Path(exists=True))
@click.option(
    "--sidecar", type=click.Choice(["writer_stats", "diagnostics"]), default="writer_stats"
)
def stats(root: str, sidecar: str) -> None:
    """Read an off-bus sidecar (writer_stats / diagnostics) from a record (§6.4 / §3.8)."""
    path = Path(root) / "sidecar" / f"{sidecar}.jsonl"
    records = read_sidecar(path)
    if not records:
        _err.print(f"[empty] no {sidecar} sidecar at {path}")
        return
    click.echo(f"{sidecar}: {len(records)} record(s)")
    for r in records[-10:]:
        click.echo("  " + "  ".join(f"{k}={v}" for k, v in sorted(r.items())))
