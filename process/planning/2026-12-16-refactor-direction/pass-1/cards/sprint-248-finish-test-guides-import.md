# Sprint 248 — finish `tests/library/test_guides_import.py`

---
id: 248
status: pending
phase: 1
pass_kind: docs
---

## scope

`tests/library/test_guides_import.py` opens with one whole sentence on its first line saying what it tests.

## prerequisites

- none

## context_files

- `tests/library/test_guides_import.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- `tests/library/test_guides_import.py`

### Invariants

- No line below the module docstring changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/library/test_guides_import.py`

### Edits

Lines 3–4, old:

```python
"""Each import of this package that a guide's Python block shows resolves, so a reader who copies
the block does not meet a module that has gone."""
```

New:

```python
"""Tests that the `substrate` imports in the Python blocks of three guides resolve."""
```

### Content assertions

- `grep -qxF '"""Tests that the `substrate` imports in the Python blocks of three guides resolve."""' tests/library/test_guides_import.py` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/library/test_guides_import.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/library/test_guides_import.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml tests/library/test_guides_import.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/library/test_guides_import.py` returns 0

## observation contract

Not required: `pass_kind: docs`.

## done criteria

The file opens with its sentence and its tests pass.

## notes

Line 15 finds `docs/` from `parents[2]`. The form moves the file up to `tests/`, where the repository is `parents[1]`; the closing card that moves it changes line 15.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
