# Sprint 084 — `tests/kernel/test_lifecycle_structs.py` and `tests/kernel/test_liveness.py` import from the new places

```yaml
---
id: 084
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `bac064fc`, whose source is that of `2f3fb7fc`. No card before this one changes either file.

## scope

Change the two imports in `tests/kernel/test_lifecycle_structs.py` that name `substrate._support.kinds` or `substrate._support.encoding`, and the one in `tests/kernel/test_liveness.py` that names `substrate.producer.definition`, so each names the module that holds the thing when pass 1 ends: `substrate.event`, `substrate.encoding`, `substrate.producer`. The property to check: neither file contains `substrate._support` or `producer.definition`, `test_lifecycle_structs.py` still imports the module `substrate.runtime.lifecycle_events` by name, and both still collect and pass the same 30 tests.

## prerequisites

- 002 (the kind constants and `InvalidReason`, `RunFailureReason` in `substrate.event`), 005 (`canonical_bytes` in `substrate.encoding`)
- 051 (`Producer` in `substrate.producer`)
- Deck order: this card runs after 053.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/kernel/test_lifecycle_structs.py` (430 lines)
- `tests/kernel/test_liveness.py` (135 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the import lines below change; each file keeps its line count (430 and 135).
- No test is removed, skipped or renamed: `test_lifecycle_structs.py` keeps its four test functions (one parametrized over 24 cases), `test_liveness.py` its three.
- In `test_lifecycle_structs.py`, line 19, `from substrate.runtime import lifecycle_events as lifecycle`, stays: `runtime/lifecycle_events.py` keeps its place (inventory, T3). Line 38, `from substrate.event import ProducerRef`, stays. The fifteen names inside the parentheses of lines 20–36 (lines 21–35) stay as they are.
- In `test_liveness.py`, lines 22, 26 and 27 (`from substrate.trigger import ...`) and 23–24 stay.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/kernel/test_lifecycle_structs.py`
- `tests/kernel/test_liveness.py`

### Steps

1. In `tests/kernel/test_lifecycle_structs.py`, change line 20, the first line of a parenthesised import of fifteen names that closes with `)` at line 36. Lines 21–36 stay.

   Old:

```python
from substrate._support.kinds import (
```

   New:

```python
from substrate.event import (
```

2. In the same file, change line 37.

   Old:

```python
from substrate._support.encoding import canonical_bytes
```

   New:

```python
from substrate.encoding import canonical_bytes
```

3. In `tests/kernel/test_liveness.py`, change line 25.

   Old:

```python
from substrate.producer.definition import Producer
```

   New:

```python
from substrate.producer import Producer
```

### Content assertions

- `sh -c "! grep -qE 'substrate\._support|producer\.definition' tests/kernel/test_lifecycle_structs.py tests/kernel/test_liveness.py"` returns 0.
- `sed -n '20p' tests/kernel/test_lifecycle_structs.py` prints `from substrate.event import (`.
- `sed -n '36p' tests/kernel/test_lifecycle_structs.py` prints `)`.
- `grep -c '^from substrate.encoding import canonical_bytes$' tests/kernel/test_lifecycle_structs.py` prints `1`.
- `grep -c '^from substrate.runtime import lifecycle_events as lifecycle$' tests/kernel/test_lifecycle_structs.py` prints `1`.
- `grep -c '^from substrate.producer import Producer$' tests/kernel/test_liveness.py` prints `1`.
- `test "$(wc -l < tests/kernel/test_lifecycle_structs.py)" -eq 430 && test "$(wc -l < tests/kernel/test_liveness.py)" -eq 135` returns 0.
- `grep -cE '^(async )?def test_' tests/kernel/test_lifecycle_structs.py` prints `4`; the same for `tests/kernel/test_liveness.py` prints `3`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/kernel/test_lifecycle_structs.py tests/kernel/test_liveness.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/kernel/test_lifecycle_structs.py tests/kernel/test_liveness.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_lifecycle_structs.py tests/kernel/test_liveness.py -q`

No `mypy` command: both changed files are under `tests/`, and `mypy` checks `src/substrate` only.

## observation contract

- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_lifecycle_structs.py tests/kernel/test_liveness.py -q` reports `30 passed`: 27 in `test_lifecycle_structs.py` (24 cases and three tests) and three in `test_liveness.py`.
- No record changes by design. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Neither test file names `substrate._support` or `producer.definition`, both pass their 30 tests, and every command above returns 0.

## notes

- Two of the 109 importers outside the chunk. `test_lifecycle_structs.py` is the second file of inventory T3 ("two tests that import a package's submodule by name"); its submodule import, of `substrate.runtime.lifecycle_events`, names a module this pass does not move, so it stays, and T3 is closed for it by this card's invariant.
- The constants `INJECTION_APPLIED` to `TRIGGER_FIRED`, `LIFECYCLE_KINDS`, `InvalidReason` and `RunFailureReason` are the kind vocabulary card 002 folds into `substrate.event`; the import keeps its fifteen names and its layout.
- `mypy` checks `src/substrate` only, so these two files are covered by `ruff` and by their own tests.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
