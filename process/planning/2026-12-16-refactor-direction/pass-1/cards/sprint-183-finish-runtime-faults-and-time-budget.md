---
id: 183
status: pending
phase: 1
pass_kind: architecture
---

# Sprint 183 — finish runtime_faults and time_budget

## scope

Finish `src/substrate/testing_support/runtime_faults.py` and `src/substrate/testing_support/time_budget.py`: each opens with one plain sentence, and `time_budget.py` imports `BUDGET_US` from `substrate.runtime.execution`.

## prerequisites

- 021 (defines `BUDGET_US` in `src/substrate/runtime/execution.py`)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `src/substrate/testing_support/runtime_faults.py`
- `src/substrate/testing_support/time_budget.py`
- `src/substrate/runtime/execution.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `BUDGET_US` is the same value.
- `runtime_faults.py` changes only its docstring.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/testing_support/runtime_faults.py`
- `src/substrate/testing_support/time_budget.py`

### Edits

**`src/substrate/testing_support/runtime_faults.py`**, lines 2–3. Old:

```
# Copyright (C) 2026 Peter Laffey
from __future__ import annotations
```

New:

```
# Copyright (C) 2026 Peter Laffey
"""Patches the Runtime for tests: cancel a new Producer at once, or hold a resumed run's start."""

from __future__ import annotations
```

**`src/substrate/testing_support/time_budget.py`**, lines 2–11. Old:

```
# Copyright (C) 2026 Peter Laffey
from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
from typing import Any

from substrate._support.limits import BUDGET_US
from substrate.record.record_reader import read_record
from substrate.runtime.execution import Runtime
```

New:

```
# Copyright (C) 2026 Peter Laffey
"""Runs a topology with no time budget and reads its record back with the default budget."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
from typing import Any

from substrate.record.record_reader import read_record
from substrate.runtime.execution import BUDGET_US, Runtime
```

### Content assertions

- `sh -c '! grep -q "_support" src/substrate/testing_support/time_budget.py'`
- `grep -qx 'from substrate.runtime.execution import BUDGET_US, Runtime' src/substrate/testing_support/time_budget.py`
- `grep -qxF "\"\"\"Patches the Runtime for tests: cancel a new Producer at once, or hold a resumed run's start.\"\"\"" src/substrate/testing_support/runtime_faults.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/testing_support/runtime_faults.py src/substrate/testing_support/time_budget.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/testing_support/runtime_faults.py src/substrate/testing_support/time_budget.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml src/substrate/testing_support/runtime_faults.py src/substrate/testing_support/time_budget.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/testing_support/runtime_faults.py src/substrate/testing_support/time_budget.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail -k "testing_support/runtime_faults.py or testing_support/time_budget.py"` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/kernel/test_cancel_before_start.py tests/kernel/test_hold_resumed_run_start.py tests/examples/test_game_of_life.py tests/agents/patterns/test_code_review_golden_master.py` returns 0

## observation contract

None; the card changes no behavior.

## done criteria

`time_budget.py` names no `_support` module, each module opens with its one sentence, and the checks above exit 0.

## notes

`runtime_faults.py` keeps `import pytest` at its top. The package lists its modules and imports none (card 184), so only a test that asks for this module loads `pytest`.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
