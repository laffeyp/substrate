# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Comparing a frozen pre-conversion record with a fresh run across vocabulary v0.7.

The pre-374/377/378 records under `tests/support/` are history and stay as written; they predate
the manifest's `initial_producers` field (sprint 461). `all_divergences` names the whole
`topology` descriptor at seq 0 when only that field differs, so a comparison against a frozen
record removes exactly that explained difference and keeps every other one."""

from __future__ import annotations

from typing import Any

FIELD = "initial_producers"


def without_initial_producers(diffs: list[Any]) -> list[Any]:
    """`diffs` minus the seq-0 `topology` difference whose only cause is `initial_producers`
    (the old side lacks the field; the new side equals the old plus the field)."""
    kept = []
    for d in diffs:
        a, b = d.value_a, d.value_b
        explained = (
            d.seq == 0
            and d.field == "topology"
            and isinstance(a, dict)
            and isinstance(b, dict)
            and FIELD not in a
            and FIELD in b
            and {k: v for k, v in b.items() if k != FIELD} == a
        )
        if not explained:
            kept.append(d)
    return kept
