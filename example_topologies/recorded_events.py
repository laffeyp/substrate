# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Reads the events of one type back from a run record, for the report of an example."""

from __future__ import annotations

from pathlib import Path

from msgspec import Struct, convert

from substrate import read_record
from substrate.event.kinds import recorded_kind


def recorded[E: Struct](record: Path, event_type: type[E]) -> list[E]:
    kind = recorded_kind(event_type)
    return [
        convert(frame["payload"], event_type)
        for frame in read_record(record, resolve_blobs=True)
        if frame["kind"] == kind
    ]
