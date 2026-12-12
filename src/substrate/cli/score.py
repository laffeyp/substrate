# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""`substrate score`."""

from __future__ import annotations

import sys
from pathlib import Path

import click

from substrate.kernel.log.record_reader import read_record
from substrate.topologies._shared.instruments.grader import score_grades
from substrate.topologies._shared.instruments.scoring import select_scoring_rule
from . import main
from ._common import (
    EXIT_CONFIG,
    _err,
)


@main.command()
@click.argument("root", type=click.Path(exists=True))
@click.option("--rule", "rule_name", default="brier", help="brier | log_loss | spherical")
def score(root: str, rule_name: str) -> None:
    """Score a record's Grade events under a proper rule — the calibration PAYOFF (lower is
    better). Turns 'calibration pays, confident-sounding doesn't' from raw Grade rows into a
    per-speaker result. Closes the cheap-talk loop the grader instrument opens."""
    grades = [e["payload"] for e in read_record(Path(root)) if e.get("kind") == "Grade"]
    if not grades:
        _err.print("[config] no Grade events here; run a topology with scoring on first")
        sys.exit(EXIT_CONFIG)
    try:
        rule = select_scoring_rule(rule_name)
    except Exception as exc:  # noqa: BLE001 - unknown rule -> clean config error
        _err.print(f"[config] {exc}")
        sys.exit(EXIT_CONFIG)
    try:
        # record payload fields are attacker-controllable; a malformed Grade (non-numeric /
        # out-of-range confidence) is a clean config error, not an uncaught traceback (review #20).
        losses = score_grades(grades, rule)
    except Exception as exc:  # noqa: BLE001 - any malformed Grade payload -> clean [config]
        _err.print(f"[config] malformed Grade payload in record: {exc}")
        sys.exit(EXIT_CONFIG)
    by_speaker: dict[str, list[float]] = {}
    for claim, loss in losses.items():
        by_speaker.setdefault(str(claim).split("-", 1)[0], []).append(float(loss))
    click.echo(f"calibration loss ({rule_name}, lower is better):")
    for spk in sorted(by_speaker):
        vals = by_speaker[spk]
        click.echo(f"  {spk}: mean={sum(vals) / len(vals):.4f}  n={len(vals)}")
