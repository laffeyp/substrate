---
id: 551
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 551 — three folders list their modules

*Committed in substrate-ui.*

## scope

In `topologies/session/`, the folders `language_analysis/`, `session_management/` and `session_records/` each have a face that says in one sentence what the folder holds and lists its modules in `__all__`. None imports a module.

## prerequisites

- 426 (adds `language_analysis/exceptions.py`)
- 454 (writes the row of the collections in `WORKING_AGREEMENT.md`)

## context_files

- `../standards/python-form.md`, rule 5
- `../sdd-kit-3/AGENTS.md`
- `../substrate/process/planning/2026-12-16-refactor-direction/FORM-substrate-ui.md`, "Faces"
- `.importlinter`, the contract `session-layers`
- the three `__init__.py`, which are empty

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Importing one of the three folders loads none of its modules.

## artifact contract

### Files created

- none

### Files modified

- `topologies/session/language_analysis/__init__.py`
- `topologies/session/session_management/__init__.py`
- `topologies/session/session_records/__init__.py`
- `WORKING_AGREEMENT.md`, one row

### Edits

1. **`topologies/session/language_analysis/__init__.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The language of a session's texts: their measures, the Producer that records them, the view."""

__all__ = [
    "child_process",
    "exceptions",
    "lines",
    "producer",
    "settings",
    "text_measurement",
    "view",
    "views_cache",
]
```

2. **`topologies/session/session_management/__init__.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The sessions of the program: how each is opened, found, changed, ended and deleted."""

__all__ = [
    "background_work",
    "ending",
    "program_dependencies",
    "removal",
    "session_catalog",
    "session_creation",
    "sessions",
    "state_folders",
]
```

3. **`topologies/session/session_records/__init__.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""What is read from a run record: its turns, its Views, its place among the others, its damage."""

__all__ = [
    "catalog",
    "context_slice",
    "current_record",
    "damage",
    "handoff_measure",
    "record_tail",
    "run_lineage",
    "session_record",
    "views",
]
```

4. **`WORKING_AGREEMENT.md`**, the row card 454 writes. Old:

```
| `topologies/session/build_and_review_runs/__init__.py`, `session_inputs/__init__.py`, `turn_execution/__init__.py` |
```

New:

```
| `topologies/session/build_and_review_runs/__init__.py`, `language_analysis/__init__.py`, `session_inputs/__init__.py`, `session_management/__init__.py`, `session_records/__init__.py`, `turn_execution/__init__.py` |
```

### Content assertions

- Each face lists what stands beside it, and imports nothing:

```
uv run --project . python - <<'PY'
import ast
from pathlib import Path

for name in ("language_analysis", "session_management", "session_records"):
    folder = Path("topologies/session") / name
    tree = ast.parse((folder / "__init__.py").read_text())
    assert ast.get_docstring(tree), folder
    assert not [node for node in ast.walk(tree) if isinstance(node, (ast.Import, ast.ImportFrom))]
    (listed,) = [ast.literal_eval(node.value) for node in tree.body if isinstance(node, ast.Assign)]
    beside = {path.stem for path in folder.glob("*.py")} - {"__init__"}
    beside |= {path.parent.name for path in folder.glob("*/__init__.py")}
    assert set(listed) == beside, folder
PY
```

### Command exit codes

- `uv run --project . ruff check topologies` returns 0
- `uv run --project . ruff format --check topologies` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select D104,D400,F401 topologies/session/language_analysis/__init__.py topologies/session/session_management/__init__.py topologies/session/session_records/__init__.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check topologies/session/language_analysis/__init__.py topologies/session/session_management/__init__.py topologies/session/session_records/__init__.py` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python -m pytest tests/orchestration/test_modules_import_alone.py -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 5: a folder that is a collection lists its modules and imports none.
- 8: one sentence says what is there.

## done criteria

None of the three files is empty, and each names what stands beside it.

## notes

The modules of each folder stand in more than one layer of `session-layers`. `text_measurement` is the lowest layer and the rest of `language_analysis/` is six above it. `session_management.state_folders` is below the catalog, and `sessions` at the top. `session_records.run_lineage` is below the records, and `current_record` above them. The form makes such a folder a collection.

A static scan of the load order, recorded in the deck, finds 114 names asked of a module still loading when these three have full faces, and none when they are collections.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Three files that held nothing, one concept.
