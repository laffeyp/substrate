---
id: 110
status: pending
phase: 2
pass_kind: architecture
---

# Sprint 110 — holding a resumed run's start does not depend on its arguments

## scope

`hold_resumed_run_start` in `testing_support/runtime_faults.py` wraps `Runtime._resume_bootstrap` in a delay that passes on whatever it is given, so card 103 can change that method's arguments.

## prerequisites

- none

Built before 103.

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-2/FORM.md`, §5 and gate 6
- `src/substrate/testing_support/runtime_faults.py`
- `tests/runtime/test_hold_resumed_run_start.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `hold_resumed_run_start(monkeypatch, seconds)` keeps its signature and its effect; four tests of the two repositories call it.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/testing_support/runtime_faults.py`

### Edits

**`src/substrate/testing_support/runtime_faults.py`**, lines 7–12. Old:

```python
import time
from typing import Any

import pytest
```

New:

```python
import time
from collections.abc import Callable

import pytest
```

**`src/substrate/testing_support/runtime_faults.py`**, lines 30–37, the end of the file. Old:

```python
def hold_resumed_run_start(monkeypatch: pytest.MonkeyPatch, seconds: float) -> None:
    bootstrap = Runtime._resume_bootstrap

    def held(self: Runtime, registration: Any, resume_event: Any) -> None:
        time.sleep(seconds)
        bootstrap(self, registration, resume_event)

    monkeypatch.setattr(Runtime, "_resume_bootstrap", held)
```

New:

```python
def _delayed[**P, R](function: Callable[P, R], seconds: float) -> Callable[P, R]:

    def call_later(*positional: P.args, **named: P.kwargs) -> R:
        time.sleep(seconds)
        return function(*positional, **named)

    return call_later


def hold_resumed_run_start(monkeypatch: pytest.MonkeyPatch, seconds: float) -> None:
    held = _delayed(Runtime._resume_bootstrap, seconds)
    monkeypatch.setattr(Runtime, "_resume_bootstrap", held)
```

### Content assertions

- `sh -c '! grep -n "resume_event\|registration\|Any" src/substrate/testing_support/runtime_faults.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/testing_support/runtime_faults.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --select ANN401 src/substrate/testing_support/runtime_faults.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/testing_support/runtime_faults.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/runtime/test_hold_resumed_run_start.py tests/runtime/test_cancel_before_start.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 11: the helper knows that the method is delayed and nothing about what the method takes.
- 13: this is a decorator in its plain Python form, a function that returns a function with the same signature, `Callable[P, R]`.
- 14: delaying is one function and patching another.

## done criteria

The file names no argument of `_resume_bootstrap`.

## notes

`[**P, R]` is the parameter specification of PEP 695, in Python 3.12; `mypy` then holds the wrapper to the wrapped method's own signature, whatever it is. The inner function is a plain function, so it binds `self` once it is set on the class, as the old one did.

The names `positional` and `named` are whole words: substrate-ui's `scripts/check_names.py` counts a parameter called `args` as an abbreviation, in this repository too, and this file has no entry in its baseline.

The callers are `tests/runtime/test_hold_resumed_run_start.py:32` here and, in substrate-ui, `test_cancel_wait.py:188`, `test_interrupt_pending.py:89` and `test_running_handles.py:92`.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
