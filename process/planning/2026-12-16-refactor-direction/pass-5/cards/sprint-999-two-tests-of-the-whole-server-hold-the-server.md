---
id: 999
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 999 — two tests of the whole server hold the server

*Committed in substrate-ui.*

## scope

`test_server_composition.py` and `test_server_security_boundary.py` each hold tests of other parts: a session's role, the agent's route, the probe of a model, the catalog of drivers, the demo records, the diff of a worktree and the sign-in. Each test goes to the folder of its code. The fixture `base` that both files write goes, because `tests/backend/conftest.py` has both halves of it.

## prerequisites

- 455, 501, 503, 582, 609, 616, 617, 618, 626, 639, 852, 857 (change the tests or what they check)
- 945, 946, 949, 952 (the places of the files)
- 961, 965, 971, 972 (change the tests again)
- 990 (writes `own_sessions_folder`), 994 (changes `test_server_security_boundary.py`)

## context_files

- `../standards/python-form.md`, rules 10, 12 and 21
- `../sdd-kit-3/AGENTS.md`
- `tests/backend/test_server_composition.py`, `tests/backend/test_server_security_boundary.py`
- `tests/backend/sessions/test_server_session_role.py`, `tests/backend/sessions/test_server_agent_compat.py`
- `tests/backend/conftest.py`, `tests/topologies/session/model_drivers/conftest.py`, `test_ollama_probe_one_request.py` beside it
- `tests/support/git_commands.py`, `tests/support/serving.py`, `tests/support/file_routes.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- pytest collects the same tests, by name and by case. Every assertion stays.
- The tests still keep their sessions out of the folder the whole test run shares.

## artifact contract

### Files created

- `tests/backend/runs/test_worktree_diff.py`
- `tests/backend/drivers/test_sign_in_table.py`
- `tests/topologies/session/model_drivers/test_driver_catalog.py`
- `tests/scripts/test_demo_records.py`

### Files modified

- `tests/backend/test_server_composition.py`
- `tests/backend/test_server_security_boundary.py`
- `tests/backend/sessions/test_server_session_role.py`
- `tests/backend/sessions/test_server_agent_compat.py`
- `tests/topologies/session/model_drivers/test_ollama_probe_one_request.py`

### Edits

1. The names of the tests, before anything changes:

```
uv run --project . python -m pytest tests/backend tests/topologies/session/model_drivers tests/scripts --collect-only -q -p no:cacheprovider | sed -n 's/^tests[^:]*\.py:://p' | sort > "${TMPDIR:-/tmp}/tests-before-999.txt"
test -s "${TMPDIR:-/tmp}/tests-before-999.txt"
```

2. **`tests/backend/sessions/test_server_session_role.py`**. At its end, new: two tests of `test_server_composition.py` and one of `test_server_security_boundary.py`.

```python


@pytest.mark.usefixtures("own_sessions_folder")
def test_a_workspace_role_prompt_rides_the_record(
    app: server.App, base: str, tmp_path: Path
) -> None:
    workspace = tmp_path / "ws"
    prompt = workspace / ".substrate" / "prompts" / "auditor.md"
    prompt.parent.mkdir(parents=True)
    prompt.write_text("You audit ledgers.\n")
    status, created = call(
        "POST",
        base + "/api/session",
        {"driver": "deterministic", "workspace": str(workspace), "role": "auditor"},
    )
    assert status == 200, created
    session_id = created["session_id"]
    status, turn = call("POST", base + f"/api/session/{session_id}/turn", {"text": "hello"})
    assert status == 200, turn
    record_root = Path(app.sessions.catalog.get(session_id).record_root)
    fragments = [
        event["payload"]
        for event in read_record(record_root, resolve_blobs=True)
        if event["kind"] == "PromptFragment" and event["payload"]["source"] == "role"
    ]
    assert len(fragments) == 1, "the role producer never ran"
    assert fragments[0]["text"] == "You audit ledgers.\n"
    assert fragments[0]["provenance"]["resolved_from"] == str(prompt)


@pytest.mark.usefixtures("own_sessions_folder")
def test_a_role_only_in_the_server_cwd_is_refused(
    base: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    server_folder = tmp_path / "server-cwd"
    prompt = server_folder / ".substrate" / "prompts" / "cwd-only.md"
    prompt.parent.mkdir(parents=True)
    prompt.write_text("from the server cwd\n")
    monkeypatch.chdir(server_folder)
    workspace = tmp_path / "ws"
    workspace.mkdir()
    status, answer = call(
        "POST",
        base + "/api/session",
        {"driver": "deterministic", "workspace": str(workspace), "role": "cwd-only"},
    )
    assert status == 400, answer


@pytest.mark.usefixtures("own_sessions_folder")
def test_bundle_and_role_names_are_one_path_component(base: str) -> None:
    status, answer = call(
        "POST", base + "/api/session", {"driver": "deterministic", "role": "../escape"}
    )
    assert status == 400, answer
    status, created = call("POST", base + "/api/session", {"driver": "deterministic"})
    assert status == 200
    session = f"{base}/api/session/{created['session_id']}"
    status, answer = call("PATCH", session, {"bundle": "../../etc"})
    assert status == 400, answer
```

With its imports, new:

```python
from substrate import read_record
```

3. **`tests/backend/sessions/test_server_agent_compat.py`**. At its end, new, from `test_server_composition.py`:

```python


@pytest.mark.usefixtures("own_sessions_folder")
def test_the_agent_bridge_refuses_an_unknown_model(app: server.App, base: str) -> None:
    status, answer = call("POST", base + "/api/agent?model=codex-typo&task=hi")
    assert status == 400, answer
    assert "unknown model 'codex-typo'" in answer["error"]
    assert app.sessions.catalog.list_all() == []
    status, answer = call("POST", base + "/api/agent?model=deterministic&task=hi")
    assert status == 200, answer
```

4. **`tests/topologies/session/model_drivers/test_driver_catalog.py`**, new:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Checks that each family of Claude's models defaults to its current one."""

from __future__ import annotations

from topologies.session.model_drivers import cli_catalog


def test_the_claude_catalog_defaults_to_the_current_models() -> None:
    families = {family.id: family for family in cli_catalog.KNOWN_CLI_ADAPTERS["claude"].versions}
    for family, model in (("opus", "claude-opus-5-5"), ("sonnet", "claude-sonnet-5-5")):
        pin = families[family].pin(families[family].default_pin)
        assert pin is not None and pin.flag == ("--model", model)
```

**`tests/topologies/session/model_drivers/test_ollama_probe_one_request.py`**. Its description, new:

```python
"""Checks that Ollama is asked once about a model, and asked again when it did not answer."""
```

With its imports, new:

```python
import urllib.request
from typing import NoReturn
```

At its end, new:

```python


def test_a_failed_thinking_probe_is_not_cached(
    probe: OllamaProbe, monkeypatch: pytest.MonkeyPatch
) -> None:
    attempts: list[object] = []

    def unreachable(*given: object, **_settings: object) -> NoReturn:
        attempts.append(given)
        raise OSError("connection refused")

    monkeypatch.setattr(urllib.request, "urlopen", unreachable)
    assert probe.supports_thinking("probe-test:1b") is True
    assert probe.supports_thinking("probe-test:1b") is True
    assert len(attempts) == 2
```

5. **`tests/scripts/test_demo_records.py`**, new:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Checks that the script of the demo records writes nothing when no folder is named."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

REPOSITORY = Path(__file__).resolve().parents[2]


def test_demo_records_need_an_explicit_directory() -> None:
    script = REPOSITORY / "scripts" / "generate" / "gen_demo_records.py"
    ended = subprocess.run(
        [sys.executable, str(script)], cwd=REPOSITORY, capture_output=True, text=True
    )
    assert ended.returncode != 0
    assert "usage: gen_demo_records.py <runs-dir>" in ended.stderr
```

6. **`tests/backend/runs/test_worktree_diff.py`**, new:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Checks that `/api/worktree_diff` shows a session's worktree with its new files, refuses any other
repository, and changes no index: a GET is safe (RFC 9110, section 9.2.1)."""

from __future__ import annotations

from pathlib import Path

import pytest
from support.git_commands import git
from support.serving import call

from topologies.session.session_management import state_folders
from topologies.session.workspace_access.git_rules import make_worktree

pytestmark = pytest.mark.usefixtures("own_sessions_folder")


def _repository(root: Path) -> Path:
    root.mkdir(parents=True)
    git(root, "init", "-q")
    git(root, "config", "user.email", "t@t")
    git(root, "config", "user.name", "t")
    (root / "a.txt").write_text("a\n")
    git(root, "add", "-A")
    git(root, "commit", "-qm", "init")
    return root


def test_worktree_diff_refuses_a_repository_outside_the_session_worktrees(
    base: str, tmp_path: Path
) -> None:
    repository = _repository(tmp_path / "elsewhere")
    (repository / "untracked.txt").write_text("secret\n")
    before = git(repository, "status", "--porcelain")
    _status, answer = call("GET", base + f"/api/worktree_diff?path={repository}")
    assert answer["diff"] == "" and "not a session worktree" in answer["error"]
    assert git(repository, "status", "--porcelain") == before == "?? untracked.txt\n"


def test_worktree_diff_shows_new_files_without_writing_the_index(base: str, tmp_path: Path) -> None:
    repository = _repository(tmp_path / "repo")
    worktree = make_worktree(
        repository, "substrate/s_sec", state_folders.sessions_base() / "wt" / "s_sec"
    )
    (worktree / "new.py").write_text("print('hi')\n")
    (worktree / "a.txt").write_text("changed\n")
    before = git(worktree, "status", "--porcelain")
    status, answer = call("GET", base + f"/api/worktree_diff?path={worktree}")
    assert status == 200
    assert "new.py" in answer["diff"] and "a.txt" in answer["diff"]
    assert git(worktree, "status", "--porcelain") == before
```

7. **`tests/backend/drivers/test_sign_in_table.py`**, new:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Checks that a sign-in that is closed is stopped and leaves the table of sign-ins."""

from __future__ import annotations

import signal

import pytest
import server
from support.file_routes import wait_for

from topologies.session.model_drivers import cli_catalog
from topologies.session.model_drivers.driver import Driver


def test_a_closed_login_pty_leaves_the_table(
    app: server.App, monkeypatch: pytest.MonkeyPatch
) -> None:
    sleeper = Driver(name="sleeper", login_command=("sleep", "30"))
    monkeypatch.setitem(cli_catalog.KNOWN_CLI_ADAPTERS, "sleeper", sleeper)
    sign_in_id = app.sign_ins.start("sleeper")
    sign_in = app.sign_ins.find("sleeper", sign_in_id)
    assert sign_in is not None
    assert app.sign_ins.close(sign_in_id) is True
    assert app.sign_ins.find("sleeper", sign_in_id) is None
    assert app.sign_ins.close(sign_in_id) is False
    wait_for(lambda: sign_in.output_after(0).ended, "the end of the command", 5.0)
    assert sign_in.output_after(0).exit_code == -signal.SIGTERM
```

8. **`tests/backend/test_server_composition.py`**, everything, its description too. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Checks that the server's address has one source, which the command line reads too, and that two
apps in one process share no session."""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

import server
from support.serving import call, serving

from command_line import daemon_client

REPOSITORY = Path(__file__).resolve().parents[2]


def test_the_default_address_is_the_cli_fallback() -> None:
    assert (server.HOST, server.PORT) == daemon_client.tcp_host_port()
    address = {"SUBSTRATE_DAEMON_HOST": "127.0.0.1", "SUBSTRATE_DAEMON_PORT": "9123"}
    printed = subprocess.run(
        [sys.executable, "-c", "import server; print(server.HOST, server.PORT)"],
        cwd=REPOSITORY,
        env={**os.environ, **address},
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    assert printed.split() == ["127.0.0.1", "9123"]


def test_two_apps_share_no_state(tmp_path: Path) -> None:
    one, two = server.App(tmp_path / "one"), server.App(tmp_path / "two")
    with serving(one) as first, serving(two) as second:
        status, created = call("POST", first + "/api/session", {"driver": "deterministic"})
        assert status == 200, created
        held = [manifest.session_id for manifest in one.sessions.catalog.list_all()]
        assert held == [created["session_id"]]
        assert two.sessions.catalog.list_all() == []
        status, listed = call("GET", second + "/api/session")
        assert status == 200 and created["session_id"] not in str(listed)
```

9. **`tests/backend/test_server_security_boundary.py`**. These go, each whole: the fixture `base`, the helper `_repo` and the helper `_git` if card 965 has left it, the two tests of `/api/worktree_diff`, `test_bundle_and_role_names_are_one_path_component`, `test_a_closed_login_pty_leaves_the_table`. Directly after its imports, new:

```python
pytestmark = pytest.mark.usefixtures("own_sessions_folder")
```

10. The imports left over, the baseline, the format, the new files known to git:

```
uv run --project . ruff check --select F401 --fix --quiet tests/backend/test_server_security_boundary.py tests/backend/sessions/test_server_session_role.py tests/backend/sessions/test_server_agent_compat.py
perl -ni -e 'print unless m{"substrate-ui/tests/backend/test_server_composition\.py"}' scripts/checks/baselines/names.json
uv run --project . ruff format tests/backend tests/scripts tests/topologies/session/model_drivers
git add tests/backend tests/scripts tests/topologies/session/model_drivers
```

### Content assertions

- The same tests are collected, by name:

```
bash -c 'uv run --project . python -m pytest tests/backend tests/topologies/session/model_drivers tests/scripts --collect-only -q -p no:cacheprovider | sed -n "s/^tests[^:]*\.py:://p" | sort | diff "${TMPDIR:-/tmp}/tests-before-999.txt" -'
```

- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select ANN401,SLF001,F401,F811,F821 tests/backend/test_server_composition.py tests/backend/test_server_security_boundary.py tests/backend/sessions/test_server_session_role.py tests/backend/sessions/test_server_agent_compat.py tests/backend/runs/test_worktree_diff.py tests/backend/drivers/test_sign_in_table.py tests/topologies/session/model_drivers/test_driver_catalog.py tests/topologies/session/model_drivers/test_ollama_probe_one_request.py tests/scripts/test_demo_records.py` returns 0
- `sh -c '! grep -nE "def (base|_repo|_git)\(" tests/backend/test_server_composition.py tests/backend/test_server_security_boundary.py'`

### Command exit codes

- `uv run --project . ruff check tests` returns 0
- `uv run --project . ruff format --check tests` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check` returns 0
- `uv run --project . python scripts/checks/check_names.py` returns 0
- `uv run --project . python -m pytest tests/backend/test_server_composition.py tests/backend/test_server_security_boundary.py tests/backend/sessions/test_server_session_role.py tests/backend/sessions/test_server_agent_compat.py tests/backend/runs/test_worktree_diff.py tests/backend/drivers/test_sign_in_table.py tests/topologies/session/model_drivers/test_driver_catalog.py tests/topologies/session/model_drivers/test_ollama_probe_one_request.py tests/scripts/test_demo_records.py -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior of the app.

## rules

- 10: a test stands in the folder of the module it checks.
- 12: `base`, `own_sessions_folder`, `probe`, `git` and `wait_for` stand already.

## done criteria

The two files at the top of `tests/backend/` check the server as a whole: its address, its apps, and what a request of another site gets.

## notes

`test_bundle_and_role_names_are_one_path_component` asks for a role at a create and for a bundle at a patch. It goes whole to the test of the role, whose other cases are refusals at the same route.

The probe is the fixture of the drivers' tests. The app's own has a callback that writes a fault to the trace; the test asks for nothing there.

The moved tests have names written in full, and ask what they asked.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files cut the same way, which share a fixture: one concept.
