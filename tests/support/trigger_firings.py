# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Picks out the `TriggerFired` events of one Trigger from a record's events."""

from __future__ import annotations

from typing import Any


def firings(events: list[dict[str, Any]], trigger_id: str) -> list[dict[str, Any]]:
    return [
        e
        for e in events
        if e["kind"] == "substrate.TriggerFired" and e["payload"]["trigger_id"] == trigger_id
    ]
