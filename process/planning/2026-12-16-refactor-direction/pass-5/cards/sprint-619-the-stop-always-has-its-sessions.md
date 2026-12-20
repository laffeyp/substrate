---
id: 619
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 619 — the stop always has its sessions

*Committed in substrate-ui.*

## scope

`ProgramStop` requires the catalog and the ending that it could do without, and `OneShotRuns` is typed for the catalog it is given. What allowed for sessions that were not yet there goes.

## prerequisites

- 607 (changes `one_shot_runs.py`)
- 613 (changes `shutdown.py` and its test)
- 618 (makes the stop with its catalog and its ending)

## context_files

- `../standards/python-form.md`, rules 14, 15 and 16
- `../sdd-kit-3/AGENTS.md`
- `backend/application_services/shutdown.py`
- `backend/applications/one_shot_runs.py`, `backend/applications/pair_coding.py`
- `backend/application_services/owners.py`
- `tests/orchestration/stopping/test_program_stop.py`

## signal contract

### Emits

- none — behavior-preserving. `SERVER_STOPPED` keeps its three sums.

### Consumes

- the files under `context_files`

### Invariants

- The order of the stop, its seven counts, its waits and its printed lines stay.
- No test goes.

## artifact contract

### Files created

- none

### Files modified

- `backend/application_services/shutdown.py`, `backend/applications/one_shot_runs.py`
- `tests/orchestration/stopping/test_program_stop.py`

### Edits

1. **`backend/application_services/shutdown.py`**. In `ProgramStop.__init__`. Old:

```python
        catalog: SessionCatalog | None = None,
        ending: SessionEnding | None = None,
```

New:

```python
        catalog: SessionCatalog,
        ending: SessionEnding,
```

In `end_all_runs`. Old:

```python
        if self.catalog is not None and self.ending is not None:
            self._stop_tasks(counts)
            self._end_sessions(self.catalog, self.ending, counts, per_session_timeout, deadline)
        self._stop_runs()
```

New:

```python
        self._stop_tasks(counts)
        self._end_sessions(counts, per_session_timeout, deadline)
        self._stop_runs()
```

`_end_sessions` and the two methods below it. New:

```python
    def _end_sessions(
        self, counts: StopCounts, per_session_timeout: float, deadline: float
    ) -> None:
        for manifest in list(self.catalog.list_all()):
            if manifest.status in (SessionStatus.ENDED, SessionStatus.INTERRUPTED):
                counts.skipped_ended += 1
                continue
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                counts.deferred += 1
                print(f"[shutdown] deferred {manifest.session_id}: the sweep's deadline passed")
                continue
            self._end_session(counts, manifest.session_id, min(per_session_timeout, remaining))

    def _end_session(self, counts: StopCounts, session_id: str, wait: float) -> None:
        try:
            self.ending.interrupt_then_end(session_id, END_SOURCE, wait, lock_timeout_seconds=wait)
            counts.ended += 1
        except SessionBusyError:
            counts.busy += 1
            print(f"[shutdown] busy {session_id}: a turn held its lock past {wait:.0f}s")
        except FreshSessionRequiresUserMessageError:
            self._mark_ended(counts, session_id)
        except Exception as error:  # noqa: BLE001 — the sessions after it are ended all the same
            traceback.print_exception(error)
            counts.failed += 1

    def _mark_ended(self, counts: StopCounts, session_id: str) -> None:
        try:
            self.catalog.update(session_id, status=SessionStatus.ENDED)
            counts.skipped_fresh += 1
        except Exception:  # noqa: BLE001 — the session is counted as failed
            counts.failed += 1
```

2. **`backend/applications/one_shot_runs.py`**. Old:

```python
from topologies.session.session_management import state_folders
```

New:

```python
from topologies.session.session_management import state_folders
from topologies.session.session_management.session_catalog.catalog import SessionCatalog
```

In `OneShotRuns.__init__`. Old:

```python
        catalog: Callable[[], Any],
```

New:

```python
        catalog: Callable[[], SessionCatalog],
```

3. **`tests/orchestration/stopping/test_program_stop.py`**. The four tests that made a stop without sessions make it with an empty store. Old:

```python
def test_only_the_first_caller_begins_the_stop() -> None:
    stop = ProgramStop(Language(), BackgroundWork(), NoRuns())  # type: ignore[arg-type]
```

New:

```python
def test_only_the_first_caller_begins_the_stop(tmp_path: Path) -> None:
    stop, _, _, _ = _stop(tmp_path, {}, {})
```

Old:

```python
def test_a_turn_is_refused_only_once_the_stop_has_begun() -> None:
    stop = ProgramStop(Language(), BackgroundWork(), NoRuns())  # type: ignore[arg-type]
```

New:

```python
def test_a_turn_is_refused_only_once_the_stop_has_begun(tmp_path: Path) -> None:
    stop, _, _, _ = _stop(tmp_path, {}, {})
```

Old:

```python
def test_two_stops_do_not_share_a_claim() -> None:
    first = ProgramStop(Language(), BackgroundWork(), NoRuns())  # type: ignore[arg-type]
    second = ProgramStop(Language(), BackgroundWork(), NoRuns())  # type: ignore[arg-type]
```

New:

```python
def test_two_stops_do_not_share_a_claim(tmp_path: Path) -> None:
    first, _, _, _ = _stop(tmp_path / "first", {}, {})
    second, _, _, _ = _stop(tmp_path / "second", {}, {})
```

Old:

```python
def test_the_sweep_with_no_sessions_stops_the_language_children_and_counts_nothing() -> None:
    language = Language()
    stop = ProgramStop(language, BackgroundWork(), NoRuns())  # type: ignore[arg-type]
```

New:

```python
def test_the_sweep_with_no_sessions_stops_the_language_children_and_counts_nothing(
    tmp_path: Path,
) -> None:
    stop, _, language, _ = _stop(tmp_path, {}, {})
```

4. `uv run --project . ruff format backend/application_services backend/applications tests/orchestration/stopping`

### Content assertions

- `sh -c '! grep -nE "None = None|is not None" backend/application_services/shutdown.py'`
- `grep -q "catalog: Callable\[\[\], SessionCatalog\]," backend/applications/one_shot_runs.py`

### Command exit codes

- `uv run --project . ruff check backend tests/orchestration/stopping` returns 0
- `uv run --project . ruff format --check backend tests/orchestration/stopping` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D104,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,ANN401,N801,N802,N806,E722,BLE001,S110,B904 backend/application_services backend/applications/one_shot_runs.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check backend/application_services/shutdown.py backend/applications/one_shot_runs.py` returns 0
- `uv run --project . mypy server.py backend topologies command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python scripts/check_complexity.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `sh -c 'git grep -lz "end_all_runs(" -- tests | xargs -0 uv run --project . python -m pytest tests/orchestration/applications tests/orchestration/stopping tests/orchestration/tools/test_run_topology.py tests/test_pair_coding_composite_225c.py tests/test_server_sigterm_109.py tests/test_quit_stops_runs.py tests/orchestration/test_modules_import_alone.py -q -p no:cacheprovider'` returns 0

## observation contract

`test_server_sigterm_109.py` and `test_quit_stops_runs.py` quit a real server and read the lines it prints. `test_pair_coding_composite_225c.py` starts a composite through the route.

## rules

- 15: a stop has all it needs once it is made.
- 16: no field is typed for a state that cannot be.
- 14: the two methods that end a session take what differs from call to call, and not the catalog and the ending the stop holds.

## done criteria

No line of the stop asks whether there are sessions.

## notes

613 handed the catalog and the ending from method to method, because only `end_all_runs` had asked whether they were there. They are read from the stop now.

`_stop` is the helper of the test that makes a stop with a store. With no sessions named, its store is empty, and the seven counts are 0, as they were without one.

607 noted that a composite started before the installation was refused with the builder's error. There is no such time since 618. The type is the one the builder in `pair_coding.py` takes.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two modules and the test of one, one concept.
