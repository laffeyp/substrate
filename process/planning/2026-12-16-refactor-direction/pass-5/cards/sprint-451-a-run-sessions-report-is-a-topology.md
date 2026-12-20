---
id: 451
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 451 — the report of a run session is a Topology

*Committed in substrate-ui.*

## scope

`build_and_review_runs/report_topology.py` holds `ReportTopology(Topology)`: the Producer that writes a run session's `ReportWritten`, and the Trigger that starts it when the turn returns. The session includes it. `topology_fragment.py` goes, and nothing in the app names `Fragment`.

## prerequisites

- 429, 443 (change `.importlinter` and `test_modules_import_alone.py`)
- 446 (leaves the `topology_definition.py` this card quotes)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `../substrate/process/planning/2026-12-16-refactor-direction/FORM-substrate-ui.md`, the row of `topology_fragment.py`
- `topologies/session/build_and_review_runs/topology_fragment.py`
- `topologies/session/topology_definition.py`, as card 446 leaves it
- `topologies/session/session_records/current_record.py`
- `../substrate/src/substrate/topology/topology.py`, `includes`
- `.importlinter`, the two lines that name `topology_fragment`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The Producer is recorded as `report` and the Trigger as `report-on-returned`, in the places they have.
- `ReportWritten` holds what it held.

## artifact contract

### Files created

- `topologies/session/build_and_review_runs/report_topology.py`

### Files modified

- `topologies/session/build_and_review_runs/topology_fragment.py`, removed
- `topologies/session/topology_definition.py`
- `.importlinter`, two lines; `tests/orchestration/test_modules_import_alone.py`, one line
- `WORKING_AGREEMENT.md`, a row and a line

### Edits

1. `git rm topologies/session/build_and_review_runs/topology_fragment.py`

2. **`topologies/session/build_and_review_runs/report_topology.py`**, new:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""`ReportTopology`, the part of a run session that writes its report when the turn returns."""

from __future__ import annotations

from collections.abc import AsyncIterator, Callable
from typing import Any

from substrate import Once, Producer, Topology, Trigger, read_record
from topologies.session.build_and_review_runs.report import write_report
from topologies.session.build_and_review_runs.run_specification import RunSpec
from topologies.session.events import ReportWritten
from topologies.session.events import Returned
from topologies.session.session_records.current_record import own_record
from topologies.session.session_vocabulary.kinds import SessionProducerKind
from topologies.session.session_vocabulary.kinds import SessionTriggerId


def report_writer(specification: RunSpec) -> Callable[[str], AsyncIterator[ReportWritten]]:
    async def write(reason: str) -> AsyncIterator[ReportWritten]:
        yield write_report(
            reason,
            list(read_record(own_record(), resolve_blobs=True)),
            worktree=specification.worktree,
            base=specification.base,
            expected_branch=specification.expected_branch,
        )

    return write


class ReportTopology(Topology):
    def __init__(self, specification: RunSpec) -> None:
        report: Producer[Any, Any] = Producer(
            report_writer(specification), (ReportWritten,), name=SessionProducerKind.REPORT
        )
        on_returned: Trigger[Returned, Any] = Trigger(
            on=Returned,
            start=report,
            input=lambda context: context.event.reason,
            policy=Once(),
            name=SessionTriggerId.REPORT_ON_RETURNED,
        )
        super().__init__(producers=(report,), triggers=(on_returned,))
```

3. **`topologies/session/topology_definition.py`**, its imports. Old:

```python
from topologies.session.session_records.current_record import own_record
from topologies.session.producers.registrations import SessionProducers
```

New:

```python
from topologies.session.producers.registrations import SessionProducers
```

Old:

```python
from topologies.session.build_and_review_runs.topology_fragment import compose_run
```

New:

```python
from topologies.session.build_and_review_runs.report_topology import ReportTopology
```

The body of `session_topology`. Old:

```python
    producers = session_producers(config, facts, first_message)
    registered = producers.registered()
    triggers = session_triggers(config, facts, producers)
    if config.run is not None:
        run_fragment = compose_run(config.run, own_record=own_record)
        registered.extend(run_fragment.producers)
        triggers.extend(run_fragment.triggers)
    termination = session_termination(config)
    refuse_all_completed(termination)
    return Topology(
        producers=tuple(registered),
        views=SESSION_VIEWS,
        triggers=tuple(triggers),
        initial=(Initial(producers.session_prompt, {}),),
        termination=termination,
    )
```

New:

```python
    producers = session_producers(config, facts, first_message)
    termination = session_termination(config)
    refuse_all_completed(termination)
    return Topology(
        producers=tuple(producers.registered()),
        views=SESSION_VIEWS,
        triggers=tuple(session_triggers(config, facts, producers)),
        initial=(Initial(producers.session_prompt, {}),),
        termination=termination,
        includes=() if config.run is None else (ReportTopology(config.run),),
    )
```

4. **`.importlinter`**, in `session-layers`. Old:

```ini
	build_and_review_runs.report : build_and_review_runs.run_specification : build_and_review_runs.topology_fragment : model_drivers.response_execution :
```

New:

```ini
	build_and_review_runs.report : build_and_review_runs.report_topology : build_and_review_runs.run_specification : model_drivers.response_execution :
```

The rest of the line stays. In the contract of the members. Old:

```ini
	build : report : review : run_specification : run_table : run_tool : start : topology_fragment
```

New:

```ini
	build : report : report_topology : review : run_specification : run_table : run_tool : start
```

5. **`tests/orchestration/test_modules_import_alone.py`**. The line goes:

```python
        "topologies.session.build_and_review_runs.topology_fragment",
```

Old:

```python
        "topologies.session.build_and_review_runs.report",
```

New:

```python
        "topologies.session.build_and_review_runs.report",
        "topologies.session.build_and_review_runs.report_topology",
```

6. **`WORKING_AGREEMENT.md`**, the row of a run session. Old:

```
| A run session: `RunSpec`, `first_message`, `write_report`, `compose_run` | `topologies/session/build_and_review_runs/report.py` |
```

New:

```
| A run session: `RunSpec` and `first_message`, `write_report`, `ReportTopology` | `topologies/session/build_and_review_runs/run_specification.py`, `report.py`, `report_topology.py` |
```

In "Refactor follow-up canonical homes", inside its paragraph. Old:

```
build_and_review_runs/{run_specification,report,topology_fragment}.py
```

New:

```
build_and_review_runs/{run_specification,report,report_topology}.py
```

### Content assertions

- `test ! -e topologies/session/build_and_review_runs/topology_fragment.py`
- `sh -c '! git grep -nP "import .*\bFragment\b|\bFragment\(|as_fragment|compose_run|topology_fragment" -- "*.py" .importlinter WORKING_AGREEMENT.md ":(exclude)_deprecated" ":(exclude)runs" ":(exclude)process"'`

### Command exit codes

- `uv run --project . ruff check topologies tests/orchestration/test_modules_import_alone.py` returns 0
- `uv run --project . ruff format --check topologies tests/orchestration/test_modules_import_alone.py` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select ANN401,FBT001,SLF001,D100,D400,N801,N802 topologies/session/build_and_review_runs/report_topology.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check topologies/session/build_and_review_runs/report_topology.py` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python scripts/check_server_refs.py` returns 0
- `uv run --project . python -m pytest tests/orchestration/session_runs tests/orchestration/session/test_session_topology_order.py tests/orchestration/session/test_defect_run_report_git_failure.py tests/orchestration/session/test_kind_names.py tests/orchestration/stopping tests/orchestration/test_modules_import_alone.py -k "not real_model" -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior. `test_build.py` and `test_review.py` run sessions to their reports, and `test_session_topology_order.py` pins the order of the parts of a run session.

## rules

- 12: the two names are in `SessionProducerKind` and `SessionTriggerId`; nothing read them.
- 13: a topology that is part of another is included in it, the form pass 3 gave for `Fragment`.
- 15: the class shows its constructor, and its parts are instances.

## done criteria

A run session is the session and the topology that reports on it.

## notes

The parts of an included Topology come after the session's own, so `report` and `report-on-returned` stay last. An included Topology has no `initial`, and is not asked whether `Returned` has an emitter; the session is.

The name of the Producer's body in the `RunStarted` of a run session changes, from `compose_run.<locals>._report` to `report_writer.<locals>.write`, and its input is the reason where it was an object holding the reason. No committed record is of a run session, and no reader looks at either.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One module in the place of another and its one user, one concept.
