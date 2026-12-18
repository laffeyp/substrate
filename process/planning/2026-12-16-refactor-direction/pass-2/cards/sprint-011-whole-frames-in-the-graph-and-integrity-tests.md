---
id: 011
status: pending
phase: 2
pass_kind: architecture
---

# Sprint 011 — the run-graph tests write whole frames

## scope

`tests/record/projections/test_graph.py` and `tests/record/test_record_integrity.py` build the frames they give `run_graph` with `build_frame`.

## prerequisites

- 010 (creates `tests/record/frames.py`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-2/FORM.md`, §1
- `tests/record/frames.py`
- `tests/record/projections/test_graph.py`
- `tests/record/test_record_integrity.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Every assertion of the tests stays as it is. The frames are still dicts.

## artifact contract

### Files created

- none

### Files modified

- `tests/record/projections/test_graph.py`
- `tests/record/test_record_integrity.py`

### Edits

**`tests/record/projections/test_graph.py`**, line 11. Old:

```python
from tests.record.record_topologies import committed_record
```

New:

```python
from tests.record.frames import build_frame
from tests.record.record_topologies import committed_record
```

**`tests/record/projections/test_graph.py`**, lines 133–238 before the edit above. Old:

```python
def _fired(instance: str, factory: str) -> dict[str, object]:
    return {
        "trigger_id": "__initial__",
        "firing_key": None,
        "factory": factory,
        "instance": instance,
        "input_sha256": "0" * 64,
        "resolved_input": None,
    }


def test_run_graph_running_instance_has_no_end() -> None:
    envs = [
        {"seq": 0, "kind": "substrate.RunStarted", "payload": _RUN_STARTED_PAYLOAD},
        {
            "seq": 1,
            "kind": "substrate.TriggerFired",
            "payload": _fired("i1", "worker"),
        },
        {
            "seq": 2,
            "kind": "substrate.ProducerStarted",
            "payload": {"producer": {"kind": "worker", "instance": "i1", "parent": None}},
        },
    ]
    g = run_graph(envs)
    (inst,) = g.instances
    assert inst.status == "running" and inst.ended_seq is None and inst.started_seq == 2
    assert g.status == "incomplete"


def test_run_graph_paused_run_is_distinct_from_running() -> None:
    envs = [
        {"seq": 0, "kind": "substrate.RunStarted", "payload": _RUN_STARTED_PAYLOAD},
        {
            "seq": 1,
            "kind": "substrate.TerminationMatched",
            "payload": {
                "policy": "p",
                "decision": "pause-await-input",
                "resume_condition": "OperatorOverride",
            },
        },
    ]
    g = run_graph(envs)
    assert g.status == "paused"
    assert g.paused_on == "OperatorOverride"


def test_run_graph_started_not_ended_is_interrupted_in_a_finished_run() -> None:
    env = [
        {"seq": 0, "kind": "substrate.RunStarted", "payload": _RUN_STARTED_PAYLOAD},
        {
            "seq": 1,
            "kind": "substrate.TriggerFired",
            "payload": _fired("i1", "w"),
        },
        {
            "seq": 2,
            "kind": "substrate.ProducerStarted",
            "payload": {"producer": {"kind": "w", "instance": "i1", "parent": None}},
        },
        {"seq": 3, "kind": "substrate.RunFinalised", "payload": {}},
    ]
    g = run_graph(env)
    assert g.status == "finalised"
    assert g.instances[0].status == "interrupted"


def test_run_graph_run_level_failure_is_status_failed() -> None:
    for reason in ("kernel_error", "stuck_quiescent", "view_failure"):
        env = [
            {"seq": 0, "kind": "substrate.RunStarted", "payload": _RUN_STARTED_PAYLOAD},
            {"seq": 1, "kind": "substrate.RunFinalised", "payload": {"reason": reason}},
        ]
        g = run_graph(env)
        assert g.status == "failed", reason
        assert g.final_reason == reason


def test_run_graph_clean_finalise_with_producer_failures_is_still_finalised() -> None:
    env = [
        {"seq": 0, "kind": "substrate.RunStarted", "payload": _RUN_STARTED_PAYLOAD},
        {
            "seq": 1,
            "kind": "substrate.TriggerFired",
            "payload": _fired("i1", "w"),
        },
        {
            "seq": 2,
            "kind": "substrate.ProducerStarted",
            "payload": {"producer": {"kind": "w", "instance": "i1", "parent": None}},
        },
        {
            "seq": 3,
            "kind": "substrate.ProducerFailed",
            "payload": {
                "producer": {"kind": "w", "instance": "i1", "parent": None},
                "error": "boom",
            },
        },
        {"seq": 4, "kind": "substrate.RunFinalised", "payload": {}},
    ]
    g = run_graph(env)
    assert g.status == "finalised"
    assert g.instances[0].status == "failed"
```

New:

```python
def _fired(instance: str, factory: str) -> dict[str, object]:
    return {
        "trigger_id": "__initial__",
        "firing_key": None,
        "factory": factory,
        "instance": instance,
        "input_sha256": "0" * 64,
        "resolved_input": None,
    }


def _ref(kind: str) -> dict[str, object]:
    return {"kind": kind, "instance": "i1", "parent": None}


def test_run_graph_running_instance_has_no_end() -> None:
    frames = [
        build_frame(0, "substrate.RunStarted", _RUN_STARTED_PAYLOAD),
        build_frame(1, "substrate.TriggerFired", _fired("i1", "worker")),
        build_frame(2, "substrate.ProducerStarted", {"producer": _ref("worker")}),
    ]
    g = run_graph(frames)
    (inst,) = g.instances
    assert inst.status == "running" and inst.ended_seq is None and inst.started_seq == 2
    assert g.status == "incomplete"


def test_run_graph_paused_run_is_distinct_from_running() -> None:
    pause = {
        "policy": "p",
        "decision": "pause-await-input",
        "resume_condition": "OperatorOverride",
    }
    frames = [
        build_frame(0, "substrate.RunStarted", _RUN_STARTED_PAYLOAD),
        build_frame(1, "substrate.TerminationMatched", pause),
    ]
    g = run_graph(frames)
    assert g.status == "paused"
    assert g.paused_on == "OperatorOverride"


def test_run_graph_started_not_ended_is_interrupted_in_a_finished_run() -> None:
    frames = [
        build_frame(0, "substrate.RunStarted", _RUN_STARTED_PAYLOAD),
        build_frame(1, "substrate.TriggerFired", _fired("i1", "w")),
        build_frame(2, "substrate.ProducerStarted", {"producer": _ref("w")}),
        build_frame(3, "substrate.RunFinalised", {}),
    ]
    g = run_graph(frames)
    assert g.status == "finalised"
    assert g.instances[0].status == "interrupted"


def test_run_graph_run_level_failure_is_status_failed() -> None:
    for reason in ("kernel_error", "stuck_quiescent", "view_failure"):
        frames = [
            build_frame(0, "substrate.RunStarted", _RUN_STARTED_PAYLOAD),
            build_frame(1, "substrate.RunFinalised", {"reason": reason}),
        ]
        g = run_graph(frames)
        assert g.status == "failed", reason
        assert g.final_reason == reason


def test_run_graph_clean_finalise_with_producer_failures_is_still_finalised() -> None:
    frames = [
        build_frame(0, "substrate.RunStarted", _RUN_STARTED_PAYLOAD),
        build_frame(1, "substrate.TriggerFired", _fired("i1", "w")),
        build_frame(2, "substrate.ProducerStarted", {"producer": _ref("w")}),
        build_frame(3, "substrate.ProducerFailed", {"producer": _ref("w"), "error": "boom"}),
        build_frame(4, "substrate.RunFinalised", {}),
    ]
    g = run_graph(frames)
    assert g.status == "finalised"
    assert g.instances[0].status == "failed"
```

**`tests/record/test_record_integrity.py`**, line 34. Old:

```python
from substrate.record.sidecar import read_sidecar
```

New:

```python
from substrate.record.sidecar import read_sidecar
from tests.record.frames import build_frame
```

**`tests/record/test_record_integrity.py`**, lines 113–151 before the edit above. Old:

```python
def _env(seq: int, kind: str, payload: dict, producer: dict | None = None) -> dict:
    return {"seq": seq, "kind": kind, "payload": payload, "producer": producer}


def test_a_resumed_session_mid_turn_is_not_paused() -> None:
    a = {"kind": "note", "instance": "a"}
    b = {"kind": "note", "instance": "b"}
    envs = [
        _env(
            0,
            RUN_STARTED,
            {
                "run_id": "R",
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
        ),
        _env(1, PRODUCER_STARTED, {"producer": a}),
        _env(2, PRODUCER_COMPLETED, {"producer": a}),
        _env(
            3,
            TERMINATION_MATCHED,
            {"policy": "p", "decision": Decision.PAUSE_AWAIT_INPUT.value},
        ),
        _env(4, "Ask", {"text": "go"}),
        _env(5, PRODUCER_STARTED, {"producer": b}),
    ]
    g = run_graph(envs)
```

New:

```python
def test_a_resumed_session_mid_turn_is_not_paused() -> None:
    a = {"kind": "note", "instance": "a"}
    b = {"kind": "note", "instance": "b"}
    frames = [
        build_frame(
            0,
            RUN_STARTED,
            {
                "run_id": "R",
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
        ),
        build_frame(1, PRODUCER_STARTED, {"producer": a}),
        build_frame(2, PRODUCER_COMPLETED, {"producer": a}),
        build_frame(
            3,
            TERMINATION_MATCHED,
            {"policy": "p", "decision": Decision.PAUSE_AWAIT_INPUT.value},
        ),
        build_frame(4, "Ask", {"text": "go"}),
        build_frame(5, PRODUCER_STARTED, {"producer": b}),
    ]
    g = run_graph(frames)
```

### Content assertions

- `sh -c '! grep -n "_env(" tests/record/test_record_integrity.py'`
- `sh -c 'test "$(grep -c "\"seq\":" tests/record/projections/test_graph.py)" = 1'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/record/projections/test_graph.py tests/record/test_record_integrity.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/record/projections/test_graph.py tests/record/test_record_integrity.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/record/projections/test_graph.py tests/record/test_record_integrity.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 12: both files use `build_frame`; the second file's own `_env` is gone.
- 16: the Producer's identity is written once, `def _ref(kind: str)`.

## done criteria

Every frame these tests give `run_graph` has all six fields.

## notes

The one partial frame left in `test_graph.py`, line 60, is `{"seq": 0, "kind": "NotARunStart", "payload": {}}`, given to `topology_graph`. That call raises `RecordIncompleteError` before it decodes a frame, so the frame's shape does not matter, as in `test_topology_manifest.py:104`. `test_runs_on_a_record.py:66,161–167` gives partial frames to `runs()` and `replay()`, which read frames as dicts and do not change.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
