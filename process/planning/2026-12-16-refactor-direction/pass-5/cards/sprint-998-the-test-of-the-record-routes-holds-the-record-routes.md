---
id: 998
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 998 — the test of the record routes holds the record routes

*Committed in substrate-ui.*

## scope

`test_read_api.py` checks the record routes, and also a session's worktree, the list of models and the page the server sends. Those three go to the folders of the code they check. The helper that starts an application's run has a flag no test sets, and it goes.

## prerequisites

- 407, 455, 501, 503, 582, 607, 617, 822, 857 (change the test or what it checks)
- 946, 953 (the places of the files)
- 961, 965, 966, 971, 972 (change the test again)

## context_files

- `../standards/python-form.md`, rules 10, 12, 14 and 21
- `../sdd-kit-3/AGENTS.md`
- `tests/backend/runs/test_read_api.py`
- `tests/backend/conftest.py`, `tests/support/serving.py`, `tests/support/git_commands.py`
- `topologies/session/workspace_access/git_rules.py`
- `backend/drivers/routes.py`, `backend/exchange.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Every test keeps its name. The test of the worktree asked four things and is four tests, so three names are added. Every assertion stays.

## artifact contract

### Files created

- `tests/topologies/session/workspace_access/test_session_worktree.py`
- `tests/backend/drivers/test_models_route.py`
- `tests/backend/test_static_page.py`

### Files modified

- `tests/backend/runs/test_read_api.py`

### Edits

1. The names of the tests, before anything changes:

```
uv run --project . python -m pytest tests/backend tests/topologies/session/workspace_access --collect-only -q -p no:cacheprovider | sed -n 's/^tests[^:]*\.py:://p' | sort > "${TMPDIR:-/tmp}/tests-before-998.txt"
test -s "${TMPDIR:-/tmp}/tests-before-998.txt"
```

2. **`tests/topologies/session/workspace_access/test_session_worktree.py`**, new:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Checks that a session's worktree has a branch of its own, is made once, and shows its changes and
its new files in a diff. A folder that is no repository gets none."""

from __future__ import annotations

from pathlib import Path

import pytest
from support.git_commands import git, git_value

from topologies.session.session_management import state_folders
from topologies.session.workspace_access.git_rules import make_worktree, session_worktree_diff

BRANCH = "substrate/sess-abc"


@pytest.fixture
def worktrees(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    sessions = tmp_path / "sessions"
    monkeypatch.setattr(state_folders, "sessions_base", lambda: sessions)
    return sessions / "wt"


@pytest.fixture
def repository(tmp_path: Path) -> Path:
    root = tmp_path / "repo"
    root.mkdir()
    git(root, "init", "-q")
    git(root, "config", "user.email", "t@t")
    git(root, "config", "user.name", "t")
    (root / "a.txt").write_text("hello")
    git(root, "add", "-A")
    git(root, "commit", "-qm", "init")
    return root


def test_session_worktree_isolates_a_session_on_a_branch(worktrees: Path, repository: Path) -> None:
    worktree = make_worktree(repository, BRANCH, worktrees / "sess-abc")

    assert worktree.is_dir() and (worktree / "a.txt").read_text() == "hello"
    assert git_value(worktree, "rev-parse", "--abbrev-ref", "HEAD") == BRANCH


def test_a_worktree_that_stands_is_given_back(worktrees: Path, repository: Path) -> None:
    worktree = make_worktree(repository, BRANCH, worktrees / "sess-abc")

    assert make_worktree(repository, BRANCH, worktrees / "sess-abc") == worktree


def test_the_diff_of_a_worktree_shows_changes_and_new_files(
    worktrees: Path, repository: Path
) -> None:
    worktree = make_worktree(repository, BRANCH, worktrees / "sess-abc")
    (worktree / "a.txt").write_text("changed")
    (worktree / "new.py").write_text("print('hi')\n")

    changes = session_worktree_diff(worktree)

    assert "a.txt" in changes["diff"] and "new.py" in changes["diff"]
    assert any("new.py" in line for line in changes["files"])


def test_a_folder_that_is_no_repository_gets_no_worktree(worktrees: Path, tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="not a git repo"):
        make_worktree(tmp_path / "notarepo", "b", worktrees / "s")
```

3. **`tests/backend/drivers/test_models_route.py`**, new:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Checks that `/api/models` lists Ollama's models, the installed command lines and the
deterministic driver, and names a default."""

from __future__ import annotations

import io
import shutil
import urllib.request

import pytest
import server
from support.serving import call

from topologies.session.model_drivers.cli_versions import VersionTree
from topologies.session.model_drivers.driver import ModelFamily, ModelPin

OLLAMA_TAGS = b'{"models":[{"name":"llama3:8b"},{"name":"kimi-k2.7-code:cloud"}]}'


@pytest.fixture
def two_ollama_models(monkeypatch: pytest.MonkeyPatch) -> None:
    open_url = urllib.request.urlopen

    def answer_for_ollama(request: object, *given: object, **settings: object) -> object:
        url = request if isinstance(request, str) else getattr(request, "full_url", "")
        if str(url).startswith("http://localhost:11434/"):
            return io.BytesIO(OLLAMA_TAGS)
        return open_url(request, *given, **settings)  # type: ignore[arg-type]

    monkeypatch.setattr(urllib.request, "urlopen", answer_for_ollama)


@pytest.fixture
def only_cursor_installed(app: server.App, monkeypatch: pytest.MonkeyPatch) -> None:
    def which(command: str, *_given: object, **_settings: object) -> str | None:
        return "/bin/x" if command == "cursor-agent" else None

    auto = ModelFamily("auto", "Auto", "auto", (ModelPin("auto", "auto", ("--model", "auto")),))
    monkeypatch.setattr(shutil, "which", which)
    monkeypatch.setattr(
        app.cli_versions, "probe", lambda _name: VersionTree((auto,), "auto", "curated")
    )


@pytest.mark.usefixtures("two_ollama_models", "only_cursor_installed")
def test_models_endpoint_lists_drivers_with_a_default(base: str) -> None:
    status, roster = call("GET", base + "/api/models")
    assert status == 200, roster
    assert roster["cli"] == ["cursor-agent"]
    assert roster["models"] == [
        "kimi-k2.7-code:cloud",
        "llama3:8b",
        "cursor-agent",
        "deterministic",
    ]
    assert roster["ollama_cloud"] == ["kimi-k2.7-code:cloud"]
    assert roster["ollama_local"] == ["llama3:8b"]
    assert roster["default"] == "kimi-k2.7-code:cloud", "a verified-agentic cloud tag wins"
    assert set(roster["cli_versions"]) == {"cursor-agent"}
```

4. **`tests/backend/test_static_page.py`**, new:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Checks that the server sends the window's page, at the root and at the page's old address."""

from __future__ import annotations

from urllib.request import urlopen


def test_static_index_is_served(base: str) -> None:
    with urlopen(base + "/", timeout=10) as page:
        assert "<title>substrate · reveal</title>" in page.read().decode()


def test_the_page_answers_at_both_its_addresses(base: str) -> None:
    with urlopen(base + "/", timeout=10) as root, urlopen(base + "/reveal.html", timeout=10) as old:
        assert old.read() == root.read()
        assert old.headers["Content-Type"] == "text/html"
```

5. **`tests/backend/runs/test_read_api.py`**. These four tests go, each whole: `test_session_worktree_isolates_a_session_on_a_branch`, `test_models_endpoint_lists_drivers_with_a_default`, `test_static_index_is_served`, `test_the_page_answers_at_both_its_addresses`. The function `_finished`, which nothing calls, goes too. The head of `test_run_graph_reports_server_authoritative_liveness` loses `monkeypatch`, which it does not use:

```python
def test_run_graph_reports_server_authoritative_liveness(app: server.App, base: str) -> None:
```

Its description, new:

```python
"""Checks the record routes over HTTP: each serves what substrate reads from the record, the run of
an application is listed with its real status, and a clear keeps the demos."""
```

The function `_topology_run`, whole. New:

```python
def _topology_run(app: server.App, base: str) -> dict[str, Any]:
    app.applications.load()
    inputs = {
        "task": "double 3",
        "drafter_model": "deterministic",
        "verify_model": "deterministic",
        "n": 2,
        "max_rounds": 1,
    }
    run = post_json(
        base,
        "/api/topology/best_of_n_verified/run",
        {"inputs": inputs, "await_completion": True},
    )
    assert isinstance(run, dict)
    return run
```

With its imports, new:

```python
from typing import Any
```

6. The imports left over, the format, the new files known to git:

```
uv run --project . ruff check --select F401 --fix --quiet tests/backend/runs/test_read_api.py
uv run --project . ruff format tests/backend tests/topologies/session/workspace_access
git add tests/backend tests/topologies/session/workspace_access
```

### Content assertions

- The same tests are collected, by name, with the three that the test of the worktree gives off:

```
bash -c '
uv run --project . python -m pytest tests/backend tests/topologies/session/workspace_access --collect-only -q -p no:cacheprovider | sed -n "s/^tests[^:]*\.py:://p" | sort > "${TMPDIR:-/tmp}/tests-after-998.txt"
changed=$(diff "${TMPDIR:-/tmp}/tests-before-998.txt" "${TMPDIR:-/tmp}/tests-after-998.txt" | grep "^[<>]" | sort)
test "$changed" = "> test_a_folder_that_is_no_repository_gets_no_worktree
> test_a_worktree_that_stands_is_given_back
> test_the_diff_of_a_worktree_shows_changes_and_new_files"
'
```

- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select ANN401,SLF001,FBT001,FBT002,F401,F811,F821 tests/backend/runs/test_read_api.py tests/backend/drivers/test_models_route.py tests/backend/test_static_page.py tests/topologies/session/workspace_access/test_session_worktree.py` returns 0

### Command exit codes

- `uv run --project . ruff check tests` returns 0
- `uv run --project . ruff format --check tests` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check` returns 0
- `uv run --project . python scripts/checks/check_names.py` returns 0
- `uv run --project . python -m pytest tests/backend/runs/test_read_api.py tests/backend/drivers/test_models_route.py tests/backend/test_static_page.py tests/topologies/session/workspace_access/test_session_worktree.py -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior of the app.

## rules

- 10: a test stands in the folder of the module it checks: `workspace_access/git_rules.py`, `backend/drivers/routes.py`, `backend/exchange.py`.
- 12: git is run by `tests/support/git_commands.py`, and the server is `base` of `tests/backend/conftest.py`.
- 11: a helper that nothing calls goes.
- 21: each test of the worktree asks one thing.
- 14: what stands in for Ollama and for the installed commands has its fixture.

## done criteria

Every test left in `test_read_api.py` asks a record route or the clear of the runs.

## notes

The three moved tests do not need the record of a code review that a fixture of `test_read_api.py` puts in the runs folder for each of its tests.

The card names the modules by their homes, where the test took `workspace` from a module of re-exports.

The helper waited for the run's end at each of its three calls, and still does.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file cut by what its tests check: one concept.
