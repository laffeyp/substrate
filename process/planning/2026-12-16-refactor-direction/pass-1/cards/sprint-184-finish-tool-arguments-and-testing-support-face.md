---
id: 184
status: pending
phase: 1
pass_kind: architecture
---

# Sprint 184 — finish testing_support tool_arguments and the package face

## scope

Finish `src/substrate/testing_support/tool_arguments.py` and `src/substrate/testing_support/__init__.py`: each opens with one plain sentence, and the package imports the three names code outside it uses and lists them in `__all__`.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `src/substrate/testing_support/tool_arguments.py`
- `src/substrate/testing_support/__init__.py`
- `src/substrate/testing_support/assertions.py`
- `src/substrate/testing_support/calculator.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No module of `record/`, `runtime/`, `models/` or `tools/` imports `substrate.testing_support`, so the face closes no cycle.
- `from substrate.testing_support import runtime_faults` still gives the module: the face binds no name equal to one of its modules' names.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/testing_support/tool_arguments.py`
- `src/substrate/testing_support/__init__.py`

### Edits

**`src/substrate/testing_support/tool_arguments.py`**, lines 3–11. Old:

```
"""Doubles for a tool migrated to a typed args Struct (sprints 431-437).

A migrated tool's recorded `ToolCall.args` stays the positional list.
`assert_schema_matches_literal` pins `arguments_schema(tool.args_type)` to the tool's entry in the
schema fixture it is given (`tests/fixtures/tool_schemas_437.json`), the schema literal as it
stood before sprint 437 removed it. `observe` runs a model's named
arguments through `parse_tool_call` and the tool, and returns the recorded list with the result or
the exception type and text.
"""
```

New:

```
"""Helpers that check a tool's typed arguments: schema, decoding, recorded form and outcome."""
```

**`src/substrate/testing_support/__init__.py`**, whole file, lines 1–2. Old:

```
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
```

New:

```
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Test helpers substrate ships: record assertions, tool doubles, harness streams and faults."""

from .assertions import assert_event, assert_no_event
from .calculator import CALCULATOR

__all__ = ["CALCULATOR", "assert_event", "assert_no_event"]
```

### Content assertions

- `uv run --locked --extra dev --python 3.12 python -c "import sys; import substrate.testing_support as p; assert p.__all__ == ['CALCULATOR', 'assert_event', 'assert_no_event'] and all(hasattr(p, n) for n in p.__all__) and 'pytest' not in sys.modules"`
- `uv run --locked --extra dev --python 3.12 python -c "import types; from substrate.testing_support import runtime_faults; assert isinstance(runtime_faults, types.ModuleType)"`
- `grep -qxF "\"\"\"Helpers that check a tool's typed arguments: schema, decoding, recorded form and outcome.\"\"\"" src/substrate/testing_support/tool_arguments.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/testing_support/tool_arguments.py src/substrate/testing_support/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/testing_support/tool_arguments.py src/substrate/testing_support/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml src/substrate/testing_support/tool_arguments.py src/substrate/testing_support/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/testing_support/tool_arguments.py src/substrate/testing_support/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail -k "testing_support/tool_arguments.py or testing_support/__init__.py"` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/agents/tools tests/agents/tool_loop tests/kernel/test_cancel_before_start.py tests/kernel/test_hold_resumed_run_start.py tests/kernel/test_failure_frames.py` returns 0

## observation contract

None; the card changes no behavior.

## done criteria

The package imports and lists its three public names without importing `pytest`, and the checks above exit 0.

## notes

Outside the package and the tests, only `CALCULATOR` (`examples/tool_loop/calculator.py` and two substrate-ui scripts), `assert_event` and `assert_no_event` (substrate-ui's `substrate_boundary.py`) are imported. Every other name is used by tests alone and stays at its module path, where they import it. `calculator.py` already meets the form and gets no card.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
