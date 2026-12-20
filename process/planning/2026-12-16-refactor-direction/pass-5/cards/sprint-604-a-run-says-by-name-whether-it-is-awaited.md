---
id: 604
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 604 — a run says by name whether it is awaited

*Committed in substrate-ui.*

## scope

`OneShotRuns.start` takes `await_completion` and `timeout_seconds` by name alone, and so does the Protocol `ApplicationStarter` that repeats its signature. The report that a run has started takes `awaited` by name alone. Every caller gives them so.

## prerequisites

- 602 (the paths)
- 603 (changes `owners.py`)
- 408, 425, 513, 565 (change `run_topology.py`)

## context_files

- `../standards/python-form.md`, rule 14
- `../sdd-kit-3/AGENTS.md`
- `backend/applications/one_shot_runs.py`
- `backend/application_services/owners.py`, `backend/trace.py`, `backend/runs/routes_topology.py`
- `topologies/session/session_tools/run_topology.py`
- `tests/orchestration/applications/test_one_shot_runs_report.py`, `tests/orchestration/stopping/test_runs_in_their_windows.py`, `test_work_refused_while_stopping.py`, `tests/test_runs_clear_during_start.py`

## signal contract

### Emits

- none — behavior-preserving. `APPLICATION_RUN_STARTED` keeps its payload.

### Consumes

- the files under `context_files`

### Invariants

- An absent `await_completion` still means `true` in the route and in the tool, and an absent limit still means none.
- `timeout_seconds` is still `None` by default. `await_completion` still has no default.

## artifact contract

### Files created

- none

### Files modified

- `backend/applications/one_shot_runs.py`, `backend/application_services/owners.py`, `backend/trace.py`, `backend/runs/routes_topology.py`, `topologies/session/session_tools/run_topology.py`
- by the command: the four tests
- `WORKING_AGREEMENT.md`, one row

### Edits

1. **`backend/applications/one_shot_runs.py`**. Old:

```python
from typing import Any
```

New:

```python
from typing import Any, Protocol
```

Old:

```python
_LINGER_SECONDS = 3600.0
```

New:

```python
_LINGER_SECONDS = 3600.0


class StartReport(Protocol):
    def __call__(self, run_id: str, application: str, /, *, awaited: bool) -> None: ...
```

In `OneShotRuns.__init__`. Old:

```python
        on_started: Callable[[str, str, bool], None],
```

New:

```python
        on_started: StartReport,
```

In `start`. Old:

```python
        inputs: dict[str, Any],
        await_completion: bool,
        timeout_seconds: float | None = None,
    ) -> StartedRun:
```

New:

```python
        inputs: dict[str, Any],
        *,
        await_completion: bool,
        timeout_seconds: float | None = None,
    ) -> StartedRun:
```

Old:

```python
        self._on_started(run_id, name, await_completion)
```

New:

```python
        self._on_started(run_id, name, awaited=await_completion)
```

2. **`backend/application_services/owners.py`**. Old:

```python
from backend.applications.one_shot_runs import OneShotRuns
```

New:

```python
from backend.applications.one_shot_runs import OneShotRuns, StartReport
```

Old:

```python
        on_run_started: Callable[[str, str, bool], None],
```

New:

```python
        on_run_started: StartReport,
```

3. **`backend/trace.py`**. Old:

```python
def report_run_started(run_id: str, application: str, awaited: bool) -> None:
```

New:

```python
def report_run_started(run_id: str, application: str, *, awaited: bool) -> None:
```

4. **`backend/runs/routes_topology.py`**, in `topology_run`. Old:

```python
            h.json(_started_answer(runs.start(application_name, inputs, await_completion)))
```

New:

```python
            started = runs.start(application_name, inputs, await_completion=await_completion)
            h.json(_started_answer(started))
```

5. **`topologies/session/session_tools/run_topology.py`**, in `ApplicationStarter`. Old:

```python
        inputs: dict[str, Any],
        await_completion: bool,
        timeout_seconds: float | None = None,
    ) -> StartedRunView: ...
```

New:

```python
        inputs: dict[str, Any],
        *,
        await_completion: bool,
        timeout_seconds: float | None = None,
    ) -> StartedRunView: ...
```

In `_run_topology_impl`. Old:

```python
        started = runs.start(name, inputs, await_completion, timeout_seconds)
```

New:

```python
        started = runs.start(
            name, inputs, await_completion=await_completion, timeout_seconds=timeout_seconds
        )
```

6. The tests:

```
perl -pi -e 's/(\.start\("best_of_n_verified", \w+), (True|False|awaited)(?:, ([\d.]+))?\)/$1 . ", await_completion=$2" . (defined $3 ? ", timeout_seconds=$3" : "") . ")"/ge' tests/orchestration/applications/test_one_shot_runs_report.py tests/orchestration/stopping/test_runs_in_their_windows.py tests/orchestration/stopping/test_work_refused_while_stopping.py tests/test_runs_clear_during_start.py
uv run --project . ruff format backend topologies/session/session_tools tests/orchestration/applications tests/orchestration/stopping tests/test_runs_clear_during_start.py
```

7. **`WORKING_AGREEMENT.md`**, the row of the one-shot runs. Old:

```
`start(name, inputs, await_completion, timeout_seconds=None)`
```

New:

```
`start(name, inputs, *, await_completion, timeout_seconds=None)`
```

### Content assertions

- `sh -c '! git grep -nE "\.start\(\"best_of_n_verified\", [A-Za-z_]+, (True|False|awaited)" -- tests'`
- `grep -q 'start(name, inputs, \*, await_completion, timeout_seconds=None)' WORKING_AGREEMENT.md`

### Command exit codes

- `uv run --project . ruff check backend topologies/session/session_tools tests/orchestration/applications tests/orchestration/stopping tests/test_runs_clear_during_start.py` returns 0
- `uv run --project . ruff format --check backend topologies/session/session_tools tests/orchestration/applications tests/orchestration/stopping tests/test_runs_clear_during_start.py` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select FBT001 backend/applications backend/trace.py backend/application_services topologies/session/session_tools/run_topology.py` returns 0
- `uv run --project . mypy server.py backend topologies command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python -m pytest tests/orchestration/applications tests/orchestration/stopping tests/orchestration/session/test_session_owners.py tests/orchestration/tools/test_run_topology.py tests/orchestration/tools/test_substrate_tool_arguments.py tests/test_runs_clear_during_start.py tests/test_server_topology_run_225a.py tests/test_server_topology_status_225d.py tests/test_server_faults.py tests/orchestration/test_modules_import_alone.py -q -p no:cacheprovider` returns 0

## observation contract

`test_server_topology_run_225a.py` starts a run through the route, awaited and not. `test_run_topology.py` calls the tool with each argument and without.

## rules

- 14: no boolean is given by place.

## done criteria

Every call that says whether a run is awaited says it by name.

## notes

The class and the Protocol change together with their callers, because mypy holds the one to the other. That makes five files of code for one signature.

The stand-ins of the tests are functions with a parameter named `awaited` or `await_completion`, so they take the arguments by name already.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One signature and its callers, one concept.
