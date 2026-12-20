---
id: 430
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 430 — a path outside the workspace has its error

*Committed in substrate-ui.*

## scope

`topologies/session/workspace_access/exceptions.py` holds `WorkspaceEscapeError`. `folder.py`, which raises it, and the three routes and four tests that read it import it from there. With this card every error of the app stands in a module named `exceptions.py`.

## prerequisites

- 421–429 (each moves the errors of one package, and they change the same files and settings)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `../substrate/process/planning/2026-12-16-refactor-direction/FORM-substrate-ui.md`, "Errors, internal code, tooling"
- `topologies/session/workspace_access/folder.py`
- `.importlinter`, every contract that names `workspace_access`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The class keeps its name and stays a `ValueError`; both texts stay.
- A path that leaves the workspace still answers 400.

## artifact contract

### Files created

- `topologies/session/workspace_access/exceptions.py`

### Files modified

- `topologies/session/workspace_access/folder.py`
- by the command: `daemon/workspace/routes_read.py`, `routes_search.py`, `routes_write.py`, `tests/orchestration/workspace/test_workspace_folder.py`, `tests/test_session_hunks_418.py`, `tests/test_session_search_435.py`, `tests/test_workspace_files_348.py`
- `.importlinter`, five places
- `tests/orchestration/test_modules_import_alone.py`, one line of its list
- `WORKING_AGREEMENT.md`, one row and a new one

### Edits

1. **`exceptions.py`** of the package, the whole file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The error of a path that leaves the workspace it is named in."""

from __future__ import annotations


class WorkspaceEscapeError(ValueError):
    pass
```

2. **`folder.py`**, line 9. Old:

```python
from substrate import substrate_home
```

New:

```python
from substrate import substrate_home
from topologies.session.workspace_access.exceptions import WorkspaceEscapeError
```

Lines 24–26. The class goes:

```python
class WorkspaceEscapeError(ValueError):
    pass


```

3. The readers:

```
git grep -lz 'workspace_access\.folder import WorkspaceEscapeError' -- '*.py' ':(exclude)_deprecated' ':(exclude)runs' ':(exclude)process' |
  xargs -0 perl -pi -e 's/\bworkspace_access\.folder import WorkspaceEscapeError\b/workspace_access.exceptions import WorkspaceEscapeError/'
git diff HEAD --name-only -z --diff-filter=AMR -- '*.py' | xargs -0 uv run --project . ruff format
```

4. **`.importlinter`**. In `session-layers`. Old:

```ini
session_records.views : workspace_access.folder :
```

New:

```ini
session_records.views : workspace_access.exceptions : workspace_access.folder :
```

In `members-topologies-session-workspace_access`. Old:

```ini
	folder : git_rules : recent_workspaces
```

New:

```ini
	exceptions : folder : git_rules : recent_workspaces
```

In the three contracts `preserved-layer-peers-12-0`, `-1` and `-2`:

```
perl -pi -e 's/^(\ttopologies\.session\.workspace_access\.)folder$/$1exceptions\n$1folder/' .importlinter
```

5. **`tests/orchestration/test_modules_import_alone.py`**. Old:

```python
        "topologies.session.workspace_access.folder",
```

New:

```python
        "topologies.session.workspace_access.exceptions",
        "topologies.session.workspace_access.folder",
```

6. **`WORKING_AGREEMENT.md`**, the row of `folder.py`. Old:

```
Interface: `resolve_workspace_argument`, `WorkspaceEscapeError`, `workspace_target`.
```

New:

```
Interface: `resolve_workspace_argument`, `workspace_target`.
```

Below that row, a new one:

```
| The error of a path that leaves its workspace: `WorkspaceEscapeError` | `topologies/session/workspace_access/exceptions.py` | A `ValueError`; `workspace_target` raises it, and so does the save for a path that is a folder. Writes no state. |
```

### Content assertions

- `sh -c '! git grep -n "folder import WorkspaceEscapeError" -- "*.py"'`
- `sh -c 'test "$(grep -c "workspace_access.exceptions" .importlinter)" -eq 4'`
- Every error of the app is in an errors module, and its name ends in `Error`:

```
sh -c '! git grep -nP "^class \w+\(\w*(Exception|Error)\)" -- command_line daemon launch topologies server.py ":(exclude)*exceptions.py"'
uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select N818 command_line daemon launch topologies server.py
```

### Command exit codes

- `uv run --project . ruff check topologies daemon tests` returns 0
- `uv run --project . ruff format --check topologies daemon tests` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select D100,D400 topologies/session/workspace_access/exceptions.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check topologies/session/workspace_access/exceptions.py topologies/session/workspace_access/folder.py` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/check_private_imports.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python -m pytest tests/orchestration/workspace tests/test_session_hunks_418.py tests/test_session_search_435.py tests/test_workspace_files_348.py tests/test_file_routes_guards.py tests/test_file_routes_write.py tests/orchestration/test_modules_import_alone.py -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior. The tests ask for paths that climb out, are absolute, or go through a link.

## rules

- 6: every exception class of the app is defined in an errors module.
- 9: the module is in the layer of the one it leaves, and in each contract that names that one.

## done criteria

No module of the app but an `exceptions.py` defines an error.

## notes

`N818` finds nothing in the app from here on. `app-scripts` turns the codes on for the whole tree and can take it without a fix in these four packages.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One home and its old place, seven readers by one command, one concept.
