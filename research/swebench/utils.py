# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Helpers the SWE-bench modules share: an edge's events, a diff's files and an instance's id."""

from __future__ import annotations

import json
import sys
import time
from collections.abc import Mapping

_OLD_FILE = "--- a/"
_NEW_FILE = "+++ b/"
_NO_FILE = "dev/null"


class BoundaryEvents:
    def __init__(self, boundary: str, **subject: str) -> None:
        self._boundary = boundary
        self._subject = subject
        self._started = time.monotonic()

    def write(self, kind: str, **fields: object) -> None:
        line = json.dumps(
            {
                "t": time.time(),
                "kind": kind,
                "boundary": self._boundary,
                "payload": {**self._subject, **fields},
            },
            sort_keys=True,
            separators=(",", ":"),
        )
        print(line, file=sys.stderr, flush=True)

    def write_timed(self, kind: str, **fields: object) -> None:
        self.write(kind, wall_ms=milliseconds_since(self._started), **fields)


def milliseconds_since(started: float) -> int:
    return int((time.monotonic() - started) * 1000)


def added_files(diff: str) -> set[str]:
    names = {
        line.removeprefix(_NEW_FILE) for line in diff.splitlines() if line.startswith(_NEW_FILE)
    }
    return names - {_NO_FILE}


def touched_files(diff: str) -> set[str]:
    names = {
        line[len(_NEW_FILE) :].strip()
        for line in diff.splitlines()
        if line.startswith((_OLD_FILE, _NEW_FILE))
    }
    return names - {"", _NO_FILE}


def instance_id_of(ground_truth: object) -> str:
    if isinstance(ground_truth, Mapping):
        return str(ground_truth["instance_id"])
    return str(ground_truth)


__all__ = [
    "BoundaryEvents",
    "added_files",
    "instance_id_of",
    "milliseconds_since",
    "touched_files",
]
