---
id: 454
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 454 — four folders list their modules

*Committed in substrate-ui.*

## scope

`topologies/`, and in `topologies/session/` the folders `build_and_review_runs/`, `session_inputs/` and `turn_execution/`, each have a face that says in one sentence what the folder holds and lists its modules in `__all__`. None imports a module.

## prerequisites

- 429, 443, 451 (add the modules `exceptions`, `input_producer` and `report_topology`)

## context_files

- `../standards/python-form.md`, rule 5
- `../sdd-kit-3/AGENTS.md`
- `../substrate/process/planning/2026-12-16-refactor-direction/FORM-substrate-ui.md`, "Faces"
- `.importlinter`, the contract `session-layers`
- the four `__init__.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Importing one of the four folders loads none of its modules.

## artifact contract

### Files created

- none

### Files modified

- `topologies/__init__.py`
- `topologies/session/build_and_review_runs/__init__.py`
- `topologies/session/session_inputs/__init__.py`
- `topologies/session/turn_execution/__init__.py`
- `WORKING_AGREEMENT.md`, one row

### Edits

1. **`topologies/__init__.py`**, the whole file. New; its comment goes (comment 28):

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The topologies this program runs: the session, a conversation with a model."""

__all__ = ["session"]
```

2. **`topologies/session/build_and_review_runs/__init__.py`**, which is empty. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The builds and reviews a session starts: each a session of its own, held by its caller."""

__all__ = [
    "build",
    "report",
    "report_topology",
    "review",
    "run_specification",
    "run_table",
    "run_tool",
    "start",
]
```

3. **`topologies/session/session_inputs/__init__.py`**, which is empty. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""What reaches a session from outside: its input Producer, saves, interrupts and attachments."""

__all__ = ["append", "attachments", "cancel_wait", "input_producer", "interrupt"]
```

4. **`topologies/session/turn_execution/__init__.py`**, which is empty. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""A turn as the program runs it: the queue, the worker thread, the running turns, the errors."""

__all__ = ["dispatcher", "exceptions", "handles", "queue", "runtime_setup", "threads"]
```

5. **`WORKING_AGREEMENT.md`**, the row of the session runs package. Old:

```
| The session runs package's marker | `topologies/session/build_and_review_runs/__init__.py` | Empty. Makes the folder importable, so `importlib.resources.files("topologies.session.build_and_review_runs")` reaches the review styles; holds no code and writes no state. |
```

New:

```
| The face of a folder whose modules stand in more than one layer of `session-layers` | `topologies/session/build_and_review_runs/__init__.py`, `session_inputs/__init__.py`, `turn_execution/__init__.py` | Says what the folder holds and lists its modules in `__all__`, and imports none: a lower module of the folder would load the higher ones, and through them itself. Importers name the module. |
```

### Content assertions

- Each face lists the modules that stand beside it, and loads none:

```
uv run --project . python - <<'PY'
import ast
from pathlib import Path

SESSION = Path("topologies/session")
for folder in (
    Path("topologies"),
    SESSION / "build_and_review_runs",
    SESSION / "session_inputs",
    SESSION / "turn_execution",
):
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
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select D104,D400,F401 topologies/__init__.py topologies/session/build_and_review_runs/__init__.py topologies/session/session_inputs/__init__.py topologies/session/turn_execution/__init__.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check topologies/__init__.py topologies/session/build_and_review_runs/__init__.py topologies/session/session_inputs/__init__.py topologies/session/turn_execution/__init__.py` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python scripts/check_server_refs.py` returns 0
- `uv run --project . python -m pytest tests/orchestration/test_modules_import_alone.py tests/orchestration/session_runs/test_review.py tests/test_server_faults.py -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior. `test_review.py` reads the review styles through `importlib.resources`, by the name of the package.

## rules

- 5: a folder that is a collection lists its modules and imports none.
- 8: one sentence says what is there.

## done criteria

None of the four files is empty, and each names what stands beside it.

## notes

The modules of the three folders stand in more than one layer. `session_inputs.input_producer` is below the dispatcher, and `append` above it. `turn_execution.runtime_setup` is below the rest of its folder. `build_and_review_runs` has three layers. The form makes such a folder a collection.

`topologies/` holds one package, which its face does not load: `server.py` and the tests ask for the folder alone.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Four files that held nothing, one concept.
