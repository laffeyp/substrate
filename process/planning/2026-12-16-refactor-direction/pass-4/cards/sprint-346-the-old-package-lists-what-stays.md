---
id: 346
status: pending
phase: 4
pass_kind: architecture
---

# Sprint 346 — the old package lists what stays in it

## scope

`src/substrate/examples/__init__.py` lists the three modules substrate-ui imports, and comment 18 goes from it. `src/substrate/examples/README.md`, whose place `examples/README.md` has taken, is removed.

## prerequisites

- 322 (the new guide)
- 334, 335, 337 (take the old guide out of the runbook and the README)

## context_files

- `../standards/python-form.md`, rule 5
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "What pass 4 changes in the tree above"
- `src/substrate/examples/__init__.py`
- `src/substrate/examples/README.md`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `best_of_n_verified`, `fanout_review`, `research_sweep`, `manifests/` and `templates/` do not change.
- The old modules can still be imported by their own names until their cards remove them.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/examples/__init__.py`
- `src/substrate/examples/README.md`, removed

### Edits

**`src/substrate/examples/__init__.py`**, line 3 to the end of the file: the docstring, the comment that begins `# NOTE: This is poorly organized` and ends `refactor right now?`, and `__all__` with its 16 names. New:

```python
"""Lists the three example modules Substrate UI imports, each by its own name."""

__all__ = ["best_of_n_verified", "fanout_review", "research_sweep"]
```

**`src/substrate/examples/README.md`**: `git rm` the file.

### Content assertions

- `sh -c '! grep -n "NOTE" src/substrate/examples/__init__.py'`
- `sh -c '! git grep -n "src/substrate/examples/README" -- ":!process"'`
- `uv run --locked --extra dev --python 3.12 python -c "import substrate.examples as e; assert e.__all__ == ['best_of_n_verified', 'fanout_review', 'research_sweep']"`

### Command exit codes

- `git rm src/substrate/examples/README.md` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/examples/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/examples/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 5: a collection lists its modules and imports none.

## done criteria

The list names what stays until pass 5, and comment 18 has been carried out.

## notes

The comment asks for examples that are "runnable basically on the command line", each "within its own file, clearly organized with the entry point according to standard Python". `examples/` is the answer, so the comment goes (direction 7).

The list is shortened before the modules go, so that no later card changes this file. The structure test asks that every listed name is a module, and not that every module is listed.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
