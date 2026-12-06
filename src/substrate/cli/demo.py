# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""`substrate demo` group."""

from __future__ import annotations

import sys

import click

from substrate import topologies as bundled
from . import main
from ._common import (
    EXIT_CONFIG,
    _err,
)
from .run import run
from .tail import tail


@main.group()
def demo() -> None:
    """Run or replay a bundled demonstration topology (the one-command on-ramp)."""


@demo.command("replay")
@click.argument("name")
@click.pass_context
def demo_replay(ctx: click.Context, name: str) -> None:
    """Replay a bundled topology's committed CI record — tail it (no run, no network)."""
    record = bundled.record_path(name)
    if not record.exists():
        _err.print(
            f"[config] no committed record for {name!r}. Try `substrate topology list`, "
            f"or `substrate demo run {name}` to run it live."
        )
        sys.exit(EXIT_CONFIG)
    ctx.invoke(
        tail, root=str(record), kinds=None, producer=None, since=None, fmt="aligned", follow=False
    )


@demo.command("run")
@click.argument("name")
@click.option("--root", "root", default=None, help="record root (default: ./runs/<run-id>)")
@click.pass_context
def demo_run(ctx: click.Context, name: str, root: str | None) -> None:
    """Run a bundled topology live (CI-default, deterministic) and stream it to stderr."""
    ctx.invoke(
        run,
        topology_name=name,
        topology_module=None,
        root=root,
        persistent=False,
        writer_stats=False,
        diagnostics=False,
        tail_live=True,
        verbose=False,
        strict=False,
    )
