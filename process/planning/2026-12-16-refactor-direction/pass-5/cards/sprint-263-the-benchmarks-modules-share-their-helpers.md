---
id: 263
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 263 — the benchmark's modules share their helpers

## scope

`research/swebench/utils.py` holds what several modules of the package write for themselves today: the events an edge writes to stderr, the files a diff names, and the id of an instance. Nothing calls it yet; the cards after this one move each module to it.

## prerequisites

- 262 (writes the fixture `boundary_events`)

## context_files

- `../standards/python-form.md`, rules 7, 12 and 15
- `../sdd-kit-3/AGENTS.md`
- `research/swebench/harness.py`, `research/swebench/suite.py`, `research/swebench/solver/docker_test_runner.py`: the three writers of events
- `research/swebench/solver/firewall.py`, `research/swebench/workspace.py`, `research/swebench/solver/select_regression.py`: the readers of a diff

## signal contract

### Emits

- none — no run uses the module yet

### Consumes

- the files under `context_files`

### Invariants

- An event is one line of JSON with the keys `boundary`, `kind`, `payload` and `t`, sorted and without spaces, as the three functions write it today.
- `added_files` and `touched_files` give what `_added_files` and `patch_touched_files` give.

## artifact contract

### Files created

- `research/swebench/utils.py`
- `research/tests/swebench/test_utils.py`

### Files modified

- none

### Edits

1. **`research/swebench/utils.py`**, the whole file. New:

```python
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
```

2. **`research/tests/swebench/test_utils.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the helpers the SWE-bench modules share."""

from research.swebench.utils import BoundaryEvents, added_files, instance_id_of, touched_files

_DIFF = "--- a/src/old.py\n+++ b/src/new.py\n--- /dev/null\n+++ b/src/added.py\n"


def test_an_event_names_its_boundary_and_its_subject(boundary_events):
    BoundaryEvents("container", image="i:1").write("ContainerRequested", timeout_s=60)

    (event,) = boundary_events("container")
    assert event["kind"] == "ContainerRequested"
    assert event["payload"] == {"image": "i:1", "timeout_s": 60}
    assert event["t"] > 0


def test_a_timed_event_says_how_long_its_subject_has_taken(boundary_events):
    BoundaryEvents("container", image="i:1").write_timed("ContainerExited", exit_code=0)

    (event,) = boundary_events("container")
    assert event["payload"].pop("wall_ms") >= 0
    assert event["payload"] == {"image": "i:1", "exit_code": 0}


def test_the_added_files_are_those_after_the_change():
    assert added_files(_DIFF) == {"src/new.py", "src/added.py"}


def test_the_touched_files_are_those_before_and_after_the_change():
    assert touched_files(_DIFF) == {"src/old.py", "src/new.py", "src/added.py"}


def test_a_deleted_file_is_touched_and_not_added():
    diff = "--- a/src/gone.py\n+++ b/dev/null\n"

    assert added_files(diff) == set()
    assert touched_files(diff) == {"src/gone.py"}


def test_an_instance_is_known_by_its_row_or_by_its_id():
    assert instance_id_of({"instance_id": "pallets__flask-4045"}) == "pallets__flask-4045"
    assert instance_id_of("pallets__flask-4045") == "pallets__flask-4045"
```

### Content assertions

- `test -s research/swebench/utils.py`
- `test -s research/tests/swebench/test_utils.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check research/swebench/utils.py research/tests/swebench/test_utils.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check research/swebench/utils.py research/tests/swebench/test_utils.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D104,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,RUF006,ASYNC210,ASYNC230,ASYNC251,PT011 research/swebench/utils.py research/tests/swebench/test_utils.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest research/tests/swebench/test_utils.py` returns 0

## observation contract

None; the module has no caller but its test.

## rules

- 7: a helper that several modules of one package call is in that package's `utils.py`.
- 12: the writer of events stands three times today, the files a patch adds three times, the files it touches twice, and the id of an instance five times.
- 15: an edge's events keep their subject and the moment it began.

## done criteria

The module exists, and each of its functions is tested.

## notes

The two functions over a diff stay apart because they differ: one keeps a name as it stands, the other strips it. A name with a space ends in a tab in a diff of git, so joining them would change which files are found.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One module and its test, one concept.
