# Sprint 347 — finish `test_adversarial_pair.py` and `test_pair_coding.py`

---
id: 347
status: pending
phase: 1
pass_kind: architecture
---

## scope

`tests/examples/test_adversarial_pair.py` and `tests/examples/test_pair_coding.py` each open with one sentence saying what it tests, with no wave or sprint number.

## prerequisites

- none

## context_files

- `tests/examples/test_adversarial_pair.py`
- `tests/examples/test_pair_coding.py`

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

- `tests/examples/test_adversarial_pair.py`
- `tests/examples/test_pair_coding.py`

### Edits

`tests/examples/test_adversarial_pair.py`, line 3, old:

```python
"""Adversarial pair — CI structural + bound + determinism tests (Wave 13)."""
```

New:

```python
"""Tests that the adversarial pair refinement loop is bounded and deterministic."""
```

`tests/examples/test_pair_coding.py`, lines 3–8, old:

```python
"""Pair coding topology — CI MODE structural tests (Sprint 131).

Deterministic driver + navigator, asserting the wiring: the driver streams chunks in
instantiations, the navigator reviews each chunk (never itself), its Suggestion is staged
(substrate.InjectionApplied) and reaches the driver's NEXT instantiation's resolved input.
"""
```

New:

```python
"""Tests that pair coding starts a driver per chunk and routes each Suggestion to the next one."""
```

### Content assertions

- `grep -qxF '"""Tests that the adversarial pair refinement loop is bounded and deterministic."""' tests/examples/test_adversarial_pair.py` returns 0
- `grep -qxF '"""Tests that pair coding starts a driver per chunk and routes each Suggestion to the next one."""' tests/examples/test_pair_coding.py` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/examples/test_adversarial_pair.py tests/examples/test_pair_coding.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/examples/test_adversarial_pair.py tests/examples/test_pair_coding.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml tests/examples/test_adversarial_pair.py tests/examples/test_pair_coding.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/examples/test_adversarial_pair.py tests/examples/test_pair_coding.py` returns 0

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
