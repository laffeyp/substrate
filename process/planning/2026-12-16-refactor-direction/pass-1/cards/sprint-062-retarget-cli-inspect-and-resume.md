# Sprint 062 — `cli/inspect.py` and `cli/resume.py` import exceptions from the exceptions modules

```yaml
---
id: 062
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `888e2f70`, whose source is that of `2f3fb7fc`. No card before this one changes either file.

## scope

Change the one import in `src/substrate/cli/inspect.py` and the two in `src/substrate/cli/resume.py` that name `substrate._support.errors`, or that take `RegistrationError` from `substrate.topology.registration`, so they name `substrate.exceptions` and `substrate.topology.exceptions`. The property to check: neither file contains `_support` or `topology.registration`.

## prerequisites

- 001 (`substrate.exceptions`), 010 (`substrate.topology.exceptions`)
- Deck order: this card runs after 053.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/cli/inspect.py` (91 lines)
- `src/substrate/cli/resume.py` (106 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the import lines below change: one line in `inspect.py`, two in `resume.py`.
- The exit codes and the text each command prints do not change.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/cli/inspect.py`
- `src/substrate/cli/resume.py`

### Steps

1. In `src/substrate/cli/inspect.py`, change line 11.

   Old:

```python
from substrate._support.errors import ProducerNotFound, SequenceOutOfRange
```

   New:

```python
from substrate.exceptions import ProducerNotFound, SequenceOutOfRange
```

2. In `src/substrate/cli/resume.py`, change lines 13 and 15. Line 14, `from substrate.runtime.execution import Runtime`, stays.

   Old line 13, new line 13:

```python
from substrate._support.errors import BusLockedError, UnsupportedPlatformError
```
```python
from substrate.exceptions import BusLockedError, UnsupportedPlatformError
```

   Old line 15, new line 15:

```python
from substrate.topology.registration import RegistrationError
```
```python
from substrate.topology.exceptions import RegistrationError
```

### Content assertions

- `sh -c "! grep -qE '_support|topology\.registration' src/substrate/cli/inspect.py src/substrate/cli/resume.py"` returns 0.
- `grep -c '^from substrate.exceptions import ProducerNotFound, SequenceOutOfRange$' src/substrate/cli/inspect.py` prints `1`.
- `grep -c '^from substrate.exceptions import BusLockedError, UnsupportedPlatformError$' src/substrate/cli/resume.py` prints `1`.
- `grep -c '^from substrate.topology.exceptions import RegistrationError$' src/substrate/cli/resume.py` prints `1`.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate, substrate.exceptions as x, substrate.cli.inspect as i, substrate.cli.resume as r; assert i.ProducerNotFound is x.ProducerNotFound and r.BusLockedError is x.BusLockedError and r.RegistrationError is substrate.RegistrationError"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check .`
- `uv run --locked --extra dev --python 3.12 ruff format --check .`
- `uv run --locked --extra dev --python 3.12 mypy`
- `uv run --locked --extra dev --python 3.12 lint-imports`
- `uv run --locked --extra dev --python 3.12 python scripts/strip_comments.py --check`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/command_line/test_command_line.py tests/command_line/test_failure_surfacing.py tests/command_line/test_damaged_record.py -q`

## observation contract

- `uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py` returns 0 and its last line reads `12 of 12 records match their committed form`. No record changes by design.

## done criteria

Neither file names `_support` or `topology.registration`, and every command above returns 0.

## notes

- Two of the 109 importers outside the chunk. `resume.py` is one of the nine files outside the chunk that took `RegistrationError` from `registration` (sprint 010, notes).
- `import substrate.cli.inspect as i` binds the submodule, not the click command of the same name that the submodule defines; run at `888e2f70`, `type(i).__name__` prints `module` for `inspect` and for `resume`.
- `substrate.cli` is the top layer of the import contract; both new imports point at the bottom layer.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
