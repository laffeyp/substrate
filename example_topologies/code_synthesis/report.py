# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tells what the two records of code synthesis hold, and whether the inner one stayed inside."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

from example_topologies.recorded_events import recorded
from substrate import read_record
from substrate.event.kinds import is_reserved

from .topology import OuterArtifact
from .writing import CodeChunk, Declaration


def report(record: Path, *, inner_record: Path) -> Iterator[str]:
    chunks, declarations = recorded(inner_record, CodeChunk), recorded(inner_record, Declaration)
    yield f"{len(chunks)} chunks and {len(declarations)} declarations in {inner_record}"
    yield f"{len(recorded(record, OuterArtifact))} artifact left the inner run"
    leaked = _own_kinds(inner_record) & _own_kinds(record)
    yield f"inner events in the outer record: {', '.join(sorted(leaked)) or 'none'}"


def _own_kinds(record: Path) -> set[str]:
    return {frame["kind"] for frame in read_record(record) if not is_reserved(frame["kind"])}
