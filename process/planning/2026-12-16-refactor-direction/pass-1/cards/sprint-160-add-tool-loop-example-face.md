# Sprint 160 — `examples/tool_loop/` becomes a package that states its one module

---
id: 160
status: pending
phase: 1
pass_kind: architecture
---

## scope

Create `src/substrate/examples/tool_loop/__init__.py`, whose `__all__` names its one module, `calculator`, and which imports nothing; and replace the docstring of `calculator.py`, whose first line is a heading, with one plain sentence. The property to check: ruff reports no `INP001` on `calculator.py`, and importing the package loads no other `substrate.examples` module.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `../standards/python-form.md`, rules 5, 8 and 11
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, section "Package faces (rule 5)"
- `src/substrate/examples/tool_loop/calculator.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- `from substrate.examples.tool_loop import calculator` still gives the module (`tests/support/tool_loop.py:11`).
- In `calculator.py` only the docstring changes. Its import of `substrate.testing_support.calculator` at line 25 is by module path, so it works when `testing_support/__init__.py` imports nothing.
- `src/substrate/examples/tool_loop/records/` is untouched.

## artifact contract

### Files created

- `src/substrate/examples/tool_loop/__init__.py`, whole content:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Lists the one tool-loop example, the calculator, which is imported by its module name."""

__all__ = ["calculator"]
```

### Files modified

- `src/substrate/examples/tool_loop/calculator.py`, lines 3–7. Old:

```python
"""The calculator example: add and mul as tools, and the two model steps that drive them.

`model_step` is the deterministic policy: a scripted list of (tool, arguments) calls, or add 2 and
3 then multiply the sum by 4. `walkthrough_model_step` hands the same tools to a real local model.
"""
```

New:

```python
"""Builds two model steps for the calculator tools: a scripted one and one that asks a model."""
```

### Content assertions

- `uv run --locked --extra dev --python 3.12 python -c "import sys, substrate.examples.tool_loop as p; assert p.__all__ == ['calculator']; assert 'substrate.examples.tool_loop.calculator' not in sys.modules"`
- `uv run --locked --extra dev --python 3.12 python -c "from substrate.examples.tool_loop import calculator; calculator.model_step()"`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/examples/tool_loop/__init__.py src/substrate/examples/tool_loop/calculator.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/examples/tool_loop/__init__.py src/substrate/examples/tool_loop/calculator.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml src/substrate/examples/tool_loop/__init__.py src/substrate/examples/tool_loop/calculator.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/examples/tool_loop/__init__.py src/substrate/examples/tool_loop/calculator.py` returns 0
- `uv run --locked --extra dev --python 3.12 lint-imports` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail -k "examples/tool_loop"` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/agents/tool_loop/test_tool_loop.py tests/agents/tool_loop/test_tool_loop_declared.py` returns 0

## done criteria

The folder is a package that names its one module, and the tool-loop tests pass.

## notes

- No code outside the package and its tests imports a name of `calculator.py`, so by the form's rule on faces no function of it belongs in the face. Its users import the module itself, which rule 5 covers: the face lists the module's name and imports nothing.
- `lint-imports` runs here because the import graph skips a folder without an `__init__.py`: this card brings `calculator.py` into the graph for the first time. The contract "production code imports no test support" does not list `substrate.examples` as a source.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] `Emits` invents no tag.
- [x] The artifact contract is gradable.
- [x] No observation contract needed: behavior-preserving.
- [x] At most two files, one concept.
