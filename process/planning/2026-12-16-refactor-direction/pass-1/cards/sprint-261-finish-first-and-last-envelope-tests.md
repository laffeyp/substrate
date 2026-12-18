# Sprint 261 — finish the first-envelope and last-envelope tests

---
id: 261
status: pending
phase: 1
pass_kind: architecture
---

## scope

Bring `tests/record/test_read_first_envelope.py` and `tests/record/test_read_last_envelope.py` to the form: each opens with one plain sentence, and the first imports `RUN_STARTED` from `substrate.event.kinds`.

## prerequisites

- The core card (001–060) that creates `src/substrate/event/kinds.py`.

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, sections "Imports of `_support` outside the library" and "Docstrings (rule 8)"
- `tests/record/test_read_first_envelope.py`
- `tests/record/test_read_last_envelope.py`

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

- `tests/record/test_read_first_envelope.py`
- `tests/record/test_read_last_envelope.py`

### Edits

1. `tests/record/test_read_first_envelope.py`, lines 2–4. Old:

```python
# Copyright (C) 2026 Peter Laffey

from pathlib import Path
```

New:

```python
# Copyright (C) 2026 Peter Laffey
"""Tests that `read_first_envelope` reads only a record's first frame."""

from pathlib import Path
```

2. `tests/record/test_read_first_envelope.py`, line 30, inside `test_read_first_envelope_reads_only_the_first_frame`. Old:

```python
    from substrate._support.kinds import RUN_STARTED
```

New:

```python
    from substrate.event.kinds import RUN_STARTED
```

3. `tests/record/test_read_last_envelope.py`, line 3. Old:

```python
"""`read_last_envelope`: the record's tail from its last frame (lens audit F310)."""
```

New:

```python
"""Tests reading a record's last envelope, skipping a cut final frame."""
```

### Content assertions

Each line exits 0.

```sh
grep -Fq '"""Tests that `read_first_envelope` reads only a record' tests/record/test_read_first_envelope.py
grep -Fxq '    from substrate.event.kinds import RUN_STARTED' tests/record/test_read_first_envelope.py
grep -Fq 'last envelope, skipping a cut final frame."""' tests/record/test_read_last_envelope.py
sh -c '! grep -q "_support" tests/record/test_read_first_envelope.py'
sh -c '! grep -q "F310" tests/record/test_read_last_envelope.py'
```

### Command exit codes

Each line exits 0.

```sh
uv run --locked --extra dev --python 3.12 ruff check tests/record/test_read_first_envelope.py tests/record/test_read_last_envelope.py
uv run --locked --extra dev --python 3.12 ruff format --check tests/record/test_read_first_envelope.py tests/record/test_read_last_envelope.py
uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml tests/record/test_read_first_envelope.py tests/record/test_read_last_envelope.py
uv run --locked --extra dev --python 3.12 pytest tests/record/test_read_first_envelope.py tests/record/test_read_last_envelope.py
```

## done criteria

Neither file names `_support`, each opens with its sentence, and both pass.

## notes

The import inside the function stays there: the form does not apply `PLC0415` to `tests/`.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] No signal tag is named.
- [x] Assertions and commands run as written.
- [x] Not a functional or observation card; no observation contract is needed.
- [x] At most two files, one concept.
