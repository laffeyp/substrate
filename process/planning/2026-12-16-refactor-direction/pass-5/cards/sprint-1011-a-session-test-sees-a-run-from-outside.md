---
id: 1011
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 1011 — a session test sees a run from outside

*Committed in substrate-ui.*

## scope

Five tests of the session, and the cleanup of a sixth file, no longer read or replace a private member of the app or of substrate. Each sees the same behavior from outside: what a program was given, where it ran, what a run table answers. One test of the syllable table keeps its private read, because nothing outside shows what it checks, and its line says so.

## prerequisites

- 425, 504, 604, 607 (change the code these tests call, and the tests)
- 941–957 (the places of the files)
- 961, 965, 966, 971 (change the imports, the fixtures and the types of the files)
- 986–1010 (run before this card)

## context_files

- `../standards/python-form.md`, rule 21
- `../sdd-kit-3/AGENTS.md`
- `tests/topologies/session/model_drivers/conftest.py`, `test_harness_driver_profiles.py`, `test_harness_driver_streams.py`
- `tests/topologies/session/build_and_review_runs/test_app_cli_folder.py`, `test_run_table_ownership.py`, `test_runs_in_their_windows.py`
- `tests/topologies/session/language_analysis/text_measurement/test_language_measures.py`
- `tests/topologies/session/prompt_assembly/guidance_bundles/test_shipped_bundles.py`
- `topologies/session/build_and_review_runs/run_table.py`, `start` and `stop_every_run`
- `backend/applications/one_shot_runs.py`, `_admit`
- `../substrate/src/substrate_language_models/command_line/responder.py`, `arespond`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- pytest collects the same tests, by name and by case.
- Every assertion stays, or is made of what the same behavior shows outside, as the table under "notes" says.
- No code outside `tests/` changes.

## artifact contract

### Files created

- none

### Files modified

- the eight test files under `context_files`

### Edits

Run from the root of the repository. The names of the tests, before anything changes:

```
uv run --project . python -m pytest tests/topologies/session --collect-only -q -p no:cacheprovider | sed -n 's/^tests[^:]*\.py:://p' | sort > "${TMPDIR:-/tmp}/tests-before-1011.txt"
test -s "${TMPDIR:-/tmp}/tests-before-1011.txt"
```

1. **`tests/topologies/session/model_drivers/conftest.py`**. With its imports, new, each line it has already left out:

```python
import asyncio
import json
import os
import shlex
import sys
from collections.abc import Callable
from pathlib import Path

import pytest

from substrate_language_models.model_call import ModelRequest
```

Below the imports, new:

```python
ECHO_PROGRAM = """
import json, sys
text = json.dumps([sys.argv[1:], sys.stdin.read()])
print(json.dumps({"type": "result", "result": text, "usage": {}}))
print(json.dumps({"type": "item.completed", "item": {"type": "agent_message", "text": text}}))
"""
```

At its end, new. It gives the arguments and the input that the driver's program was given:

```python


@pytest.fixture
def sent_to_program(
    responders: Responders, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> Callable[[str, str], tuple[list[str], str]]:
    folder = tmp_path / "programs"
    folder.mkdir()
    monkeypatch.setenv("PATH", str(folder), prepend=os.pathsep)

    def send(driver: str, prompt: str) -> tuple[list[str], str]:
        command = shlex.join([sys.executable, "-c", ECHO_PROGRAM])
        program = folder / driver
        program.write_text(f'#!/bin/sh\nexec {command} "$@"\n', encoding="utf-8")
        program.chmod(0o755)
        responder = responders.responder(driver, workspace=str(tmp_path))
        reply = asyncio.run(responder.respond(ModelRequest(prompt=prompt)))
        arguments, stdin_text = json.loads(reply.text)
        return arguments, stdin_text

    return send
```

2. **`test_harness_driver_profiles.py`**, in `test_the_daemon_builds_claude_with_the_profile`. Old:

```python
def test_the_daemon_builds_claude_with_the_profile(responders: Responders) -> None:
```

New:

```python
def test_the_daemon_builds_claude_with_the_profile(
    responders: Responders, sent_to_program: Callable[[str, str], tuple[list[str], str]]
) -> None:
```

Old:

```python
    argv, stdin_text = responder._call("P", "")
    assert argv[-2:] == ["--system-prompt", ""] and stdin_text == "P"
```

New:

```python
    arguments, stdin_text = sent_to_program("claude", "P")
    assert arguments[-2:] == ["--system-prompt", ""] and stdin_text == "P"
```

With its imports, new:

```python
from collections.abc import Callable
```

3. **`test_harness_driver_streams.py`**, in `test_the_resolver_builds_a_streaming_responder`. Old:

```python
def test_the_resolver_builds_a_streaming_responder(responders: Responders) -> None:
```

New:

```python
def test_the_resolver_builds_a_streaming_responder(
    responders: Responders, sent_to_program: Callable[[str, str], tuple[list[str], str]]
) -> None:
```

Old:

```python
    argv, stdin_text = responder._call("P", "")
    assert argv[-1] == "--json" and stdin_text == "P"
```

New:

```python
    arguments, stdin_text = sent_to_program("codex", "P")
    assert arguments[-1] == "--json" and stdin_text == "P"
```

With its imports, the same new line as in step 2.

4. **`test_app_cli_folder.py`**. `_PWD` and the fixture `built`, whole, give way to this. New:

```python
WRITES_ITS_FOLDER = """
import json, os, sys
with open(sys.argv[1], "a", encoding="utf-8") as folders:
    folders.write(os.getcwd() + "\\n")
print(json.dumps({"type": "result", "result": os.getcwd(), "usage": {}}))
"""


@pytest.fixture
def ran_in(
    app: server.App, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> Callable[[], set[Path]]:
    folders = tmp_path / "folders.txt"
    folders.touch()
    command = [sys.executable, "-c", WRITES_ITS_FOLDER, str(folders)]
    monkeypatch.setattr(app.cli_versions, "command", lambda name, version=None: list(command))
    return lambda: {Path(line) for line in folders.read_text(encoding="utf-8").splitlines()}
```

In the heads of its three tests, the argument `built: list[tuple[str, Any]]` becomes `ran_in: Callable[[], set[Path]]`.

In `test_each_reviewer_runs_in_its_own_worktree`. Old:

```python
    assert {Path(r._cwd).resolve() for _, r in built} >= {
        (sb / "wt" / rid).resolve() for rid in run_ids
    }
```

New:

```python
    assert ran_in() >= {(sb / "wt" / rid).resolve() for rid in run_ids}
```

In `test_a_build_runs_in_its_own_worktree_on_its_own_branch`. Old:

```python
    assert wt in {Path(r._cwd).resolve() for _, r in built}
```

New:

```python
    assert wt in ran_in()
```

In `test_best_of_n_roles_run_in_a_run_folder_removed_after`. Old:

```python
    folders = {Path(r._cwd) for _, r in built}
    assert len(folders) == 1, folders
    (folder,) = folders
```

New:

```python
    folders = ran_in()
    assert len(folders) == 1, folders
    (folder,) = folders
```

With its imports, `from collections.abc import Callable`, new. `from typing import Any` goes if ruff finds it unused.

5. **`test_run_table_ownership.py`**, in the fixture `_cleanup`. Old:

```python
        runs = _TABLES.pop()
        for parent in list(runs._runs):
            runs.stop_runs_of(parent)
```

New:

```python
        _TABLES.pop().stop_every_run(2.0)
```

6. **`test_runs_in_their_windows.py`**. The function `held_in_the_check`, whole. New:

```python
def waiting_check() -> tuple[Callable[[], None], threading.Event, threading.Event]:
    reached, release = threading.Event(), threading.Event()

    def check() -> None:
        reached.set()
        release.wait(30)

    return check, reached, release


def held_in_the_check() -> tuple[Callable[[], None], threading.Event, threading.Event]:
    wait, reached, release = waiting_check()

    def check() -> None:
        wait()
        raise StoppingError

    return check, reached, release
```

`test_a_held_run_that_gets_its_loop_after_the_stop_began_is_stopped`, whole. New:

```python
@pytest.mark.timeout(30)
def test_a_held_run_that_gets_its_loop_after_the_stop_began_is_stopped(tmp_path: Path) -> None:
    check, reached, release = waiting_check()
    table = RunTable(check)
    record = tmp_path / "record"
    sessions = [RunSession("s_r_late", "worker", str(record))]
    starter = threading.Thread(
        target=lambda: table.start(
            PARENT, "r_late", "build", sessions, sleeping_topology(), record
        )
    )
    starter.start()
    try:
        assert reached.wait(10)
        assert table.in_flight()
        threading.Timer(1.2, release.set).start()
        table.stop_every_run(2.0)
        starter.join(10)
        assert not table.in_flight()
    finally:
        release.set()
        starter.join(10)
        table.stop_every_run(2.0)
```

`test_an_application_run_that_gets_its_loop_after_the_stop_began_is_stopped`, whole. New:

```python
@pytest.mark.timeout(30)
def test_an_application_run_that_gets_its_loop_after_the_stop_began_is_stopped(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    check, reached, release = waiting_check()
    runs = one_shot_runs(tmp_path, monkeypatch, check)
    starter = threading.Thread(
        target=lambda: runs.start("best_of_n_verified", INPUTS, await_completion=False)
    )
    starter.start()
    try:
        assert reached.wait(10)
        assert runs.in_flight()
        threading.Timer(0.5, release.set).start()
        runs.stop_every_run(2.0)
        assert not runs.in_flight()
    finally:
        release.set()
        starter.join(10)
        runs.stop_every_run(2.0)
```

The function `until` goes: nothing else calls it. `time` goes with it if ruff finds it unused.

7. **`test_language_measures.py`**, in `test_syllable_table_equals_cmudict`. Old:

```python
    table = m._cmu()
```

New:

```python
    table = m._cmu()  # noqa: SLF001 — syllables() hides a word the table lacks by a guess
```

8. **`test_shipped_bundles.py`**, in `test_first_shipped_bundle_wins`. Old:

```python
    monkeypatch.setattr(bundles, "_default_bundles_root", lambda: tmp_path / "user")
```

New:

```python
    monkeypatch.setenv("SUBSTRATE_HOME", str(tmp_path / "home"))
```

9. `git diff --name-only -z -- tests | xargs -0 uv run --project . ruff format`

### Content assertions

- No private member is read in the session's tests but the one that says why:

```
uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select SLF001,F401,F811,F821 tests/topologies/session
```

- `sh -c '! git grep -nE "\"(_run_on_thread|_execute|_default_bundles_root)\"" -- tests/topologies/session'`
- The same tests and cases are collected:

```
bash -c 'uv run --project . python -m pytest tests/topologies/session --collect-only -q -p no:cacheprovider | sed -n "s/^tests[^:]*\.py:://p" | sort | diff "${TMPDIR:-/tmp}/tests-before-1011.txt" -'
```

### Command exit codes

- `uv run --project . ruff check tests` returns 0
- `uv run --project . ruff format --check tests` returns 0
- `uv run --project . mypy server.py backend topologies command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check` returns 0
- `uv run --project . python scripts/checks/check_names.py` returns 0
- `uv run --project . python scripts/checks/check_private_imports.py` returns 0
- `uv run --project . python -m pytest tests/topologies/session/model_drivers/test_harness_driver_profiles.py tests/topologies/session/model_drivers/test_harness_driver_streams.py tests/topologies/session/build_and_review_runs/test_app_cli_folder.py tests/topologies/session/build_and_review_runs/test_run_table_ownership.py tests/topologies/session/build_and_review_runs/test_runs_in_their_windows.py tests/topologies/session/language_analysis/text_measurement/test_language_measures.py tests/topologies/session/prompt_assembly/guidance_bundles/test_shipped_bundles.py -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior of the app. Each rewritten test runs the program, the run or the table that its old form looked into.

## rules

- 12: `stop_every_run` and the check `refuse_while_stopping` exist, and the run table and the application runs both take them.
- 21: a test uses what a caller would use, so the insides can change without breaking it.

## done criteria

Ruff finds no private member read in the session's tests, but for one line that gives its reason.

## notes

What each private read checked, and what shows it now:

| Test | Before | Now |
| --- | --- | --- |
| the profiles of Claude and Codex | the argument list and the input `_call` makes | the arguments and the input a stand-in program of that name reads |
| the folders of an application's roles | `_cwd` of every responder that was made | the folder each program ran in, which it writes down itself |
| the cleanup of the run tables | each caller in `_runs`, asked to stop | `stop_every_run`, over every caller, which also waits for the end |
| a run that gets its loop late | `_run_on_thread` and `_execute`, replaced by a late one | the check every start makes after it enters the run and before it gives the run a loop, held until the stop has begun |

The first two tests of `test_app_cli_folder.py` still ask only that the worktrees are among the folders, as they did.

The stand-in program starts through `/bin/sh`, because a `#!` line cannot name an interpreter whose path holds a space.

`test_shipped_bundles.py` still replaces `_SHIPPED_SESSION_BUNDLES` and `files`, by their names in text. They are the two places the app ships bundles in, and a test cannot ship a bundle of its own. Ruff names neither, so no line carries an ignore; the deck says so.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One kind of change, a private member seen from outside: one concept.
