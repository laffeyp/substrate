---
id: 583
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 583 — the catalog and the runs read that name

*Committed in substrate-ui.*

## scope

`session_catalog/catalog.py` and `build_and_review_runs/start.py` take the name of the worktrees' folder from `state_folders.py`. With this card the app writes `"wt"` once.

## prerequisites

- 470 (leaves `start.py`)
- 569 (leaves the constant in `catalog.py`)
- 582 (gives the name its home)

## context_files

- `../standards/python-form.md`, rule 12
- `../sdd-kit-3/AGENTS.md`
- `topologies/session/session_management/session_catalog/catalog.py`, as card 569 leaves it
- `topologies/session/build_and_review_runs/start.py`, as card 470 leaves it
- `topologies/session/session_management/state_folders.py`, as card 582 leaves it

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- A worktree of a session stands in the catalog's own sessions folder, and one of a held run under `sessions_base()`, as today.

## artifact contract

### Files created

- none

### Files modified

- `topologies/session/session_management/session_catalog/catalog.py`
- `topologies/session/build_and_review_runs/start.py`

### Edits

1. **`catalog.py`**. The constant goes. Old:

```python
from topologies.session.workspace_access.git_rules import make_worktree

WORKTREES_FOLDER = "wt"


class SessionCatalog:
```

New:

```python
from topologies.session.workspace_access.git_rules import make_worktree


class SessionCatalog:
```

Among the imports. Old:

```python
from topologies.session.session_management.session_catalog.record_status import scan_record_status
```

New:

```python
from topologies.session.session_management.session_catalog.record_status import scan_record_status
from topologies.session.session_management.state_folders import WORKTREES_FOLDER
```

2. **`start.py`**, which names the folder once after card 470. Old:

```python
        worktrees=base / "wt",
```

New:

```python
        worktrees=base / state_folders.WORKTREES_FOLDER,
```

### Content assertions

- `sh -c 'test "$(git grep -n "\"wt\"" -- topologies daemon launch command_line server.py | wc -l)" -eq 1'`

### Command exit codes

- `uv run --project . ruff check topologies/session/session_management/session_catalog/catalog.py topologies/session/build_and_review_runs/start.py` returns 0
- `uv run --project . ruff format --check topologies/session/session_management/session_catalog/catalog.py topologies/session/build_and_review_runs/start.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check topologies/session/session_management/session_catalog/catalog.py topologies/session/build_and_review_runs/start.py` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python -m pytest tests/orchestration/registry tests/orchestration/workspace tests/orchestration/session_runs tests/orchestration/test_modules_import_alone.py -k "not real_model" -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior. `test_the_registry_makes_every_workspace_a_repository_and_a_branch_on_request` opens a session on a branch, and the boot scan's tests hold a folder `wt` that is no session.

## rules

- 12: a fact known to three modules has one home.

## done criteria

Only `state_folders.py` writes the name.

## notes

The tests write `"wt"` themselves: they say what stands on the disk.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two modules, one concept.
