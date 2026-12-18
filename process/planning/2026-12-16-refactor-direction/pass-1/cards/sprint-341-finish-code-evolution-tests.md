# Sprint 341 — finish `test_code_evolution.py` and `test_code_evolution_declared.py`

---
id: 341
status: pending
phase: 1
pass_kind: architecture
---

## scope

`tests/examples/test_code_evolution.py` and `tests/examples/test_code_evolution_declared.py` each open with one sentence saying what it tests, with no sprint number.

## prerequisites

- none

## context_files

- `tests/examples/test_code_evolution.py`
- `tests/examples/test_code_evolution_declared.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the two files above

### Invariants

- No test or assertion changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/examples/test_code_evolution.py`
- `tests/examples/test_code_evolution_declared.py`

### Edits

`tests/examples/test_code_evolution.py`, lines 3–10, old:

```python
"""code_evolution — the evolutionary loop's decisions (pure) + the topology wiring (integration).

The EA decisions (selection, terminate-at-budget, exhaust, stagnation) are a PURE function, tested
directly and exhaustively. The topology run is an outcome-deterministic smoke test (CI responders
draft a fixed correct genome; the loop must run its generations, select on cost, and reach a
terminal) — the real claim (does evolution lower cost vs best-of-N) needs real models and the assay,
not this.
"""
```

New:

```python
"""Tests the decisions of the code evolution loop, its AST cost and a CI run of its topology."""
```

`tests/examples/test_code_evolution_declared.py`, lines 3–8, old:

```python
"""Sprint 383 — code_evolution is a frozen ``Topology`` declaration.

code_evolution has no committed `ci_mode` record. It authors from primitives (it owns its
Spawn/Genome/Fitness vocabulary), so the declaration is checked directly: its shape, and a fresh CI
run's terminal `Evolved` cost against the genome's real AST cost.
"""
```

New:

```python
"""Tests that code evolution is a Topology whose CI run reaches the real cost of its genome."""
```

### Content assertions

- `grep -qxF '"""Tests the decisions of the code evolution loop, its AST cost and a CI run of its topology."""' tests/examples/test_code_evolution.py` returns 0
- `grep -qxF '"""Tests that code evolution is a Topology whose CI run reaches the real cost of its genome."""' tests/examples/test_code_evolution_declared.py` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/examples/test_code_evolution.py tests/examples/test_code_evolution_declared.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/examples/test_code_evolution.py tests/examples/test_code_evolution_declared.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml tests/examples/test_code_evolution.py tests/examples/test_code_evolution_declared.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/examples/test_code_evolution.py tests/examples/test_code_evolution_declared.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

Both files open with their sentence and their tests pass.

## notes

none

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
