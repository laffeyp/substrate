# Sprint 065 — `conformance/run_checks.py` and `testing_support/time_budget.py` import from the new places

```yaml
---
id: 065
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `888e2f70`, whose source is that of `2f3fb7fc`. No card before this one changes either file.

## scope

Change the three imports in `src/substrate/conformance/run_checks.py` that name `substrate._support.kinds`, `substrate.producer.definition` and `substrate.producer.embedded`, and the one import in `src/substrate/testing_support/time_budget.py` that names `substrate._support.limits`, so they name `substrate.event`, `substrate.producer`, `substrate.embedded` and `substrate.limits`. The property to check: neither file contains `_support`, `producer.definition` or `producer.embedded`.

## prerequisites

- 002 (the kind vocabulary in `substrate.event`), 003 (`substrate.limits`)
- 049 (`src/substrate/embedded.py`), 050 (the import contracts name `substrate.embedded`), 051 (`Producer` in `substrate.producer`)
- Deck order: this card runs after 053.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/conformance/run_checks.py` (306 lines)
- `src/substrate/testing_support/time_budget.py` (21 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the import lines below change: three lines in `run_checks.py`, one in `time_budget.py`.
- In `run_checks.py`, line 31, `from ..runtime.external_event import append_at_rest`, stays: `append_at_rest` is defined in that module.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/conformance/run_checks.py`
- `src/substrate/testing_support/time_budget.py`

### Steps

1. In `src/substrate/conformance/run_checks.py`, change lines 13, 25 and 28. Line 13 is the first line of an eleven-line import; its nine names (`PREDICATE_QUARANTINED`, `PRODUCER_COMPLETED`, `PRODUCER_EMITTED_INVALID`, `PRODUCER_FAILED`, `RUN_FINALISED`, `TERMINATION_MATCHED`, `TRIGGER_FIRED`, `InvalidReason`, `RunStatus`), its `)` on line 23 and the blank line 24 stay.

   Old line 13, new line 13:

```python
from .._support.kinds import (
```
```python
from ..event import (
```

   Old line 25, new line 25:

```python
from ..producer.definition import Producer
```
```python
from ..producer import Producer
```

   Old line 28, new line 28:

```python
from ..producer.embedded import Embedded, EmbeddedInput
```
```python
from ..embedded import Embedded, EmbeddedInput
```

2. In `src/substrate/testing_support/time_budget.py`, change line 9.

   Old:

```python
from substrate._support.limits import BUDGET_US
```

   New:

```python
from substrate.limits import BUDGET_US
```

### Content assertions

- `sh -c "! grep -qE '_support|producer\.definition|producer\.embedded' src/substrate/conformance/run_checks.py src/substrate/testing_support/time_budget.py"` returns 0.
- `grep -c '^from ..event import ($' src/substrate/conformance/run_checks.py` prints `1`.
- `grep -c '^from ..producer import Producer$' src/substrate/conformance/run_checks.py` prints `1`.
- `grep -c '^from ..embedded import Embedded, EmbeddedInput$' src/substrate/conformance/run_checks.py` prints `1`.
- `grep -c '^from ..runtime.external_event import append_at_rest$' src/substrate/conformance/run_checks.py` prints `1`.
- `grep -c '^from substrate.limits import BUDGET_US$' src/substrate/testing_support/time_budget.py` prints `1`.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate, substrate.embedded as m, substrate.event as e, substrate.limits as l, substrate.conformance.run_checks as r, substrate.testing_support.time_budget as t; assert r.Embedded is m.Embedded is substrate.Embedded and r.EmbeddedInput is m.EmbeddedInput and r.Producer is substrate.Producer and r.InvalidReason is e.InvalidReason and t.BUDGET_US == l.BUDGET_US"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check .`
- `uv run --locked --extra dev --python 3.12 ruff format --check .`
- `uv run --locked --extra dev --python 3.12 mypy`
- `uv run --locked --extra dev --python 3.12 lint-imports`
- `uv run --locked --extra dev --python 3.12 python scripts/strip_comments.py --check`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/conformance/test_conformance.py tests/examples/test_game_of_life.py tests/examples/test_golden_master.py -q`
- `uv run --locked --extra dev --python 3.12 substrate conformance --no-perf`

## observation contract

- `uv run --locked --extra dev --python 3.12 substrate conformance --no-perf` returns 0 with no check failed; at `2f3fb7fc` its summary reads 15 passed, 0 failed, 1 deferred, 1 skipped. Checks 1 to 9 run from `run_checks.py`; check 7 runs an embedded run through `Embedded.of`.
- `uv run --locked --extra dev --python 3.12 lint-imports` ends with the line `Contracts: 8 kept, 0 broken.`
- `uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py` returns 0 and its last line reads `12 of 12 records match their committed form`. No record changes by design.

## done criteria

Neither file names `_support`, `producer.definition` or `producer.embedded`, and every command above returns 0.

## notes

- Two of the 109 importers outside the chunk. `run_checks.py` is one of the four files outside the chunk that import `substrate.producer.embedded` (sprint 049, notes); sprint 116 removes that path and names this card as a prerequisite.
- `substrate.embedded` sits on a layer of its own, one above the core (sprint 050). `substrate.conformance` is the second layer from the top, so the import points down.
- `tests/examples/test_game_of_life.py` and `tests/examples/test_golden_master.py` import `substrate.testing_support.time_budget`; they are in the command list for that reason.
- Neither `run_checks.py` nor `time_budget.py` has a module docstring. That is chunk 2's to write; this card touches imports only.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
