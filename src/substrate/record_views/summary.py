# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Two small projections of a record that the agent library's tools and the orchestration's tools
both read: the name a run was started under, and the payload its application ended on."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from ..kernel.kinds import RUN_STARTED
from ..kernel.log.record_reader import read_first_envelope, read_record


def run_name(record_root: str) -> str | None:
    try:
        envelope = read_first_envelope(Path(record_root))
    except Exception:  # noqa: BLE001 — unreadable record: the filter treats it as no-match.
        return None
    if envelope is None or envelope.get("kind") != RUN_STARTED:
        return None
    payload = envelope.get("payload") or {}
    name = payload.get("name") if isinstance(payload, dict) else None
    return name if isinstance(name, str) else None


def terminal_output(record_root: str) -> Any:
    try:
        envelopes = list(read_record(Path(record_root)))
    except Exception:  # noqa: BLE001 — a torn record is a real state; no output
        return None
    for envelope in reversed(envelopes):
        if str(envelope.get("kind", "")).startswith("substrate."):
            continue
        return envelope.get("payload")
    return None
