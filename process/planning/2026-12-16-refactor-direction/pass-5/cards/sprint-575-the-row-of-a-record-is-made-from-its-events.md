---
id: 575
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 575 — the row of a record is made from its events

*Committed in substrate-ui.*

## scope

In `topologies/session/session_records/catalog.py` the row that sums up a record is made by a function of its events, and the row of a damaged one by a function of its damage. `RecordCatalog` reads the files and keeps the cache. `records_index` takes its boolean by name.

## prerequisites

- 551

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `topologies/session/session_records/catalog.py`
- `daemon/runs/routes_records.py`, the call of `records_index`
- `tests/orchestration/records/test_record_catalog_cache.py`, `tests/test_damage_inside_a_record.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- A damaged record is a row of status `incomplete` with its damage in words, and is read again at each request.
- A record whose segments did not change is not read again.
- `read_record` stays a name of the module, and `state_folders` is asked each time; tests replace both.

## artifact contract

### Files created

- none

### Files modified

- `topologies/session/session_records/catalog.py`

### Edits

1. Between `_segment_fingerprint` and `class RecordCatalog`, new:

```python
def _source_of(name: str) -> str:
    return "run" if name.startswith(SESSION_PREFIXES) else "demo"


def _damaged_row(name: str, damage: BaseException) -> dict[str, object]:
    return {
        "name": name,
        "run_id": "",
        "status": RunStatus.INCOMPLETE,
        "final_reason": None,
        "paused_on": None,
        "total_events": 0,
        "producers_failed": 0,
        "application_events": 0,
        "source": _source_of(name),
        "damage": damage_words(damage, PLAIN_RECORD),
    }


def _row(name: str, events: list[dict[str, Any]]) -> dict[str, object]:
    counts = narration_summary(events)
    graph = run_graph(events)
    starts = (event.get("payload") or {} for event in events if event.get("kind") == RUN_STARTED)
    first_start = next(starts, None)
    return {
        "name": name,
        "run_id": "" if first_start is None else str(first_start.get("run_id")),
        "status": graph.status,
        "final_reason": graph.final_reason,
        "paused_on": graph.paused_on,
        "total_events": counts.total_events,
        "producers_failed": counts.producers_failed
        + counts.input_build_failures
        + counts.predicate_quarantines
        + counts.invalid_emissions,
        "application_events": counts.application_events,
        "source": _source_of(name),
    }
```

2. `_record_summary` and `records_index`, the last two methods. New:

```python
    def _record_summary(self, name: str, path: Path) -> dict[str, object]:
        key = path.resolve()
        fingerprint = _segment_fingerprint(path)
        with self._summary_lock:
            cached = self._summary_cache.get(key)
        if cached is not None and cached[0] == fingerprint:
            return {**cached[1], "name": name}
        try:
            events = list(read_record(path))
        except (RecordGapError, CRCMismatchError) as exc:
            return _damaged_row(name, exc)
        row = _row(name, events)
        with self._summary_lock:
            self._summary_cache[key] = (fingerprint, row)
        return row

    def records_index(self, *, exclude_sessions: bool = False) -> list[dict[str, object]]:
        return [
            self._record_summary(name, path)
            for name in self._record_names()
            if not (exclude_sessions and _is_of_a_session(name))
            and (path := self.record_path(name)) is not None
        ]
```

and above `_source_of`:

```python
def _is_of_a_session(name: str) -> bool:
    return name.startswith(SESSION_PREFIXES) or _SESSION_ID_RE.match(name) is not None


```

3. Its imports. Old:

```python
from pathlib import Path

from substrate import (
    CRCMismatchError,
```

New:

```python
from pathlib import Path
from typing import Any

from substrate import (
    CRCMismatchError,
```

### Content assertions

- `sh -c 'test "$(grep -c "\"source\":" topologies/session/session_records/catalog.py)" -eq 2'`

### Command exit codes

- `uv run --project . ruff check topologies/session/session_records/catalog.py` returns 0
- `uv run --project . ruff format --check topologies/session/session_records/catalog.py` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,ANN401,N801,N802,N806 topologies/session/session_records/catalog.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check topologies/session/session_records/catalog.py` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python -m pytest tests/orchestration/records tests/test_damage_inside_a_record.py tests/test_server.py tests/test_run_routes_182.py -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior. `test_record_catalog_cache.py` counts the reads, and `test_damage_inside_a_record.py` lists a damaged record among whole ones.

## rules

- 14: no boolean is given by place, and each row has its function.
- 18: a row is worked out from events; only the catalog opens files.

## done criteria

`_record_summary` reads and remembers, and does not say what a row holds.

## notes

The one caller in the daemon gives `exclude_sessions` by name already.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One module, one concept.
