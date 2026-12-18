# Sprint 114 — The argument helpers move to `tools/utils.py`

---
id: 114
status: pending
phase: 1
pass_kind: architecture
---

## scope

Create `src/substrate/tools/utils.py` holding `positive_integer`, `as_boolean`, `resolve_path` and `require_argument`, and delete the four from `src/substrate/tools/tool.py`, which re-exports them. `tool.py` then holds only what a tool is. Verifiable property: both modules pass the structure test and the form lint, and each helper is one object under both paths.

## prerequisites

- 113 (leaves `tools/tool.py` as quoted here)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md` ("The target tree")
- `src/substrate/tools/tool.py`

## signal contract

### Emits

none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No helper's body or message changes, and each is defined once.

## artifact contract

### Files created

- `src/substrate/tools/utils.py`

### Files modified

- `src/substrate/tools/tool.py`

### Steps

**1.** Create `src/substrate/tools/utils.py` with exactly this content:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Reads the arguments a model gives a tool: whole numbers, yes or no, paths and required values."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from msgspec import UNSET


def positive_integer(value: Any, name: str, default: int) -> int:
    if value is None:
        return default
    try:
        n = int(value)
    except (TypeError, ValueError):
        raise ValueError(
            f"{name} must be a whole number >= 1 (got {value!r}); omit it for {default}"
        ) from None
    if n < 1:
        raise ValueError(f"{name} must be >= 1 (got {n}); omit it for {default}")
    return n


def as_boolean(v: Any) -> bool:
    if isinstance(v, str):
        return v.strip().lower() not in ("", "false", "0", "no", "off")
    return bool(v)


def resolve_path(root: Path, p: Any) -> Path:
    return root / Path(str(p))


def require_argument(value: Any, key: str, tool_name: str) -> Any:
    if value is UNSET:
        raise ValueError(f"{tool_name}: missing required argument {key!r}")
    return value
```

**2.** `src/substrate/tools/tool.py`, lines 11–15 as card 113 leaves it, old:

```python
from msgspec import UNSET, Struct

from substrate.tools.exceptions import ToolCancelled as ToolCancelled

TOOL_NAME_READ_FILE: Final[str] = "read_file"
```

new:

```python
from msgspec import Struct

from substrate.tools.exceptions import ToolCancelled as ToolCancelled
from substrate.tools.utils import (
    as_boolean as as_boolean,
    positive_integer as positive_integer,
    require_argument as require_argument,
    resolve_path as resolve_path,
)

TOOL_NAME_READ_FILE: Final[str] = "read_file"
```

**3.** `src/substrate/tools/tool.py`, lines 69–99 as card 113 leaves it, the end of the file, old:

```python
    workspace: Path | None = None


def positive_integer(value: Any, name: str, default: int) -> int:
    if value is None:
        return default
    try:
        n = int(value)
    except (TypeError, ValueError):
        raise ValueError(
            f"{name} must be a whole number >= 1 (got {value!r}); omit it for {default}"
        ) from None
    if n < 1:
        raise ValueError(f"{name} must be >= 1 (got {n}); omit it for {default}")
    return n


def as_boolean(v: Any) -> bool:
    if isinstance(v, str):
        return v.strip().lower() not in ("", "false", "0", "no", "off")
    return bool(v)


def resolve_path(root: Path, p: Any) -> Path:
    return root / Path(str(p))


def require_argument(value: Any, key: str, tool_name: str) -> Any:
    if value is UNSET:
        raise ValueError(f"{tool_name}: missing required argument {key!r}")
    return value
```

new:

```python
    workspace: Path | None = None
```

### Content assertions

- `sh -c '! grep -nE "^def |UNSET" src/substrate/tools/tool.py'`
- `sh -c '! grep -nE "^(from|import) +(substrate|\.)" src/substrate/tools/utils.py'`
- `uv run --locked --extra dev --python 3.12 python -c "import substrate.tools.tool as t, substrate.tools.utils as u; assert all(getattr(t, n) is getattr(u, n) for n in ('as_boolean', 'positive_integer', 'require_argument', 'resolve_path'))"`

### Command exit codes

Each returns 0. `RUN` stands for `uv run --locked --extra dev --python 3.12`.

- `RUN ruff check src/substrate/tools/utils.py src/substrate/tools/tool.py`
- `RUN ruff format --check src/substrate/tools/utils.py src/substrate/tools/tool.py`
- `RUN ruff check --config ruff-form.toml src/substrate/tools/utils.py src/substrate/tools/tool.py`
- `RUN mypy src/substrate/tools/utils.py src/substrate/tools/tool.py`
- `RUN pytest tests/test_structure.py --runxfail -k "tools/utils.py or tools/tool.py"`
- `RUN pytest tests/agents/tools/test_argument_decode.py tests/agents/tools/test_read_tool_arguments.py tests/agents/tools/test_inspect_record.py tests/agents/tool_loop/test_tool_runner_write_guard.py`

## done criteria

The helpers that read arguments live in `tools/utils.py`, `tool.py` holds what a tool is, and every old path still works.

## notes

- No cycle: `tools/utils.py` imports only `pathlib`, `typing` and `msgspec`; `tools/tool.py` imports `tools/utils.py` and `tools/exceptions.py`, and neither imports it back. `import substrate.tools.utils` runs `tools/__init__.py` first; once card 118 fills that face, it loads `background_tasks`, `exceptions`, `record_tools`, `tool` and then `utils`, which waits on none of them.
- `tool.py` re-exports the four until pass 5: substrate-ui imports `positive_integer` (`topologies/session/session_tools/listings.py:14`) and `require_argument` (`run_topology.py:15`) from it, and two tests import from it.
- The callers move in cards 115 (`file_tools.py`, `image_tools.py`), 117 (`record_tools.py`), 119 (`shell_tool.py`) and 189 (`topologies/tool_loop/tool_runner.py`).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] `Emits` names no tag; the card is behavior-preserving.
- [x] Assertions and commands run as written.
- [x] Observation contract not required (`architecture`).
- [x] Two files, one concept.
