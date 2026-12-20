---
id: 993
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 993 — a stop is tested with the sessions it is given

*Committed in substrate-ui.*

## scope

Three tests of the quit put a topology of their own in the dispatcher's private field, and one read the stop's private runs. Two of the three need no topology of their own, because the app opens a deterministic session itself. The third gives a `ProgramStop` sessions made with its own driver, and the fourth keeps the runs it hands in.

## prerequisites

- 425, 429, 447, 448, 453, 613, 617, 618, 619, 691, 692 (change the four tests; 619 changes `test_program_stop.py` and gives the stop its sessions)
- 947 (their places)
- 961, 965, 966, 971, 972 (change them again)
- 986 (the types of `registry_build.py`)

## context_files

- `../standards/python-form.md`, rules 12, 14 and 21
- `../sdd-kit-3/AGENTS.md`
- `tests/backend/application_services/test_quit_clocks.py`, `test_quit_queued_turn.py`, `test_shutdown_interrupts_running_turn.py`, `test_program_stop.py`
- `tests/support/registry_build.py`, `tests/support/serving.py`
- `backend/application_services/shutdown.py`, as card 619 leaves it

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Every test keeps its name, its limit of time and its assertions.
- The limits asked of the sweep are those of today: one second and ten, zero, two and ten, ten.

## artifact contract

### Files created

- none

### Files modified

- the four tests under `context_files`

### Edits

1. **`tests/backend/application_services/test_quit_clocks.py`**, everything below its description. New:

```python
from __future__ import annotations

import re
import time
from pathlib import Path

import pytest
import server

from backend import process
from backend.application_services import shutdown as stopping
from topologies.session.events import UserMessage
from topologies.session.session_management.session_catalog.manifest import SessionStatus

MAIN_TS = Path(__file__).resolve().parents[3] / "src" / "main" / "backend_process.ts"


def test_the_server_ends_itself_before_electron_kills_it() -> None:
    match = re.search(r"const KILL_GRACE_MS = ([\d_]+);", MAIN_TS.read_text(encoding="utf-8"))
    assert match is not None
    kill_grace_s = int(match.group(1).replace("_", "")) / 1000
    assert stopping.SHUTDOWN_SWEEP_DEADLINE_S < process.SHUTDOWN_HARD_DEADLINE_S < kill_grace_s


def _create_session(app: server.App, session_id: str, tmp_path: Path) -> None:
    app.sessions.catalog.create(
        session_id=session_id,
        name=None,
        driver="deterministic",
        workspace=str(tmp_path / f"ws_{session_id}"),
        workspace_shape="flat",
        bundle=None,
        seed="",
        make_repository=False,
    )


def _run_a_turn(app: server.App, session_id: str) -> None:
    message = UserMessage(text="hello", turn_index=0, assembled_prompt="hello", slash_source="user")
    app.sessions.dispatcher.turn_sync(session_id, message)


@pytest.mark.timeout(20)
def test_a_session_whose_lock_is_held_does_not_hold_the_sweep(
    app: server.App, tmp_path: Path
) -> None:
    stuck, free = "s_00000000000000a5", "s_00000000000000a6"
    for session_id in (stuck, free):
        _create_session(app, session_id, tmp_path)
        _run_a_turn(app, session_id)

    with app.sessions.turn_queue.lock_for(stuck):
        started = time.monotonic()
        outcome = app.program_stop.end_all_runs(per_session_timeout=1.0, deadline_s=10.0)
        elapsed = time.monotonic() - started

    assert outcome.busy == 1 and outcome.ended == 1
    assert elapsed < 8.0
    manifest = app.sessions.catalog.get(free)
    assert manifest is not None and manifest.status == SessionStatus.ENDED


def test_the_sweep_defers_what_it_cannot_reach_by_its_deadline(
    app: server.App, tmp_path: Path
) -> None:
    for session_id in ("s_00000000000000b5", "s_00000000000000b6"):
        _create_session(app, session_id, tmp_path)

    outcome = app.program_stop.end_all_runs(per_session_timeout=1.0, deadline_s=0.0)

    assert outcome.deferred == 2 and outcome.ended == 0
```

2. **`tests/backend/application_services/test_quit_queued_turn.py`**, everything below its description. New:

```python
from __future__ import annotations

import threading
import time
from pathlib import Path
from typing import Any

import pytest
import server
from substrate import read_record
from support.serving import call, serving

from topologies.session.events import UserMessage
from topologies.session.exceptions import StoppingError
from topologies.session.session_management.session_catalog.manifest import (
    SessionManifest,
    SessionStatus,
)

SESSION_ID = "s_00000000000000c7"


def _open_session(app: server.App, tmp_path: Path) -> None:
    app.sessions.catalog.create(
        session_id=SESSION_ID,
        name=None,
        driver="deterministic",
        workspace=str(tmp_path / "ws"),
        workspace_shape="flat",
        bundle=None,
        seed="",
        make_repository=False,
    )
    message = UserMessage(text="hello", turn_index=0, assembled_prompt="hello", slash_source="user")
    app.sessions.dispatcher.turn_sync(SESSION_ID, message)


@pytest.mark.timeout(30)
def test_a_queued_turn_taking_the_lock_after_the_shutdown_began_does_not_start(
    app: server.App, tmp_path: Path
) -> None:
    _open_session(app, tmp_path)
    built: list[int] = []
    refused: list[StoppingError] = []

    def build(_manifest: SessionManifest, _record_root: Path) -> UserMessage:
        built.append(1)
        return UserMessage(
            text="and then this", turn_index=1, assembled_prompt="", slash_source="daemon"
        )

    def queued_post() -> None:
        try:
            app.sessions.dispatcher.turn_sync(SESSION_ID, resume_event_builder=build)
        except StoppingError as error:
            refused.append(error)

    waiting = threading.Thread(target=queued_post)
    with app.sessions.turn_queue.lock_for(SESSION_ID):
        waiting.start()
        app.program_stop.begin_stopping()
    waiting.join(timeout=10)

    assert not waiting.is_alive()
    assert built == []
    assert len(refused) == 1
    outcome = app.program_stop.end_all_runs(per_session_timeout=2.0, deadline_s=10.0)
    assert outcome.busy == 0 and outcome.ended == 1
    manifest = app.sessions.catalog.get(SESSION_ID)
    assert manifest is not None and manifest.status == SessionStatus.ENDED


def test_a_turn_before_the_shutdown_is_not_refused(app: server.App) -> None:
    app.program_stop.refuse_while_stopping()


@pytest.mark.timeout(30)
def test_a_post_queued_behind_the_lock_is_refused_once_the_stop_has_begun(
    app: server.App, monkeypatch: pytest.MonkeyPatch
) -> None:
    turn_queue = app.sessions.turn_queue
    enqueue = turn_queue.try_enqueue_turn
    queued = threading.Event()

    def enqueue_and_say_so(session_id: str) -> tuple[bool, int]:
        queued.set()
        return enqueue(session_id)

    with serving(app) as base:
        _status, made = call("POST", base + "/api/session", {"driver": "deterministic"})
        session_id = made["session_id"]
        turn = f"{base}/api/session/{session_id}/turn"
        assert call("POST", turn, {"text": "hello"})[0] == 200
        monkeypatch.setattr(turn_queue, "try_enqueue_turn", enqueue_and_say_so)
        answer: list[tuple[int, Any]] = []
        post = threading.Thread(
            target=lambda: answer.append(call("POST", turn, {"text": "and then this"}))
        )
        with turn_queue.lock_for(session_id):
            post.start()
            assert queued.wait(10)
            time.sleep(0.3)
            assert app.program_stop.begin_stopping()
        post.join(10)

    assert answer == [(503, {"error": "the daemon is shutting down"})]
    record_root = Path(app.sessions.catalog.get(session_id).record_root)
    kinds = [event["kind"] for event in read_record(record_root)]
    assert kinds.count("UserMessage") == 1
```

3. **`tests/backend/application_services/test_shutdown_interrupts_running_turn.py`**, everything below its description. New:

```python
from __future__ import annotations

import asyncio
import threading
import time
from pathlib import Path

import server
from substrate import PRODUCER_CANCELLED, read_record
from substrate_language_models.deterministic_responder import DeterministicResponder
from substrate_language_models.model_call import ModelRequest, ModelResponse
from support.registry_build import build_registry, run_turn
from support.serving import record_tail_seq, wait_model_started

from backend.application_services.shutdown import ProgramStop
from topologies.session.session_management.session_catalog.manifest import SessionStatus

SESSION_ID = "s_0123456789abcdef"


class SlowSecondReply(DeterministicResponder):
    def __init__(self) -> None:
        super().__init__(seed=0)
        self._calls = 0

    async def respond(self, request: ModelRequest) -> ModelResponse:
        self._calls += 1
        if self._calls == 2:
            await asyncio.sleep(30)
        return await super().respond(request)


def test_shutdown_interrupts_a_running_turn_then_ends_the_session(
    app: server.App, tmp_path: Path
) -> None:
    sessions = build_registry(tmp_path / "held", SlowSecondReply())
    stop = ProgramStop(
        app.language_views,
        app.background_work,
        app.one_shot_runs,
        sessions.catalog,
        sessions.ending,
    )
    manifest = sessions.catalog.create(
        session_id=SESSION_ID,
        name=None,
        driver="deterministic",
        workspace=str(tmp_path / "ws"),
        workspace_shape="flat",
        bundle=None,
        seed="",
    )
    record_root = Path(manifest.record_root)
    run_turn(sessions, SESSION_ID, "first")
    tail = record_tail_seq(record_root)
    second = threading.Thread(target=run_turn, args=(sessions, SESSION_ID, "second"), daemon=True)
    second.start()
    wait_model_started(record_root, after_seq=tail)
    assert sessions.catalog.get(SESSION_ID).status == SessionStatus.RUNNING

    started = time.monotonic()
    outcome = stop.end_all_runs(per_session_timeout=10.0)
    elapsed = time.monotonic() - started
    second.join(5)

    assert elapsed < 10, f"shutdown waited {elapsed:.1f} s behind a running turn"
    assert outcome.ended == 1, vars(outcome)
    kinds = [event["kind"] for event in read_record(record_root)]
    assert PRODUCER_CANCELLED in kinds, "the running turn was interrupted, on the record"
    assert "SessionEnded" in kinds
    assert sessions.catalog.get(SESSION_ID).status == SessionStatus.ENDED
```

4. **`tests/backend/application_services/test_program_stop.py`**. With its imports, new:

```python
from topologies.session.session_management.session_catalog.catalog import SessionCatalog
```

The class `NoRuns`, its constructor, whole. New:

```python
    def __init__(self, *, flying: bool = False, ending: Ending | None = None) -> None:
        self.flying = flying
        self.ending = ending
        self.limits: list[float] = []
        self.sessions_ended_before: list[int] = []
```

The function `_stop`, whole, with one before it. New:

```python
def _catalog(tmp_path: Path, statuses: dict[str, SessionStatus]) -> SessionCatalog:
    catalog = make_registry(base=tmp_path / "sessions").catalog
    for session_id, status in statuses.items():
        catalog.create(
            session_id=session_id,
            name=None,
            driver="deterministic",
            workspace=str(tmp_path / session_id),
            workspace_shape="flat",
            bundle=None,
            seed="",
            make_repository=False,
        )
        catalog.update(session_id, status=status)
    return catalog


def _stop(
    tmp_path: Path,
    outcomes: dict[str, BaseException | None],
    statuses: dict[str, SessionStatus],
    *,
    flying: bool = False,
) -> tuple[ProgramStop, Ending, Language, SessionCatalog]:
    catalog = _catalog(tmp_path, statuses)
    ending, language = Ending(outcomes), Language()
    runs = NoRuns(flying=flying, ending=ending)
    stop = ProgramStop(language, BackgroundWork(), runs, catalog, ending)  # type: ignore[arg-type]
    return stop, ending, language, catalog
```

The test `test_the_runs_are_stopped_after_every_session_has_been_asked_to_end`, whole. New:

```python
def test_the_runs_are_stopped_after_every_session_has_been_asked_to_end(tmp_path: Path) -> None:
    parked = ("s_00000000000fb03", "s_00000000000fb04")
    catalog = _catalog(tmp_path, dict.fromkeys(parked, SessionStatus.PARKED))
    ending = Ending({})
    runs = NoRuns(flying=True, ending=ending)
    stop = ProgramStop(Language(), BackgroundWork(), runs, catalog, ending)  # type: ignore[arg-type]

    stop.end_all_runs(per_session_timeout=1.0, deadline_s=100.0)

    assert runs.limits == [RUNS_STOP_WAIT_S]
    assert runs.sessions_ended_before == [2]
```

5. The imports left over, the baseline, the format:

```
uv run --project . ruff check --select F401 --fix --quiet tests/backend/application_services
perl -ni -e 'print unless m{"substrate-ui/tests/backend/application_services/test_(quit_clocks|quit_queued_turn|shutdown_interrupts_running_turn)\.py"}' scripts/checks/baselines/names.json
uv run --project . ruff format tests/backend/application_services
```

### Content assertions

- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select SLF001,ANN401,BLE001,FBT001,F401,F811,F821 tests/backend/application_services/test_quit_clocks.py tests/backend/application_services/test_quit_queued_turn.py tests/backend/application_services/test_shutdown_interrupts_running_turn.py tests/backend/application_services/test_program_stop.py` returns 0
- `sh -c '! git grep -n "_session_topology_factory" -- tests/backend'`

### Command exit codes

- `uv run --project . ruff check tests` returns 0
- `uv run --project . ruff format --check tests` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check` returns 0
- `uv run --project . python scripts/checks/check_names.py` returns 0
- `uv run --project . python -m pytest tests/backend/application_services/test_quit_clocks.py tests/backend/application_services/test_quit_queued_turn.py tests/backend/application_services/test_shutdown_interrupts_running_turn.py tests/backend/application_services/test_program_stop.py -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior of the app.

## rules

- 12: `build_registry` and `run_turn` of `tests/support/` open sessions on a driver the test gives.
- 14: `_stop` made the sessions and the stop. Each has its function.
- 21: the app's own topology stands where the test replaced it, and `ProgramStop` is given its sessions by its constructor.

## done criteria

No test of the stop reads or writes a private member.

## notes

The topology the two tests put in had a limit of four steps to a turn and no tools. The app's own session has its tools and a higher limit. The deterministic driver asks for no tool, so the turn is one step in both.

The sweep that defers two sessions starts no turn, so its factory was never called.

The queued turn caught every exception and then asked that the one it had was `StoppingError`. It catches that one. Another error leaves `refused` empty, and the test fails there.

The lock of a session is held by a `with`, so it is let go when the test fails.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] The same change in four tests of one part: one concept.
