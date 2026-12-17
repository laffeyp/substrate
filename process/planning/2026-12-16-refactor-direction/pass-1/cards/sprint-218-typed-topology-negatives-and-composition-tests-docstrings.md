# Sprint 218 — the typed-topology negatives and the composition tests open with one plain sentence

```yaml
---
id: 218
status: pending
phase: 1
pass_kind: docs
---
```

Kind: docstring. Written against substrate `76feb96b`. Card 076 changes lines 21 and 23 of `tests/kernel/typed_topology_negatives.py` (60 lines kept). Card 092 changes import lines of `tests/library/test_composition.py` (393 lines kept), and planned card 149 (not written) retargets its `ViewName` import. None touches the docstrings quoted below.

## scope

Replace the module docstrings of `tests/kernel/typed_topology_negatives.py` (which cites sprint 365 and design review r3) and `tests/library/test_composition.py` (which cites technical §20 and conformance check 7) with one plain sentence each, saying what the file holds or tests. The property to check: each file's module docstring is one line, equal to the sentence below; `test_composition.py` passes its sixteen tests, and the mypy test that reads the negatives module still passes.

## prerequisites

- 076 (`typed_topology_negatives.py` stays 60 lines; lines 3–13 are as quoted in step 1)
- 092 and planned 149 (import lines of `test_composition.py` only; lines 3–7 are as quoted in step 2)
- Deck order: after 217.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/kernel/typed_topology_negatives.py` (60 lines)
- `tests/library/test_composition.py` (393 lines at `76feb96b`)
- `tests/kernel/test_typed_topology.py`, function `test_four_wiring_mistakes_rejected_by_mypy` (the one test that reads the negatives module)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the files above

### Invariants

- `process/signals/current.json` is not modified.
- Lines 1–2, the license header, are not changed in either file. Neither file has a NOTE comment.
- The four deliberate type errors in `typed_topology_negatives.py` (`n1`, `n2`, `n3`, `n5`) are not touched. The mypy test looks for message fragments, not line numbers, so moving them up ten lines changes nothing it checks.
- Only the docstring lines below change. No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/kernel/typed_topology_negatives.py`
- `tests/library/test_composition.py`

### Steps

1. In `tests/kernel/typed_topology_negatives.py`, replace lines 3–13.

   Old:

```python
"""Four wiring mistakes the typed declaration turns into mypy --strict errors (sprint 365,
the observation contract's second leg). This module is NOT collected by pytest (its name
does not start with test_) and NOT part of the mypy gate (the gate checks src/substrate only); it
holds deliberate type errors, run through mypy by tests/kernel/test_typed_topology.py, which asserts
each mistake is flagged on its line. Adapted from the prototype's negative.py.

The four are, from the design review r3 "Test rewrite of the ensemble topology": an input
mapping returning the wrong type for the started Producer; a predicate reading a misspelled
event field; a View value used as the wrong type; a Trigger starting a Producer with a
different input type.
"""
```

   New:

```python
"""Holds four Trigger wiring mistakes for a test to check that `mypy --strict` rejects each."""
```

   The file is then 50 lines; the blank line and `from __future__ import annotations` follow unchanged.

2. In `tests/library/test_composition.py`, replace lines 3–7.

   Old:

```python
"""Composition tests — substrate as a Producer (technical §20; conformance check 7).

Check 7: an embedded substrate exports ONLY mapped kinds; inner control-plane (substrate.*)
events do NOT cross; outer congestion blocks at the boundary. Plus inner-failure surfacing
and a nested-depth smoke test."""
```

   New:

```python
"""Tests a Topology embedded as a Producer: exported kinds, inner records and inner failures."""
```

   The file loses four lines (389 if 149 keeps its count); the blank line and `from enum import StrEnum` follow unchanged.

### Content assertions

- `sed -n 3p tests/kernel/typed_topology_negatives.py` prints `"""Holds four Trigger wiring mistakes for a test to check that `mypy --strict` rejects each."""`.
- `sed -n 3p tests/library/test_composition.py` prints `"""Tests a Topology embedded as a Producer: exported kinds, inner records and inner failures."""`.
- `test "$(wc -l < tests/kernel/typed_topology_negatives.py | tr -d ' ')" = 50` returns 0.
- `sed -n 4p tests/library/test_composition.py` prints an empty line, and `sed -n 5p tests/library/test_composition.py` prints `from enum import StrEnum`.
- `sh -c "! grep -qiE 'sprint|design review|§|check 7' tests/kernel/typed_topology_negatives.py tests/library/test_composition.py"` returns 0.
- `head -1 tests/kernel/typed_topology_negatives.py tests/library/test_composition.py | grep -c SPDX` prints `2`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/kernel/typed_topology_negatives.py tests/library/test_composition.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/kernel/typed_topology_negatives.py tests/library/test_composition.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/library/test_composition.py "tests/kernel/test_typed_topology.py::test_four_wiring_mistakes_rejected_by_mypy" -q`

No `mypy` gate command: both files are under `tests/`, and the gate checks `src/substrate` only; the third command runs `mypy --strict` over the negatives module through its test.

## observation contract

- The pytest command reports `17 passed` (16 and 1), as at `76feb96b`.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both files open, after the license header, with one plain sentence, and every command above returns 0.

## notes

- Gap B of the review, entries 129 and 130 of the list in `DECK-chunk-1.md`. The sentence says what the file holds or tests when pass 1 ends (deck Settled 9). The negatives module is not a test module (pytest does not collect it), so its sentence says what it holds.
- `ruff check` lints the negatives module (ruff does not type-check), and it exits 0 at `76feb96b`.
- `W505` holds docstrings to 100 columns; both new lines are within it (92 and 96).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
