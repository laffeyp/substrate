# Sprint 079 — `tests/kernel/test_cancel_others.py` and `tests/kernel/test_cancel_producer.py` import from the new places

```yaml
---
id: 079
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `888e2f70`, whose source is that of `2f3fb7fc`. No card before this one changes either file.

## scope

Change the one import in `tests/kernel/test_cancel_others.py` that names `substrate.producer.definition`, and the two in `tests/kernel/test_cancel_producer.py` that name `substrate._support.kinds` and `substrate.producer.definition`, so they name `substrate.producer` and `substrate.event`. The property to check: neither file contains `_support` or `producer.definition`, and both still collect and pass the same tests.

## prerequisites

- 002 (the kind vocabulary in `substrate.event`), 051 (`Producer` in `substrate.producer`)
- Deck order: this card runs after 053.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/kernel/test_cancel_others.py` (117 lines)
- `tests/kernel/test_cancel_producer.py` (315 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the import lines below change: one in `test_cancel_others.py`, two in `test_cancel_producer.py`.
- No test is removed, skipped or renamed: `test_cancel_others.py` keeps its two test functions and `test_cancel_producer.py` its nine.
- In `test_cancel_producer.py`, line 34 (`from substrate.topology.registration import Budget, Cap`) and line 42 (`from substrate.runtime.lifecycle_events import ProducerCancelled`) stay.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/kernel/test_cancel_others.py`
- `tests/kernel/test_cancel_producer.py`

### Steps

1. In `tests/kernel/test_cancel_others.py`, change line 21. Line 22, `from substrate.trigger import Trigger`, stays.

   Old:

```python
from substrate.producer.definition import Producer
```

   New:

```python
from substrate.producer import Producer
```

2. In `tests/kernel/test_cancel_producer.py`, change lines 38 and 40. Line 39, `from substrate.topology.definition import Initial, Topology`, stays.

   Old line 38, new line 38:

```python
from substrate._support.kinds import PRODUCER_CANCELLED, RUN_FINALISED
```
```python
from substrate.event import PRODUCER_CANCELLED, RUN_FINALISED
```

   Old line 40, new line 40:

```python
from substrate.producer.definition import Producer
```
```python
from substrate.producer import Producer
```

### Content assertions

- `sh -c "! grep -qE '_support|producer\.definition' tests/kernel/test_cancel_others.py tests/kernel/test_cancel_producer.py"` returns 0.
- `grep -c '^from substrate.producer import Producer$' tests/kernel/test_cancel_others.py` prints `1`.
- `grep -c '^from substrate.event import PRODUCER_CANCELLED, RUN_FINALISED$' tests/kernel/test_cancel_producer.py` prints `1`.
- `grep -c '^from substrate.producer import Producer$' tests/kernel/test_cancel_producer.py` prints `1`.
- `grep -cE '^(async )?def test_' tests/kernel/test_cancel_others.py` prints `2`.
- `grep -cE '^(async )?def test_' tests/kernel/test_cancel_producer.py` prints `9`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/kernel/test_cancel_others.py tests/kernel/test_cancel_producer.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/kernel/test_cancel_others.py tests/kernel/test_cancel_producer.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_cancel_others.py tests/kernel/test_cancel_producer.py -q`

No `mypy` command: both changed files are under `tests/`, and `mypy` checks `src/substrate` only.

## observation contract

- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_cancel_others.py tests/kernel/test_cancel_producer.py -q` reports `11 passed`.
- No record changes by design. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Neither test file names `_support` or `producer.definition`, the two files pass their eleven tests, and every command above returns 0.

## notes

- Two of the 109 importers outside the chunk.
- `test_cancel_others.py` then has two one-line imports from `substrate.trigger` (lines 18 and 22), as it has today; this card touches neither.
- `mypy` checks `src/substrate` only, so these two files are covered by `ruff` and by their own tests.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
