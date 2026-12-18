# Sprint 350 — finish `test_golden_master.py` and `test_examples_are_declarations.py`

---
id: 350
status: pending
phase: 1
pass_kind: architecture
---

## scope

`tests/examples/test_golden_master.py` and `tests/examples/test_examples_are_declarations.py` each open with one sentence on one line saying what it tests, with no sprint number.

## prerequisites

- none

## context_files

- `tests/examples/test_golden_master.py`
- `tests/examples/test_examples_are_declarations.py`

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

- `tests/examples/test_golden_master.py`
- `tests/examples/test_examples_are_declarations.py`

### Edits

`tests/examples/test_golden_master.py`, lines 3–17, old:

```python
"""Sprint 360 — the Golden Master over the committed CI-mode records of the examples.

A fresh `ci_mode` run is `first_divergence`-equivalent to the record committed under its
`examples/<name>/records/ci_mode.record/`. The committed records are the master; a change to an
example's frames fails this test until `uv run python scripts/gen_topology_records.py`
regenerates and re-commits that record.

The list is DRAWN FROM DISK, not hand-typed, so a dropped example is caught two ways: the count
assertion (exactly ten) and the directory-vs-factory cross-check (every record directory has a
CI configuration and vice versa). `tool_loop` keeps its record under `examples/` too, and is
checked by the agent library's own golden master.

Equivalence is 359's comparator with an empty name map; the card's invariant that it agrees with
`first_divergence` is asserted alongside every comparison.
"""
```

New:

```python
"""Tests that a fresh run of each CI configuration matches its example's committed record."""
```

`tests/examples/test_examples_are_declarations.py`, lines 3–4, old:

```python
"""Every example whose record is committed is a `Topology` declaration, and the set is the eleven
(ten examples and the code_review pattern)."""
```

New:

```python
"""Tests that there are eleven CI configurations and that each one builds a Topology."""
```

### Content assertions

- `grep -qxF "\"\"\"Tests that a fresh run of each CI configuration matches its example's committed record.\"\"\"" tests/examples/test_golden_master.py` returns 0
- `grep -qxF '"""Tests that there are eleven CI configurations and that each one builds a Topology."""' tests/examples/test_examples_are_declarations.py` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/examples/test_golden_master.py tests/examples/test_examples_are_declarations.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/examples/test_golden_master.py tests/examples/test_examples_are_declarations.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml tests/examples/test_golden_master.py tests/examples/test_examples_are_declarations.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/examples/test_golden_master.py tests/examples/test_examples_are_declarations.py` returns 0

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
