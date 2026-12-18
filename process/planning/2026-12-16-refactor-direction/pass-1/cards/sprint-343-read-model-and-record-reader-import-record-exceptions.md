# Sprint 343 — `read_model.py` and `record_reader.py` import the record's exceptions

```yaml
---
id: 343
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `fbddbee4` as cards 339–342 leave it.

## scope

Change the exceptions import of `src/substrate/record/read_model.py` and `src/substrate/record/record_reader.py` from `..exceptions` to the record's own `.exceptions`. The property to check: neither file imports from `..exceptions`.

## prerequisites

- 339

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/record/read_model.py` (223 lines)
- `src/substrate/record/record_reader.py` (330 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files below

### Invariants

- `process/signals/current.json` is not modified.
- Only the one import line in each file changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/record/read_model.py`
- `src/substrate/record/record_reader.py`

### Steps

1. In `src/substrate/record/read_model.py`, change line 43.

   Old:

```python
from ..exceptions import ProducerNotFound, RecordIncompleteError, UnsupportedFrameVersion
```

   New:

```python
from .exceptions import ProducerNotFound, RecordIncompleteError, UnsupportedFrameVersion
```

2. In `src/substrate/record/record_reader.py`, change line 18.

   Old:

```python
from ..exceptions import CRCMismatchError, RecordGapError, TornFrameError
```

   New:

```python
from .exceptions import CRCMismatchError, RecordGapError, TornFrameError
```

### Content assertions

- `sh -c "! grep -qE '^from \.\.exceptions import' src/substrate/record/read_model.py src/substrate/record/record_reader.py"` returns 0.
- `grep -qxF 'from .exceptions import ProducerNotFound, RecordIncompleteError, UnsupportedFrameVersion' src/substrate/record/read_model.py` returns 0.
- `grep -qxF 'from .exceptions import CRCMismatchError, RecordGapError, TornFrameError' src/substrate/record/record_reader.py` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/record/read_model.py src/substrate/record/record_reader.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/record/read_model.py src/substrate/record/record_reader.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/record/read_model.py src/substrate/record/record_reader.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/record/ tests/kernel/test_attach.py tests/kernel/test_resume.py -q`

## observation contract

- No record changes by design. Records, the full suite and project-wide gates run at chunk close (direction 25).

## done criteria

Both files import their exceptions from `record/exceptions.py`, and every command above returns 0.

## notes

- Inventory instances I5 (`read_model.py:43`) and I6 (`record_reader.py:18`).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
