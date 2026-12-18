# Sprint 262 — finish the read-range and record-writer tests

---
id: 262
status: pending
phase: 1
pass_kind: architecture
---

## scope

Bring `tests/record/test_read_range.py` and `tests/record/test_record_writer.py` to the form: each imports `RecordGapError` from `substrate.exceptions` and opens with one plain sentence.

## prerequisites

- 004 (defines `RecordGapError` in `src/substrate/exceptions.py`)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, sections "Errors (rule 6)" and "Docstrings (rule 8)"
- `tests/record/test_read_range.py`
- `tests/record/test_record_writer.py`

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

- `tests/record/test_read_range.py`
- `tests/record/test_record_writer.py`

### Edits

1. `tests/record/test_read_range.py`, line 3. Old:

```python
"""K268: read a seq range of a record without reading the whole record."""
```

New:

```python
"""Tests reading a seq range of a record without reading the whole record."""
```

2. `tests/record/test_read_range.py`, line 13. Old:

```python
from substrate._support.errors import RecordGapError
```

New:

```python
from substrate.exceptions import RecordGapError
```

3. `tests/record/test_record_writer.py`, lines 3–6. Old:

```python
"""Tests for the run record writer/reader/recovery (technical §3, §5).

Covers conformance check 16 (torn-tail recovery) in miniature and the
manifest-is-advisory / segments-are-authoritative invariant (§3.5)."""
```

New:

```python
"""Tests the record writer: segment rolling, torn-tail recovery, and gaps found on read."""
```

4. `tests/record/test_record_writer.py`, line 11. Old:

```python
from substrate._support.errors import RecordGapError
```

New:

```python
from substrate.exceptions import RecordGapError
```

### Content assertions

Each line exits 0.

```sh
grep -Fxq '"""Tests reading a seq range of a record without reading the whole record."""' tests/record/test_read_range.py
grep -Fxq 'from substrate.exceptions import RecordGapError' tests/record/test_read_range.py
grep -Fxq '"""Tests the record writer: segment rolling, torn-tail recovery, and gaps found on read."""' tests/record/test_record_writer.py
grep -Fxq 'from substrate.exceptions import RecordGapError' tests/record/test_record_writer.py
sh -c '! grep -q "_support" tests/record/test_read_range.py tests/record/test_record_writer.py'
```

### Command exit codes

Each line exits 0.

```sh
uv run --locked --extra dev --python 3.12 ruff check tests/record/test_read_range.py tests/record/test_record_writer.py
uv run --locked --extra dev --python 3.12 ruff format --check tests/record/test_read_range.py tests/record/test_record_writer.py
uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml tests/record/test_read_range.py tests/record/test_record_writer.py
uv run --locked --extra dev --python 3.12 pytest tests/record/test_read_range.py tests/record/test_record_writer.py
```

## done criteria

Neither file names `_support`, each opens with its sentence, and both pass.

## notes

Both files patch `SEGMENT_MAX_BYTES` on `substrate.record.record_writer`, the home the form gives the constant.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] No signal tag is named.
- [x] Assertions and commands run as written.
- [x] Not a functional or observation card; no observation contract is needed.
- [x] At most two files, one concept.
