# Sprint 113 — `ToolCancelled` moves to `tools/exceptions.py`

---
id: 113
status: pending
phase: 1
pass_kind: architecture
---

## scope

Create `src/substrate/tools/exceptions.py` holding `ToolCancelled`, and delete the class from `src/substrate/tools/tool.py`, which imports the name back as a re-export and opens with one plain sentence. Card 114 then takes the argument helpers out of `tool.py`. Verifiable property: both modules pass the structure test and the form lint, and `substrate.tools.tool.ToolCancelled` is `substrate.tools.exceptions.ToolCancelled`.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md` ("Errors")
- `src/substrate/tools/tool.py`

## signal contract

### Emits

none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `ToolCancelled` keeps its name and its base, `Exception`, and is defined once.

## artifact contract

### Files created

- `src/substrate/tools/exceptions.py`

### Files modified

- `src/substrate/tools/tool.py`

### Steps

**1.** Create `src/substrate/tools/exceptions.py` with exactly this content:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Defines the error a cancelled tool raises."""


class ToolCancelled(Exception):
    pass
```

**2.** `src/substrate/tools/tool.py`, lines 2–12, old:

```python
# Copyright (C) 2026 Peter Laffey

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
from typing import Any, Final, NamedTuple, Protocol

from msgspec import UNSET, Struct

TOOL_NAME_READ_FILE: Final[str] = "read_file"
```

new:

```python
# Copyright (C) 2026 Peter Laffey
"""Defines a tool, the context of one call and the names of the library's tools."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
from typing import Any, Final, NamedTuple, Protocol

from msgspec import UNSET, Struct

from substrate.tools.exceptions import ToolCancelled as ToolCancelled

TOOL_NAME_READ_FILE: Final[str] = "read_file"
```

**3.** `src/substrate/tools/tool.py`, lines 66–73, old:

```python
    workspace: Path | None = None


class ToolCancelled(Exception):
    pass


def positive_integer(value: Any, name: str, default: int) -> int:
```

new:

```python
    workspace: Path | None = None


def positive_integer(value: Any, name: str, default: int) -> int:
```

### Content assertions

- `grep -qx 'class ToolCancelled(Exception):' src/substrate/tools/exceptions.py`
- `sh -c '! grep -n "^class ToolCancelled" src/substrate/tools/tool.py'`
- `uv run --locked --extra dev --python 3.12 python -c "import substrate.tools.exceptions as e, substrate.tools.tool as t; assert t.ToolCancelled is e.ToolCancelled"`

### Command exit codes

Each returns 0. `RUN` stands for `uv run --locked --extra dev --python 3.12`.

- `RUN ruff check src/substrate/tools/exceptions.py src/substrate/tools/tool.py`
- `RUN ruff format --check src/substrate/tools/exceptions.py src/substrate/tools/tool.py`
- `RUN ruff check --config ruff-form.toml src/substrate/tools/exceptions.py src/substrate/tools/tool.py`
- `RUN mypy src/substrate/tools/exceptions.py src/substrate/tools/tool.py`
- `RUN pytest tests/test_structure.py --runxfail -k "tools/exceptions.py or tools/tool.py"`
- `RUN pytest tests/agents/tools/test_walking_tools_bounded.py tests/agents/tools/test_argument_decode.py tests/agents/tool_loop/test_tool_context.py`

## done criteria

`ToolCancelled` lives in the package's errors module, and its old path still works.

## notes

- `ruff-form.toml` exempts `src/substrate/tools/exceptions.py` from `N818`; pass 3 adds the name with the `Error` suffix.
- The form keeps every error importable from its old module path while pass 1 runs, so `tool.py` re-exports `ToolCancelled`. Card 115 moves `file_tools.py` to the new path, and card 312 moves the test.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] `Emits` names no tag; the card is behavior-preserving.
- [x] Assertions and commands run as written.
- [x] Observation contract not required (`architecture`).
- [x] Two files, one concept.
