# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Builds a whole frame by hand, with every field a run record holds."""

from __future__ import annotations


def build_frame(
    seq: int, kind: str, payload: object, producer: dict[str, object] | None = None
) -> dict[str, object]:
    return {
        "seq": seq,
        "kind": kind,
        "schema": f"{kind}@1",
        "producer": producer,
        "t": 0.0,
        "payload": payload,
    }
