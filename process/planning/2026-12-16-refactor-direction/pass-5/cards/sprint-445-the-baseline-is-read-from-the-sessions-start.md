---
id: 445
status: pending
phase: 5
pass_kind: functional
---

# Sprint 445 — the baseline is read from the session's start

*Committed in substrate-ui.*

## scope

`topologies/session/session_records/views.py` reads a record's baseline from its `SessionStarted`, and from its `RunStarted` when no `SessionStarted` has one. It also reads the events a projection needs, so that a baseline kept in the blob store is found.

## prerequisites

- 419 (changes the imports of `routes_records.py`)
- 444

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `../substrate/process/planning/2026-12-16-refactor-direction/FORM-substrate-ui.md`, "The baseline"
- `topologies/session/session_records/views.py`
- `daemon/runs/routes_records.py`, as card 419 leaves it, `record_get`
- `web/views/structure_view.ts`, the rows of the baseline
- `tests/test_api_record_projection.py`

## signal contract

### Emits

- none

### Consumes

- the files under `context_files`

### Invariants

- The routes `/api/records/<name>/topology_graph` and `/io` answer what they answer today for every record that stands.
- A record with no `SessionStarted` opens no blob for `run_graph`, `topology_graph` and `summary`.

## artifact contract

### Files created

- `tests/orchestration/records/test_record_views.py`

### Files modified

- `topologies/session/session_records/views.py`
- `daemon/runs/routes_records.py`
- `WORKING_AGREEMENT.md`, one row

### Edits

1. **`topologies/session/session_records/views.py`**, its imports. Old:

```python
from typing import Any

import msgspec
from substrate import (
    RUN_FINALISED,
    RUN_STARTED,
    TRIGGER_FIRED,
    narrate,
    narration_summary,
    run_graph,
    topology_graph,
)
```

New:

```python
from pathlib import Path
from typing import Any

import msgspec
from substrate import (
    RUN_FINALISED,
    RUN_STARTED,
    TRIGGER_FIRED,
    narrate,
    narration_summary,
    read_record,
    resolve_blob_payload,
    run_graph,
    topology_graph,
)
from topologies.session.events import SessionStarted


def _first_payload(events: list[dict[str, Any]], kind: str) -> dict[str, Any]:
    first = next((event for event in events if event.get("kind") == kind), None)
    return (first or {}).get("payload") or {}


def _baseline(events: list[dict[str, Any]]) -> dict[str, Any]:
    recorded = (
        _first_payload(events, kind).get("baseline")
        for kind in (SessionStarted.__name__, RUN_STARTED)
    )
    return next((baseline for baseline in recorded if baseline), {})
```

In `_io`. Old:

```python
    seed = (init.get("payload") or {}).get("resolved_input") if init else None
    started = next((e for e in events if e.get("kind") == RUN_STARTED), None)
    baseline = (started.get("payload") or {}).get("baseline") if started else None
    outputs = [
```

New:

```python
    seed = (init.get("payload") or {}).get("resolved_input") if init else None
    outputs = [
```

Old:

```python
    fin = next((e for e in events if e.get("kind") == RUN_FINALISED), None)
    return {
        "input": seed,
        "baseline": baseline or None,
        "outputs": outputs,
        "finalisation": (fin.get("payload") or None) if fin else None,
    }
```

New:

```python
    return {
        "input": seed,
        "baseline": _baseline(events) or None,
        "outputs": outputs,
        "finalisation": _first_payload(events, RUN_FINALISED) or None,
    }
```

In `_topology_graph`. Old:

```python
    started = next((e for e in events if e.get("kind") == RUN_STARTED), None)
    payload = (started.get("payload") or {}) if started else {}
    topology = payload.get("topology") or {}
    graph["exports"] = topology.get("exports") or []
    graph["baseline"] = payload.get("baseline") or {}
    graph["config"] = payload.get("config") or {}
    return graph
```

New:

```python
    started = _first_payload(events, RUN_STARTED)
    graph["exports"] = (started.get("topology") or {}).get("exports") or []
    graph["baseline"] = _baseline(events)
    graph["config"] = started.get("config") or {}
    return graph
```

At the end of the file, after `PROJECTIONS`:

```python


def _with_its_payload(event: dict[str, Any], record_root: Path) -> dict[str, Any]:
    return {**event, "payload": resolve_blob_payload(event["payload"], record_root)}


def read_events_for(projection: str, record_root: Path) -> list[dict[str, Any]]:
    if projection not in RAW_PROJECTIONS:
        return list(read_record(record_root, resolve_blobs=True))
    return [
        _with_its_payload(event, record_root) if event["kind"] == SessionStarted.__name__ else event
        for event in read_record(record_root)
    ]
```

2. **`daemon/runs/routes_records.py`**. Old:

```python
from topologies.session.session_records.views import PROJECTIONS
from topologies.session.session_records.views import RAW_PROJECTIONS
```

New:

```python
from topologies.session.session_records.views import PROJECTIONS
from topologies.session.session_records.views import read_events_for
```

In `record_get`. Old:

```python
        events = list(read_record(record, resolve_blobs=route not in RAW_PROJECTIONS))
```

New:

```python
        events = read_events_for(route, record)
```

That was the one use of `read_record` in the file, so the name leaves the import that card 419 writes. Old:

```python
    first_divergence,
    read_record,
    run_graph,
```

New:

```python
    first_divergence,
    run_graph,
```

3. **`tests/orchestration/records/test_record_views.py`**, new:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests where the baseline of a record is read: the session's start, or the run's in an old one."""

from __future__ import annotations

from collections.abc import AsyncIterator
from pathlib import Path
from typing import Any

import pytest

from substrate import (
    BLOB_THRESHOLD_BYTES,
    RUN_STARTED,
    Initial,
    Producer,
    Topology,
    read_record,
)
from topologies.session.events import SessionStarted
from topologies.session.session_records.views import PROJECTIONS, read_events_for

MORE_THAN_A_LINE_HOLDS = "+" * (BLOB_THRESHOLD_BYTES + 1)


def _start_of_a_session(baseline: dict[str, Any]) -> SessionStarted:
    return SessionStarted(
        session_id="s_baseline",
        seed="",
        driver_model="deterministic",
        driver_context_tokens=4096,
        tool_suite=(),
        workspace_path="/none",
        workspace_shape="flat",
        bundle=None,
        baseline=baseline,
        parent_session_id=None,
        parent_seq_at_call=None,
    )


async def _start(given: SessionStarted) -> AsyncIterator[SessionStarted]:
    yield given


async def _recorded(baseline: dict[str, Any], record_root: Path) -> None:
    starter = Producer(_start, (SessionStarted,))
    topology = Topology(
        producers=(starter,), initial=(Initial(starter, _start_of_a_session(baseline)),)
    )
    await topology.run(record_root)


@pytest.mark.parametrize("projection", ["topology_graph", "io"])
@pytest.mark.parametrize("diff", ["", MORE_THAN_A_LINE_HOLDS])
async def test_the_baseline_is_the_one_the_session_recorded(
    tmp_path: Path, projection: str, diff: str
) -> None:
    baseline = {"date": "2026-12-19", "git_diff": diff}
    await _recorded(baseline, tmp_path)

    shown = PROJECTIONS[projection](read_events_for(projection, tmp_path))

    assert shown["baseline"] == baseline


async def test_a_long_baseline_is_kept_in_the_blob_store(tmp_path: Path) -> None:
    await _recorded({"git_diff": MORE_THAN_A_LINE_HOLDS}, tmp_path)

    (started,) = [e for e in read_record(tmp_path) if e["kind"] == SessionStarted.__name__]

    assert "$blob" in started["payload"]


def test_the_baseline_of_an_old_record_is_the_runs() -> None:
    started = {"seq": 0, "kind": RUN_STARTED, "payload": {"baseline": {"seed": 7}}}

    assert PROJECTIONS["io"]([started])["baseline"] == {"seed": 7}
```

4. **`WORKING_AGREEMENT.md`**, the row of the record Views. Old:

```
Interface: `RAW_PROJECTIONS`, `PROJECTIONS`. Pure; writes no state. |
```

New:

```
Interface: `PROJECTIONS`, and `read_events_for`, which reads the events one of them needs and opens no blob it does not. Hides that a baseline is the one `SessionStarted` holds, or `RunStarted` in an old record. Writes no state. |
```

### Content assertions

- `sh -c '! grep -nE "RAW_PROJECTIONS" daemon/runs/routes_records.py'`

### Command exit codes

- `uv run --project . ruff check topologies/session/session_records/views.py daemon/runs/routes_records.py tests/orchestration/records/test_record_views.py` returns 0
- `uv run --project . ruff format --check topologies/session/session_records/views.py daemon/runs/routes_records.py tests/orchestration/records/test_record_views.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check topologies/session/session_records/views.py daemon/runs/routes_records.py tests/orchestration/records/test_record_views.py` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python scripts/check_server_refs.py` returns 0
- `uv run --project . python -m pytest tests/orchestration/records tests/test_api_record_projection.py tests/test_server.py tests/test_run_routes_182.py tests/test_damage_inside_a_record.py -q -p no:cacheprovider` returns 0

## observation contract

`test_api_record_projection.py` serves seven projections of two records, compares each with a whole read, and counts the blobs opened: none for the three that need no payload. The new tests read a baseline longer than a line of the record may be.

On the Structure page the rows `baseline · …` stay, for a new record and for an old one.

## rules

- 12: `resolve_blob_payload` and `read_record` are substrate's.
- 14: finding the first payload of a kind is one function; it stood written out three times.
- 16: the baseline has one home, the event in which the session records it.

## done criteria

The Structure page shows a session's baseline whether or not its `RunStarted` holds one.

## notes

A lifecycle event always holds its payload. `SessionStarted` is a Producer's event, and past 64 KiB (`BLOB_THRESHOLD_BYTES`) its payload goes to the blob store. A git diff in a baseline may reach 32 KiB (`GIT_DIFF_BYTES`), and the seed, which stands in the same payload, has no limit there. Read as the route reads today, such a record would show no baseline at all. So the one payload is read from the store, and no other.

A session that was ended and opened again has more than one `RunStarted` and more than one `SessionStarted`. The first of each is read, as today.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two modules and a test, one concept.
