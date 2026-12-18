# Sprint 260 — finish the inspection and record-comparator tests

---
id: 260
status: pending
phase: 1
pass_kind: architecture
---

## scope

Bring `tests/record/test_inspect.py` and `tests/record/test_record_comparator.py` to the form: each opens with one plain sentence, and the first imports `ProducerNotFound` and `SequenceOutOfRange` from `substrate.exceptions`.

## prerequisites

- 004 (defines `ProducerNotFound` and `SequenceOutOfRange` in `src/substrate/exceptions.py`)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, sections "Errors (rule 6)" and "Docstrings (rule 8)"
- `tests/record/test_inspect.py`
- `tests/record/test_record_comparator.py`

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

- `tests/record/test_inspect.py`
- `tests/record/test_record_comparator.py`

### Edits

1. `tests/record/test_inspect.py`, lines 3–6. Old:

```python
"""Inspection / provenance / divergence tests (technical §14).

Close conformance check 11 (provenance closure — no dangling ProducerIds),
check 12 (view-at fidelity), check 13 (divergence localization)."""
```

New:

```python
"""Tests provenance, `view_at`, `decisions_between` and first divergence over run records."""
```

2. `tests/record/test_inspect.py`, line 23. Old:

```python
from substrate._support.errors import ProducerNotFound, SequenceOutOfRange
```

New:

```python
from substrate.exceptions import ProducerNotFound, SequenceOutOfRange
```

3. `tests/record/test_record_comparator.py`, lines 3–19. Old:

```python
"""Sprint 359 — the all-frames, name-map record comparator.

`all_divergences(rec_a, rec_b, name_map)` is the sibling of `first_divergence`: it applies a
committed old->new name map to record A's names and returns EVERY post-mapping frame difference,
each naming the frame seq and the field, excluding exactly what `first_divergence` excludes
(run_id, instance ULIDs, `t`). This file is the card's observation contract, run for real:

  1. Two equivalent records -> empty list (a fresh round-robin run vs its committed record).
  2. One flipped payload field in a copy of the committed record -> the comparator names that
     frame seq and the field.
  3. A renamed producer in a copy + the matching map -> no difference; remove the map entry and
     the rename is reported, naming the field.

Plus the card invariant: an empty map's verdict equals `first_divergence is None`, in both
directions. The committed record is read-only; every mutation is on an in-memory deep copy
(`load_envelopes` accepts an iterable of envelopes), so no committed record is ever altered.
"""
```

New:

```python
"""Tests `all_divergences`, every frame difference between two records after a name map."""
```

### Content assertions

Each line exits 0.

```sh
grep -Fxq '"""Tests provenance, `view_at`, `decisions_between` and first divergence over run records."""' tests/record/test_inspect.py
grep -Fxq 'from substrate.exceptions import ProducerNotFound, SequenceOutOfRange' tests/record/test_inspect.py
grep -Fxq '"""Tests `all_divergences`, every frame difference between two records after a name map."""' tests/record/test_record_comparator.py
sh -c '! grep -q "_support" tests/record/test_inspect.py'
sh -c '! grep -q "Sprint 359" tests/record/test_record_comparator.py'
```

### Command exit codes

Each line exits 0.

```sh
uv run --locked --extra dev --python 3.12 ruff check tests/record/test_inspect.py tests/record/test_record_comparator.py
uv run --locked --extra dev --python 3.12 ruff format --check tests/record/test_inspect.py tests/record/test_record_comparator.py
uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml tests/record/test_inspect.py tests/record/test_record_comparator.py
uv run --locked --extra dev --python 3.12 pytest tests/record/test_inspect.py tests/record/test_record_comparator.py
```

## done criteria

Neither file names `_support`, each opens with its sentence, and both pass.

## notes

The imports at lines 241, 242 and 277 of `test_inspect.py` carry `noqa: E402` and pass the form's check today; they do not change.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] No signal tag is named.
- [x] Assertions and commands run as written.
- [x] Not a functional or observation card; no observation contract is needed.
- [x] At most two files, one concept.
