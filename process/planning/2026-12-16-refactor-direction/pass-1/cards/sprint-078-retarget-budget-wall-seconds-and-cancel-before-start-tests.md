# Sprint 078 — `tests/kernel/test_budget_wall_seconds.py` and `tests/kernel/test_cancel_before_start.py` import from the new places

```yaml
---
id: 078
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `888e2f70`, whose source is that of `2f3fb7fc`. No card before this one changes either file.

## scope

Change the one import in `tests/kernel/test_budget_wall_seconds.py` that names `substrate.producer.definition`, and the two in `tests/kernel/test_cancel_before_start.py` that name `substrate._support.kinds` and `substrate.producer.definition`, so they name `substrate.producer` and `substrate.event`. The property to check: neither file contains `substrate._support` or `producer.definition`, and both still collect and pass the same tests.

## prerequisites

- 002 (the kind vocabulary in `substrate.event`), 051 (`Producer` in `substrate.producer`)
- Deck order: this card runs after 053.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/kernel/test_budget_wall_seconds.py` (175 lines)
- `tests/kernel/test_cancel_before_start.py` (77 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the import lines below change: one in `test_budget_wall_seconds.py`, two in `test_cancel_before_start.py`.
- No test is removed, skipped or renamed: `test_budget_wall_seconds.py` keeps its seven test functions and `test_cancel_before_start.py` its two.
- In `test_cancel_before_start.py`, line 22, `from substrate.testing_support import runtime_faults`, stays. It names `substrate.testing_support`, which is not `substrate._support`; a search for the bare text `_support import` matches it (deck, "Chunk 1b corrections", 9).
- In `test_budget_wall_seconds.py`, line 33 (`from substrate.topology.registration import Budget, Cap`), line 35 (`from substrate.testing_support.assertions import assert_event, assert_no_event`) and lines 38–41 (the import from `substrate.runtime.producer_supervisor`) stay.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/kernel/test_budget_wall_seconds.py`
- `tests/kernel/test_cancel_before_start.py`

### Steps

1. In `tests/kernel/test_budget_wall_seconds.py`, change line 37.

   Old:

```python
from substrate.producer.definition import Producer
```

   New:

```python
from substrate.producer import Producer
```

2. In `tests/kernel/test_cancel_before_start.py`, change lines 25 and 27. Line 26, `from substrate.record.record_reader import read_record`, stays.

   Old line 25, new line 25:

```python
from substrate._support.kinds import PRODUCER_CANCELLED, PRODUCER_STARTED, RUN_FINALISED
```
```python
from substrate.event import PRODUCER_CANCELLED, PRODUCER_STARTED, RUN_FINALISED
```

   Old line 27, new line 27:

```python
from substrate.producer.definition import Producer
```
```python
from substrate.producer import Producer
```

### Content assertions

- `sh -c "! grep -qE 'substrate\._support|producer\.definition' tests/kernel/test_budget_wall_seconds.py tests/kernel/test_cancel_before_start.py"` returns 0.
- `grep -c '^from substrate.producer import Producer$' tests/kernel/test_budget_wall_seconds.py` prints `1`.
- `grep -c '^from substrate.event import PRODUCER_CANCELLED, PRODUCER_STARTED, RUN_FINALISED$' tests/kernel/test_cancel_before_start.py` prints `1`.
- `grep -c '^from substrate.producer import Producer$' tests/kernel/test_cancel_before_start.py` prints `1`.
- `grep -c '^from substrate.testing_support import runtime_faults$' tests/kernel/test_cancel_before_start.py` prints `1`.
- `grep -cE '^(async )?def test_' tests/kernel/test_budget_wall_seconds.py` prints `7`.
- `grep -cE '^(async )?def test_' tests/kernel/test_cancel_before_start.py` prints `2`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/kernel/test_budget_wall_seconds.py tests/kernel/test_cancel_before_start.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/kernel/test_budget_wall_seconds.py tests/kernel/test_cancel_before_start.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_budget_wall_seconds.py tests/kernel/test_cancel_before_start.py -q`

No `mypy` command: both changed files are under `tests/`, and `mypy` checks `src/substrate` only.

## observation contract

- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_budget_wall_seconds.py tests/kernel/test_cancel_before_start.py -q` reports `9 passed`.
- No record changes by design. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Neither test file names `substrate._support` or `producer.definition`, the two files pass their nine tests, and every command above returns 0.

## notes

- Two of the 109 importers outside the chunk.
- The content assertion searches for `substrate\._support`, not `_support`, because `test_cancel_before_start.py` rightly keeps the text `testing_support`.
- `mypy` checks `src/substrate` only, so these two files are covered by `ruff` and by their own tests.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
