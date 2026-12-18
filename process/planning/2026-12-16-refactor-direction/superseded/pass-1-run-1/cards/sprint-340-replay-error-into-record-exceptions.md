# Sprint 340 — `ReplayError` into the record's exceptions module

```yaml
---
id: 340
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: fold. Written against substrate `fbddbee4` as card 339 leaves it.

## scope

Move `class ReplayError(SubstrateError)` from `src/substrate/record/replay.py` to the end of `src/substrate/record/exceptions.py`; `replay.py` imports it back under the same name. The property to check: `substrate.record.replay.ReplayError is substrate.record.exceptions.ReplayError is substrate.ReplayError`, and `replay.py` defines no class whose name ends in `Error`.

## prerequisites

- 339

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/record/replay.py` (239 lines)
- `src/substrate/record/exceptions.py` (as card 339 creates it)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- `src/substrate/record/replay.py`, `src/substrate/record/exceptions.py`

### Invariants

- `process/signals/current.json` is not modified.
- The docstring of `replay.py` (lines 3–26) is not touched here; card 367 replaces it.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/record/exceptions.py`
- `src/substrate/record/replay.py`

### Steps

1. Append to the end of `src/substrate/record/exceptions.py`, after `class SequenceOutOfRange(SubstrateError):` and its `    pass`, two blank lines and:

```python
class ReplayError(SubstrateError):
    pass
```

2. In `src/substrate/record/replay.py`, delete lines 47–50: `class ReplayError(SubstrateError):`, `    pass`, and the two blank lines after it, so that line 44 `ReplayLevel = Literal["1", "2", "3a", "3b"]` is followed by two blank lines and `class HashMismatch(Struct, frozen=True):`.
3. In the same file, change line 39.

   Old:

```python
from ..exceptions import CRCMismatchError, RecordIncompleteError, SubstrateError
```

   New (two lines):

```python
from ..exceptions import CRCMismatchError, RecordIncompleteError
from .exceptions import ReplayError as ReplayError
```

4. `uv run --locked --extra dev --python 3.12 ruff format src/substrate/record/exceptions.py src/substrate/record/replay.py`.

### Content assertions

- `grep -qxF 'class ReplayError(SubstrateError):' src/substrate/record/exceptions.py` returns 0.
- `sh -c "! grep -qE '^class [A-Za-z]*Error|SubstrateError' src/substrate/record/replay.py"` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate, substrate.record.replay as r, substrate.record.exceptions as e, substrate.exceptions as x; assert r.ReplayError is e.ReplayError is substrate.ReplayError and issubclass(e.ReplayError, x.SubstrateError)"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/record/exceptions.py src/substrate/record/replay.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/record/exceptions.py src/substrate/record/replay.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/record/exceptions.py src/substrate/record/replay.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/record/test_replay.py tests/kernel/test_error_hierarchy.py tests/test_public_api.py -q`

## observation contract

- No record changes by design. Records, the full suite and project-wide gates run at chunk close (direction 25).

## done criteria

`ReplayError` is defined once, in `record/exceptions.py`, `replay.py` re-exports it, and every command above returns 0.

## notes

- Inventory instance E13. The `as ReplayError` form keeps `substrate.record.replay.ReplayError` an export under `mypy --strict` (deck chunk 1, Settled 6) while `src/substrate/__init__.py:97`, `tests/kernel/test_error_hierarchy.py:17` and `tests/record/test_replay.py:20` still import it from `replay`; cards 346 and 350 move them and card 358 drops the alias.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
