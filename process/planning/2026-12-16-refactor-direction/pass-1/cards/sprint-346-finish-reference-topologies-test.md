# Sprint 346 — finish `tests/examples/spec_references/test_reference_topologies.py`

---
id: 346
status: pending
phase: 1
pass_kind: architecture
---

## scope

`tests/examples/spec_references/test_reference_topologies.py` opens with one sentence saying what it tests, with no requirement number and no section mark.

## prerequisites

- none

## context_files

- `tests/examples/spec_references/test_reference_topologies.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- `tests/examples/spec_references/test_reference_topologies.py`

### Invariants

- No test or assertion changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/examples/spec_references/test_reference_topologies.py`

### Edits

Lines 3–11, old:

```python
"""Reference topologies R-1/R-2/R-3 — CI MODE (product §8).

These run the three reference topologies with DETERMINISTIC stand-in Producers (no network,
reproducible) and assert the wiring each topology exists to exercise. CI mode proves the
WIRING and gates every commit; it deliberately does NOT stand in for the walkthrough (the
spec is explicit that CI mode alone "sanitizes away the thing each topology exists to
demonstrate" — the real adjudication/overlap is the walkthrough, run separately against
local LLMs and documented in docs/walkthroughs/). Here we assert structure: the right events
appear on the record in the right relationships."""
```

New:

```python
"""Tests the ensemble, pipeline and composed code-synthesis reference topologies in CI mode."""
```

### Content assertions

- `grep -qxF '"""Tests the ensemble, pipeline and composed code-synthesis reference topologies in CI mode."""' tests/examples/spec_references/test_reference_topologies.py` returns 0
- `sh -c '! grep -q "§" tests/examples/spec_references/test_reference_topologies.py'` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/examples/spec_references/test_reference_topologies.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/examples/spec_references/test_reference_topologies.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml tests/examples/spec_references/test_reference_topologies.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/examples/spec_references/test_reference_topologies.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

The file opens with its sentence and its tests pass.

## notes

none

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
