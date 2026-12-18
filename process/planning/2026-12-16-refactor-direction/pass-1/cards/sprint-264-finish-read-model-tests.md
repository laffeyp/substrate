# Sprint 264 — finish the read-model tests

---
id: 264
status: pending
phase: 1
pass_kind: architecture
---

## scope

Bring `tests/record/test_record_read_model.py` and `tests/record/test_record_sources_agree.py` to the form: each opens with one plain sentence, and the first imports its four `_support` names from the homes the form gives them.

## prerequisites

- 004 (defines `ProducerNotFound` in `src/substrate/exceptions.py`)
- 012 (creates `src/substrate/event/kinds.py`)
- 019 (defines `BLOB_THRESHOLD_BYTES` in `src/substrate/runtime/payload_resolution.py`)
- 028 (defines `ViewName` in `src/substrate/view/definition.py`)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, sections "Errors (rule 6)", "Imports of `_support` outside the library" and "Docstrings (rule 8)"
- `tests/record/test_record_read_model.py`
- `tests/record/test_record_sources_agree.py`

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

- `tests/record/test_record_read_model.py`
- `tests/record/test_record_sources_agree.py`

### Edits

1. `tests/record/test_record_read_model.py`, lines 3–9. Old:

```python
"""Sprint 457 (stage 10, A1): `Record`, the read model over the log.

Additive: nothing but this test reads `Record` yet. The checks run against the committed
fan-out-and-cancel record (typed events, the firing index, `explain` parity with
`explain_producer`), the committed record that holds all twelve lifecycle kinds, and a built
record that carries a blob Claim Check (resolved by default, raw through `events_raw`).
"""
```

New:

```python
"""Tests `Record`, the read model that gives the events of a run record as typed Structs."""
```

2. `tests/record/test_record_read_model.py`, lines 23–24. Old:

```python
from substrate._support.limits import BLOB_THRESHOLD_BYTES
from substrate._support.kinds import LIFECYCLE_KINDS
```

New:

```python
from substrate.runtime.payload_resolution import BLOB_THRESHOLD_BYTES
from substrate.event.kinds import LIFECYCLE_KINDS
```

3. `tests/record/test_record_read_model.py`, lines 28–30. Old:

```python
from substrate.view.definition import View
from substrate._support.names import ViewName
from substrate._support.errors import ProducerNotFound
```

New:

```python
from substrate.view.definition import View, ViewName
from substrate.exceptions import ProducerNotFound
```

4. `tests/record/test_record_sources_agree.py`, lines 3–9. Old:

```python
"""Sprint 459 (stage 10, A3): `run_graph`, `replay`, `assert_replayable`, `view_at` and
`decisions_between` read through `Record`.

Each gives one result for an opened `Record`, a record path and an envelope list, on every
record the record tests write themselves; and a held `Record` is
read once.
"""
```

New:

```python
"""Tests that projections give one result for a `Record`, a record path and an envelope list."""
```

### Content assertions

Each line exits 0.

```sh
grep -Fxq '"""Tests `Record`, the read model that gives the events of a run record as typed Structs."""' tests/record/test_record_read_model.py
grep -Fxq 'from substrate.runtime.payload_resolution import BLOB_THRESHOLD_BYTES' tests/record/test_record_read_model.py
grep -Fxq 'from substrate.event.kinds import LIFECYCLE_KINDS' tests/record/test_record_read_model.py
grep -Fxq 'from substrate.view.definition import View, ViewName' tests/record/test_record_read_model.py
grep -Fxq 'from substrate.exceptions import ProducerNotFound' tests/record/test_record_read_model.py
grep -Fxq '"""Tests that projections give one result for a `Record`, a record path and an envelope list."""' tests/record/test_record_sources_agree.py
sh -c '! grep -q "_support" tests/record/test_record_read_model.py'
sh -c '! grep -q "Sprint 459" tests/record/test_record_sources_agree.py'
```

### Command exit codes

Each line exits 0.

```sh
uv run --locked --extra dev --python 3.12 ruff check tests/record/test_record_read_model.py tests/record/test_record_sources_agree.py
uv run --locked --extra dev --python 3.12 ruff format --check tests/record/test_record_read_model.py tests/record/test_record_sources_agree.py
uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml tests/record/test_record_read_model.py tests/record/test_record_sources_agree.py
uv run --locked --extra dev --python 3.12 pytest tests/record/test_record_read_model.py tests/record/test_record_sources_agree.py
```

## done criteria

Neither file names `_support`, each opens with its sentence, and both pass.

## notes

None.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] No signal tag is named.
- [x] Assertions and commands run as written.
- [x] Not a functional or observation card; no observation contract is needed.
- [x] At most two files, one concept.
