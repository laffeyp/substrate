---
id: 010
status: pending
phase: 2
pass_kind: architecture
---

# Sprint 010 — the narration tests write whole frames

## scope

`tests/record/frames.py` gives `build_frame`, which returns a frame with the six fields a record holds. `tests/record/projections/test_narrate.py` builds its hand-written frames with it, so each has `schema`, `producer` and `t`.

## prerequisites

- none

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-2/FORM.md`, §1
- `docs/specs/technical_spec/draft6.md`, §3.4, the envelope
- `tests/record/projections/test_narrate.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Every assertion of the tests stays as it is. The frames are still dicts.

## artifact contract

### Files created

- `tests/record/frames.py`

### Files modified

- `tests/record/projections/test_narrate.py`

### Edits

**`tests/record/frames.py`**, the whole file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Builds a whole frame by hand, with every field a run record holds."""

from __future__ import annotations


def build_frame(
    seq: int, kind: str, payload: object, producer: dict[str, object] | None = None
) -> dict[str, object]:
    return {
        "seq": seq,
        "kind": kind,
        "schema": f"{kind}@1",
        "producer": producer,
        "t": 0.0,
        "payload": payload,
    }
```

**`tests/record/projections/test_narrate.py`**, line 7. Old:

```python
from tests.record.record_topologies import committed_record
```

New:

```python
from tests.record.frames import build_frame
from tests.record.record_topologies import committed_record
```

**`tests/record/projections/test_narrate.py`**, lines 95–160 before the edit above. Old:

```python
def test_producer_failed_renders_prominently() -> None:
    env = [
        {
            "seq": 3,
            "kind": "substrate.ProducerFailed",
            "payload": {"producer": _ref("solver"), "error": "RuntimeError('boom')"},
        }
    ]
    (line,) = list(narrate(env))
    assert line.text == "solver FAILED: RuntimeError('boom')"


def test_input_build_failed_renders_the_trigger_and_error() -> None:
    env = [
        {
            "seq": 4,
            "kind": "substrate.InputBuildFailed",
            "payload": {"trigger_id": "after-3", "firing_key": "k1", "error": "KeyError('x')"},
        }
    ]
    (line,) = list(narrate(env))
    assert line.text == "Input build failed for after-3: KeyError('x')"


def test_predicate_quarantined_and_invalid_emission() -> None:
    env = [
        {
            "seq": 5,
            "kind": "substrate.PredicateQuarantined",
            "payload": {
                "predicate_id": "p1",
                "trigger_id": "t1",
                "reason": "slow_predicate",
                "measured_us": 9001.0,
                "k": 3,
                "error": "took 9001us",
            },
        },
        {
            "seq": 6,
            "kind": "substrate.ProducerEmittedInvalidEvent",
            "payload": {
                "reason": "schema_violation",
                "raw_payload": {"n": "x"},
                "producer": _ref("writer"),
                "at_path": "$.n",
            },
        },
    ]
    quar, inval = list(narrate(env))
    assert quar.text == "Predicate quarantined (trigger t1): slow_predicate -- took 9001us"
    assert inval.text == "writer emitted an invalid event: schema_violation at $.n"


def test_every_beat_is_a_single_line_even_with_newline_payloads() -> None:
    env = [
        {
            "seq": 1,
            "kind": "CodeChunk",
            "producer": _ref("driver"),
            "payload": {"text": "def solve(x):\n    return x\n", "chunk_index": 0},
        }
    ]
    (line,) = list(narrate(env))
    assert "\n" not in line.text
    assert "\\n" in line.text
```

New:

```python
def test_producer_failed_renders_prominently() -> None:
    failed = build_frame(
        3,
        "substrate.ProducerFailed",
        {"producer": _ref("solver"), "error": "RuntimeError('boom')"},
    )
    (line,) = narrate([failed])
    assert line.text == "solver FAILED: RuntimeError('boom')"


def test_input_build_failed_renders_the_trigger_and_error() -> None:
    failed = build_frame(
        4,
        "substrate.InputBuildFailed",
        {"trigger_id": "after-3", "firing_key": "k1", "error": "KeyError('x')"},
    )
    (line,) = narrate([failed])
    assert line.text == "Input build failed for after-3: KeyError('x')"


def test_predicate_quarantined_and_invalid_emission() -> None:
    quarantined = build_frame(
        5,
        "substrate.PredicateQuarantined",
        {
            "predicate_id": "p1",
            "trigger_id": "t1",
            "reason": "slow_predicate",
            "measured_us": 9001.0,
            "k": 3,
            "error": "took 9001us",
        },
    )
    invalid = build_frame(
        6,
        "substrate.ProducerEmittedInvalidEvent",
        {
            "reason": "schema_violation",
            "raw_payload": {"n": "x"},
            "producer": _ref("writer"),
            "at_path": "$.n",
        },
    )
    quar, inval = narrate([quarantined, invalid])
    assert quar.text == "Predicate quarantined (trigger t1): slow_predicate -- took 9001us"
    assert inval.text == "writer emitted an invalid event: schema_violation at $.n"


def test_every_beat_is_a_single_line_even_with_newline_payloads() -> None:
    chunk = build_frame(
        1,
        "CodeChunk",
        {"text": "def solve(x):\n    return x\n", "chunk_index": 0},
        producer=_ref("driver"),
    )
    (line,) = narrate([chunk])
    assert "\n" not in line.text
    assert "\\n" in line.text
```

**`tests/record/projections/test_narrate.py`**, lines 174–254. Old:

```python
def test_unknown_forward_compat_substrate_kind_is_named_not_dropped() -> None:
    (line,) = list(narrate([{"seq": 5, "kind": "substrate.SomethingNew", "payload": {"a": 1}}]))
    assert line.text == "SomethingNew (a=1)"


def test_degrades_on_missing_or_malformed_application_payload() -> None:
    envs = [
        {"seq": 1, "kind": "CritiquePosted", "producer": _ref("r"), "payload": None},
        {"seq": 2, "kind": "substrate.RunFinalised", "payload": {}},
        {"seq": 3, "kind": "Widget", "payload": {"x": 1}},
        {"seq": 4, "kind": "Thing", "payload": "not a dict"},
    ]
    texts = [line.text for line in narrate(envs)]
    assert texts == ["r -> CritiquePosted", "Run finalised.", "? -> Widget (x=1)", "? -> Thing"]


def test_pause_beat_renders_the_resume_condition() -> None:
    env = [
        {
            "seq": 3,
            "kind": "substrate.TerminationMatched",
            "payload": {
                "policy": "pause_await_input",
                "decision": "pause-await-input",
                "resume_condition": "human approval of the plan",
            },
        }
    ]
    (line,) = list(narrate(env))
    assert line.text == "Run paused -- awaiting: human approval of the plan."


def test_pause_beat_without_condition_is_still_legible() -> None:
    env = [
        {
            "seq": 3,
            "kind": "substrate.TerminationMatched",
            "payload": {"policy": "pause_await_input", "decision": "pause-await-input"},
        }
    ]
    (line,) = list(narrate(env))
    assert line.text == "Run paused -- awaiting input."


def test_failed_finalise_reason_is_carried() -> None:
    env = [{"seq": 7, "kind": "substrate.RunFinalised", "payload": {"reason": "view_failure"}}]
    (line,) = list(narrate(env))
    assert line.text == "Run finalised (view_failure)."
    assert narration_summary(env).final_reason == "view_failure"


def test_summary_counts_failures_on_a_broken_run() -> None:
    env = [
        {
            "seq": 0,
            "kind": "substrate.RunStarted",
            "payload": {
                "run_id": "R1",
                "topology": {
                    "producer_kinds": [],
                    "triggers": [],
                    "routes": [],
                    "views": [],
                    "policies": [],
                    "exports": {},
                },
                "baseline": None,
                "config": {},
            },
        },
        {
            "seq": 1,
            "kind": "substrate.ProducerFailed",
            "payload": {"producer": _ref("a"), "error": "e"},
        },
        {"seq": 2, "kind": "substrate.RunFinalised", "payload": {}},
    ]
    s = narration_summary(env)
    assert s.finalised is True
    assert s.producers_failed == 1
    assert s.total_events == 3
```

New:

```python
def test_unknown_forward_compat_substrate_kind_is_named_not_dropped() -> None:
    unknown = build_frame(5, "substrate.SomethingNew", {"a": 1})
    (line,) = narrate([unknown])
    assert line.text == "SomethingNew (a=1)"


def test_degrades_on_missing_or_malformed_application_payload() -> None:
    frames = [
        build_frame(1, "CritiquePosted", None, producer=_ref("r")),
        build_frame(2, "substrate.RunFinalised", {}),
        build_frame(3, "Widget", {"x": 1}),
        build_frame(4, "Thing", "not a dict"),
    ]
    texts = [line.text for line in narrate(frames)]
    assert texts == ["r -> CritiquePosted", "Run finalised.", "? -> Widget (x=1)", "? -> Thing"]


def test_pause_beat_renders_the_resume_condition() -> None:
    paused = build_frame(
        3,
        "substrate.TerminationMatched",
        {
            "policy": "pause_await_input",
            "decision": "pause-await-input",
            "resume_condition": "human approval of the plan",
        },
    )
    (line,) = narrate([paused])
    assert line.text == "Run paused -- awaiting: human approval of the plan."


def test_pause_beat_without_condition_is_still_legible() -> None:
    paused = build_frame(
        3,
        "substrate.TerminationMatched",
        {"policy": "pause_await_input", "decision": "pause-await-input"},
    )
    (line,) = narrate([paused])
    assert line.text == "Run paused -- awaiting input."


def test_failed_finalise_reason_is_carried() -> None:
    failed = build_frame(7, "substrate.RunFinalised", {"reason": "view_failure"})
    (line,) = narrate([failed])
    assert line.text == "Run finalised (view_failure)."
    assert narration_summary([failed]).final_reason == "view_failure"


def test_summary_counts_failures_on_a_broken_run() -> None:
    started = build_frame(
        0,
        "substrate.RunStarted",
        {
            "run_id": "R1",
            "topology": {
                "producer_kinds": [],
                "triggers": [],
                "routes": [],
                "views": [],
                "policies": [],
                "exports": {},
            },
            "baseline": None,
            "config": {},
        },
    )
    failed = build_frame(1, "substrate.ProducerFailed", {"producer": _ref("a"), "error": "e"})
    finalised = build_frame(2, "substrate.RunFinalised", {})
    s = narration_summary([started, failed, finalised])
    assert s.finalised is True
    assert s.producers_failed == 1
    assert s.total_events == 3
```

### Content assertions

- `sh -c '! grep -n "\"seq\":" tests/record/projections/test_narrate.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/record/frames.py tests/record/projections/test_narrate.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/record/frames.py tests/record/projections/test_narrate.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/record/projections/test_narrate.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 12: one function writes a frame by hand for the three test files that need it, `def build_frame(`.
- 21: each test reads as setup, action, result: `failed = build_frame(…)`, `(line,) = narrate([failed])`, `assert line.text == …`.

## done criteria

No test in the file writes a frame without `schema`, `producer` and `t`.

## notes

`Event.from_envelope` fills a missing `schema`, `producer` or `t`; `msgspec.convert(frame, Event)`, which the form puts in its place, refuses the frame, since those fields have no default. A frame the record holds always has all six (technical spec §3.4). These tests wrote partial frames, so they are made whole before card 016 changes the decoding. The brief's list of test files in `CHUNKS.md` does not name this one or `test_graph.py`; the deck reports it.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
