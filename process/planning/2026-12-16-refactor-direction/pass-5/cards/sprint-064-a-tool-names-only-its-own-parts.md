---
id: 064
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 064 — the module of a tool names only its own parts

## scope

`src/substrate_tools/tool.py` defines a tool, the context of a call and the names of the library's tools, and re-exports nothing. The context says that its runtime is a `Runtime`, and the type of a progress report has a public name.

## prerequisites

- 061 (the old path takes the helpers from `utils.py`)
- 063 (the last two users of the re-exports)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate_tools/tool.py`
- `src/substrate/tools/tool.py`, the old path

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `Tool` and `ToolContext` keep their fields, in their order.
- `substrate.tools.tool` still gives every name it gave.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate_tools/tool.py`

### Edits

Line numbers are those of the file at `de6c351f`; card 061 changes only the name of the package.

Lines 7–19. Old:

```python
from collections.abc import Callable
from pathlib import Path
from typing import Any, Final, NamedTuple, Protocol

from msgspec import Struct

from substrate_tools.exceptions import ToolCancelled as ToolCancelled
from substrate_tools.utils import (
    as_boolean as as_boolean,
    positive_integer as positive_integer,
    require_argument as require_argument,
    resolve_path as resolve_path,
)
```

New:

```python
from collections.abc import Callable
from pathlib import Path
from typing import Any, Final, NamedTuple, Protocol

from msgspec import Struct

from substrate.topology.runtime import Runtime
```

Lines 56–65. Old:

```python
class _ProgressReporter(Protocol):
    def __call__(self, chunk: str, *, offset: int, eof: bool) -> None: ...


class ToolContext(Struct, frozen=True):
    runtime: Any
    record_root: str | None
    call_id: str
    report_progress: _ProgressReporter
```

New:

```python
class ProgressReporter(Protocol):
    def __call__(self, chunk: str, *, offset: int, eof: bool) -> None: ...


class ToolContext(Struct, frozen=True):
    runtime: Runtime | None
    record_root: str | None
    call_id: str
    report_progress: ProgressReporter
```

### Content assertions

- `sh -c '! grep -nE "utils|ToolCancelled|_ProgressReporter" src/substrate_tools/tool.py'`
- `uv run --locked --extra dev --python 3.12 python -c 'from substrate.tools.tool import ToolCancelled, as_boolean, positive_integer, require_argument, resolve_path'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate_tools/tool.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select D100,D400,E402,PLC0415,F401,ERA001,FBT001,SLF001,RUF012,ANN401,N801,N802,N806 src/substrate_tools/tool.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate_tools/tool.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy` returns 0
- `uv run --locked --extra dev --python 3.12 lint-imports` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/substrate_tools tests/topologies/tool_loop/test_tool_context.py tests/test_structure.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 2: two modules use the type of a progress report, so its name carries no underscore.
- 11: a helper has one home, `utils.py`.
- 16: the runtime has its type. `substrate.topology.runtime` is the core, which the tools stand above.

## done criteria

Every name in the module is defined there or used there.

## notes

A Struct is not decoded from outside, so the type of a field costs nothing when the program runs. `Tool.run` takes and gives `Any`, because each tool has its own arguments and its own answer.

In substrate-ui, `topologies/session/session_tools/listings.py` and `run_topology.py` import `positive_integer` and `require_argument` from `substrate.tools.tool`. The old path serves them; the deck tells `app-imports` that their new home is `substrate_tools.utils`.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
