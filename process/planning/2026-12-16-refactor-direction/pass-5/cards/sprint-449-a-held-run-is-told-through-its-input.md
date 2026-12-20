---
id: 449
status: pending
phase: 5
pass_kind: functional
---

# Sprint 449 — a held run is told through its input

*Committed in substrate-ui.*

## scope

`RunTable` hands its two events to `SESSION_INPUT`: `TopologyRunStarted`, for the record of the session that started a run, and `SessionEndRequested`, for a run that is asked to stop.

## prerequisites

- 386, 408 (change the imports of `run_table.py`)
- 443 (both topologies declare `SESSION_INPUT`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `../substrate/process/planning/2026-12-16-refactor-direction/FORM-substrate-ui.md`, "Input from outside"
- `topologies/session/build_and_review_runs/run_table.py`, as card 408 leaves it
- `topologies/session/session_inputs/input_producer.py`
- `tests/orchestration/session_runs/test_callers_hold.py`
- `tests/orchestration/stopping/test_runs_in_their_windows.py`

## signal contract

### Emits

- none; no tag of the trace changes. On the record, both events come from `session_input`

### Consumes

- the files under `context_files`

### Invariants

- `RunTable.start` returns at once, and the start of a run is on the caller's record with the seq of the `ToolCall` that asked for it.
- A run asked to stop ends with the reason `caller_stop`.
- `_run_on_thread` keeps its name and its two arguments; two tests hold it back.

## artifact contract

### Files created

- none

### Files modified

- `topologies/session/build_and_review_runs/run_table.py`
- `tests/orchestration/session_runs/test_callers_hold.py`, two assertions

### Edits

1. **`topologies/session/build_and_review_runs/run_table.py`**, its docstring. Old:

```python
"""The caller's hold on its runs (session vocabulary § Z.1, research r9 § 4).

A run started by a session belongs to that session. `RunTable.start` runs it on its own event loop
in a worker thread and returns at once. When the run is started from inside the caller's tool, its
`TopologyRunStarted` is posted into the caller's record then, with the seq of the `ToolCall` that
started it. When the run ends, the caller's next model step writes `TopologyRunEnded` and tells the
model once, as it does for a background command (`BackgroundTaskEnded`). The caller can stop a run:
its session is asked to end, and ends with reason `caller_stop`. Ending the caller stops all of its
runs.

The caller also steps through a run's events from a seq, and replays it (the kernel's level-2 check
of every recorded decision). The caller's model reaches these through the `run` tool
(`orchestration/session_runs/run_tool.py`); the app reads `listing`.
"""
```

New:

```python
"""The caller's hold on its runs.

A run started by a session belongs to that session. `RunTable.start` runs it on its own event loop
in a worker thread and returns at once. When the run is started from inside the caller's tool, the
caller's input Producer writes its `TopologyRunStarted` then, with the seq of the `ToolCall` that
started it. When the run ends, the caller's next model step writes `TopologyRunEnded` and tells the
model once, as it does for a background command (`BackgroundTaskEnded`). The caller can stop a run:
its session is asked to end, and ends with reason `caller_stop`. Ending the caller stops all of its
runs.

The caller also steps through a run's events from a seq, and replays it (the kernel's level-2 check
of every recorded decision). The caller's model reaches these through the `run` tool, in
`run_tool.py`; the app reads `listing`.
"""
```

Its imports. Old:

```python
from substrate import Runtime, Topology, describe_error, read_record, replay
```

New:

```python
from substrate import Initial, Runtime, Topology, describe_error, read_record, replay
```

Old:

```python
from topologies.session.session_records.run_lineage.run_record import ParentLink
from topologies.session.turn_execution.threads import QUIT_CALLER
```

New:

```python
from topologies.session.session_inputs.input_producer import SESSION_INPUT
from topologies.session.session_records.run_lineage.run_record import ParentLink
from topologies.session.turn_execution.threads import QUIT_CALLER
```

In `RunTable.start`. Old:

```python
            runtime.loop.call_soon_threadsafe(runtime.inject_event, started)
```

New:

```python
            runtime.loop.call_soon_threadsafe(
                runtime.start_producer, Initial(SESSION_INPUT, started)
            )
```

In `_ask_to_end`. Old:

```python
            held.loop.call_soon_threadsafe(held.runtime.inject_event, request)
```

New:

```python
            held.loop.call_soon_threadsafe(
                held.runtime.start_producer, Initial(SESSION_INPUT, request)
            )
```

2. **`tests/orchestration/session_runs/test_callers_hold.py`**, its docstring. Old:

```python
"""Kernel sprint 330: the caller's hold on its runs (vocabulary § Z.1, research r9 § 4). A run
returns at once; its start lands in the caller's record when it starts and its end at the caller's
next model step, once; the caller can stop, step through and replay it; ending the caller stops
its runs."""
```

New:

```python
"""The caller's hold on its runs. A run returns at once; its start lands in the caller's record
when it starts and its end at the caller's next model step, once; the caller can stop, step through
and replay it; ending the caller stops its runs."""
```

In the test of the stop. Old:

```python
    ends = [e["payload"] for e in read_record(root) if e["kind"] == "SessionEnded"]
    assert ends and ends[-1]["reason"] == "caller_stop"
```

New:

```python
    ends = [e["payload"] for e in read_record(root) if e["kind"] == "SessionEnded"]
    assert ends and ends[-1]["reason"] == "caller_stop"
    (request,) = [e for e in read_record(root) if e["kind"] == "SessionEndRequested"]
    assert request["producer"]["kind"] == "session_input"
```

At the end of the last test. Old:

```python
    assert len(ends) == 1 and ends[0]["payload"]["outcome"] == "done"
```

New:

```python
    assert starts[0]["producer"]["kind"] == "session_input"
    assert len(ends) == 1 and ends[0]["payload"]["outcome"] == "done"
```

### Content assertions

- `sh -c '! grep -nE "inject_event|research r|§" topologies/session/build_and_review_runs/run_table.py'`

### Command exit codes

- `uv run --project . ruff check topologies/session/build_and_review_runs tests/orchestration/session_runs` returns 0
- `uv run --project . ruff format --check topologies/session/build_and_review_runs tests/orchestration/session_runs` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check topologies/session/build_and_review_runs/run_table.py` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python -m pytest tests/orchestration/session_runs tests/orchestration/stopping tests/orchestration/test_modules_import_alone.py tests/test_quit_stops_runs.py -k "not real_model" -q -p no:cacheprovider` returns 0

## observation contract

`test_callers_hold.py` starts a run from a tool of a session and reads the start on the session's record, then stops a run whose shell sleeps and reads why it ended. Both events name `session_input`.

## rules

- 11: how a run is told something stands in this module and in `SESSION_INPUT`; its callers do not change.
- 12: `Initial` and `start_producer` are substrate's.

## done criteria

`run_table.py` calls no deprecated form to send an event.

## notes

Every topology a `RunTable` holds in the app is a session, of a build or of a review, and every caller is a session, so both declare `SESSION_INPUT`. `test_runs_in_their_windows.py` holds a topology of one Producer that sleeps. Asked to end, it refuses the Producer it does not declare; the loop logs the error, and the run is stopped by the cancel that follows, as the test asks.

The start of a run may stand just after the result of the tool that started it, where it stood before, if the tool returns within two turns of the loop. Nothing reads their order: the start names its call by seq.

`Runtime.run` stays in `start`, for the reason card 447 gives.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One module and its test, one concept.
