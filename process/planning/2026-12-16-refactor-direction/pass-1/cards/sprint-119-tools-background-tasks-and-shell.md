# Sprint 119 — Finish `tools/background_tasks.py` and `tools/shell_tool.py`

---
id: 119
status: pending
phase: 1
pass_kind: architecture
---

## scope

Finish `src/substrate/tools/background_tasks.py` and `src/substrate/tools/shell_tool.py`: each opens with one plain sentence, and `shell_tool.py` imports `signal` and `time` at the top and `as_boolean` from `tools/utils.py`. Verifiable property: both modules pass the structure test and the form lint.

## prerequisites

- 114 (creates `src/substrate/tools/utils.py`)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `src/substrate/tools/background_tasks.py`
- `src/substrate/tools/shell_tool.py`

## signal contract

### Emits

none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No tool's behavior, limits or messages change.

## artifact contract

### Files created

none

### Files modified

- `src/substrate/tools/background_tasks.py`
- `src/substrate/tools/shell_tool.py`

### Steps

**1.** `src/substrate/tools/background_tasks.py`, lines 3–16, old:

```python
"""Supervised background commands for the bash tool ().

The reference is Claude Code's Bash tool (code.claude.com/docs/en/tools-reference, "Background
commands"): `run_in_background` returns a task id at once; output streams to a file; a task is read
and stopped by id; a foreground command that reaches its timeout moves to the background instead of
dying, unless it starts with `sleep`; a subagent's tasks end with the subagent; everything is
cleaned up at exit, including processes that left the task's process group. Research and decisions:
RESEARCH-2026-10-02-background-commands.md.

A task belongs to an *owner*, a string its caller chooses. Only the owner's tools see it, and
`stop_owner` ends all of them. A task's status is read from the process when asked,
never stored at start: Claude Code's own reports #12302, #13091 and #14049 are tasks that kept
saying "running" after they had ended.
"""
```

new:

```python
"""Tracks the bash tool's background commands by owner: their output files, status and end."""
```

**2.** `src/substrate/tools/shell_tool.py`, lines 2–9, old:

```python
# Copyright (C) 2026 Peter Laffey

from __future__ import annotations

import os
import subprocess
from pathlib import Path
from typing import Annotated, Any, Final
```

new:

```python
# Copyright (C) 2026 Peter Laffey
"""Defines the bash tool and the tools that read, stop and list its background tasks."""

from __future__ import annotations

import os
import signal
import subprocess
import time
from pathlib import Path
from typing import Annotated, Any, Final
```

**3.** `src/substrate/tools/shell_tool.py`, line 14, old:

```python
from substrate.tools.tool import ToolContext, as_boolean
```

new:

```python
from substrate.tools.tool import ToolContext
from substrate.tools.utils import as_boolean
```

**4.** `src/substrate/tools/shell_tool.py`, lines 41–45, old:

```python
def kill_process_group(proc: subprocess.Popen[Any]) -> None:
    import os
    import signal

    try:
```

new:

```python
def kill_process_group(proc: subprocess.Popen[Any]) -> None:
    try:
```

**5.** `src/substrate/tools/shell_tool.py`, lines 63–66, old:

```python
) -> dict[str, Any]:
    import time

    command = str(args.cmd)
```

new:

```python
) -> dict[str, Any]:
    command = str(args.cmd)
```

### Content assertions

- `grep -qx 'import signal' src/substrate/tools/shell_tool.py`
- `grep -qx 'import time' src/substrate/tools/shell_tool.py`
- `grep -qx 'from substrate.tools.utils import as_boolean' src/substrate/tools/shell_tool.py`
- `sh -c '! grep -n "^    import " src/substrate/tools/shell_tool.py'`

### Command exit codes

Each returns 0. `RUN` stands for `uv run --locked --extra dev --python 3.12`.

- `RUN ruff check src/substrate/tools/background_tasks.py src/substrate/tools/shell_tool.py`
- `RUN ruff format --check src/substrate/tools/background_tasks.py src/substrate/tools/shell_tool.py`
- `RUN ruff check --config ruff-form.toml src/substrate/tools/background_tasks.py src/substrate/tools/shell_tool.py`
- `RUN mypy src/substrate/tools/background_tasks.py src/substrate/tools/shell_tool.py`
- `RUN pytest tests/test_structure.py --runxfail -k "tools/background_tasks.py or tools/shell_tool.py"`
- `RUN pytest tests/agents/tools/test_background_commands.py tests/agents/tools/test_background_task_table.py tests/agents/tools/test_bash_arguments.py tests/agents/tools/test_bash_cut_marker.py tests/agents/tools/test_bash_deadline.py tests/agents/tools/test_bash_environment.py tests/agents/patterns/test_coding_gate_kills_its_group.py`

## done criteria

Both modules meet the form.

## notes

- `tests/agents/patterns/test_coding_gate_kills_its_group.py:46` patches `killpg` on the `os` module itself, so the patch reaches `kill_process_group` through the top import.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] `Emits` names no tag; the card is behavior-preserving.
- [x] Assertions and commands run as written.
- [x] Observation contract not required (`architecture`).
- [x] Two files, one concept.
