# Sprint 118 — The `tools` package states its names

---
id: 118
status: pending
phase: 1
pass_kind: architecture
---

## scope

Finish `src/substrate/tools/__init__.py`: it opens with one plain sentence, imports the package's public names and lists them in `__all__`. Verifiable property: the module passes the structure test and the form lint.

## prerequisites

- 113 (creates `src/substrate/tools/exceptions.py`)
- 114 (creates `src/substrate/tools/utils.py`)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md` ("Package faces", "Errors")
- `src/substrate/tools/__init__.py`

## signal contract

### Emits

none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Every module path under `substrate.tools` that substrate-ui imports keeps working.

## artifact contract

### Files created

none

### Files modified

- `src/substrate/tools/__init__.py`

### Steps

**1.** `src/substrate/tools/__init__.py`, line 3, the end of the file, old:

```python
"""substrate.agents.tools: what a tool is to the loop, and the tools a model acts with."""
```

new:

```python
"""Exports the `Tool` type, the suite and inspect builders, the task table and argument helpers."""

from substrate.tools.background_tasks import Task, TaskStatus, TaskTable
from substrate.tools.exceptions import ToolCancelled
from substrate.tools.record_tools import make_inspect_record
from substrate.tools.shell_tool import kill_process_group
from substrate.tools.suite import file_and_shell_suite
from substrate.tools.tool import (
    TOOL_NAME_BASH,
    TOOL_NAME_BASH_OUTPUT,
    TOOL_NAME_BASH_STOP,
    TOOL_NAME_BASH_TASKS,
    TOOL_NAME_EDIT_FILE,
    TOOL_NAME_READ_FILE,
    TOOL_NAME_WRITE_FILE,
    Tool,
    ToolContext,
)
from substrate.tools.tool_arguments import (
    ARGUMENT_ERROR_KEY,
    arguments_schema,
    decode_arguments,
    describe_suite,
    named_to_positional,
    ollama_tools,
    parse_tool_call,
    required_parameters,
)
from substrate.tools.utils import positive_integer, require_argument, resolve_path

__all__ = [
    "ARGUMENT_ERROR_KEY",
    "TOOL_NAME_BASH",
    "TOOL_NAME_BASH_OUTPUT",
    "TOOL_NAME_BASH_STOP",
    "TOOL_NAME_BASH_TASKS",
    "TOOL_NAME_EDIT_FILE",
    "TOOL_NAME_READ_FILE",
    "TOOL_NAME_WRITE_FILE",
    "Task",
    "TaskStatus",
    "TaskTable",
    "Tool",
    "ToolCancelled",
    "ToolContext",
    "arguments_schema",
    "decode_arguments",
    "describe_suite",
    "file_and_shell_suite",
    "kill_process_group",
    "make_inspect_record",
    "named_to_positional",
    "ollama_tools",
    "parse_tool_call",
    "positive_integer",
    "require_argument",
    "required_parameters",
    "resolve_path",
]
```

### Content assertions

- `grep -q '^__all__ = \[$' src/substrate/tools/__init__.py`
- `sh -c '! grep -n "substrate.agents" src/substrate/tools/__init__.py'`
- `uv run --locked --extra dev --python 3.12 python -c "import substrate.tools as t; assert all(hasattr(t, n) for n in t.__all__)"`

### Command exit codes

Each returns 0. `RUN` stands for `uv run --locked --extra dev --python 3.12`.

- `RUN ruff check src/substrate/tools/__init__.py`
- `RUN ruff format --check src/substrate/tools/__init__.py`
- `RUN ruff check --config ruff-form.toml src/substrate/tools/__init__.py`
- `RUN mypy src/substrate/tools/__init__.py`
- `RUN pytest tests/test_structure.py --runxfail -k "tools/__init__.py"`
- `RUN pytest tests/agents/tools tests/agents/tool_loop`

## done criteria

`substrate.tools` states its public names, and every module path under it still imports.

## notes

- `__all__` holds the names that code outside `tools/` imports and that are not tests (`src/substrate/topologies`, `src/substrate/testing_support`, `research/`, `scripts/`, substrate-ui); `Task`, which the public methods of `TaskTable` take and return; and `ToolCancelled`, the package's error. `as_boolean` is left out: outside `tools/` only tests import it.
- The face reaches `substrate.record` and `substrate.models.token_count` (through `record_tools.py`). Neither `record/` nor `models/` imports `tools`, so no cycle closes.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] `Emits` names no tag; the card is behavior-preserving.
- [x] Assertions and commands run as written.
- [x] Observation contract not required (`architecture`).
- [x] One file, one concept.
