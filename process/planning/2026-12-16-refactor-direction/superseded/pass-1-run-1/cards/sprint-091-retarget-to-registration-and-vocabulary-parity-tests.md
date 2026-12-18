# Sprint 091 — `tests/kernel/test_to_registration.py` and `tests/kernel/test_vocabulary_parity.py` import from the new places

```yaml
---
id: 091
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `bac064fc`, whose source is that of `2f3fb7fc`. No card before this one changes either file.

## scope

Change the two imports in `tests/kernel/test_to_registration.py` that name `substrate.producer.embedded` or `substrate.producer.definition`, and the one in `tests/kernel/test_vocabulary_parity.py` that names `substrate._support.kinds`, so each names the module that holds the thing when pass 1 ends: `substrate.embedded`, `substrate.producer`, `substrate.event`. The property to check: neither file contains `substrate._support`, `producer.embedded` or `producer.definition`, `test_vocabulary_parity.py` still reads the module `substrate.runtime.lifecycle_events`, and both still collect and pass the same four tests.

## prerequisites

- 002 (`RESERVED_PREFIX` in `substrate.event`)
- 049 (`Embedded` in `substrate.embedded`), 051 (`Producer` in `substrate.producer`)
- Deck order: this card runs after 053. Card 116, which removes `producer/embedded.py`, names this card as a prerequisite.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/kernel/test_to_registration.py` (55 lines)
- `tests/kernel/test_vocabulary_parity.py` (74 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified; `test_vocabulary_parity.py` reads it and its twelve lifecycle tags still match the twelve Structs.
- Only the import lines below change; each file keeps its line count (55 and 74).
- No test is removed, skipped or renamed: each file keeps its two test functions.
- In `test_vocabulary_parity.py`, line 31, `import substrate.runtime.lifecycle_events as lifecycle`, stays: the test compares `__module__` against that module's name (inventory, S12), and the module does not move. In `test_to_registration.py`, line 18 (`substrate.topology.definition`) stays.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/kernel/test_to_registration.py`
- `tests/kernel/test_vocabulary_parity.py`

### Steps

1. In `tests/kernel/test_to_registration.py`, change lines 16–17.

   Old:

```python
from substrate.producer.embedded import Embedded
from substrate.producer.definition import Producer
```

   New:

```python
from substrate.embedded import Embedded
from substrate.producer import Producer
```

2. In `tests/kernel/test_vocabulary_parity.py`, change line 32.

   Old:

```python
from substrate._support.kinds import RESERVED_PREFIX
```

   New:

```python
from substrate.event import RESERVED_PREFIX
```

### Content assertions

- `sh -c "! grep -qE 'substrate\._support|producer\.embedded|producer\.definition' tests/kernel/test_to_registration.py tests/kernel/test_vocabulary_parity.py"` returns 0.
- `grep -c '^from substrate.embedded import Embedded$' tests/kernel/test_to_registration.py` prints `1`.
- `grep -c '^from substrate.producer import Producer$' tests/kernel/test_to_registration.py` prints `1`.
- `grep -c '^from substrate.event import RESERVED_PREFIX$' tests/kernel/test_vocabulary_parity.py` prints `1`.
- `grep -c '^import substrate.runtime.lifecycle_events as lifecycle$' tests/kernel/test_vocabulary_parity.py` prints `1`.
- `test "$(wc -l < tests/kernel/test_to_registration.py)" -eq 55 && test "$(wc -l < tests/kernel/test_vocabulary_parity.py)" -eq 74` returns 0.
- `grep -cE '^def test_' tests/kernel/test_to_registration.py` prints `2`; the same for `tests/kernel/test_vocabulary_parity.py` prints `2`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/kernel/test_to_registration.py tests/kernel/test_vocabulary_parity.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/kernel/test_to_registration.py tests/kernel/test_vocabulary_parity.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_to_registration.py tests/kernel/test_vocabulary_parity.py -q`

No `mypy` command: both changed files are under `tests/`, and `mypy` checks `src/substrate` only.

## observation contract

- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_to_registration.py tests/kernel/test_vocabulary_parity.py -q` reports `4 passed`.
- No record changes by design. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Neither test file names `substrate._support`, `producer.embedded` or `producer.definition`, both pass their four tests, and every command above returns 0.

## notes

- Two of the 109 importers outside the chunk. `test_to_registration.py` is one of the two importers of `substrate.producer.embedded` "Chunk 1c corrections" left to chunk 1d; card 092 moves the other.
- `Embedded` is in `substrate.embedded`, which sits one layer above the core in the import contract; a test module is outside the contracts, so the import is clean under `lint-imports`.
- `mypy` checks `src/substrate` only, so these two files are covered by `ruff` and by their own tests.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
