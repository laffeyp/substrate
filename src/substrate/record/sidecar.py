# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The sidecar files kept off the Bus in a run record's root: diagnostics and writer statistics."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


class Sidecar:
    def __init__(self, root: Path | str, name: str) -> None:
        self._dir = Path(root) / "sidecar"
        self._dir.mkdir(parents=True, exist_ok=True)
        self._path = self._dir / f"{name}.jsonl"
        self._buf: list[dict[str, Any]] = []

    @property
    def path(self) -> Path:
        return self._path

    def record(self, entry: dict[str, Any]) -> None:
        self._buf.append(entry)

    def flush(self) -> None:
        if not self._buf:
            return
        lines = b"".join(
            (json.dumps(e, sort_keys=True, separators=(",", ":")) + "\n").encode()
            for e in self._buf
        )
        with open(self._path, "ab") as fh:
            fh.write(lines)
        self._buf.clear()


class DiagnosticSidecar:
    def __init__(self, root: Path | str) -> None:
        self._sink = Sidecar(root, "diagnostics")

    @property
    def path(self) -> Path:
        return self._sink.path

    def predicate_evaluated(
        self, *, seq: int, predicate_id: str, result: bool, elapsed_us: float
    ) -> None:
        self._sink.record(
            {
                "observed_seq": seq,
                "predicate_id": predicate_id,
                "result": result,
                "elapsed_us": round(elapsed_us, 3),
            }
        )

    def budget_violation(
        self, *, seq: int, predicate_id: str, measured_us: float, count: int
    ) -> None:
        self._sink.record(
            {
                "observed_seq": seq,
                "predicate_id": predicate_id,
                "kind": "budget_violation",
                "measured_us": round(measured_us, 3),
                "consecutive": count,
            }
        )

    def flush(self) -> None:
        self._sink.flush()


class WriterStatsSidecar:
    def __init__(self, root: Path | str) -> None:
        self._sink = Sidecar(root, "writer_stats")

    @property
    def path(self) -> Path:
        return self._sink.path

    def sample(self, metrics: dict[str, Any]) -> None:
        self._sink.record(dict(metrics))

    def flush(self) -> None:
        self._sink.flush()


def read_sidecar(path: Path | str) -> list[dict[str, Any]]:
    p = Path(path)
    if not p.exists():
        return []
    out: list[dict[str, Any]] = []
    lines = [ln.strip() for ln in p.read_text().splitlines() if ln.strip()]
    for i, line in enumerate(lines):
        try:
            out.append(json.loads(line))
        except json.JSONDecodeError:
            if i == len(lines) - 1:
                break
            raise
    return out
