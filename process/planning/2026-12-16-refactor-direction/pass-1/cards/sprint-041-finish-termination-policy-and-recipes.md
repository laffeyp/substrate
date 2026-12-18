# Sprint 041 — finish `termination/policy.py` and `termination/recipes.py`

---
id: 041
status: pending
phase: 1
pass_kind: architecture
---

## scope

`src/substrate/termination/policy.py` and `src/substrate/termination/recipes.py` each open with one plain sentence. The checkable property: both pass the form checks.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Docstrings"
- `src/substrate/termination/policy.py`
- `src/substrate/termination/recipes.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- no line below either docstring changes

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/termination/policy.py`
- `src/substrate/termination/recipes.py`

### Edits

`src/substrate/termination/policy.py`, lines 3–10, old:

```python
"""TerminationPolicy + the standard recipe set (kernel §8; F-TERM-1, F-LIFE-2).

A TerminationPolicy interprets the run state (the just-processed event, the
completion/failure counts, quiescence) into a Decision. The contract is the callback;
the recipes ship on top as named convenience functions (kernel §8). Per-Producer and
per-run scoping compose per the kernel; v0.1 ships the run-scoped recipes the
reference topologies need.
"""
```

New:

```python
"""TerminationPolicy, the Decision it returns, the context it reads, and the quiescence policy."""
```

`src/substrate/termination/recipes.py`, lines 3–8, old:

```python
"""The standard TerminationPolicy recipes (kernel §8; F-TERM-1, F-LIFE-2).

Named convenience constructors built on the kernel primitives `Decision`, `TermContext` and
`TerminationPolicy` (`termination/policy.py`). v0.1 ships the run-scoped recipes the reference
topologies need.
"""
```

New:

```python
"""The standard TerminationPolicy recipes: named constructors over Decision and TermContext."""
```

### Content assertions

- `sh -c '! grep -q "§" src/substrate/termination/policy.py src/substrate/termination/recipes.py'` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/termination/policy.py src/substrate/termination/recipes.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/termination/policy.py src/substrate/termination/recipes.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml src/substrate/termination/policy.py src/substrate/termination/recipes.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/termination/policy.py src/substrate/termination/recipes.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail -k "termination/policy.py or termination/recipes.py"` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/kernel/test_cancel_others.py tests/kernel/test_resume.py tests/kernel/test_runtime.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

Both files meet the form, and the checks return 0.

## notes

none

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
