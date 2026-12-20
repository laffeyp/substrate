---
id: 582
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 582 — the folder of the worktrees has its name

*Committed in substrate-ui.*

## scope

`topologies/session/session_management/state_folders.py`, which names the runs and the sessions folders, names the folder of the worktrees inside the sessions folder too, as `WORKTREES_FOLDER`. `git_rules.py` reads it from there.

## prerequisites

- 579 (leaves `git_rules.py`)

## context_files

- `../standards/python-form.md`, rules 7 and 12
- `../sdd-kit-3/AGENTS.md`
- `topologies/session/session_management/state_folders.py`
- `topologies/session/workspace_access/git_rules.py`, as card 579 leaves it

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The folder is `wt`, as on every disk today.
- `session_worktree_diff` still refuses a folder outside it, and the folder itself.

## artifact contract

### Files created

- none

### Files modified

- `topologies/session/session_management/state_folders.py`
- `topologies/session/workspace_access/git_rules.py`
- `WORKING_AGREEMENT.md`, one row

### Edits

1. **`state_folders.py`**. Old:

```python
"""The program's folders under the state root, the runs and the sessions, resolved when asked."""
```

New:

```python
"""The program's folders under the state root: the runs, the sessions, and the worktrees in them."""
```

Old:

```python
from substrate import substrate_home


def runs_dir() -> Path:
```

New:

```python
from substrate import substrate_home

WORKTREES_FOLDER = "wt"


def runs_dir() -> Path:
```

2. **`git_rules.py`**, in `session_worktree_diff`. Old:

```python
    root = (state_folders.sessions_base() / "wt").resolve()
```

New:

```python
    root = (state_folders.sessions_base() / state_folders.WORKTREES_FOLDER).resolve()
```

3. **`WORKING_AGREEMENT.md`**, the row of the state folders. Old:

```
Interface: `runs_dir`, `sessions_base`. Resolved at use,
```

New:

```
Interface: `runs_dir`, `sessions_base`, and `WORKTREES_FOLDER`, the name of the folder inside a sessions folder that holds its worktrees. The two folders are resolved at use,
```

### Content assertions

- `sh -c '! grep -n "\"wt\"" topologies/session/workspace_access/git_rules.py'`

### Command exit codes

- `uv run --project . ruff check topologies/session/session_management/state_folders.py topologies/session/workspace_access/git_rules.py` returns 0
- `uv run --project . ruff format --check topologies/session/session_management/state_folders.py topologies/session/workspace_access/git_rules.py` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,ANN401,N801,N802,N806 topologies/session/session_management/state_folders.py topologies/session/workspace_access/git_rules.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check topologies/session/session_management/state_folders.py topologies/session/workspace_access/git_rules.py` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python -m pytest tests/orchestration/test_state_folders.py tests/orchestration/workspace tests/test_server.py tests/test_server_security_boundary_110.py tests/orchestration/test_modules_import_alone.py -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior. `test_server.py` and `test_server_security_boundary_110.py` ask for the diff of a worktree under the folder and of one outside it.

## rules

- 7 and 12: the name of a state folder stands in the module of the state folders.

## done criteria

`git_rules.py` writes no name of a state folder.

## notes

It is a name and not a path, because the catalog's sessions folder may be another than `sessions_base()`: it is given one. Card 583 moves the two other readers.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two modules, one concept.
