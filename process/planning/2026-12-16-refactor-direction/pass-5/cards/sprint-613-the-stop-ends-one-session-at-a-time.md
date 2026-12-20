---
id: 613
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 613 — the stop ends one session at a time

*Committed in substrate-ui.*

## scope

In `backend/application_services/shutdown.py` the seven counts of the sweep are a `StopCounts`, where they were a dict, and ending one session is a method of its own. Each broad `except` says why it is there.

## prerequisites

- 603 (the face of the folder)
- 425, 429 (the names of the errors)

## context_files

- `../standards/python-form.md`, rules 14, 16 and 19
- `../sdd-kit-3/AGENTS.md`
- `backend/application_services/shutdown.py`, `__init__.py`
- `backend/process.py`, which prints the counts
- `tests/orchestration/stopping/test_program_stop.py`, and the tests the command names

## signal contract

### Emits

- none — behavior-preserving. `SERVER_STOPPED` keeps its three sums.

### Consumes

- the files under `context_files`

### Invariants

- The order stays: the language children, the background tasks, each session in the order of the catalog, then the held runs and the application runs.
- Each session adds to one count. The lines `[shutdown] …` and the line `shutdown: …` keep their words.
- One deadline holds for all the sessions, and a session waits for the less of its own limit and what is left.

## artifact contract

### Files created

- none

### Files modified

- `backend/application_services/shutdown.py`, `backend/application_services/__init__.py`
- `backend/process.py`, the function that prints the counts
- by the command: the tests that call `end_all_runs` and read its counts
- `tests/orchestration/stopping/test_program_stop.py`, one assertion by hand
- `vulture_whitelist.py`, one line
- `WORKING_AGREEMENT.md`, one row

### Edits

1. **`backend/application_services/shutdown.py`**. Above `class RunsToStop`. Old:

```python
END_SOURCE = "daemon_shutdown"
```

New:

```python
END_SOURCE = "daemon_shutdown"


class StopCounts:
    def __init__(self) -> None:
        self.ended = 0
        self.skipped_fresh = 0
        self.skipped_ended = 0
        self.failed = 0
        self.busy = 0
        self.deferred = 0
        self.background_stopped = 0
```

`end_all_runs` and everything below it. New:

```python
    def end_all_runs(
        self,
        per_session_timeout: float = PER_SESSION_TIMEOUT_S,
        deadline_s: float = SHUTDOWN_SWEEP_DEADLINE_S,
    ) -> StopCounts:
        counts = StopCounts()
        deadline = time.monotonic() + deadline_s
        self._language_views.stop()
        if self._background_work.runs_in_flight() or self._one_shot_runs.in_flight():
            deadline -= 2 * RUNS_STOP_WAIT_S
        if self.catalog is not None and self.ending is not None:
            self._stop_tasks(counts)
            self._end_sessions(self.catalog, self.ending, counts, per_session_timeout, deadline)
        self._stop_runs()
        return counts

    def _stop_tasks(self, counts: StopCounts) -> None:
        try:
            counts.background_stopped = self._background_work.stop_all_tasks("the app quit")
        except Exception as error:  # noqa: BLE001 — the sessions are ended all the same
            traceback.print_exception(error)

    def _stop_runs(self) -> None:
        for stop_every_run in (
            self._background_work.stop_every_run,
            self._one_shot_runs.stop_every_run,
        ):
            try:
                stop_every_run(RUNS_STOP_WAIT_S)
            except Exception as error:  # noqa: BLE001 — the other runs are stopped all the same
                traceback.print_exception(error)

    def _end_sessions(
        self,
        catalog: SessionCatalog,
        ending: SessionEnding,
        counts: StopCounts,
        per_session_timeout: float,
        deadline: float,
    ) -> None:
        for manifest in list(catalog.list_all()):
            if manifest.status in (SessionStatus.ENDED, SessionStatus.INTERRUPTED):
                counts.skipped_ended += 1
                continue
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                counts.deferred += 1
                print(f"[shutdown] deferred {manifest.session_id}: the sweep's deadline passed")
                continue
            wait = min(per_session_timeout, remaining)
            self._end_session(catalog, ending, counts, manifest.session_id, wait)

    def _end_session(
        self,
        catalog: SessionCatalog,
        ending: SessionEnding,
        counts: StopCounts,
        session_id: str,
        wait: float,
    ) -> None:
        try:
            ending.interrupt_then_end(session_id, END_SOURCE, wait, lock_timeout_seconds=wait)
            counts.ended += 1
        except SessionBusyError:
            counts.busy += 1
            print(f"[shutdown] busy {session_id}: a turn held its lock past {wait:.0f}s")
        except FreshSessionRequiresUserMessageError:
            self._mark_ended(catalog, counts, session_id)
        except Exception as error:  # noqa: BLE001 — the sessions after it are ended all the same
            traceback.print_exception(error)
            counts.failed += 1

    def _mark_ended(self, catalog: SessionCatalog, counts: StopCounts, session_id: str) -> None:
        try:
            catalog.update(session_id, status=SessionStatus.ENDED)
            counts.skipped_fresh += 1
        except Exception:  # noqa: BLE001 — the session is counted as failed
            counts.failed += 1
```

2. **`backend/application_services/__init__.py`**. Old:

```python
from backend.application_services.shutdown import ProgramStop

__all__ = ["ProgramOwners", "ProgramStop"]
```

New:

```python
from backend.application_services.shutdown import ProgramStop, StopCounts

__all__ = ["ProgramOwners", "ProgramStop", "StopCounts"]
```

3. **`backend/process.py`**, in `_shutdown_sequence`. Old:

```python
    outcome = app.program_stop.end_all_runs(per_session_timeout=10.0)
    _say(
        f"shutdown: ended={outcome['ended']} "
        f"skipped_fresh={outcome['skipped_fresh']} "
        f"skipped_ended={outcome['skipped_ended']} "
        f"failed={outcome['failed']} busy={outcome['busy']} deferred={outcome['deferred']}"
    )
    TRACE.emit(
        Signal.SERVER_STOPPED,
        {
            "ended": outcome["ended"],
            "skipped": outcome["skipped_fresh"] + outcome["skipped_ended"],
            "failed": outcome["failed"] + outcome["busy"] + outcome["deferred"],
        },
    )
```

New:

```python
    counts = app.program_stop.end_all_runs(per_session_timeout=10.0)
    _say(
        f"shutdown: ended={counts.ended} "
        f"skipped_fresh={counts.skipped_fresh} "
        f"skipped_ended={counts.skipped_ended} "
        f"failed={counts.failed} busy={counts.busy} deferred={counts.deferred}"
    )
    TRACE.emit(
        Signal.SERVER_STOPPED,
        {
            "ended": counts.ended,
            "skipped": counts.skipped_fresh + counts.skipped_ended,
            "failed": counts.failed + counts.busy + counts.deferred,
        },
    )
```

4. The tests that read a count:

```
git grep -lz 'end_all_runs(' -- tests |
  xargs -0 perl -pi -e 's/\b(outcome|result)\["(ended|skipped_fresh|skipped_ended|failed|busy|deferred|background_stopped)"\]/$1.$2/g; s/^(\s*assert )(outcome|result) == \{/$1vars($2) == {/'
```

**`tests/orchestration/stopping/test_program_stop.py`**. Old:

```python
    assert stop.end_all_runs() == dict.fromkeys(
```

New:

```python
    assert vars(stop.end_all_runs()) == dict.fromkeys(
```

5. **`WORKING_AGREEMENT.md`**, the row of `ProgramStop`. Old:

```
(`end_all_runs(per_session_timeout, deadline_s)`, its seven counts)
```

New:

```
(`end_all_runs(per_session_timeout, deadline_s)`, its seven counts, `StopCounts`)
```

6. **`vulture_whitelist.py`**. Old:

```python
_.line_index_scans
```

New:

```python
_.line_index_scans

_.background_stopped
```

7. `uv run --project . ruff format backend/application_services backend/process.py`, and `git diff HEAD --name-only -z --diff-filter=AMR -- 'tests/*.py' | xargs -0 uv run --project . ruff format`

### Content assertions

- `sh -c '! git grep -nE "(outcome|result)\[\"(ended|skipped_fresh|skipped_ended|busy|deferred|background_stopped)\"\]" -- "*.py" ":(exclude)_deprecated" ":(exclude)runs" ":(exclude)process"'`
- `sh -c '! grep -nE "noqa: BLE001$" backend/application_services/shutdown.py'`

### Command exit codes

- `uv run --project . ruff check backend tests vulture_whitelist.py` returns 0
- `uv run --project . ruff format --check backend tests vulture_whitelist.py` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select N999,D100,D104,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,ANN401,N801,N802,N806,E722,BLE001,S110,B904 backend/application_services` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check backend/application_services/shutdown.py` returns 0
- `uv run --project . mypy server.py backend topologies command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `sh -c 'git grep -lz "end_all_runs(" -- tests | xargs -0 uv run --project . python -m pytest tests/test_server_sigterm_109.py tests/test_quit_stops_runs.py tests/orchestration/test_modules_import_alone.py -q -p no:cacheprovider'` returns 0

## observation contract

`test_server_sigterm_109.py` and `test_quit_stops_runs.py` quit a real server and read the lines it prints.

## rules

- 14: one method ends one session, and one walks them.
- 16: the seven counts are a class with seven fields.
- 19: an error that is passed over says why, and is printed or counted.

## done criteria

Each outcome of a session is one branch of `_end_session`.

## notes

The deadline is worked out once as a time, and not again for each session from the start and a length.

The tasks are stopped, as today, only when the sessions are installed.

The tests of the stop read `vars(…)` of the counts, so a count more or less fails them, as it did with the dict.

`process.py` prints six of the counts, as today. `background_stopped` is read by tests alone, which the dead-code check does not scan, so it has a line in `vulture_whitelist.py`, as `line_index_scans` has.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One module, with the readers of its counts, one concept.
