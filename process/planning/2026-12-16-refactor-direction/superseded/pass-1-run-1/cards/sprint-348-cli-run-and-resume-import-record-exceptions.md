# Sprint 348 — `cli/resume.py` and `cli/run.py` import the record's exceptions

```yaml
---
id: 348
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget (cross-package: `cli`). Written against substrate `fbddbee4` as cards 339–347 leave it.

## scope

Change the exceptions import of `src/substrate/cli/resume.py` and `src/substrate/cli/run.py` to `substrate.record.exceptions`. The property to check: neither file imports from `substrate.exceptions`.

## prerequisites

- 339

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/cli/resume.py` (106 lines)
- `src/substrate/cli/run.py` (108 lines)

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

- `src/substrate/cli/resume.py`
- `src/substrate/cli/run.py`

### Steps

1. In `src/substrate/cli/resume.py`, change line 13; in `src/substrate/cli/run.py`, change line 14. Both lines are the same.

   Old:

```python
from substrate.exceptions import BusLockedError, UnsupportedPlatformError
```

   New:

```python
from substrate.record.exceptions import BusLockedError, UnsupportedPlatformError
```

### Content assertions

- `grep -qxF 'from substrate.record.exceptions import BusLockedError, UnsupportedPlatformError' src/substrate/cli/resume.py` returns 0.
- `grep -qxF 'from substrate.record.exceptions import BusLockedError, UnsupportedPlatformError' src/substrate/cli/run.py` returns 0.
- `sh -c "! grep -qF 'from substrate.exceptions import' src/substrate/cli/resume.py src/substrate/cli/run.py"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/cli/resume.py src/substrate/cli/run.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/cli/resume.py src/substrate/cli/run.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/cli/resume.py src/substrate/cli/run.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/command_line/ -q`

## observation contract

- No record changes by design. Records, the full suite and project-wide gates run at chunk close (direction 25).

## done criteria

Both files import the record exceptions from their home, and every command above returns 0.

## notes

- Inventory instances O5 (`cli/resume.py:13`) and O6 (`cli/run.py:14`). Cross-package: `cli`.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
