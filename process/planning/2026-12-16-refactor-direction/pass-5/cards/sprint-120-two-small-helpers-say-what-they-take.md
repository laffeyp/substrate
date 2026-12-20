---
id: 120
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 120 — two small helpers of the tools' tests say what they take

## scope

`pair` in `src/substrate_testing/tool_argument_tables.py` takes the items of a pair or nothing, and `start_background_task` in `background_task_start.py` takes a suite of `Tool`s and calls `bash` with its own Struct.

## prerequisites

- 112 (moves both modules)
- 066 (writes `Bash` as it is called here)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate_testing/tool_argument_tables.py`
- `src/substrate_testing/background_task_start.py`
- `src/substrate_tools/tool.py` and `shell_tool.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Every call of both repositories works as it is written.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate_testing/tool_argument_tables.py`
- `src/substrate_testing/background_task_start.py`

### Edits

Line numbers are those of the files at `de6c351f`.

**`tool_argument_tables.py`**, lines 7–11. Old:

```python
import json
from collections.abc import Callable
from functools import cache
from pathlib import Path
from typing import Any
```

New:

```python
import json
from collections.abc import Callable, Iterable
from functools import cache
from pathlib import Path
from typing import Any
```

**`tool_argument_tables.py`**, line 20. Old:

```python
def pair(value: Any) -> tuple[Any, ...] | None:
```

New:

```python
def pair(value: Iterable[object] | None) -> tuple[object, ...] | None:
```

**`background_task_start.py`**, lines 5–12. Old:

```python
from __future__ import annotations

from typing import Any


def start_background_task(suite: dict[str, Any], cmd: str = "sleep 30") -> str:
    bash = suite["bash"]
    return str(bash.run(bash.args_type(cmd, run_in_background=True))["task_id"])
```

New:

```python
from __future__ import annotations

from substrate_tools.shell_tool import Bash
from substrate_tools.tool import TOOL_NAME_BASH, Tool


def start_background_task(suite: dict[str, Tool], command: str = "sleep 30") -> str:
    started = suite[TOOL_NAME_BASH].run(Bash(command, run_in_background=True), None)
    return str(started["task_id"])
```

### Content assertions

- `sh -c '! grep -n "Any" src/substrate_testing/background_task_start.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate_testing` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select N818,D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115 src/substrate_testing/tool_argument_tables.py src/substrate_testing/background_task_start.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate_testing` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate_testing` returns 0
- `uv run --locked --extra dev --python 3.12 lint-imports` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/substrate_tools/test_background_task_table.py tests/substrate_tools/test_bash_arguments.py tests/substrate_tools/test_edit_and_write_arguments.py tests/substrate_tools/test_fetch_and_calculator_arguments.py tests/substrate_tools/test_read_tool_arguments.py tests/test_structure.py` returns 0

## observation contract

None; the tests are the check. They start real background commands.

## rules

- 16: the suite, the call and the pair have their types.

## done criteria

Neither function takes `Any`.

## notes

The table itself stays `dict[str, Any]`, because its cases are read from JSON and hold whatever a tool may be given.

`bash` takes `None` for no context, as the runner's callers outside a run give it.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
