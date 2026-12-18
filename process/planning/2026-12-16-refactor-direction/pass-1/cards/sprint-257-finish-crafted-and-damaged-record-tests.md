# Sprint 257 — finish the crafted-record and damaged-record tests

---
id: 257
status: pending
phase: 1
pass_kind: architecture
---

## scope

Bring `tests/record/test_blob_path_traversal.py` and `tests/record/test_damage_inside_a_record.py` to the form: each opens with one plain sentence, and the second imports `CRCMismatchError` from `substrate.exceptions` and `SegmentDamagedError` from `substrate.record.exceptions`.

## prerequisites

- 004 (defines `CRCMismatchError` in `src/substrate/exceptions.py`)
- 005 (defines `SegmentDamagedError` in `src/substrate/record/exceptions.py`)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, sections "Errors (rule 6)" and "Docstrings (rule 8)"
- `tests/record/test_blob_path_traversal.py`
- `tests/record/test_damage_inside_a_record.py`

## signal contract

### Emits

none — behavior-preserving

### Consumes

- the context files

### Invariants

- No test is added, removed, skipped or weakened.

## artifact contract

### Files created

none

### Files modified

- `tests/record/test_blob_path_traversal.py`
- `tests/record/test_damage_inside_a_record.py`

### Edits

1. `tests/record/test_blob_path_traversal.py`, lines 3–8. Old:

```python
"""Security regression: a crafted record's $blob field must NOT path-traverse (review #20).

The reviewer's PoC: a record carrying `{"input_blob": {"$blob": "sha256:../../<abs path>"}}`
made `replay --level 2` read an arbitrary file (the digest was re-derived into a filesystem path
with no validation). A sha256 is always 64 lowercase hex; anything else must never become a path.
"""
```

New:

```python
"""Tests that a crafted record's `$blob` digest cannot reach a path outside the blob store."""
```

2. `tests/record/test_damage_inside_a_record.py`, lines 3–5. Old:

```python
"""A bad line with a good line after it is damage, not a torn tail (technical §3.3): every reader of
the open segment raises and no byte of the file changes. A torn tail, and a bad last line with
nothing after it, are cut as before."""
```

New:

```python
"""Tests that a bad line before a good one is damage that readers report, not a torn tail to cut."""
```

3. `tests/record/test_damage_inside_a_record.py`, line 15. Old:

```python
from substrate._support.errors import CRCMismatchError, SegmentDamagedError
```

New:

```python
from substrate.exceptions import CRCMismatchError
from substrate.record.exceptions import SegmentDamagedError
```

### Content assertions

Each line exits 0.

```sh
grep -Fq '`$blob` digest cannot reach a path outside the blob store."""' tests/record/test_blob_path_traversal.py
grep -Fxq '"""Tests that a bad line before a good one is damage that readers report, not a torn tail to cut."""' tests/record/test_damage_inside_a_record.py
grep -Fxq 'from substrate.exceptions import CRCMismatchError' tests/record/test_damage_inside_a_record.py
grep -Fxq 'from substrate.record.exceptions import SegmentDamagedError' tests/record/test_damage_inside_a_record.py
sh -c '! grep -q "review #20" tests/record/test_blob_path_traversal.py'
sh -c '! grep -q "_support" tests/record/test_damage_inside_a_record.py'
```

### Command exit codes

Each line exits 0.

```sh
uv run --locked --extra dev --python 3.12 ruff check tests/record/test_blob_path_traversal.py tests/record/test_damage_inside_a_record.py
uv run --locked --extra dev --python 3.12 ruff format --check tests/record/test_blob_path_traversal.py tests/record/test_damage_inside_a_record.py
uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml tests/record/test_blob_path_traversal.py tests/record/test_damage_inside_a_record.py
uv run --locked --extra dev --python 3.12 pytest tests/record/test_blob_path_traversal.py tests/record/test_damage_inside_a_record.py
```

## done criteria

Neither file names `_support`, each opens with its sentence, and both pass.

## notes

`test_damage_inside_a_record.py` patches `SEGMENT_MAX_BYTES` on `substrate.record.record_writer` (lines 144 and 247). The form makes that module the constant's home, so the patch still reaches the writer.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] No signal tag is named.
- [x] Assertions and commands run as written.
- [x] Not a functional or observation card; no observation contract is needed.
- [x] At most two files, one concept.
