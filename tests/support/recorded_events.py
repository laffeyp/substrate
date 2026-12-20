# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Reads the events of one type from a run record, as that type."""

from __future__ import annotations

from pathlib import Path

import msgspec

from substrate import read_record
from substrate.event.kinds import recorded_kind


def recorded[E: msgspec.Struct](root: Path, event_type: type[E]) -> list[E]:
    kind = recorded_kind(event_type)
    return [
        msgspec.convert(frame["payload"], event_type)
        for frame in read_record(root, resolve_blobs=True)
        if frame["kind"] == kind
    ]
