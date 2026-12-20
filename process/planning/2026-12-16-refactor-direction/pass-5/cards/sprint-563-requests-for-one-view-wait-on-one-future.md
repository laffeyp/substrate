---
id: 563
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 563 — requests for one view wait on one future

*Committed in substrate-ui.*

## scope

In `topologies/session/language_analysis/views_cache.py` the view that several requests wait for is a `concurrent.futures.Future` of the standard library. `_LanguageFlight` keeps it with the number of requests that joined, and no longer has an event, a view and an error that others set. Which request computes, waits, leaves or fails is as today.

## prerequisites

- 426 (leaves the names of the errors)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `topologies/session/language_analysis/views_cache.py`, as card 426 leaves it
- `daemon/sessions/language.py`
- `tests/test_session_language_single_flight.py`
- `tests/test_language_in_child_722.py`, its last five tests

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- One computation runs for each record root and size, and each waiting request gets its view or its error.
- A request that starts the computation and hangs up ends it only when no other request has joined.
- A failure leaves nothing in the cache, so the next request computes again.

## artifact contract

### Files created

- none

### Files modified

- `topologies/session/language_analysis/views_cache.py`

### Edits

**`views_cache.py`**, the whole file below its two license lines. New:

```python
"""The language view of a record root, computed again only when the record grew, with one
computation for each record root and size shared by every request that asks for it."""

from __future__ import annotations

import threading
from collections.abc import Callable
from concurrent.futures import Future, wait
from pathlib import Path
from typing import Any

from topologies.session.language_analysis.child_process import LanguageChildren
from topologies.session.language_analysis.exceptions import ChildAbandonedError

type View = dict[str, Any]
type FlightKey = tuple[Path, int]


class _LanguageFlight:
    def __init__(self) -> None:
        self.view: Future[View] = Future()
        self.joiners = 0


def empty_language_view() -> View:
    return {"lines": [], "lanes": {}, "shifts": [], "changes": [], "last_seq": -1}


def record_bytes(record_root: Path) -> int:
    if not record_root.is_dir():
        return -1
    return sum(f.stat().st_size for f in record_root.glob("*") if f.is_file())


class LanguageViews:
    def __init__(self, children: LanguageChildren) -> None:
        self._children = children
        self._lock = threading.Lock()
        self._cache: dict[Path, tuple[int, View]] = {}
        self._flying: dict[FlightKey, _LanguageFlight] = {}

    def view(
        self, record_root: Path, abandoned: Callable[[], bool], wait_seconds: float
    ) -> View:
        key = (record_root, record_bytes(record_root))
        with self._lock:
            cached_size, cached = self._cache.get(record_root, (None, {}))
            if cached_size == key[1]:
                return cached
            joined = self._flying.get(key)
            if joined is not None:
                joined.joiners += 1
            else:
                started = self._flying[key] = _LanguageFlight()
        if joined is not None:
            return self._wait_for(joined, abandoned, wait_seconds)
        return self._compute(key, started, abandoned)

    def stop(self) -> int:
        return self._children.stop_all()

    def _wait_for(
        self, flight: _LanguageFlight, abandoned: Callable[[], bool], wait_seconds: float
    ) -> View:
        while not wait([flight.view], wait_seconds).done:
            if abandoned():
                with self._lock:
                    flight.joiners -= 1
                raise ChildAbandonedError("the request for the language view is gone")
        return flight.view.result()

    def _compute(
        self, key: FlightKey, flight: _LanguageFlight, abandoned: Callable[[], bool]
    ) -> View:
        record_root, size = key
        try:
            view = (
                empty_language_view()
                if size < 0
                else self._children.compute(
                    record_root, lambda: abandoned() and self._leave(key, flight)
                )
            )
        except BaseException as error:
            self._land(key, flight)
            flight.view.set_exception(error)
            raise
        with self._lock:
            self._cache[record_root] = (size, view)
        self._land(key, flight)
        flight.view.set_result(view)
        return view

    def _leave(self, key: FlightKey, flight: _LanguageFlight) -> bool:
        with self._lock:
            if flight.joiners > 0 or self._flying.get(key) is not flight:
                return False
            del self._flying[key]
            return True

    def _land(self, key: FlightKey, flight: _LanguageFlight) -> None:
        with self._lock:
            if self._flying.get(key) is flight:
                del self._flying[key]
```

Then `uv run --project . ruff format topologies/session/language_analysis/views_cache.py`.

### Content assertions

- `sh -c '! grep -nE "threading.Event|cast\(" topologies/session/language_analysis/views_cache.py'`

### Command exit codes

- `uv run --project . ruff check topologies/session/language_analysis/views_cache.py` returns 0
- `uv run --project . ruff format --check topologies/session/language_analysis/views_cache.py` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,ANN401,N801,N802,N806,BLE001 topologies/session/language_analysis/views_cache.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check topologies/session/language_analysis/views_cache.py` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python -m pytest tests/test_session_language_single_flight.py tests/test_language_in_child_722.py tests/test_language_route_168.py tests/test_language_shift_route_172.py -q -p no:cacheprovider` returns 0

## observation contract

`test_session_language_single_flight.py` sends ten requests at once and counts one launch, then plants a failure and reads ten answers of 500. `test_language_in_child_722.py` hangs up the request that started a child, with and without another that waits, and the request that waits.

## rules

- 12: a value that comes later, or an error in its place, is the library's `Future`.
- 14: `view` finds who computes; waiting and computing are two functions.
- 15: the flight is complete once made, and nobody sets its parts one by one.
- 20: the request that starts a computation owns it, and passes on every failure.

## done criteria

No class of the module is filled in by its callers.

## notes

`Future.result` raises the error object it was given, to each thread that asks, as `raise flight.error` did; the writer saw this in a probe.

The cache is filled before the flight leaves the table, so a request that comes between the two finds the view in one or the other and never computes it again.

An abandoned computation has no joiner: `_leave` answers yes only then, and takes the flight out of the table. Its error is set on a future nobody holds. `BaseException` is caught to land the flight, and is raised again at once.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One module, one concept.
