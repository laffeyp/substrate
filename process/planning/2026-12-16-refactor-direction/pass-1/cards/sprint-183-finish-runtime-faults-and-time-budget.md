---
id: 183
status: pending
phase: 1
pass_kind: architecture
---

# Sprint 183 — finish runtime_faults and time_budget

## scope

Finish `src/substrate/testing_support/runtime_faults.py` and `src/substrate/testing_support/time_budget.py`: each opens with one plain sentence, `time_budget.py` imports `BUDGET_US` from `substrate.runtime.execution`, and `runtime_faults.py` imports `pytest` for type checking only.

## prerequisites

- the `core` card that defines `BUDGET_US` in `src/substrate/runtime/execution.py` (block 001–060)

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
- Both functions of `runtime_faults.py` patch the same `Runtime` attributes, `_flush_scheduled` and `_resume_bootstrap`.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/testing_support/runtime_faults.py`
- `src/substrate/testing_support/time_budget.py`

### Edits

**`src/substrate/testing_support/runtime_faults.py`**, lines 2–13. Old:

```
# Copyright (C) 2026 Peter Laffey
from __future__ import annotations

import time
from typing import Any

import pytest

from substrate.runtime.execution import Runtime


def cancel_on_creation(monkeypatch: pytest.MonkeyPatch) -> set[str]:
```

New:

```
# Copyright (C) 2026 Peter Laffey
"""Patches the Runtime for tests: cancel a new Producer at once, or hold a resumed run's start."""

from __future__ import annotations

import time
from typing import TYPE_CHECKING, Any

from substrate.runtime.execution import Runtime

if TYPE_CHECKING:
    import pytest


def cancel_on_creation(monkeypatch: pytest.MonkeyPatch) -> set[str]:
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
- `grep -qx '    import pytest' src/substrate/testing_support/runtime_faults.py`
- `uv run --locked --extra dev --python 3.12 python -c "import sys; import substrate.testing_support.runtime_faults; assert 'pytest' not in sys.modules"`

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

`time_budget.py` names no `_support` module, importing `runtime_faults` does not import `pytest`, and the checks above exit 0.

## notes

`pytest` appears in `runtime_faults.py` only in two annotations, which `from __future__ import annotations` leaves unevaluated. It is in the `dev` extra, not a dependency. Card 184 makes `testing_support/__init__.py` import this module, and the shipped example `examples/tool_loop/calculator.py` imports `substrate.testing_support.calculator`; with `pytest` at the module top that example would fail on an install without the `dev` extra.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
