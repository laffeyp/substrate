---
id: 994
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 994 — a test of the server asks it from outside

*Committed in substrate-ui.*

## scope

Seven tests read or replaced a private member of the server or of a helper: the limit of a body, the limit the system gives a process, the folders a fault is named from, the check of a request's host, the step between a run's folder and its start, and the process of the helper `QuitDaemon`. Each sees the same from outside. `QuitDaemon` gets three methods for what its caller did to its process.

## prerequisites

- 602, 604, 607, 609, 611, 614, 615, 617, 618, 619 (change the modules and the tests; 619 is the last to change `one_shot_runs.py`)
- 941, 944, 946 (the places of the files)
- 961, 965, 971, 972 (change the files)
- 986 (changes `quit_daemon.py`)

## context_files

- `../standards/python-form.md`, rule 21
- `../sdd-kit-3/AGENTS.md`
- `backend/exchange.py`, `_refuse_foreign_host` and `_host_ok`; `backend/trace.py`, `fault_where`; `backend/process.py`, `raise_open_file_limit`; `backend/applications/one_shot_runs.py`, `_admit`
- `tests/support/quit_daemon.py`, `tests/support/serving.py`
- `tests/backend/test_daemon_open_file_limit.py`, `test_handler_dispatch.py`, `test_second_daemon_refused.py`, `test_server_faults.py`, `test_server_security_boundary.py`
- `tests/backend/runs/test_runs_clear_during_start.py`, `tests/backend/workspace/test_no_size_limit.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Every test keeps its cases and what it asks, as the notes say for each. No file outside `tests/` changes.

## artifact contract

### Files created

- none

### Files modified

- the nine files of `tests/` under `context_files`

### Edits

1. **`tests/support/serving.py`**. Below its imports, new:

```python
BODY_LIMIT_BYTES = 4 * 1024 * 1024
```

**`tests/backend/test_server_security_boundary.py`** and **`tests/backend/workspace/test_no_size_limit.py`**. In both `exchange._MAX_BODY_BYTES` becomes `BODY_LIMIT_BYTES`, which each imports from `support.serving`:

```
perl -pi -e 's/\bexchange\._MAX_BODY_BYTES\b/BODY_LIMIT_BYTES/g; s/^(from support\.serving import )(?=.*\bcall_raw\b)/$1BODY_LIMIT_BYTES, /' tests/backend/test_server_security_boundary.py tests/backend/workspace/test_no_size_limit.py
```

2. **`tests/backend/test_daemon_open_file_limit.py`**, in `test_the_raise_is_a_function_of_the_limits_it_finds`. Old:

```python
    per_proc = daemon_process._kern_maxfilesperproc()
    if per_proc is not None:
        ceilings.append(per_proc)
```

New:

```python
    per_process = re.search(r"kern\.maxfilesperproc (\d+)", line)
    if per_process is not None:
        ceilings.append(int(per_process.group(1)))
```

3. **`tests/backend/test_handler_dispatch.py`**, the function `_dispatch`, whole. New:

```python
def _dispatch(
    monkeypatch: pytest.MonkeyPatch, command: str, target: str
) -> list[tuple[str, tuple[Any, ...]]]:
    calls: list[tuple[str, tuple[Any, ...]]] = []

    def recorder(name: str) -> Callable[..., None]:
        def record(_handler: object, *given: object) -> None:
            calls.append((name, given))

        return record

    for name in ROUTE_NAMES:
        monkeypatch.setattr(handler_module, name, recorder(name))
    for name in METHOD_NAMES:
        monkeypatch.setattr(Handler, name, recorder(name))
    monkeypatch.setattr(handler_module, "spec_to_wire", lambda spec: f"wire:{spec}")
    applications = SimpleNamespace(specs=lambda: {"x": "spec-x"})
    monkeypatch.setattr(Handler, "app", SimpleNamespace(applications=applications))
    handler = Handler.__new__(Handler)
    handler.path = target
    handler.command = command
    handler.server = SimpleNamespace(server_address=("127.0.0.1", 8799))
    handler.headers = {"Host": "127.0.0.1:8799"}
    getattr(handler, f"do_{command}")()
    return calls
```

With its imports, new:

```python
from collections.abc import Callable
```

4. **`tests/support/quit_daemon.py`**. In the class `QuitDaemon`, above `quit`, new:

```python
    def pause(self) -> None:
        self._running_process().send_signal(signal.SIGSTOP)

    def resume(self) -> None:
        self._running_process().send_signal(signal.SIGCONT)

    def wait_for_exit(self, timeout: float) -> int:
        return self._running_process().wait(timeout=timeout)

    def _running_process(self) -> subprocess.Popen[str]:
        assert self._process is not None
        return self._process

```

The method `quit`, whole. New:

```python
    def quit(self) -> QuitOutcome:
        process = self._running_process()
        started = time.monotonic()
        process.send_signal(signal.SIGTERM)
        try:
            code: int | None = process.wait(timeout=90)
        except subprocess.TimeoutExpired:
            code = None
        return QuitOutcome(code, time.monotonic() - started)
```

**`tests/backend/test_second_daemon_refused.py`**. In `resume_once_waited_for`. Old:

```python
        assert owner._process is not None
        owner._process.send_signal(signal.SIGCONT)
```

New:

```python
        owner.resume()
```

In `test_a_daemon_started_after_a_crash_waits_for_the_last_one_to_stop`. Old:

```python
        assert owner._process is not None
        owner._process.send_signal(signal.SIGSTOP)
```

New:

```python
        owner.pause()
```

Old:

```python
            assert owner._process.wait(timeout=10) == 0
```

New:

```python
            assert owner.wait_for_exit(timeout=10) == 0
```

5. **`tests/backend/test_server_faults.py`**. Directly below its imports, new:

```python
PROGRAM = Path(trace.__file__).resolve().parents[1]
```

These four tests go, each whole: `test_fault_where_names_a_function_in_a_file_under_daemon`, `test_the_folders_whose_frames_count_are_the_daemon_and_orchestration_packages`, `test_fault_where_names_a_function_in_a_file_under_orchestration`, `test_fault_where_names_the_deepest_function_between_the_route_and_the_fault`. In the place of the first, new:

```python
@pytest.mark.parametrize("folder", ["backend", "backend/applications", "topologies"])
def test_fault_where_names_a_function_in_a_file_of_the_program(folder: str) -> None:
    fault = _raise_from(str(PROGRAM / folder / "probe.py"))
    assert fault_where(fault) == "probe_function"


def test_fault_where_names_the_deepest_function_between_the_route_and_the_fault() -> None:
    namespace: dict[str, Any] = {}
    for filename, source in (
        ("topologies/deep.py", "def deep_function():\n    raise ValueError('probe')\n"),
        ("backend/route_probe.py", "def route_function():\n    deep_function()\n"),
    ):
        exec(compile(source, str(PROGRAM / filename), "exec"), namespace)
    with pytest.raises(ValueError, match="probe") as raised:
        namespace["route_function"]()
    assert fault_where(raised.value) == "deep_function"
```

In the class `Planted`, the head of `run`. New:

```python
        async def run(self, *_arguments: object, **_keywords: object) -> NoReturn:
```

and `from typing import Any` becomes `from typing import Any, NoReturn`.

6. **`tests/backend/runs/test_runs_clear_during_start.py`**, everything below its description. New:

```python
from __future__ import annotations

import threading
from pathlib import Path

import pytest
import server
from support.serving import call, serving

from backend.applications.one_shot_runs import StartedRun
from topologies.session.session_management import state_folders

INPUTS = {
    "task": "double 3",
    "drafter_model": "deterministic",
    "verify_model": "deterministic",
    "n": 1,
    "max_rounds": 1,
}


@pytest.mark.timeout(60)
def test_a_clear_keeps_the_record_of_a_run_held_between_its_folder_and_its_start(
    app: server.App, monkeypatch: pytest.MonkeyPatch
) -> None:
    app.applications.load()
    reached, release = threading.Event(), threading.Event()
    make_folder = Path.mkdir

    def make_and_hold(folder: Path, *given: object, **settings: object) -> None:
        make_folder(folder, *given, **settings)
        if folder.name.startswith("s_topo_"):
            reached.set()
            release.wait(30)

    earlier = set(state_folders.runs_dir().glob("s_topo_*.record"))
    monkeypatch.setattr(Path, "mkdir", make_and_hold)
    started: list[StartedRun] = []
    starter = threading.Thread(
        target=lambda: started.append(
            app.one_shot_runs.start("best_of_n_verified", INPUTS, await_completion=True)
        )
    )
    starter.start()
    try:
        assert reached.wait(20)
        records = sorted(set(state_folders.runs_dir().glob("s_topo_*.record")) - earlier)
        assert len(records) == 1
        with serving(app) as base:
            call("POST", base + "/api/runs/clear", None)
        assert records[0].exists()
    finally:
        release.set()
        starter.join(30)
    assert started and started[0].status == "finalised"
```

7. The imports left over and the format:

```
FILES="tests/support/serving.py tests/support/quit_daemon.py tests/backend/test_daemon_open_file_limit.py tests/backend/test_handler_dispatch.py tests/backend/test_second_daemon_refused.py tests/backend/test_server_faults.py tests/backend/test_server_security_boundary.py tests/backend/runs/test_runs_clear_during_start.py tests/backend/workspace/test_no_size_limit.py"
uv run --project . ruff check --select F401 --fix --quiet $(echo $FILES)
uv run --project . ruff format $(echo $FILES)
```

### Content assertions

- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select SLF001,ANN401,F401,F811,F821 tests/support tests/backend/test_daemon_open_file_limit.py tests/backend/test_handler_dispatch.py tests/backend/test_second_daemon_refused.py tests/backend/test_server_faults.py tests/backend/test_server_security_boundary.py tests/backend/runs/test_runs_clear_during_start.py tests/backend/workspace/test_no_size_limit.py` returns 0
- `sh -c '! git grep -nE "_MAX_BODY_BYTES|_kern_maxfilesperproc|_refuse_foreign_host|_forget_finished|_(BACKEND|TOPOLOGIES|DAEMON|LAUNCH)_DIR" -- tests'`
- `test -z "$(git diff HEAD --name-only -- . ':(exclude)tests')"`

### Command exit codes

- `uv run --project . ruff check tests` returns 0
- `uv run --project . ruff format --check tests` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check` returns 0
- `uv run --project . python scripts/checks/check_names.py` returns 0
- `uv run --project . python scripts/checks/check_private_imports.py` returns 0
- `uv run --project . python -m pytest tests/backend/test_daemon_open_file_limit.py tests/backend/test_handler_dispatch.py tests/backend/test_second_daemon_refused.py tests/backend/test_server_faults.py tests/backend/test_server_security_boundary.py tests/backend/runs/test_runs_clear_during_start.py tests/backend/workspace/test_no_size_limit.py tests/backend/application_services/test_quit_stops_runs.py tests/harness/test_observation_tool.py -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior of the app.

## rules

- 15: the helper's process is its own, and its callers ask the helper.
- 21: what the server refuses, says or keeps is asked of the server.

## done criteria

No test at the top of `tests/backend/` reads a private member of the app or of a helper.

## notes

What each asked, and how it asks now:

| It read or replaced | Now |
| --- | --- |
| `_MAX_BODY_BYTES` | the 4 MiB a caller meets. `test_file_routes_search.py` asks that a refusal names that number, so a server with another limit fails there and here |
| `_kern_maxfilesperproc()` | the number the line of the server names, which is the one it used |
| `_refuse_foreign_host`, replaced | the request has the host of its server, so the real check lets it pass |
| `QuitDaemon._process` | `pause`, `resume`, `wait_for_exit` |
| `_BACKEND_DIR`, `_TOPOLOGIES_DIR`, replaced and compared | faults raised by code that bears a path in the program's real folders. The case `backend/applications` asks what the comparison with `one_shot_runs.__file__` asked (card 602) |
| `OneShotRuns._forget_finished`, replaced | `Path.mkdir` holds the start as soon as the folder of the record stands. That is the same moment: `_forget_finished` is the next line of `_admit` |

**Two tests of the faults went by name** and one with three cases stands for them and for the test of the folders. Each checked that a file in one folder of the program is named, with the folder replaced or read. The test of the deepest function keeps its name and has no replaced folder.

`METHOD_NAMES` of the dispatch names `_static`. It is replaced by its name to record the call, as the routes are: the static files are the handler's answer to a path no route takes. `SLF001` does not see it, and nothing public stands in its place, because `test_read_api.py` asks the served page itself.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One kind of change, the private members of the server: one concept.
