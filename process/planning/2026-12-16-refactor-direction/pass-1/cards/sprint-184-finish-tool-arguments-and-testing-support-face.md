---
id: 184
status: pending
phase: 1
pass_kind: architecture
---

# Sprint 184 — finish testing_support tool_arguments; the package lists its modules

## scope

Finish `src/substrate/testing_support/tool_arguments.py` and `src/substrate/testing_support/__init__.py`: each opens with one plain sentence, and the package, a collection of independent modules, lists its twelve module names in `__all__` and imports none of them.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `../standards/python-form.md`, rule 5
- `src/substrate/testing_support/tool_arguments.py`
- `src/substrate/testing_support/__init__.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `testing_support/__init__.py` imports nothing, so using one helper loads no other.
- Every importer names the module it wants, so every import works as before.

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
"""Holds the test helpers, each a module that is imported by its own name."""

__all__ = [
    "assertions",
    "background_task_start",
    "calculator",
    "claude_harness_lines",
    "claude_token_texts",
    "exception_repr_sites",
    "harness_stream_replay",
    "responders",
    "runtime_faults",
    "time_budget",
    "tool_argument_tables",
    "tool_arguments",
]
```

### Content assertions

- `uv run --locked --extra dev --python 3.12 python -c "import pkgutil, substrate.testing_support as p; assert sorted(m.name for m in pkgutil.iter_modules(p.__path__)) == p.__all__"`
- `uv run --locked --extra dev --python 3.12 python -c "import sys, substrate.testing_support.calculator; assert 'pytest' not in sys.modules and 'substrate.testing_support.runtime_faults' not in sys.modules"`
- `sh -c '! grep -qE "^(import|from) " src/substrate/testing_support/__init__.py'`
- `grep -qxF "\"\"\"Helpers that check a tool's typed arguments: schema, decoding, recorded form and outcome.\"\"\"" src/substrate/testing_support/tool_arguments.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/testing_support/tool_arguments.py src/substrate/testing_support/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/testing_support/tool_arguments.py src/substrate/testing_support/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml src/substrate/testing_support/tool_arguments.py src/substrate/testing_support/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/testing_support/tool_arguments.py src/substrate/testing_support/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail -k "testing_support/tool_arguments.py or testing_support/__init__.py"` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/agents/tools tests/agents/tool_loop tests/kernel/test_cancel_before_start.py tests/kernel/test_hold_resumed_run_start.py` returns 0

## observation contract

None; the card changes no behavior.

## done criteria

The package states its twelve modules and loads none of them, and the checks above exit 0.

## notes

The one name imported from the package itself, in either repository, is `runtime_faults`, which is a module: `from substrate.testing_support import runtime_faults` loads it. Every other importer names a module path. The shipped example `examples/tool_loop/calculator.py` imports `substrate.testing_support.calculator`, and so needs no `pytest`. `calculator.py` already meets the form and gets no card.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
