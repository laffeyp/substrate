---
id: 990
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 990 — a fixture that two files write stands in their folder

*Committed in substrate-ui.*

## scope

Two tests of the command line each serve an app for the whole file, and two each put the bundles in a state folder of the test. Three tests of the server each serve an app whose applications are loaded. Each of these fixtures stands once, in the `conftest.py` of the folder whose tests take it.

## prerequisites

- 435, 436, 438, 440 (leave the tests of the command line)
- 607, 617, 618 (leave the tests of the server)
- 946, 948 (the places of the files)
- 961, 965, 971, 972 (write `tests/backend/conftest.py` and change the tests)
- 989 (changes `test_server_topology_run.py`)

## context_files

- `../standards/python-form.md`, rules 12, 16 and 21
- `../sdd-kit-3/AGENTS.md`
- `tests/backend/conftest.py`, as card 965 writes it
- `tests/command_line/served_daemon.py`
- `tests/command_line/test_bundle_verbs.py`, `tests/command_line/test_bundle_wizard.py`, `tests/command_line/test_chat_slash_commands.py`, `tests/command_line/test_session_verbs.py`
- `tests/backend/runs/test_server_topology_run.py`, `tests/backend/runs/test_server_topology_status.py`, `tests/backend/sessions/test_server_session_tags.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- pytest collects the same tests, by name and by case, and no assertion changes.
- The app of a file of the command line is served once for that file.
- The wizard still meets a state folder that has no `bundles` in it.

## artifact contract

### Files created

- `tests/command_line/conftest.py`

### Files modified

- `tests/backend/conftest.py`
- the seven tests under `context_files`

### Edits

Run from the root of the repository.

1. **`tests/command_line/conftest.py`**, new:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""What the tests of the command line share: an app the client reaches, and a place for bundles."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

import pytest
import server
from served_daemon import served_daemon


@pytest.fixture(scope="module")
def daemon(tmp_path_factory: pytest.TempPathFactory) -> Iterator[server.App]:
    with served_daemon(tmp_path_factory.mktemp("daemon")) as (app, _base):
        yield app


@pytest.fixture
def bundles_root(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    monkeypatch.setenv("SUBSTRATE_HOME", str(tmp_path))
    return tmp_path / "bundles"
```

2. **`tests/command_line/test_chat_slash_commands.py`**. The fixture `daemon` goes, whole.

3. **`tests/command_line/test_session_verbs.py`**, everything below its description. New:

```python
from __future__ import annotations

import pytest
import server
from click.testing import CliRunner

from command_line import daemon_client
from command_line.__main__ import main
from command_line.console import EXIT_CONFIG
from topologies.session.session_management.session_catalog.manifest import SessionStatus

pytestmark = pytest.mark.usefixtures("daemon")


def _create(name: str) -> str:
    session = daemon_client.create_session(driver="deterministic", name=name)
    return str(session["session_id"])


def test_session_ls_shows_a_created_session() -> None:
    session_id = _create("ls-target")
    result = CliRunner().invoke(main, ["session", "ls"])
    assert result.exit_code == 0, result.output
    assert session_id in result.output
    assert "ls-target" in result.output


def test_session_end_by_name(daemon: server.App) -> None:
    session_id = _create("end-me")
    result = CliRunner().invoke(main, ["session", "end", "end-me"])
    assert result.exit_code == 0, result.output
    assert daemon.sessions.catalog.get(session_id).status == SessionStatus.ENDED


def test_session_end_unknown_name_exits_config() -> None:
    result = CliRunner().invoke(main, ["session", "end", "no-such-name"])
    assert result.exit_code == EXIT_CONFIG
    assert "no session named" in result.output


def test_session_rm_recent_without_force_refuses() -> None:
    _create("rm-recent")
    result = CliRunner().invoke(main, ["session", "rm", "rm-recent"])
    assert result.exit_code == EXIT_CONFIG
    assert "--force" in result.output


def test_session_rm_with_force_deletes(daemon: server.App) -> None:
    session_id = _create("rm-forced")
    assert daemon.sessions.catalog.get(session_id) is not None
    result = CliRunner().invoke(main, ["session", "rm", "rm-forced", "--force"])
    assert result.exit_code == 0, result.output
    assert daemon.sessions.catalog.get(session_id) is None


def test_session_set_name_renames(daemon: server.App) -> None:
    session_id = _create("old-name")
    result = CliRunner().invoke(main, ["session", "set-name", session_id, "new-name"])
    assert result.exit_code == 0, result.output
    assert daemon.sessions.catalog.get(session_id).name == "new-name"
```

4. **`tests/command_line/test_bundle_verbs.py`**, the fixture `bundles_root`, whole. New:

```python
@pytest.fixture(autouse=True)
def _made_bundles_root(bundles_root: Path) -> None:
    bundles_root.mkdir()
```

5. **`tests/command_line/test_bundle_wizard.py`**. The fixture `wizard_environment` goes, whole. Its name in the tests follows:

```
perl -pi -e 's/\bwizard_environment\b/bundles_root/g' tests/command_line/test_bundle_wizard.py
```

6. **`tests/backend/conftest.py`**. With its imports, new:

```python
from topologies.session.session_management import state_folders
```

At its end, new:

```python


@pytest.fixture
def own_sessions_folder(app: server.App, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(state_folders, "sessions_base", lambda: app.sessions.base)


@pytest.fixture
def loaded_applications(app: server.App, own_sessions_folder: None) -> None:
    app.applications.load()
```

7. **`tests/backend/runs/test_server_topology_run.py`**, **`tests/backend/runs/test_server_topology_status.py`** and **`tests/backend/sessions/test_server_session_tags.py`**. In each the fixture `base` goes, whole. Directly after the imports of each, new:

```python
pytestmark = pytest.mark.usefixtures("loaded_applications")
```

8. The imports left over, the baseline, the format, the new file known to git:

```
uv run --project . ruff check --select F401 --fix --quiet tests/command_line tests/backend
perl -ni -e 'print unless m{"substrate-ui/tests/command_line/test_session_verbs\.py"}' scripts/checks/baselines/names.json
uv run --project . ruff format tests/command_line tests/backend
git add tests/command_line
```

### Content assertions

- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select ANN401,SLF001,F401,F811,F821 tests/command_line tests/backend/conftest.py tests/backend/sessions/test_server_session_tags.py` returns 0
- `sh -c '! git grep -nE "def (base|wizard_environment|daemon_base|daemon_app)\(" -- tests/command_line tests/backend/runs/test_server_topology_run.py tests/backend/runs/test_server_topology_status.py tests/backend/sessions/test_server_session_tags.py'`
- `test "$(git grep -l 'usefixtures("loaded_applications")' -- tests/backend | wc -l)" -eq 3`

### Command exit codes

- `uv run --project . ruff check tests` returns 0
- `uv run --project . ruff format --check tests` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check` returns 0
- `uv run --project . python scripts/checks/check_names.py` returns 0
- `uv run --project . python -m pytest tests/command_line tests/backend/runs/test_server_topology_run.py tests/backend/runs/test_server_topology_status.py tests/backend/sessions/test_server_session_tags.py -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior of the app.

## rules

- 12: where the bundles stand and how an app is served are each said once for a folder.
- 16: a test that looked into a pair of an app and an address is given the app.
- 21: a test names what it checks; the fixture says how the app is made.

## done criteria

No two files of `tests/command_line/` or of `tests/backend/runs/` write the same fixture.

## notes

`tests/conftest.py` has a fixture `daemon` too, one session of an app over a workspace. A test of the command line gets the one of its own folder, as it did from its own file.

`own_sessions_folder` gives the app's own folder where the three files built `tmp_path / "sessions"` again. It is the same folder: the fixture `app` is made with it.

`test_pair_coding_composite.py` and `test_server_faults.py` load the applications too. The first gives its tests a pair, and the second loads them inside one test. They are left.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Copies of a fixture that go to one home: one concept.
