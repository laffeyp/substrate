---
id: 644
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 644 — the four folders state their public names

*Committed in substrate-ui.*

## scope

The faces of `backend/drivers/`, `backend/runs/`, `backend/sessions/` and `backend/workspace/`, whose modules each stand in one layer, import and list what code outside the folder uses.

## prerequisites

- 603 (the faces of `backend/` and `application_services/`)
- 626–643 (the names the modules have)

## context_files

- `../standards/python-form.md`, rule 5
- `../sdd-kit-3/AGENTS.md`
- `../substrate/process/planning/2026-12-16-refactor-direction/FORM-substrate-ui.md`, "Faces"
- the four `__init__.py`
- `backend/handler.py`, its imports; `backend/app_state.py`; `server.py`
- `.importlinter`, the contract `daemon-layers`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Each module is still reached by its own path, and a name that is a module stays the module.
- Each module of the backend still imports alone, whichever is first.

## artifact contract

### Files created

- none

### Files modified

- `backend/drivers/__init__.py`, `backend/runs/__init__.py`, `backend/sessions/__init__.py`, `backend/workspace/__init__.py`, each whole

### Edits

1. **`backend/drivers/__init__.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The programs that answer as a model: signing in to one, signing out, and the models they have."""

from backend.drivers.login import SignIn, SignInOutput, SignIns
from backend.drivers.routes import (
    cli_logout_endpoint,
    cli_pty_close_endpoint,
    cli_pty_start_endpoint,
    cli_pty_stdin_endpoint,
    cli_pty_stream_endpoint,
    cli_status_endpoint,
    models_endpoint,
)

__all__ = [
    "SignIn",
    "SignInOutput",
    "SignIns",
    "cli_logout_endpoint",
    "cli_pty_close_endpoint",
    "cli_pty_start_endpoint",
    "cli_pty_stdin_endpoint",
    "cli_pty_stream_endpoint",
    "cli_status_endpoint",
    "models_endpoint",
]
```

2. **`backend/runs/__init__.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Topology runs: the routes that launch an application and those that read the records."""

from backend.runs.routes_records import (
    assay_get,
    assays_list,
    bundles_list,
    child_name_get,
    record_get,
    records_diff,
    records_list,
    runs_clear,
    worktree_diff_get,
)
from backend.runs.routes_topology import topology_run, topology_status

__all__ = [
    "assay_get",
    "assays_list",
    "bundles_list",
    "child_name_get",
    "record_get",
    "records_diff",
    "records_list",
    "runs_clear",
    "topology_run",
    "topology_status",
    "worktree_diff_get",
]
```

3. **`backend/sessions/__init__.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The routes of a session: its opening, its turns, its edits, its events, its work and its end."""

from backend.sessions.language import session_language
from backend.sessions.lifecycle import load_daemon_config
from backend.sessions.routes_agent import agent_turn
from backend.sessions.routes_catalog import (
    session_by_name,
    session_get,
    session_list,
    sessions_by_workspace,
    workspace_add,
    workspaces_list,
)
from backend.sessions.routes_edit import session_delete, session_patch_and_report
from backend.sessions.routes_end import session_end, session_interrupt
from backend.sessions.routes_events import record_events_by_path, session_events
from backend.sessions.routes_open import session_create
from backend.sessions.routes_turn import session_mcp, session_turn
from backend.sessions.routes_work import (
    session_children,
    session_run_stop,
    session_runs,
    session_task_stop,
    session_tasks,
)

__all__ = [
    "agent_turn",
    "load_daemon_config",
    "record_events_by_path",
    "session_by_name",
    "session_children",
    "session_create",
    "session_delete",
    "session_end",
    "session_events",
    "session_get",
    "session_interrupt",
    "session_language",
    "session_list",
    "session_mcp",
    "session_patch_and_report",
    "session_run_stop",
    "session_runs",
    "session_task_stop",
    "session_tasks",
    "session_turn",
    "sessions_by_workspace",
    "workspace_add",
    "workspaces_list",
]
```

4. **`backend/workspace/__init__.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The files of a session's workspace: the routes that list, read, search, compare and save them."""

from backend.workspace.exceptions import SearchQueryError, WorkspaceConflictError
from backend.workspace.routes_read import (
    session_bytes,
    session_diff,
    session_files,
    session_files_watch,
    session_lines,
)
from backend.workspace.routes_search import (
    session_files_list,
    session_find_names,
    session_search,
    session_search_posted,
    session_search_replace,
)
from backend.workspace.routes_write import session_file_write, session_file_written

__all__ = [
    "SearchQueryError",
    "WorkspaceConflictError",
    "session_bytes",
    "session_diff",
    "session_file_write",
    "session_file_written",
    "session_files",
    "session_files_list",
    "session_files_watch",
    "session_find_names",
    "session_lines",
    "session_search",
    "session_search_posted",
    "session_search_replace",
]
```

### Content assertions

- Each face gives every name the rest of the backend imports from its folder, lists nothing twice, and hides no module:

```
uv run --project . python - <<'PY'
import ast
import importlib
from pathlib import Path

FOLDERS = ("drivers", "runs", "sessions", "workspace")
files = [Path("server.py"), *Path("backend").rglob("*.py")]
for name in FOLDERS:
    package, folder = f"backend.{name}", Path("backend") / name
    face = importlib.import_module(package)
    assert face.__all__ == sorted(set(face.__all__), key=lambda word: (word.islower(), word))
    assert all(hasattr(face, listed) for listed in face.__all__)
    assert not {path.stem for path in folder.glob("*.py")} & set(face.__all__)
    taken = {
        alias.name
        for file in files
        if folder not in file.parents
        for node in ast.walk(ast.parse(file.read_text()))
        if isinstance(node, ast.ImportFrom) and (node.module or "").startswith(f"{package}.")
        for alias in node.names
    }
    assert taken <= set(face.__all__), (name, taken - set(face.__all__))
PY
```

- A module is still a module under its package: `uv run --project . python -c 'import types; from backend.workspace import git, listing, read, search; from backend.drivers import login; assert all(isinstance(module, types.ModuleType) for module in (git, listing, read, search, login))'`

### Command exit codes

- `uv run --project . ruff check backend` returns 0
- `uv run --project . ruff format --check backend` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select D100,D104,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,N999,PLW0603,E722,BLE001,S110,B904,SIM115 backend/drivers backend/runs backend/sessions backend/workspace` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check backend/drivers/__init__.py backend/runs/__init__.py backend/sessions/__init__.py backend/workspace/__init__.py` returns 0
- `uv run --project . mypy server.py backend topologies command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python -m pytest tests/orchestration/test_modules_import_alone.py tests/test_handler_dispatch.py tests/test_server.py -k "not real_model" -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior. `test_modules_import_alone.py` imports each module of the backend in a process of its own, with the faces in place.

## rules

- 5: a face names what code outside the folder imports, the types those names take or give, and the folder's errors.

## done criteria

Each of the four folders says in one place what the rest of the app may use, and every code of the standard finds nothing in them.

## notes

The modules of each folder stand in one layer of `daemon-layers`, so the form gives each folder a full face and not a collection.

`handler.py` and the others go on importing each name from its own module.

The handler's tests replace a route by its name in `handler.py`, so the faces do not touch them.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Four faces of one kind, one concept.
