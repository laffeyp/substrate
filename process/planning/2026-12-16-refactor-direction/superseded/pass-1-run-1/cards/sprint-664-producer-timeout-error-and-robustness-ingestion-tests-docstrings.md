# Sprint 664 — `test_producer_timeout_error.py` and `test_robustness_ingestion.py` open with one plain sentence

```yaml
---
id: 664
status: pending
phase: 1
pass_kind: docs
---
```

Kind: docstring. Written against substrate `fbddbee4`. Cards 086 and 088, built at `fbddbee4`, changed import lines of the two files; no card after `fbddbee4` changes either file.

## scope

Replace the module docstrings of `tests/kernel/test_producer_timeout_error.py` (lines 3–10, which cite "lens audit F014" and a scratchpad probe) and `tests/kernel/test_robustness_ingestion.py` (lines 3–6, which cite "Priority-1" and "the external-review findings") with one plain sentence each, saying what the file tests. The property to check: each file's module docstring is the one line below, cites no audit or review, and both test files pass.

## prerequisites

- none

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/kernel/test_producer_timeout_error.py` (67 lines)
- `tests/kernel/test_robustness_ingestion.py` (96 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the docstring lines change; no code changes, and no test is removed or skipped.

## artifact contract

### Files created

- none

### Files modified

- `tests/kernel/test_producer_timeout_error.py`
- `tests/kernel/test_robustness_ingestion.py`

### Steps

1. In `tests/kernel/test_producer_timeout_error.py`, replace lines 3–10 (eight lines, from `"""A Producer whose own code raises TimeoutError fails like any other Producer.` to the closing `"""`) with this line:

```python
"""Tests that a TimeoutError raised by a Producer's own code is an ordinary Producer failure."""
```

   Line 4 is then blank and line 5 `from __future__ import annotations`. The file is then 60 lines.

2. In `tests/kernel/test_robustness_ingestion.py`, replace lines 3–6.

   Old:

```python
"""Priority-1 robustness tests: the sanitize-or-log cluster, blob offload, persistent
locking, trigger-level logical cooldown, view-failure finalisation, and the empty-View
registration guard. These cover the external-review findings — every ingestion point
that accepts user values must record an event or sanitize, never crash the writer."""
```

   New:

```python
"""Tests that values a record cannot hold are logged or stored as blobs, never crash the writer."""
```

   Line 4 is then blank and line 5 `import math`. The file is then 93 lines.

### Content assertions

- `sed -n 3p tests/kernel/test_producer_timeout_error.py` prints `"""Tests that a TimeoutError raised by a Producer's own code is an ordinary Producer failure."""`.
- `sed -n 3p tests/kernel/test_robustness_ingestion.py` prints `"""Tests that values a record cannot hold are logged or stored as blobs, never crash the writer."""`.
- `test -z "$(sed -n 4p tests/kernel/test_producer_timeout_error.py)" && test -z "$(sed -n 4p tests/kernel/test_robustness_ingestion.py)"` returns 0.
- `test "$(wc -l < tests/kernel/test_producer_timeout_error.py | tr -d ' ')" = 60 && test "$(wc -l < tests/kernel/test_robustness_ingestion.py | tr -d ' ')" = 93` returns 0.
- `sh -c "! grep -niE 'audit|F014|scratchpad|priority-1|external-review' tests/kernel/test_producer_timeout_error.py tests/kernel/test_robustness_ingestion.py"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/kernel/test_producer_timeout_error.py tests/kernel/test_robustness_ingestion.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/kernel/test_producer_timeout_error.py tests/kernel/test_robustness_ingestion.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_producer_timeout_error.py tests/kernel/test_robustness_ingestion.py -q`

No `mypy` command: the files are under `tests/`.

## observation contract

- The pytest command passes as at `fbddbee4` (two and nine tests).
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Each file opens, after its licence header, with the one sentence above, and every command above returns 0.

## notes

- Inventory: `DECK-chunk-2-remaining.md`, rows B-5 and B-6 (docstrings that cite an audit finding or a review, as "review #N" does under deck Settled G3). Each sentence is under 100 columns (`W505`).
- `test_robustness_ingestion.py` imports `tests.kernel.robustness_topologies`, which card 647 gives a docstring; neither card changes a line the other changes.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
