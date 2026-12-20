---
id: 074
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 074 — the face of the tools names the runner

## scope

`src/substrate_tools/__init__.py` exports `ToolRunner`, `ToolOutput` and `ToolOutcome`.

## prerequisites

- 073 (writes the module)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate_tools/__init__.py`, as card 061 leaves it
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Package faces"

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No name leaves the face.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate_tools/__init__.py`

### Edits

Line numbers are those of the file at `de6c351f`; card 061 changes only the name of the package.

Line 3. Old:

```python
"""Exports the `Tool` type, the suite and inspect builders, the task table and argument helpers."""
```

New:

```python
"""The tools a model can call, the runner that runs them, and what reads a model's call."""
```

Lines 8–10. Old:

```python
from substrate_tools.record_tools import make_inspect_record
from substrate_tools.shell_tool import kill_process_group
```

New:

```python
from substrate_tools.record_tools import make_inspect_record
from substrate_tools.runner import ToolOutcome, ToolOutput, ToolRunner
from substrate_tools.shell_tool import kill_process_group
```

Lines 48–51, in `__all__`. Old:

```python
    "ToolCancelledError",
    "ToolContext",
    "arguments_schema",
```

New:

```python
    "ToolCancelledError",
    "ToolContext",
    "ToolOutcome",
    "ToolOutput",
    "ToolRunner",
    "arguments_schema",
```

### Content assertions

- `uv run --locked --extra dev --python 3.12 python -c 'import substrate_tools as tools; assert {"ToolOutcome", "ToolOutput", "ToolRunner"} < set(tools.__all__); assert all(hasattr(tools, name) for name in tools.__all__)'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate_tools/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate_tools/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate_tools` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 5: the session and the tool loop, both outside the package, use the runner, and the two other names are the types it gives.

## done criteria

`from substrate_tools import ToolRunner` works.

## notes

None.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
