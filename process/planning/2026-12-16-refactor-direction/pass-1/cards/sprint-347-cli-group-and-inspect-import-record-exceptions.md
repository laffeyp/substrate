# Sprint 347 — `cli/__init__.py` and `cli/inspect.py` import the record's exceptions

```yaml
---
id: 347
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget (cross-package: `cli`). Written against substrate `fbddbee4` as cards 339–346 leave it.

## scope

Change the exceptions import of `src/substrate/cli/__init__.py` and `src/substrate/cli/inspect.py` to `substrate.record.exceptions`. The property to check: neither file imports from `substrate.exceptions`.

## prerequisites

- 339

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/cli/__init__.py` (47 lines)
- `src/substrate/cli/inspect.py` (91 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files below

### Invariants

- `process/signals/current.json` is not modified.
- Only the one import line in each file changes; the NOTE comment at `cli/__init__.py:5-6` stays.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/cli/__init__.py`
- `src/substrate/cli/inspect.py`

### Steps

1. In `src/substrate/cli/__init__.py`, change line 11.

   Old:

```python
from ..exceptions import CRCMismatchError, RecordGapError
```

   New:

```python
from ..record.exceptions import CRCMismatchError, RecordGapError
```

2. In `src/substrate/cli/inspect.py`, change line 11.

   Old:

```python
from substrate.exceptions import ProducerNotFound, SequenceOutOfRange
```

   New:

```python
from substrate.record.exceptions import ProducerNotFound, SequenceOutOfRange
```

### Content assertions

- `grep -qxF 'from ..record.exceptions import CRCMismatchError, RecordGapError' src/substrate/cli/__init__.py` returns 0.
- `grep -qxF 'from substrate.record.exceptions import ProducerNotFound, SequenceOutOfRange' src/substrate/cli/inspect.py` returns 0.
- `grep -qxF '# NOTE: what is the cli used for? I think this may be stalled out. Thats why substrate needs be' src/substrate/cli/__init__.py` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/cli/__init__.py src/substrate/cli/inspect.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/cli/__init__.py src/substrate/cli/inspect.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/cli/__init__.py src/substrate/cli/inspect.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/command_line/ -q`

## observation contract

- No record changes by design. Records, the full suite and project-wide gates run at chunk close (direction 25).

## done criteria

Both files import the record exceptions from their home, and every command above returns 0.

## notes

- Inventory instances O3 (`cli/__init__.py:11`) and O4 (`cli/inspect.py:11`). Both files belong to the `cli` package's chunk; the deck's "Cross-package" section names them.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
