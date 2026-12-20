---
id: 991
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 991 — one stand-in for the runtime of an application run

*Committed in substrate-ui.*

## scope

`test_one_shot_runs_report.py` had five stand-ins for substrate's `Runtime`, four ways to collect what a run reports, and three of the stand-ins kept their state on the class. One stand-in runs the coroutine the test gives it, and one object collects the reports.

## prerequisites

- 425, 581, 604, 605, 607, 619 (change what the test imports and calls)
- 947 (its place and its limit of 30 seconds by folder)
- 961, 966, 967, 971, 972 (change the file)

## context_files

- `../standards/python-form.md`, rules 12, 15, 16, 19 and 21
- `../sdd-kit-3/AGENTS.md`
- `tests/backend/applications/test_one_shot_runs_report.py`
- `backend/applications/one_shot_runs.py`, as card 619 leaves it

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The eleven tests keep their names, their cases and every assertion.
- What is replaced is what was replaced: `Runtime` of substrate, the builder of one application, and, in one test, `shutil.rmtree` and `Thread.join`.

## artifact contract

### Files created

- none

### Files modified

- `tests/backend/applications/test_one_shot_runs_report.py`

### Edits

1. The names and cases of the tests, before anything changes:

```
uv run --project . python -m pytest tests/backend/applications/test_one_shot_runs_report.py --collect-only -q -p no:cacheprovider | grep '::' | sort > "${TMPDIR:-/tmp}/tests-before-991.txt"
test -s "${TMPDIR:-/tmp}/tests-before-991.txt"
```

2. **`tests/backend/applications/test_one_shot_runs_report.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""An awaited run with a limit reports its failure to the caller or to the fault callback, never to
neither and never to both; a run's result says its own answer."""

from __future__ import annotations

import asyncio
import threading
import time
from collections.abc import AsyncIterator, Awaitable, Callable
from pathlib import Path
from types import SimpleNamespace

import pytest
from msgspec import Struct
from substrate import Event, Initial, Producer, RunStatus, Topology, View, ViewName

from backend.applications import one_shot_runs
from backend.applications.catalog import load_manifests
from backend.applications.one_shot_runs import OneShotRuns, RunReport, StartedComposite
from topologies.session.exceptions import StoppingError
from topologies.session.model_drivers.cli_versions import CliVersions
from topologies.session.model_drivers.ollama_probe import OllamaProbe
from topologies.session.model_drivers.responders import Responders

APPLICATION = "best_of_n_verified"
INPUTS = {"task": "held", "drafter_model": "deterministic", "verify_model": "deterministic"}

Run = Callable[[], Awaitable[SimpleNamespace]]


class Reports:
    def __init__(self) -> None:
        self.started: list[tuple[str, str, bool]] = []
        self.finished: list[tuple[str, str, str, int]] = []
        self.faulted: list[tuple[str, BaseException]] = []

    def on_started(self, run_id: str, application: str, *, awaited: bool) -> None:
        self.started.append((run_id, application, awaited))

    def on_finished(self, run_id: str, application: str, status: str, elapsed_ms: int) -> None:
        self.finished.append((run_id, application, status, elapsed_ms))

    def on_fault(self, run_id: str, error: BaseException, _where: str) -> None:
        self.faulted.append((run_id, error))

    def endings(self) -> list[tuple[str, str]]:
        return [(run_id, status) for run_id, _application, status, _elapsed_ms in self.finished]


def _runs(
    tmp_path: Path, reports: Reports, refuse_while_stopping: Callable[[], None] | None = None
) -> OneShotRuns:
    return OneShotRuns(
        applications=load_manifests,
        responders=Responders(CliVersions(), OllamaProbe(), lambda: tmp_path / "sessions"),
        catalog=lambda: None,
        on_fault=reports.on_fault,
        on_started=reports.on_started,
        on_finished=reports.on_finished,
        refuse_while_stopping=refuse_while_stopping,
    )


def _wait_for(reported: Callable[[], object]) -> None:
    deadline = time.monotonic() + 10
    while not reported() and time.monotonic() < deadline:
        time.sleep(0.05)


def _run_this(monkeypatch: pytest.MonkeyPatch, run: Run) -> None:
    class StandInRuntime:
        def __init__(self, record_root: Path, **_settings: object) -> None:
            self.record_root = record_root

        async def run(self, _topology: object, name: str | None = None) -> SimpleNamespace:
            return await run()

    monkeypatch.setattr(one_shot_runs, "Runtime", StandInRuntime)
    monkeypatch.setitem(
        one_shot_runs.APP_BUILDERS, APPLICATION, lambda responders, inputs, folder: None
    )


async def _finishes() -> SimpleNamespace:
    return SimpleNamespace(status=RunStatus.FINALISED)


async def _raises() -> SimpleNamespace:
    raise ValueError("the run raised")


async def _is_cancelled() -> SimpleNamespace:
    raise asyncio.CancelledError


class Held:
    def __init__(self, ending: Run) -> None:
        self.has_begun = threading.Event()
        self.may_end = threading.Event()
        self._ending = ending

    async def run(self) -> SimpleNamespace:
        self.has_begun.set()
        await asyncio.to_thread(self.may_end.wait, 10)
        return await self._ending()


def test_a_failure_after_the_caller_has_left_reaches_the_fault_callback(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    held, reports = Held(_raises), Reports()
    _run_this(monkeypatch, held.run)
    runs = _runs(tmp_path, reports)

    with pytest.raises(TimeoutError):
        runs.start(APPLICATION, INPUTS, await_completion=True, timeout_seconds=0.3)
    held.may_end.set()
    _wait_for(lambda: reports.faulted)

    assert [type(error) for _run_id, error in reports.faulted] == [ValueError]


def test_a_failure_as_the_limit_passes_reaches_the_caller_or_the_callback_once(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    held, reports = Held(_raises), Reports()
    _run_this(monkeypatch, held.run)
    runs = _runs(tmp_path, reports)
    cleaning, may_clean = threading.Event(), threading.Event()
    remove_folder = one_shot_runs.shutil.rmtree
    join = threading.Thread.join

    def held_cleanup(path: Path, *, ignore_errors: bool = False) -> None:
        cleaning.set()
        may_clean.wait(10)
        remove_folder(path, ignore_errors=ignore_errors)

    def limit_passes(thread: threading.Thread, timeout: float | None = None) -> None:
        if thread.name.startswith("Thread") and held.has_begun.wait(5):
            held.may_end.set()
            cleaning.wait(5)
            return
        join(thread, timeout)

    told_caller: list[Exception] = []
    with monkeypatch.context() as patch:
        patch.setattr(one_shot_runs.shutil, "rmtree", held_cleanup)
        patch.setattr(threading.Thread, "join", limit_passes)
        try:
            runs.start(APPLICATION, INPUTS, await_completion=True, timeout_seconds=0.3)
        except (TimeoutError, ValueError) as error:
            told_caller.append(error)
        finally:
            may_clean.set()
    failures = [error for error in told_caller if not isinstance(error, TimeoutError)]
    _wait_for(lambda: reports.faulted or failures)

    assert told_caller
    assert len(reports.faulted) + len(failures) == 1, (told_caller, reports.faulted)


def test_a_started_composite_and_a_run_report_say_their_answers() -> None:
    composite = StartedComposite("pair_coding", "s_b", "s_r", "/b", "/r")
    assert list(composite.answer().items()) == [
        ("application", "pair_coding"),
        ("builder_session_id", "s_b"),
        ("reviewer_session_id", "s_r"),
        ("builder_record", "/b"),
        ("reviewer_record", "/r"),
    ]
    report = RunReport("r_1", "finalised", Path("/rec"), 1.5, {"rounds": 1})
    assert list(report.answer("best_of_n_verified").items()) == [
        ("run_id", "r_1"),
        ("status", "finalised"),
        ("record_root", "/rec"),
        ("elapsed_seconds", 1.5),
        ("application", "best_of_n_verified"),
        ("output", {"rounds": 1}),
    ]
    assert "output" not in RunReport("r_2", "running", Path("/rec"), 0.0, None).answer("x")


@pytest.mark.parametrize("awaited", [True, False])
def test_a_run_reports_its_start_and_its_finish_once_each(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, *, awaited: bool
) -> None:
    reports = Reports()
    _run_this(monkeypatch, _finishes)

    begun = _runs(tmp_path, reports).start(APPLICATION, INPUTS, await_completion=awaited)
    _wait_for(lambda: reports.finished)

    assert reports.started == [(begun.run_id, APPLICATION, awaited)]
    [(run_id, application, status, elapsed_ms)] = reports.finished
    assert (run_id, application, status) == (begun.run_id, APPLICATION, "finalised")
    assert elapsed_ms >= 0


def test_an_awaited_run_that_raises_to_its_waiting_caller_closes_as_failed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    reports = Reports()
    _run_this(monkeypatch, _raises)

    with pytest.raises(ValueError, match="the run raised"):
        _runs(tmp_path, reports).start(APPLICATION, INPUTS, await_completion=True)

    [(run_id, _application, awaited)] = reports.started
    assert awaited is True
    assert reports.endings() == [(run_id, "failed")]
    assert reports.faulted == []


def test_a_background_run_that_raises_closes_with_the_fault_tag_alone(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    reports = Reports()
    _run_this(monkeypatch, _raises)

    begun = _runs(tmp_path, reports).start(APPLICATION, INPUTS, await_completion=False)
    _wait_for(lambda: reports.faulted)

    assert [run_id for run_id, _application, _awaited in reports.started] == [begun.run_id]
    assert [run_id for run_id, _error in reports.faulted] == [begun.run_id]
    assert reports.finished == []


def test_an_awaited_run_that_raises_after_its_caller_left_closes_with_the_fault_tag_alone(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    held, reports = Held(_raises), Reports()
    _run_this(monkeypatch, held.run)
    runs = _runs(tmp_path, reports)

    with pytest.raises(TimeoutError):
        runs.start(APPLICATION, INPUTS, await_completion=True, timeout_seconds=0.2)
    held.may_end.set()
    _wait_for(lambda: reports.faulted)

    [(started_id, _application, _awaited)] = reports.started
    assert [run_id for run_id, _error in reports.faulted] == [started_id]
    assert reports.finished == []


def test_an_awaited_run_that_ends_well_after_its_caller_left_closes_as_finished(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    held, reports = Held(_finishes), Reports()
    _run_this(monkeypatch, held.run)
    runs = _runs(tmp_path, reports)

    with pytest.raises(TimeoutError):
        runs.start(APPLICATION, INPUTS, await_completion=True, timeout_seconds=0.2)
    held.may_end.set()
    _wait_for(lambda: reports.finished)

    [(started_id, _application, _awaited)] = reports.started
    assert reports.endings() == [(started_id, "finalised")]
    assert reports.faulted == []


def test_a_run_the_stop_refuses_writes_no_start_tag(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    reports = Reports()
    _run_this(monkeypatch, _finishes)

    def refuse() -> None:
        raise StoppingError

    with pytest.raises(StoppingError):
        _runs(tmp_path, reports, refuse).start(APPLICATION, INPUTS, await_completion=False)

    assert reports.started == []


@pytest.mark.parametrize("awaited", [True, False])
def test_a_run_whose_task_is_cancelled_closes_as_incomplete_and_not_as_a_fault(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, *, awaited: bool
) -> None:
    reports = Reports()
    _run_this(monkeypatch, _is_cancelled)
    runs = _runs(tmp_path, reports)

    if awaited:
        with pytest.raises(StoppingError):
            runs.start(APPLICATION, INPUTS, await_completion=True)
    else:
        runs.start(APPLICATION, INPUTS, await_completion=False)
        _wait_for(lambda: reports.finished)

    [(started_id, _application, _awaited)] = reports.started
    assert reports.endings() == [(started_id, "incomplete")]
    assert reports.faulted == []


class Number(Struct, frozen=True):
    value: int


async def _one_number(_input: None) -> AsyncIterator[Number]:
    yield Number(1)


def _break(_state: None, _event: Event) -> None:
    raise ValueError("the view broke")


def _topology_whose_view_breaks() -> Topology:
    producer = Producer(_one_number, (Number,), deterministic=True)
    broken = View(ViewName("broken"), lambda: None, lambda state: state, on=Number, fold=_break)
    return Topology(producers=(producer,), views=(broken,), initial=(Initial(producer, None),))


def test_a_background_run_that_the_kernel_ends_as_failed_reads_as_failed_with_its_error(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    reports = Reports()
    topology = _topology_whose_view_breaks()
    monkeypatch.setitem(
        one_shot_runs.APP_BUILDERS, APPLICATION, lambda responders, inputs, folder: topology
    )
    runs = _runs(tmp_path, reports)

    begun = runs.start(APPLICATION, INPUTS, await_completion=False)
    _wait_for(lambda: reports.finished)

    assert [status for _run_id, status in reports.endings()] == ["failed"]
    report = runs.status(begun.run_id)
    assert report.status == "failed"
    assert "the view broke" in report.output["error"]
```

3. `uv run --project . ruff format tests/backend/applications/test_one_shot_runs_report.py`

### Content assertions

- The same tests and cases are collected:

```
bash -c 'uv run --project . python -m pytest tests/backend/applications/test_one_shot_runs_report.py --collect-only -q -p no:cacheprovider | grep "::" | sort | diff "${TMPDIR:-/tmp}/tests-before-991.txt" -'
```

- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select ANN401,SLF001,BLE001,S110,FBT001,PT011,F401,F811,F821 tests/backend/applications/test_one_shot_runs_report.py` returns 0
- `test "$(grep -c 'class .*Runtime' tests/backend/applications/test_one_shot_runs_report.py)" -eq 1`

### Command exit codes

- `uv run --project . ruff check tests` returns 0
- `uv run --project . ruff format --check tests` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check` returns 0
- `uv run --project . python scripts/checks/check_names.py` returns 0
- `uv run --project . python -m pytest tests/backend/applications/test_one_shot_runs_report.py -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior of the app.

## rules

- 12, 15: the events a run waits for belong to one object of one test, and no test clears the state another left.
- 19: the test of the limit catches the two errors the caller can be given.
- 21: each test reads as setup, action and result. It replaces `Runtime`, which is substrate's, and none of the app's own parts.

## done criteria

The file holds one stand-in for `Runtime`.

## notes

Where today's assertions are: `faults == [ValueError]`, `told == 1`, the starts, the finishes and the faults of each test are asserted under the same test name.

Two things are asked more closely:

- The test of the limit caught every exception and counted it as the failure. It catches `TimeoutError` and `ValueError`, and any other reaches the test. It also says that the caller was told something, which the index `reached_caller[0]` asked before.
- A wait for a report ends after ten seconds in every test. It was five in two of them.

The texts `the run failed` and `the run raised` were those of two stand-ins that did the same. One is left.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
