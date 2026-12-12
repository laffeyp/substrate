# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""`substrate replay` (F-CLI-2)."""

from __future__ import annotations

import sys

import click

from substrate.record_views.divergence import first_divergence
from substrate.replay import replay as _replay

from . import main
from ._common import (
    EXIT_FAILED,
    _err,
)


@main.command()
@click.argument("root", type=click.Path(exists=True))
@click.option("--level", type=click.Choice(["1", "2", "3a", "3b"]), default="1")
@click.option("--diff", "diff_root", type=click.Path(exists=True), default=None)
def replay(root: str, level: str, diff_root: str | None) -> None:
    """Replay a record at an honesty tier (F-CLI-2). Exit 0 on success, non-zero on failure
    or on a refused/deferred tier."""
    if diff_root is not None:
        div = first_divergence(root, diff_root)
        if div is None:
            click.echo("equivalent under D-8 (no divergence)")
        else:
            click.echo(f"first divergence at index {div.index} (seq={div.seq})")
        return
    try:
        result = _replay(root, level=level)  # type: ignore[arg-type]
    except NotImplementedError as exc:
        # Level 3(b) is a documented deferral (spec amendment A1.1), surfaced as a distinct
        # message, NOT a silent pass and NOT an opaque crash.
        _err.print(f"[deferred] {exc}")
        sys.exit(EXIT_FAILED)
    if result.mismatches:
        _err.print(f"[FAIL] level {level}: {len(result.mismatches)} input-hash mismatch(es)")
        for m in result.mismatches:
            _err.print(f"  seq={m.seq} trigger={m.trigger_id} recorded={m.recorded}")
        sys.exit(EXIT_FAILED)
    if level == "3a" and result.preconditions_ok is False:
        _err.print(f"[FAIL] Level 3(a) refused: {result.refusal_reason}")
        sys.exit(EXIT_FAILED)
    if level == "3a":
        # Level 3(a) gate-checks the re-execution PRECONDITIONS (replay ceiling 3a + every
        # Producer kind author-deterministic) and re-verifies the Level-2 input hashes; it does
        # NOT itself re-execute the Producers (re-execution is the Runtime's job, against the
        # same record). Say so plainly rather than implying a re-run happened.
        click.echo("[OK] Level 3(a) preconditions verified (re-execution NOT performed).")
    else:
        click.echo(f"[OK] Level {level} replay successful.")
    click.echo(f"Frames replayed: {result.frame_count}")
    if level in ("2", "3a"):
        click.echo(f"Decisions verified: {result.decisions_verified} (all inputs verified by hash)")
