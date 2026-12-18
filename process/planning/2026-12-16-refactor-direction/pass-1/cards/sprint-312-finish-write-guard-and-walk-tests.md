---
id: 312
status: pending
phase: 1
pass_kind: docs
---

# Sprint 312 — finish the write-guard and file-walk tests

## scope

Finish `tests/agents/tool_loop/test_tool_runner_write_guard.py` and `tests/agents/tools/test_walking_tools_bounded.py`: the docstring of each becomes one plain sentence that says what the module tests, and the second imports `ToolCancelled` from `substrate.tools.exceptions`, its home in the form. No other line changes.

## prerequisites

- the `cli-tools` card (block 101–140) that creates `src/substrate/tools/exceptions.py` with `ToolCancelled`
- the `cli-tools` card that finishes `src/substrate/tools/file_tools.py`, which raises that class

## context_files

- `../sdd-kit-3/AGENTS.md`
- `src/substrate/tools/exceptions.py`
- `tests/agents/tool_loop/test_tool_runner_write_guard.py`
- `tests/agents/tools/test_walking_tools_bounded.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No test or assertion changes.
- Both files stay in their folder.

## artifact contract

### Files created

- none

### Files modified

- `tests/agents/tool_loop/test_tool_runner_write_guard.py`
- `tests/agents/tools/test_walking_tools_bounded.py`

### Edits

**`tests/agents/tool_loop/test_tool_runner_write_guard.py`**, lines 3–4. Old:

```
"""The repeated-write guard in `tool_runner` compares the file a write lands on, not its name:
`a/main.py` then `b/main.py` are two files; `a/main.py` then `./a/../a/main.py` is one."""
```

New:

```
"""Tests that the repeated-write guard compares the file a write lands on, not its name."""
```

**`tests/agents/tools/test_walking_tools_bounded.py`**, lines 3–8. Old:

```
"""UI sprint 107: glob and grep stop at their caps and at the user's interrupt.

A model in the Axis B shakeout called `glob("**/*", "/")`. The tool sorted every match on the
disk before applying its 200-hit cap (grep sorted `rglob("*")` the same way), and the walk ran in
a worker thread that the interrupt could not reach, so the turn ran past the flow's 300 s limit.
"""
```

New:

```
"""Tests that glob and grep stop at their hit caps and that a cancel stops the file walk."""
```

**`tests/agents/tools/test_walking_tools_bounded.py`**, lines 16–18 before the edit above. Old:

```
from substrate.tools import file_tools
from substrate.tools.file_tools import MAX_GLOB_HITS, MAX_GREP_HITS, Glob, Grep, glob, grep
from substrate.tools.tool import ToolCancelled
```

New:

```
from substrate.tools import file_tools
from substrate.tools.exceptions import ToolCancelled
from substrate.tools.file_tools import MAX_GLOB_HITS, MAX_GREP_HITS, Glob, Grep, glob, grep
```

### Content assertions

- `grep -qxF 'from substrate.tools.exceptions import ToolCancelled' tests/agents/tools/test_walking_tools_bounded.py`
- `sh -c '! grep -q "substrate.tools.tool import" tests/agents/tools/test_walking_tools_bounded.py'`
- `grep -qxF '"""Tests that the repeated-write guard compares the file a write lands on, not its name."""' tests/agents/tool_loop/test_tool_runner_write_guard.py`
- `grep -qxF '"""Tests that glob and grep stop at their hit caps and that a cancel stops the file walk."""' tests/agents/tools/test_walking_tools_bounded.py`
- `python3 -c "import ast,sys; d=[ast.get_docstring(ast.parse(open(p).read())) for p in sys.argv[1:]]; sys.exit(any(x is None or chr(10) in x for x in d))" tests/agents/tool_loop/test_tool_runner_write_guard.py tests/agents/tools/test_walking_tools_bounded.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/agents/tool_loop/test_tool_runner_write_guard.py tests/agents/tools/test_walking_tools_bounded.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/agents/tool_loop/test_tool_runner_write_guard.py tests/agents/tools/test_walking_tools_bounded.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml tests/agents/tool_loop/test_tool_runner_write_guard.py tests/agents/tools/test_walking_tools_bounded.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/agents/tool_loop/test_tool_runner_write_guard.py tests/agents/tools/test_walking_tools_bounded.py` returns 0

## observation contract

None; the card changes no behavior.

## done criteria

Each module opens with its one sentence, and the checks above exit 0.

## notes

`mypy` covers only `src/substrate`, so it does not run here.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
