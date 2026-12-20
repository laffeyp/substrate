---
id: 643
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 643 — each refusal of a run has its code

*Committed in substrate-ui.*

## scope

In `backend/runs/routes_topology.py` a table gives the code of each refusal a run's start can end in, and one function checks the inputs of the body.

## prerequisites

- 425 (the refusals)
- 604, 607 (change the call of `start` and what it gives)
- 642 (changes `scripts/baselines/names.json`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `backend/runs/routes_topology.py`, as card 604 leaves it
- `backend/applications/one_shot_runs.py`, as card 607 leaves it
- `topologies/session/exceptions.py`
- `tests/test_server_topology_run_225a.py`, `tests/test_server_topology_status_225d.py`, `tests/test_run_routes_182.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- An unknown application answers 404, one that is a session 400, a missing input 400, an application with no builder 501, a builder that failed 400, and a start while the program stops 503. Each keeps its text.
- The name is asked before the body is read. A body that says nothing of it is awaited.
- `final_seq` stands in the answer only when the run has ended.

## artifact contract

### Files created

- none

### Files modified

- `backend/runs/routes_topology.py`, whole
- `scripts/baselines/names.json`

### Edits

1. **`backend/runs/routes_topology.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Topology runs: the answers a run's launch and its status request get."""

from __future__ import annotations

from typing import Any

from backend.applications.one_shot_runs import StartedRun
from backend.exchange import Exchange
from topologies.session.exceptions import (
    BuilderFailedError,
    MissingInputError,
    NoBuilderError,
    SessionApplicationError,
    StoppingError,
    UnknownApplicationError,
    UnknownRunError,
)

_START_REFUSALS: dict[type[Exception], int] = {
    MissingInputError: 400,
    NoBuilderError: 501,
    BuilderFailedError: 400,
    StoppingError: 503,
}


def _started_answer(started: StartedRun) -> dict[str, Any]:
    answer: dict[str, Any] = {
        "run_id": started.run_id,
        "record_root": str(started.record_root),
        "status": started.status,
    }
    if started.final_seq is not None:
        answer["final_seq"] = started.final_seq
    answer["application"] = started.application
    return answer


def _asked_inputs(body: dict[str, Any]) -> dict[str, Any]:
    inputs = body.get("inputs", {})
    if not isinstance(inputs, dict):
        raise ValueError("`inputs` must be an object")
    return inputs


def topology_run(exchange: Exchange, application_name: str) -> None:
    runs = exchange.app.one_shot_runs
    answer: dict[str, Any]
    try:
        composite = runs.is_composite(application_name)
    except UnknownApplicationError as exc:
        exchange.error(404, str(exc))
        return
    except SessionApplicationError as exc:
        exchange.error(400, str(exc))
        return
    try:
        body = exchange.read_json_body()
        inputs = _asked_inputs(body)
    except ValueError as exc:
        exchange.error(400, str(exc))
        return
    await_completion = body.get("await_completion", True)
    try:
        if composite:
            answer = runs.start_composite(application_name, inputs).answer()
        else:
            started = runs.start(application_name, inputs, await_completion=await_completion)
            answer = _started_answer(started)
    except tuple(_START_REFUSALS) as exc:
        exchange.error(_START_REFUSALS[type(exc)], str(exc))
        return
    exchange.json(answer)


def topology_status(exchange: Exchange, application_name: str, run_id: str) -> None:
    try:
        report = exchange.app.one_shot_runs.status(run_id)
    except UnknownRunError as exc:
        exchange.error(404, str(exc))
        return
    exchange.json(report.answer(application_name))
```

2. The baseline:

```
perl -ni -e 'print unless m{"substrate-ui/backend/runs/routes_topology\.py"}' scripts/baselines/names.json
```

### Content assertions

- No refusal has a class under it that the table would miss:

```
uv run --project . python -c '
from backend.runs.routes_topology import _START_REFUSALS
assert len(_START_REFUSALS) == 4
assert not [kind for kind in _START_REFUSALS if kind.__subclasses__()]
'
```

- `sh -c '! grep -n "routes_topology.py" scripts/baselines/names.json'`

### Command exit codes

- `uv run --project . ruff check backend/runs` returns 0
- `uv run --project . ruff format --check backend/runs` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115 backend/runs/routes_topology.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check backend/runs/routes_topology.py` returns 0
- `uv run --project . mypy server.py backend topologies command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python scripts/check_complexity.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python scripts/check_server_refs.py` returns 0
- `uv run --project . python -m pytest tests/test_server_topology_run_225a.py tests/test_server_topology_status_225d.py tests/test_run_routes_182.py tests/test_pair_coding_composite_225c.py tests/test_runs_clear_during_start.py tests/orchestration/stopping/test_work_refused_while_stopping.py tests/test_handler_dispatch.py tests/orchestration/test_modules_import_alone.py -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior. The tests start runs of both kinds through the route, with each refusal, over a served backend.

## rules

- 13: the refusals and their codes are a table.
- 11 and 14: the inputs are checked in one function, and the route reads as its guards, the start and the answer.

## done criteria

A refusal of a start is given its code in one line of one table.

## notes

`is_composite` refuses an application that is unknown or a session, so it is asked first, before the body is read, as today.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file and one concept, with its baseline.
