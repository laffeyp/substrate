# Sprint 162 — `examples/__init__.py` lists its modules and imports none

---
id: 162
status: pending
phase: 1
pass_kind: architecture
---

## scope

Give `src/substrate/examples/__init__.py` a docstring of one sentence and an `__all__` that lists every module and subpackage of `examples/` by name, with no import. The property to check: `__all__` equals the modules and subpackages on disk, and importing `game_of_life` loads no `substrate.models` module.

## prerequisites

- 160 (creates `src/substrate/examples/tool_loop/__init__.py`, which makes `tool_loop` a subpackage)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `../standards/python-form.md`, rule 5
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, section "Package faces (rule 5)"
- `src/substrate/examples/__init__.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- The file imports nothing, so importing one example loads no other.
- The `NOTE` comment block, lines 5–28, stays word for word.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/examples/__init__.py`, lines 1–5. Old:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey


# NOTE: This is poorly organized.... I'm not aware of a reason to have the entry points outside of
```

New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Holds the example topologies, each a module or subpackage that is imported by its own name."""

# NOTE: This is poorly organized.... I'm not aware of a reason to have the entry points outside of
```

- The same file, line 28 as it stands before the edit above, the last line of the file. Old:

```python
# refactor right now?
```

New:

```python
# refactor right now?

__all__ = [
    "adversarial_pair",
    "best_of_n_verified",
    "ci_configurations",
    "code_evolution",
    "conversation",
    "debate",
    "fanout_review",
    "game_of_life",
    "intel_asymmetry",
    "natural_conversation",
    "pair_coding",
    "prisoners_dilemma",
    "recursive_decomposition",
    "research_sweep",
    "spec_references",
    "tool_loop",
]
```

### Content assertions

- `uv run --locked --extra dev --python 3.12 python -c "import pkgutil, substrate.examples as p; assert sorted(m.name for m in pkgutil.iter_modules(p.__path__)) == p.__all__"`
- `uv run --locked --extra dev --python 3.12 python -c "import sys, substrate.examples.game_of_life; assert not [m for m in sys.modules if m.startswith('substrate.models')]"`
- `sh -c "! grep -qE '^(import|from) ' src/substrate/examples/__init__.py"`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/examples/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/examples/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml src/substrate/examples/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/examples/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail -k "examples/__init__.py"` returns 0

## done criteria

The package states its 16 names and loads none of them.

## notes

- Source: the Python tutorial, "Importing * From a Package", which lists submodule names in `__all__`.
- The folders `debate/`, `game_of_life_glider/` and the like hold only run records, and `manifests/` and `templates/` only data. None has an `__init__.py`, so none is a subpackage.
- `game_of_life` is the example that loads no `substrate.models` module today, so it shows the rule holds.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] `Emits` invents no tag.
- [x] The artifact contract is gradable.
- [x] No observation contract needed: behavior-preserving.
- [x] At most two files, one concept.
