---
id: 160
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 160 — the current run is typed by what its readers use

## scope

`CURRENT_RUNTIME` in `runtime/run_result.py` is typed by a `Protocol` with the three members its readers use, not by the class `Runtime`. The old `Runtime` and the new one of card 134 can then both set it.

## prerequisites

- none; it is built after card 159 and before card 134

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate/runtime/run_result.py`
- `src/substrate/runtime/execution.py`
- `src/substrate/topologies/tool_loop/tool_runner.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- There is one `CURRENT_RUNTIME`, with the same name and the same default.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/runtime/run_result.py`

### Edits

**`src/substrate/runtime/run_result.py`**, lines 7–17. Old:

```python
import contextvars
from enum import StrEnum
from pathlib import Path
from typing import TYPE_CHECKING, Any

from msgspec import Struct

from ..event import Event

if TYPE_CHECKING:
    from .execution import Runtime
```

New:

```python
import asyncio
import contextvars
from enum import StrEnum
from pathlib import Path
from typing import Any, Protocol

from msgspec import Struct

from ..event import Event
```

**`src/substrate/runtime/run_result.py`**, lines 47–49 before the edit above. Old:

```python
CURRENT_RUNTIME: contextvars.ContextVar["Runtime | None"] = contextvars.ContextVar(
    "substrate.CURRENT_RUNTIME", default=None
)
```

New:

```python
class _CurrentRun(Protocol):
    @property
    def _record_root(self) -> Path: ...

    @property
    def loop(self) -> asyncio.AbstractEventLoop | None: ...

    def inject_event(self, event: object) -> None: ...


CURRENT_RUNTIME: contextvars.ContextVar[_CurrentRun | None] = contextvars.ContextVar(
    "substrate.CURRENT_RUNTIME", default=None
)
```

### Content assertions

- `sh -c '! grep -n "import Runtime" src/substrate/runtime/run_result.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/runtime/run_result.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/runtime/run_result.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/topologies/tool_loop/test_tool_context.py tests/runtime/test_runtime.py tests/test_structure.py` returns 0

## observation contract

None; the card changes only types.

## rules

- 11: a reader of the current run knows three of its members.
- 13: a `Protocol` is the plain Python form of an interface that something else provides.

## done criteria

Any class with the three members can be the current run.

## notes

Without this card, card 134 would not pass `mypy`: its `Runtime` is another class than the one the variable was typed by.

The readers are `topologies/tool_loop/tool_runner.py`, which uses `loop` and `inject_event`, and `current_record_root`. Card 146 moves the variable to `topology/run_result.py`, where there is one `Runtime` again, and the Protocol goes.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
