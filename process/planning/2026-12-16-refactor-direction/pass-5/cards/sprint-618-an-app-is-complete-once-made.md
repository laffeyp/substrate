---
id: 618
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 618 — an app is complete once it is made

*Committed in substrate-ui.*

## scope

`App` and `ProgramOwners` take the folder of the sessions, the length of a turn queue and whether the store is scanned, and make the sessions in `__init__`. `install_registry` goes. The sessions, the opening, and the catalog and the ending of the stop are never `None`.

## prerequisites

- 565 (changes `sessions.py`)
- 603, 604, 607, 613, 616 (change the modules of this card)
- 617 (leaves eight callers among the tests)

## context_files

- `../standards/python-form.md`, rules 12, 14, 15 and 16
- `../sdd-kit-3/AGENTS.md`
- `backend/application_services/owners.py`, `backend/application_services/shutdown.py`, `backend/app_state.py`, `backend/applications/one_shot_runs.py`, `server.py`
- `topologies/session/session_management/sessions.py`, as card 565 leaves it
- `backend/trace.py`, `fault_where`
- the tests and the two TypeScript files under "Files modified"

## signal contract

### Emits

- none — behavior-preserving. `SERVER_UNCAUGHT` keeps its payload for a server whose folder of sessions is a file: `where` is `__init__`, the constructor of `Sessions`, today and after.

### Consumes

- the files under `context_files`

### Invariants

- The three settings keep their names and their defaults: `base` is `None`, which is the folder under the state root; `turn_queue_cap` is 4; `auto_boot` is true.
- The server still scans its store in the background and loads the applications after the app is made.
- The order of the work is that of the two steps: the owners, the sessions with their folder and their scan, the end cleanups.
- A server whose folder of sessions is a file dies before it binds, with `FileExistsError`, and its trace holds that one record.
- Every answer of a running server stays.

## artifact contract

### Files created

- none

### Files modified

- `backend/application_services/owners.py`, `backend/application_services/shutdown.py`, `backend/app_state.py`, `backend/applications/one_shot_runs.py`, `server.py`
- `tests/conftest.py`, `tests/_quit_lock_holder.py`, `tests/orchestration/command_line/served_daemon.py`, `tests/orchestration/session/test_session_owners.py`, `tests/orchestration/stopping/test_program_stop.py`, `tests/test_old_tilde_workspace_159.py`, `tests/test_quit_queued_turn_699.py`, `tests/test_reread_language_characterization.py`, `tests/test_reread_tables_characterization.py`, `tests/test_server_composition_111.py`, `tests/test_server_session_queue_cap.py`, `tests/test_session_registry_boot_scan_preserves_ended.py`
- by a command, one comment of `tests/test_continue_from_494.py`, `tests/test_damage_inside_a_record.py`, `tests/test_file_written_route.py`
- `electron/main/__tests__/invariants_server_pairing.spec.ts`, one value; `harness/shakeout/fault_signals.ts`, one comment
- `WORKING_AGREEMENT.md`, three rows

### Edits

1. **`backend/application_services/owners.py`**. This import goes:

```python
from topologies.session.session_management.session_creation.from_manifest import SessionOpening
```

The class `ProgramOwners`, whole. New:

```python
class ProgramOwners:
    def __init__(
        self,
        base: Path | None = None,
        *,
        turn_queue_cap: int = 4,
        auto_boot: bool = True,
        child_environment: Callable[[], dict[str, str]],
        on_model_probe_failed: Callable[[str, BaseException], None],
        on_run_faulted: Callable[[str, BaseException, str], None],
        on_run_started: StartReport,
        on_run_finished: Callable[[str, str, str, int], None],
        on_session_created: Callable[[SessionManifest], None],
        refuse_while_stopping: Callable[[], None],
    ) -> None:
        self.applications = ApplicationCatalog()
        self.records = RecordCatalog()
        self.language_views = LanguageViews(LanguageChildren(child_environment))
        self.cli_versions = CliVersions()
        self.ollama_probe = OllamaProbe(on_unreachable=on_model_probe_failed)
        self.responders = Responders(self.cli_versions, self.ollama_probe, sessions_base)
        self.background_work = BackgroundWork(refuse_while_stopping)
        self.one_shot_runs = OneShotRuns(
            applications=self.applications.specs,
            responders=self.responders,
            catalog=self._session_catalog,
            on_fault=on_run_faulted,
            on_started=on_run_started,
            on_finished=on_run_finished,
            refuse_while_stopping=refuse_while_stopping,
        )
        self.sessions = Sessions(
            base=base,
            program=self,
            turn_queue_cap=turn_queue_cap,
            auto_boot=auto_boot,
            on_session_created=on_session_created,
            refuse_while_stopping=refuse_while_stopping,
        )
        self.program_stop = ProgramStop(
            self.language_views,
            self.background_work,
            self.one_shot_runs,
            self.sessions.catalog,
            self.sessions.ending,
        )
        self.background_work.register_end_cleanups(self.sessions.end_callbacks)
        opening = self.sessions.opening
        assert opening is not None  # noqa: S101 — sessions given a program have an opening
        self.opening = opening

    def _session_catalog(self) -> SessionCatalog:
        return self.sessions.catalog
```

2. **`backend/application_services/shutdown.py`**. In `ProgramStop.__init__`. Old:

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

3. **`backend/applications/one_shot_runs.py`**. Old:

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

4. **`backend/app_state.py`**. Old:

```python
import threading
from typing import Any
```

New:

```python
import threading
from pathlib import Path
from typing import Any
```

Old:

```python
    def __init__(self) -> None:
        super().__init__(
            child_environment=own_interpreter_env,
```

New:

```python
    def __init__(
        self, base: Path | None = None, *, turn_queue_cap: int = 4, auto_boot: bool = True
    ) -> None:
        super().__init__(
            base,
            turn_queue_cap=turn_queue_cap,
            auto_boot=auto_boot,
            child_environment=own_interpreter_env,
```

5. **`server.py`**, in `main`. Old:

```python
    app = App()
    sessions = app.install_registry(
        turn_queue_cap=int(load_daemon_config()["turn_queue_cap"]), auto_boot=False
    )
    app.applications.load()
```

New:

```python
    app = App(turn_queue_cap=int(load_daemon_config()["turn_queue_cap"]), auto_boot=False)
    app.applications.load()
```

Old:

```python
        target=_run_boot_scan, args=(sessions.catalog,), daemon=True, name="boot_scan"
```

New:

```python
        target=_run_boot_scan, args=(app.sessions.catalog,), daemon=True, name="boot_scan"
```

6. **`tests/conftest.py`**, the fixture `app`. Old:

```python
    app = server.App()
    app.install_registry(tmp_path / "sessions")
    return app
```

New:

```python
    return server.App(tmp_path / "sessions")
```

The fixture `busy`. Old:

```python
    app = server.App()
    app.install_registry(base=root / "sessions")
```

New:

```python
    app = server.App(root / "sessions")
```

7. **`tests/_quit_lock_holder.py`**. Old:

```python
installed = app_state.App.install_registry


def capturing_install(self: Any, *arguments: Any, **keywords: Any) -> Any:
    captured["app"] = self
    return installed(self, *arguments, **keywords)


app_state.App.install_registry = capturing_install  # type: ignore[method-assign]
```

New:

```python
make_app = app_state.App.__init__


def make_and_capture(self: Any, *arguments: Any, **keywords: Any) -> None:
    make_app(self, *arguments, **keywords)
    captured["app"] = self


app_state.App.__init__ = make_and_capture  # type: ignore[method-assign]
```

8. **`tests/orchestration/command_line/served_daemon.py`**. Old:

```python
    app = server.App()
    app.install_registry(sessions_folder)
```

New:

```python
    app = server.App(sessions_folder)
```

9. **`tests/test_old_tilde_workspace_159.py`**. Old:

```python
    app = server.App()
    app.install_registry(tmp_path / "sessions")
```

New:

```python
    app = server.App(tmp_path / "sessions")
```

10. **`tests/test_server_composition_111.py`**, in `test_two_apps_share_no_state`. Old:

```python
    one, two = server.App(), server.App()
    one.install_registry(tmp_path / "one")
    two.install_registry(tmp_path / "two")
```

New:

```python
    one, two = server.App(tmp_path / "one"), server.App(tmp_path / "two")
```

11. **`tests/test_server_session_queue_cap.py`**, the fixture `app`. Old:

```python
    app = server.App()
    app.install_registry(tmp_path / "sessions", turn_queue_cap=3)
    return app
```

New:

```python
    return server.App(tmp_path / "sessions", turn_queue_cap=3)
```

12. **`tests/test_session_registry_boot_scan_preserves_ended.py`**, in both tests. Old:

```python
    reg = server.App().install_registry(base=tmp_path)
```

New:

```python
    reg = server.App(tmp_path).sessions
```

13. **`tests/orchestration/session/test_session_owners.py`**. From the head of the first test to the line on `stop.catalog`. Old:

```python
def test_installation_shares_every_owner_and_registers_the_daemon_callbacks(
    tmp_path: Path,
) -> None:
    app = App()
    stop = app.program_stop
    background = app.background_work
    runs = app.one_shot_runs
    responders = app.responders
    cache = responders.context_cache
    assert app.sessions is None
    sessions = app.install_registry(tmp_path / "custom", turn_queue_cap=7, auto_boot=False)
    assert sessions is app.sessions
    assert sessions.base == tmp_path / "custom"
    assert sessions.turn_queue.turn_queue_cap() == 7
    assert app.program_stop is stop
    assert stop.catalog is sessions.catalog is runs._catalog()
```

New:

```python
def test_an_app_shares_every_owner_and_registers_the_daemon_callbacks(tmp_path: Path) -> None:
    app = App(tmp_path / "custom", turn_queue_cap=7, auto_boot=False)
    stop = app.program_stop
    background = app.background_work
    runs = app.one_shot_runs
    responders = app.responders
    cache = responders.context_cache
    sessions = app.sessions
    assert sessions.base == tmp_path / "custom"
    assert sessions.turn_queue.turn_queue_cap() == 7
    assert stop.catalog is sessions.catalog is runs._catalog()
```

Old:

```python
    assert opening is not None and opening is sessions.opening
```

New:

```python
    assert opening is sessions.opening
```

In the second test. Old:

```python
    manual = App().install_registry(base, auto_boot=False)
```

New:

```python
    manual = App(base, auto_boot=False).sessions
```

Old:

```python
    automatic = App().install_registry(base)
```

New:

```python
    automatic = App(base).sessions
```

14. **`tests/orchestration/stopping/test_program_stop.py`**. The four tests that made a stop without sessions make it with an empty store. Old:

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

15. **`tests/test_reread_language_characterization.py`**, its last test, whole. New:

```python
def test_language_of_an_unknown_session_is_refused(app: server.App) -> None:
    mark = trace_mark()
    with serving(app) as base:
        status, body = call("GET", f"{base}/api/session/s_nope/language")
        assert (status, body) == (404, {"error": "unknown session_id 's_nope'"})
    assert traced_refusals(mark) == [(ApiRefusedArea.LANGUAGE, 404)]
```

16. **`tests/test_reread_tables_characterization.py`**, at the end of `test_tasks_of_a_session_with_none_and_of_one_the_daemon_does_not_know`, these lines go:

```python
    with serving(server.App()) as base:
        status, body = call("GET", f"{base}/api/session/s_nope/tasks")
        assert (status, body) == (404, {"error": "unknown session 's_nope'"})
```

17. **`tests/test_quit_queued_turn_699.py`**, this line goes:

```python
    assert app.sessions is not None
```

The comments that let mypy pass over sessions that may be `None`, where nothing else on the line may be:

```
perl -pi -e 's/  # type: ignore\[union-attr\]$// if /app\.sessions\.catalog\./ && !/\.get\((?:[^()]|\((?:[^()]|\([^()]*\))*\))*\)\.\w/' tests/test_continue_from_494.py tests/test_damage_inside_a_record.py tests/test_file_written_route.py tests/test_reread_tables_characterization.py
```

18. **`electron/main/__tests__/invariants_server_pairing.spec.ts`**. Old:

```ts
        where: "install_registry",
```

New:

```ts
        where: "__init__",
```

19. **`harness/shakeout/fault_signals.ts`**. Old:

```ts
// Launch 3: <home>/sessions is a file, so the server dies at startup (install_registry,
//   FileExistsError): server.jsonl's only record is SERVER_UNCAUGHT, and main's SERVER_EXITED is
```

New:

```ts
// Launch 3: <home>/sessions is a file, so the server dies at startup (the app is being made,
//   FileExistsError): server.jsonl's only record is SERVER_UNCAUGHT, and main's SERVER_EXITED is
```

20. **`WORKING_AGREEMENT.md`**. The row of the trace's writer. Old:

```
`App.install_registry` gives it to `Sessions`
```

New:

```
`ProgramOwners` gives it to `Sessions`
```

The row of `backend/app_state.py`, four places. Old:

```
temporarily inheriting the orchestration `ProgramOwners` builder until O-36; every
```

New:

```
`App(base=None, *, turn_queue_cap=4, auto_boot=True)`, on its base `ProgramOwners` and complete once made; every
```

Old:

```
installed by `install_registry`)
```

New:

```
made with the app)
```

Old:

```
(the `SessionOpening` that `install_registry` hands the sessions as their topology factory)
```

New:

```
(the `SessionOpening` the sessions take as their topology factory)
```

Old:

```
`ProgramOwners` owns that composition and transitional installation; App retains
```

New:

```
`ProgramOwners` owns that composition; App retains
```

The row of `ProgramOwners`. Old:

```
Transitional `install_registry` builds Sessions and its opening, installs the stop's catalog/ending references and registers both end cleanups. App temporarily inherits it until O-36 removes the two-step installation.
```

New:

```
Its constructor builds Sessions with its opening, gives the stop their catalog and ending, and registers both end cleanups. `App` is its one subclass.
```

21. The format:

```
uv run --project . ruff format server.py backend tests
npx prettier --write electron/main/__tests__/invariants_server_pairing.spec.ts harness/shakeout/fault_signals.ts
```

### Content assertions

- The old name is gone from the code, the tests and the agreement:

```
sh -c '! git grep -n "install_registry" -- server.py backend topologies command_line tests electron harness scripts WORKING_AGREEMENT.md'
```

- `sh -c '! grep -nE "None = None|is not None and" backend/application_services/shutdown.py'`
- An app has everything once it is made, and its defaults are the old ones:

```
SUBSTRATE_HOME="$(mktemp -d)" uv run --project . python -c '
import inspect
from backend.app_state import App
from backend.application_services import ProgramOwners
from topologies.session.session_management.state_folders import sessions_base
app = App()
assert app.sessions.base == sessions_base()
assert app.sessions.turn_queue.turn_queue_cap() == 4
assert app.opening is app.sessions.opening and app.opening is not None
assert app.program_stop.catalog is app.sessions.catalog
assert app.program_stop.ending is app.sessions.ending
for owner in (App, ProgramOwners):
    given = inspect.signature(owner).parameters
    assert [given[name].default for name in ("base", "turn_queue_cap", "auto_boot")] == [None, 4, True]
'
```

- A server whose folder of sessions is a file dies before it binds, and says so once:

```
uv run --project . python -c '
import json, os, subprocess, sys, tempfile
from pathlib import Path
home = Path(tempfile.mkdtemp())
(home / "sessions").write_text("not a folder")
(home / "traces").mkdir()
given = {"SUBSTRATE_HOME": str(home), "SUBSTRATE_TRACE_DIR": str(home / "traces"), "SUBSTRATE_BOOT_ID": "dead"}
died = subprocess.run([sys.executable, "server.py", "--port", "0"], env={**os.environ, **given}, capture_output=True, text=True, timeout=60)
assert died.returncode == 1 and "substrate-ui port=" not in died.stdout, died.stdout
[record] = [json.loads(line) for line in (home / "traces" / "server.jsonl").read_text().splitlines()]
assert record["name"] == "SERVER_UNCAUGHT"
assert record["payload"] == {"thread": "MainThread", "error_type": "FileExistsError", "where": "__init__"}, record
'
```

### Command exit codes

- `uv run --project . ruff check server.py backend tests` returns 0
- `uv run --project . ruff format --check server.py backend tests` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select D100,D104,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,N801,N802,N806,E722,BLE001,S110,B904 server.py backend/app_state.py backend/application_services backend/applications/one_shot_runs.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check server.py backend/app_state.py backend/application_services/owners.py backend/application_services/shutdown.py backend/applications/one_shot_runs.py` returns 0
- `uv run --project . mypy server.py backend topologies command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python scripts/check_complexity.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python scripts/check_private_imports.py` returns 0
- `uv run --project . python scripts/check_server_refs.py` returns 0
- `npm run typecheck` returns 0
- `npx eslint electron/main/__tests__/invariants_server_pairing.spec.ts harness/shakeout/fault_signals.ts` returns 0
- `npx tsx --test electron/main/__tests__/invariants_server_pairing.spec.ts` returns 0
- `sh -c 'git grep -lzP "\bapp: (server\.)?App\b|\bdaemon: |\bbusy: |served_daemon" -- "tests/test_*.py" "tests/**/test_*.py" | xargs -0 uv run --project . python -m pytest tests/test_server_sigterm_109.py tests/test_server_orphan_reaper_515.py tests/test_second_daemon_refused.py tests/test_server_long_state_path_106.py tests/test_quit_stops_runs.py tests/test_old_tilde_workspace_159.py tests/test_session_registry_boot_scan_preserves_ended.py tests/orchestration/session/test_session_owners.py tests/orchestration/stopping tests/orchestration/command_line tests/orchestration/applications tests/orchestration/test_modules_import_alone.py -q -p no:cacheprovider'` returns 0
- `sh -c 'git grep -lz "_quit_daemon" -- "tests/test_*.py" | xargs -0 uv run --project . python -m pytest -q -p no:cacheprovider'` returns 0

## observation contract

The content assertion above starts a real server on a store it cannot open and reads its trace. `harness/shakeout/fault_signals.ts` asks the same of the whole app, with the gates at the close of the pass. `test_server_sigterm_109.py`, `test_quit_stops_runs.py` and the tests that use `_quit_daemon.py` start the server, open sessions and quit it.

## rules

- 15: every attribute of an app is set in its constructor, and no method is called first.
- 16: no field is typed for a state that cannot be.
- 12: the stop takes its catalog and its ending where it is made, as it could already.

## done criteria

`App(…)` gives an app that can be served. No method of it installs a part of it.

## notes

**What went with the second step.** Two tests served an app between the steps:

- `test_reread_language_characterization.py` pinned the answer 503, "session registry not initialized (boot ordering)". `server.py` made both steps before it opened a listener, so a running server never gave that answer. The half of the test that asked for it goes, and its name with it. The half on an unknown session stays.
- `test_reread_tables_characterization.py` pinned 404 for the tasks of an unknown session on such an app. The same request is made and the same answer pinned a few lines above, on an app with sessions.

`test_session_owners.py` read `app.sessions is None` before the installation. That line goes; every other stays.

**The routes.** Their branches for `sessions is None` can no longer be taken. They stand in `backend/sessions/` and `backend/workspace/`, and mypy passes over them. The cards of that part take them out.

**The sessions and their program.** `Sessions` is given the program while the program is being made. It reads five of its fields, `responders`, `ollama_probe`, `background_work`, `applications` and `one_shot_runs`, and all stand before it. `_refuse_while_stopping` reads `program_stop`, and it is called only when work is asked for. The one-shot runs are made before the sessions and need their catalog only when a composite starts, so they still take a function that gives it.

`Sessions` can be made without a program, as many tests make it, and has no opening then. So its `opening` may be `None`, and the constructor says once, with an `assert`, that this one is not.

**The queue's length** is read from the configuration just before the app is made, and not between its two steps. Nothing it reads is made by the app.

**The warning of a scan that fails** still names the caller of `Sessions`, which is `owners.py`, as before.

**Two fixed texts.** `invariants_server_pairing.spec.ts` gives the checker a sample of the record a dead server writes. The server has written `__init__` there since `Sessions` has had a module of its own, so the sample says so now. `web/vocabulary/signals/proposals.json` tells of a run of 2026-11-08 and stays.

Card 607 noted that a composite started before the installation was refused with the builder's error. There is no such time now.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One constructor and its callers, one concept.
