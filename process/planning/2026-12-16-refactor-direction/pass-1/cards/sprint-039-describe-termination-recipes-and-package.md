# Sprint 039 — `termination/recipes.py` and `termination/__init__.py` open with one plain sentence

```yaml
---
id: 039
status: pending
phase: 1
pass_kind: docs
---
```

Kind: fold (a description replaces a history; a missing description is written). Written against substrate `2f3fb7fc`.

## scope

Replace the module docstring of `src/substrate/termination/recipes.py` (6 lines) with one plain sentence, and give `src/substrate/termination/__init__.py`, which has none, a one-sentence docstring. The property to check: each file's docstring is one line and cites no stage, sprint, section mark, round, decision or amendment.

## prerequisites

- none

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/termination/recipes.py`, lines 1–10
- `src/substrate/termination/__init__.py` (27 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the docstrings change; the imports and `__all__` of `termination/__init__.py` are untouched.
- The path `substrate.termination.recipes`, which substrate-ui imports, does not change.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/termination/recipes.py`
- `src/substrate/termination/__init__.py`

### Steps

1. In `src/substrate/termination/recipes.py`, replace lines 3–8 (from `"""The standard TerminationPolicy recipes (kernel §8; F-TERM-1, F-LIFE-2).` to the line holding only `"""`) with this one line:

```python
"""The standard TerminationPolicy recipes: named constructors over Decision and TermContext."""
```

2. In `src/substrate/termination/__init__.py`, line 3 is blank and line 4 is `from .policy import Decision, TermContext, TerminationPolicy, quiescence`. Put the docstring on line 3 and keep one blank line under it, so lines 3–5 read:

```python
"""TerminationPolicy and the standard recipes built on it."""

from .policy import Decision, TermContext, TerminationPolicy, quiescence
```

### Content assertions

- `grep -cF '"""The standard TerminationPolicy recipes: named constructors over Decision and TermContext."""' src/substrate/termination/recipes.py` prints `1`.
- `sed -n 3p src/substrate/termination/__init__.py` prints `"""TerminationPolicy and the standard recipes built on it."""`.
- For each of the two paths, `uv run --locked --extra dev --python 3.12 python -c "import ast, re, sys; d = ast.get_docstring(ast.parse(open(sys.argv[1]).read())); assert d and '\n' not in d and not re.search(r'stage [0-9]|sprint [0-9]|§|round [0-9]|decision #|amendment|r[0-9]+:', d, re.I)" <path>` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate.termination as t; assert len(t.__all__) == 11"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/termination/recipes.py src/substrate/termination/__init__.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/termination/recipes.py src/substrate/termination/__init__.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/termination/recipes.py src/substrate/termination/__init__.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/command_line/test_command_line.py tests/kernel/test_cancel_others.py tests/kernel/test_resume.py -q`

## observation contract

- No record changes by design. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both files open with the sentence given, and every command above returns 0.

## notes

- Inventory instances D25 and D23. `termination/` stays a package of two modules through pass 1 (deck, Settled 2), and its `__init__.py` already imports and lists the package's eleven names.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
