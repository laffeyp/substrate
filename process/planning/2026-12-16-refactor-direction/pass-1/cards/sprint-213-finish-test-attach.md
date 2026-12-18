# Sprint 213 — finish `tests/kernel/test_attach.py`

---
id: 213
status: pending
phase: 1
pass_kind: docs
---

## scope

`tests/kernel/test_attach.py` opens with one sentence saying what it tests, with no section mark or requirement number.

## prerequisites

- none

## context_files

- `tests/kernel/test_attach.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- `tests/kernel/test_attach.py`

### Invariants

- No line below the module docstring changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/kernel/test_attach.py`

### Edits

Lines 3–8, old:

```python
"""Live-attach follower tests (technical §13, F-PERS-4).

The follower is read-only by construction: it never opens a file for write, never takes
the lock, never signals the writer. These tests exercise (a) reading a closed record,
(b) following a record across simulated growth (partial tail ignored until complete), and
(c) the read-only guarantee (no .lock created, segment bytes + mtime unchanged)."""
```

New:

```python
"""Tests that the live-attach follower reads a run record in order without writing to it."""
```

### Content assertions

- `grep -qxF '"""Tests that the live-attach follower reads a run record in order without writing to it."""' tests/kernel/test_attach.py` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/kernel/test_attach.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/kernel/test_attach.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml tests/kernel/test_attach.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/kernel/test_attach.py` returns 0

## observation contract

Not required: `pass_kind: docs`.

## done criteria

The file opens with its sentence and its tests pass.

## notes

Line 82 patches `SEGMENT_MAX_BYTES` on `substrate.record.record_writer`. The form defines the constant in that module, so the patch holds before and after the `core` cards.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
