---
id: 338
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 338 — two records are compared case by case

## scope

`test_record_comparator.py` tests each difference between two records by itself, prints nothing, and gives no value the type `Any`; nor does the frame that `test_unsupported_frame_version.py` builds.

## prerequisites

- none

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `tests/record/test_record_comparator.py`
- `tests/record/test_unsupported_frame_version.py`
- `src/substrate/record/projections/divergence.py`

## signal contract

### Emits

- none; tests only

### Consumes

- the files under `context_files`

### Invariants

- No assertion goes; the notes say where each one that moves stands.

## artifact contract

### Files created

- none

### Files modified

- `tests/record/test_record_comparator.py`
- `tests/record/test_unsupported_frame_version.py`

### Edits

**`test_record_comparator.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests `all_divergences`, every frame difference between two records after a name map."""

from __future__ import annotations

import copy
from pathlib import Path
from typing import Any

from substrate.record.record_reader import read_record
from substrate.runtime.execution import Runtime
from substrate.record.projections.divergence import all_divergences, first_divergence, load_name_map
from tests.record.record_topologies import TOPOLOGIES, committed_record

_COMMITTED_RECORD = committed_record("round_robin")


def _committed_envs() -> list[dict[str, Any]]:
    return list(read_record(_COMMITTED_RECORD))


def _renamed(value: object, old: str, new: str) -> object:
    if isinstance(value, dict):
        return {k: _renamed(v, old, new) for k, v in value.items()}
    if isinstance(value, list):
        return [_renamed(v, old, new) for v in value]
    return new if value == old else value


def _with_a_changed_line(envs: list[dict[str, Any]], addition: str) -> list[dict[str, Any]]:
    changed = copy.deepcopy(envs)
    line = next(e for e in changed if e["kind"] == "Line")
    line["payload"]["text"] += addition
    return changed


async def _fresh_round_robin_root(tmp_path: Path) -> Path:
    root = tmp_path / "round-robin-fresh"
    await Runtime(root).run(TOPOLOGIES["round_robin"]())
    return root


async def test_a_fresh_run_does_not_differ_from_the_committed_record(
    tmp_path: Path, repository_root: Path
) -> None:
    fresh = await _fresh_round_robin_root(tmp_path)
    name_map = load_name_map(repository_root / "tests" / "golden" / "name_map.json")

    assert name_map == {}
    assert all_divergences(fresh, _COMMITTED_RECORD, name_map) == []
    assert first_divergence(fresh, _COMMITTED_RECORD) is None


def test_a_changed_payload_field_is_named() -> None:
    base = _committed_envs()
    line = next(e for e in base if e["kind"] == "Line")
    text = line["payload"]["text"]
    changed = _with_a_changed_line(base, " [changed by the test]")

    (difference,) = all_divergences(base, changed, {})

    assert difference.seq == line["seq"]
    assert difference.field == "text"
    assert difference.value_a == text
    assert difference.value_b == text + " [changed by the test]"
    assert difference.kind_a == "Line" and difference.kind_b == "Line"
    assert first_divergence(base, changed) is not None


def test_a_rename_in_the_name_map_is_no_difference() -> None:
    base = _committed_envs()
    renamed = [_renamed(env, "speaker-1", "talker-1") for env in base]
    assert renamed != base

    assert all_divergences(base, renamed, {"speaker-1": "talker-1"}) == []


def test_a_rename_outside_the_name_map_is_reported() -> None:
    base = _committed_envs()
    renamed = [_renamed(env, "speaker-1", "talker-1") for env in base]

    reported = all_divergences(base, renamed, {})

    factories = [(d.value_a, d.value_b) for d in reported if d.field == "factory"]
    assert factories == [("speaker-1", "talker-1")] * 3
    assert first_divergence(base, renamed) is not None


def test_a_frame_only_one_record_holds_is_reported() -> None:
    base = _committed_envs()
    shorter = base[:-1]

    differences = all_divergences(base, shorter, {})

    assert differences[-1].field == "<frame-only-in-a>"
    assert first_divergence(base, shorter) is not None
```

**`test_unsupported_frame_version.py`**. Old:

```python
def _frame(kind: str, schema: str, payload: Any, seq: int = 0) -> dict[str, Any]:
    return {
        "seq": seq,
        "kind": kind,
        "schema": schema,
        "producer": None,
        "t": 0.0,
        "payload": payload,
    }
```

New:

```python
def _frame(kind: str, schema: str, payload: object) -> dict[str, object]:
    return {**build_frame(0, kind, payload), "schema": schema}
```

Old:

```python
from typing import Any

import msgspec
```

New:

```python
import msgspec
```

Old:

```python
from substrate.record.read_model import Record
```

New:

```python
from substrate.record.read_model import Record
from tests.record.frames import build_frame
```

### Content assertions

- `sh -c '! grep -nE "print\(|: Any|-> Any" tests/record/test_record_comparator.py tests/record/test_unsupported_frame_version.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/record/test_record_comparator.py tests/record/test_unsupported_frame_version.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D104,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,RUF006,ASYNC210,ASYNC230,ASYNC251,PT011 tests/record/test_record_comparator.py tests/record/test_unsupported_frame_version.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/record/test_record_comparator.py tests/record/test_unsupported_frame_version.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/record/test_record_comparator.py tests/record/test_unsupported_frame_version.py tests/test_structure.py` returns 0

## observation contract

None; the tests are the check.

## rules

- 21: each test is named for one behavior and reads as setup, action, result.
- 16: a value walked through is an `object`, and its type is asked where it matters.
- 12: `build_frame` of `tests/record/frames.py`; `copy.deepcopy`.

## done criteria

A comparison that goes wrong fails the one test that names it.

## notes

Where the assertions of the comparator's four tests stand:

| Today | After |
| --- | --- |
| `test_equivalent_records_give_empty_list` | `test_a_fresh_run_does_not_differ_from_the_committed_record`. A committed record that is missing fails there, because reading it gives no frames |
| `test_flipped_payload_field_is_named` | `test_a_changed_payload_field_is_named`; one difference is asserted by taking one |
| `test_mapped_rename_reconciles_unmapped_rename_reported` | the two tests of a rename |
| `test_empty_map_verdict_matches_first_divergence`, three comparisons | the fresh run in the first test, the changed line in the second, the shorter record in the last |

Each `(diffs == []) == (first_divergence(…) is None)` is now the two sides, asserted with the value each has. The line that reads the committed record again after a change to a copy of it checked the test's own `deepcopy`; `difference.value_a == text` says the same of the frames compared.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
