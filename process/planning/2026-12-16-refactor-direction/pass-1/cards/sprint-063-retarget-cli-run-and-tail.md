# Sprint 063 — `cli/run.py` and `cli/tail.py` leave `_support`

```yaml
---
id: 063
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `888e2f70`, whose source is that of `2f3fb7fc`. No card before this one changes either file.

## scope

Change the two imports in `src/substrate/cli/run.py` and the one in `src/substrate/cli/tail.py` that name `substrate._support`, or that take `RegistrationError` from `substrate.topology.registration`, so they name `substrate.exceptions`, `substrate.topology.exceptions` and `substrate.event`. The property to check: neither file contains `_support` or `topology.registration`.

## prerequisites

- 001 (`substrate.exceptions`), 002 (`RUN_FINALISED` in `substrate.event`), 010 (`substrate.topology.exceptions`)
- Deck order: this card runs after 053.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/cli/run.py` (108 lines)
- `src/substrate/cli/tail.py` (88 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the import lines below change: two lines in `run.py`, one in `tail.py`.
- The exit codes and the text each command prints do not change.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/cli/run.py`
- `src/substrate/cli/tail.py`

### Steps

1. In `src/substrate/cli/run.py`, change lines 14 and 16. Line 15, `from substrate.runtime.execution import Runtime`, stays.

   Old line 14, new line 14:

```python
from substrate._support.errors import BusLockedError, UnsupportedPlatformError
```
```python
from substrate.exceptions import BusLockedError, UnsupportedPlatformError
```

   Old line 16, new line 16:

```python
from substrate.topology.registration import RegistrationError
```
```python
from substrate.topology.exceptions import RegistrationError
```

2. In `src/substrate/cli/tail.py`, change line 12.

   Old:

```python
from substrate._support.kinds import RUN_FINALISED
```

   New:

```python
from substrate.event import RUN_FINALISED
```

### Content assertions

- `sh -c "! grep -qE '_support|topology\.registration' src/substrate/cli/run.py src/substrate/cli/tail.py"` returns 0.
- `grep -c '^from substrate.exceptions import BusLockedError, UnsupportedPlatformError$' src/substrate/cli/run.py` prints `1`.
- `grep -c '^from substrate.topology.exceptions import RegistrationError$' src/substrate/cli/run.py` prints `1`.
- `grep -c '^from substrate.event import RUN_FINALISED$' src/substrate/cli/tail.py` prints `1`.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate, substrate.exceptions as x, substrate.event as e, substrate.cli.run as u, substrate.cli.tail as t; assert u.BusLockedError is x.BusLockedError and u.UnsupportedPlatformError is x.UnsupportedPlatformError and u.RegistrationError is substrate.RegistrationError and t.RUN_FINALISED == e.RUN_FINALISED"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check .`
- `uv run --locked --extra dev --python 3.12 ruff format --check .`
- `uv run --locked --extra dev --python 3.12 mypy`
- `uv run --locked --extra dev --python 3.12 lint-imports`
- `uv run --locked --extra dev --python 3.12 python scripts/strip_comments.py --check`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/command_line/test_command_line.py tests/command_line/test_failure_surfacing.py tests/command_line/test_main_module.py -q`

## observation contract

- `uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py` returns 0 and its last line reads `12 of 12 records match their committed form`. No record changes by design.

## done criteria

Neither file names `_support` or `topology.registration`, and every command above returns 0.

## notes

- Two of the 109 importers outside the chunk. `run.py` is one of the nine files outside the chunk that took `RegistrationError` from `registration` (sprint 010, notes).
- `import substrate.cli.run as u` binds the submodule, not the click command it defines; run at `888e2f70`, `type(u).__name__` prints `module` for `run` and for `tail`.
- `substrate.cli` is the top layer of the import contract; the three new imports point at the bottom layer.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
