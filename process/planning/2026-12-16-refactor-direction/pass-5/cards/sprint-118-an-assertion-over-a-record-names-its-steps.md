---
id: 118
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 118 — an assertion over a record names its steps

## scope

`src/substrate_testing/assertions.py` finds an event in one function, scrubs a frame and pins a run's frames in named steps, and holds no `Any` by itself. `tests/substrate_testing/test_assertions.py` tests each assertion when it holds and when it fails.

## prerequisites

- 112 (moves the module)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate_testing/assertions.py`, as card 112 leaves it
- `src/substrate/record/record_reader.py`, `load_envelopes`
- `src/substrate/record/projections/divergence.py`, `all_divergences` and `frame_sort_key`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The five functions keep their names, their parameters and what they return.
- Every text of an `AssertionError` stays, and so does the variable `SUBSTRATE_REGENERATE_FIXTURES`.
- A fixture is written with the same bytes.

## artifact contract

### Files created

- `tests/substrate_testing/test_assertions.py`

### Files modified

- `src/substrate_testing/assertions.py`

### Edits

**`assertions.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Assertions over a run record's events, and the pinning of a run's frames to a fixture."""

from __future__ import annotations

import json
import os
from collections.abc import Iterable, Sequence
from pathlib import Path
from typing import Any

from substrate.record.projections.divergence import FrameDiff, all_divergences, frame_sort_key
from substrate.record.record_reader import load_envelopes

_REGENERATE_ENVIRONMENT = "SUBSTRATE_REGENERATE_FIXTURES"
_WORKSPACE = "<WS>"

type RecordSource = Path | str | Iterable[dict[str, Any]]


def _matches(envelope: dict[str, Any], kind: str, partial: dict[str, object]) -> bool:
    if envelope.get("kind") != kind:
        return False
    payload = envelope.get("payload") or {}
    return all(
        isinstance(payload, dict) and payload.get(name) == value for name, value in partial.items()
    )


def _find(rec: RecordSource, kind: str, partial: dict[str, object]) -> dict[str, Any] | None:
    envelopes = load_envelopes(rec, resolve_blobs=True)
    return next((found for found in envelopes if _matches(found, kind, partial)), None)


def assert_event(rec: RecordSource, kind: str, **partial: object) -> dict[str, Any]:
    found = _find(rec, kind, partial)
    if found is None:
        raise AssertionError(f"no event kind={kind!r} with payload⊇{partial}")
    return found


def assert_no_event(rec: RecordSource, kind: str, **partial: object) -> None:
    found = _find(rec, kind, partial)
    if found is not None:
        raise AssertionError(f"unexpected event kind={kind!r} at seq={found.get('seq')}")


def assert_sequence(rec: RecordSource, kinds: Sequence[str]) -> list[dict[str, Any]]:
    envelopes = load_envelopes(rec, resolve_blobs=True)
    expected, got = list(kinds), [envelope.get("kind") for envelope in envelopes]
    if got != expected:
        raise AssertionError(f"sequence mismatch:\n  expected {expected}\n  got      {got}")
    return envelopes


def _scrub(value: object, workspace_paths: tuple[str, ...], drop_fields: tuple[str, ...]) -> object:
    if isinstance(value, dict):
        return _scrub_fields(value, workspace_paths, drop_fields)
    if isinstance(value, list):
        return [_scrub(item, workspace_paths, drop_fields) for item in value]
    if isinstance(value, str):
        return _without_paths(value, workspace_paths)
    return value


def _scrub_fields(
    fields: dict[str, Any], workspace_paths: tuple[str, ...], drop_fields: tuple[str, ...]
) -> dict[str, Any]:
    return {
        name: _scrub(value, workspace_paths, drop_fields)
        for name, value in fields.items()
        if name not in drop_fields
    }


def _without_paths(text: str, workspace_paths: tuple[str, ...]) -> str:
    for path in filter(None, workspace_paths):
        text = text.replace(path, _WORKSPACE)
    return text


def normalize(
    envs: list[dict[str, Any]],
    *,
    workspace_paths: tuple[str, ...] = (),
    drop_fields: tuple[str, ...] = ("wall_ms",),
) -> list[dict[str, Any]]:
    return [_scrub_fields(envelope, workspace_paths, drop_fields) for envelope in envs]


def pin_frames(
    fresh: list[dict[str, Any]], fixture: Path, *, order_invariant: bool = False
) -> list[FrameDiff]:
    frames = sorted(fresh, key=frame_sort_key) if order_invariant else fresh
    if os.environ.get(_REGENERATE_ENVIRONMENT) == "1":
        _write_fixture(fixture, frames)
        return []
    committed = _read_fixture(fixture)
    if order_invariant:
        committed = sorted(committed, key=frame_sort_key)
    return all_divergences(frames, committed)


def _write_fixture(fixture: Path, frames: list[dict[str, Any]]) -> None:
    fixture.parent.mkdir(parents=True, exist_ok=True)
    fixture.write_text(json.dumps(frames, indent=1, sort_keys=True), encoding="utf-8")


def _read_fixture(fixture: Path) -> list[dict[str, Any]]:
    if not fixture.exists():
        raise AssertionError(
            f"committed fixture missing at {fixture}; regenerate with "
            f"{_REGENERATE_ENVIRONMENT}=1 uv run python -m pytest <the pinning test>"
        )
    committed: list[dict[str, Any]] = json.loads(fixture.read_text(encoding="utf-8"))
    return committed
```

**`tests/substrate_testing/test_assertions.py`**, new:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the assertions over a record's events, and the pinning of frames to a fixture."""

import pytest

from substrate_testing.assertions import (
    assert_event,
    assert_no_event,
    assert_sequence,
    normalize,
    pin_frames,
)

_REGENERATE = "SUBSTRATE_REGENERATE_FIXTURES"


def _frame(seq, kind, **payload):
    return {"seq": seq, "kind": kind, "payload": payload}


_FRAMES = [_frame(0, "Note", text="tides", by="ada"), _frame(1, "Verdict", text="good")]


@pytest.fixture(autouse=True)
def no_fixture_is_written(monkeypatch):
    monkeypatch.delenv(_REGENERATE, raising=False)


def test_an_event_is_found_by_its_kind_and_a_part_of_its_payload():
    assert assert_event(_FRAMES, "Note", by="ada") == _FRAMES[0]


@pytest.mark.parametrize(("kind", "by"), [("Note", "bob"), ("Letter", "ada")])
def test_an_event_that_is_not_there_is_named(kind, by):
    with pytest.raises(AssertionError, match=f"no event kind='{kind}' with payload"):
        assert_event(_FRAMES, kind, by=by)


def test_the_absence_of_an_event_holds():
    assert_no_event(_FRAMES, "Note", by="bob")


def test_an_unexpected_event_is_named_with_its_seq():
    with pytest.raises(AssertionError, match="unexpected event kind='Verdict' at seq=1"):
        assert_no_event(_FRAMES, "Verdict")


def test_the_kinds_of_a_record_are_compared_in_order():
    assert assert_sequence(_FRAMES, ["Note", "Verdict"]) == _FRAMES
    with pytest.raises(AssertionError, match="sequence mismatch"):
        assert_sequence(_FRAMES, ["Verdict", "Note"])


def test_a_normalized_frame_has_no_path_and_no_time():
    frame = _frame(0, "Note", paths=["/work/a.py", {"at": "/work"}], wall_ms=12)

    (normalized,) = normalize([frame], workspace_paths=("", "/work"))

    assert normalized["payload"] == {"paths": ["<WS>/a.py", {"at": "<WS>"}]}


def test_frames_are_written_to_a_fixture_when_they_are_asked_for(tmp_path, monkeypatch):
    fixture = tmp_path / "pinned" / "frames.json"
    monkeypatch.setenv(_REGENERATE, "1")
    assert pin_frames(_FRAMES, fixture) == []
    monkeypatch.delenv(_REGENERATE)

    assert pin_frames(_FRAMES, fixture) == []
    (difference,) = pin_frames([_frame(0, "Note", text="rivers", by="ada"), _FRAMES[1]], fixture)
    assert (difference.value_a, difference.value_b) == ("rivers", "tides")


def test_frames_may_be_pinned_in_any_order(tmp_path, monkeypatch):
    fixture = tmp_path / "frames.json"
    monkeypatch.setenv(_REGENERATE, "1")
    pin_frames(_FRAMES, fixture)
    monkeypatch.delenv(_REGENERATE)

    assert pin_frames(_FRAMES[::-1], fixture, order_invariant=True) == []
    assert pin_frames(_FRAMES[::-1], fixture) != []


def test_a_fixture_that_is_not_there_says_how_to_make_it(tmp_path):
    with pytest.raises(AssertionError, match=f"regenerate with {_REGENERATE}=1"):
        pin_frames(_FRAMES, tmp_path / "none.json")
```

### Content assertions

- `sh -c '! grep -nE "(rec|value|partial): Any" src/substrate_testing/assertions.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate_testing/assertions.py tests/substrate_testing/test_assertions.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select N818,D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,PT011 src/substrate_testing/assertions.py tests/substrate_testing/test_assertions.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate_testing/assertions.py tests/substrate_testing/test_assertions.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate_testing` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/substrate_testing/test_assertions.py tests/route/test_routes.py tests/runtime/test_budget_wall_seconds.py tests/runtime/test_failure_frames.py tests/runtime/test_resume.py tests/runtime/test_robustness_failures.py tests/runtime/test_robustness_ingestion.py tests/runtime/test_runtime.py tests/substrate_command_line/test_failure_surfacing.py tests/test_structure.py` returns 0

## observation contract

None; the tests are the check. Four of them compare real runs with their committed fixtures.

## rules

- 12: one function finds an event for the assertion that it is there and for the one that it is not.
- 14: `pin_frames` writes or compares, and a function each reads and writes the fixture.
- 16: what may be given as a record has one name, `RecordSource`.

## done criteria

Every assertion of the module has a test for when it holds and for when it fails.

## notes

The parameters `rec` and `envs` keep their short names, because a caller may give them by name.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One module and its test, one concept.
