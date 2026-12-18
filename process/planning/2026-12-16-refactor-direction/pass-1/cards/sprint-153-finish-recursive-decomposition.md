# Sprint 153 — `recursive_decomposition.py` opens with one plain sentence

---
id: 153
status: pending
phase: 1
pass_kind: architecture
---

## scope

Replace the module docstring of `src/substrate/examples/recursive_decomposition.py`, which cites a sprint and a kernel decision, with one plain sentence. The property to check: the structure test passes on the module.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `src/substrate/examples/recursive_decomposition.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- Only the docstring changes; the example's committed run record does not.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/examples/recursive_decomposition.py`, lines 3–21. Old:

```python
"""Recursive decomposition topology — planner spawning solvers spawning solvers (Sprint 132).

A planner Producer emits N subtask events; ONE Trigger (PerEvent) on the subtask kind fires a
solver Producer per subtask; a solver may itself emit further subtask events that the SAME
Trigger matches — at any depth, with no per-depth registration (the substrate's recursive-
Trigger property, kernel Decision #17). A depth-budget Trigger gates the recursion: a subtask
proposed beyond `max_depth` does NOT spawn a solver; instead a guard Producer emits a typed
DepthBudgetExceeded event, so the bound is on the log, not silent.

This is the demonstration LangGraph structurally cannot do: its graph is declared statically,
so an unbounded, data-dependent spawn tree has no static shape to declare. Here the tree falls
out of one recursive Trigger and a budget predicate.

DepthBudgetExceeded is an APPLICATION-level kind, not a reserved substrate.* kind (answering
's open question): the runtime cannot know a topology's budget, so the bound is the
topology's to declare and emit. The recursion is bounded BY THE TOPOLOGY (the spawn Trigger's
predicate), verifiable by reading the record — the runaway-prevention test proves a solver that
tries to recurse past the budget is stopped at the boundary.
"""
```

New:

```python
"""A planner's subtasks fire solvers that may spawn further subtasks, up to a depth budget."""
```

### Content assertions

- `sh -c "! grep -qE 'Sprint 132|Decision #' src/substrate/examples/recursive_decomposition.py"`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/examples/recursive_decomposition.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/examples/recursive_decomposition.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml src/substrate/examples/recursive_decomposition.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/examples/recursive_decomposition.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail -k "examples/recursive_decomposition.py"` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/examples/test_recursive_decomposition.py tests/examples/test_recursive_decomposition_declared.py` returns 0

## done criteria

The module opens with one plain sentence and its tests pass.

## notes

None.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] `Emits` invents no tag.
- [x] The artifact contract is gradable.
- [x] No observation contract needed: behavior-preserving.
- [x] At most two files, one concept.
