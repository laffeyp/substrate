---
id: 310
status: pending
phase: 1
pass_kind: docs
---

# Sprint 310 — finish the tool-context and tool-progress tests

## scope

Finish `tests/agents/tool_loop/test_tool_context.py` and `tests/agents/tool_loop/test_tool_progress.py`: the docstring of each becomes one plain sentence that says what the module tests. No other line changes.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `tests/agents/tool_loop/test_tool_context.py`
- `tests/agents/tool_loop/test_tool_progress.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No test, import or assertion changes.
- Both files stay in their folder.

## artifact contract

### Files created

- none

### Files modified

- `tests/agents/tool_loop/test_tool_context.py`
- `tests/agents/tool_loop/test_tool_progress.py`

### Edits

**`tests/agents/tool_loop/test_tool_context.py`**, lines 3–6. Old:

```
"""Sprint 438 — the producer builds a `ToolContext` per call and passes it as the body's second
argument. This probe body reads `call_id`, `runtime`, `record_root`, and checks
that `report_progress` reaches the chunk emit (the caller passes the offset and eof) and
`on_cancel` appends to the producer's `cancel_hooks` list."""
```

New:

```
"""Tests that each tool call receives a ToolContext wired to the state of its producer."""
```

**`tests/agents/tool_loop/test_tool_progress.py`**, lines 3–19. Old:

```
"""Phase 8 item 8 — ToolProgress emission from a streaming bash tool.

The tool_loop's run_tool passes a ToolContext (call_id, report_progress) to
the body inside asyncio.to_thread; bash runs subprocess.Popen with a
line-buffered stdout and calls ctx.report_progress for each line, which
reaches emit_tool_progress.
emit_tool_progress reads the current Runtime from the kernel's
CURRENT_RUNTIME contextvar and enqueues the envelope via
loop.call_soon_threadsafe(runtime.inject_event, ...).

The test runs a bash command that emits three lines with a small delay
between each and verifies the record carries:
  - Three ToolProgress envelopes, each with producer=null and monotonic
    offset advancing by the line's byte length.
  - A trailing ToolProgress(eof=True, chunk="") that closes the stream.
  - The paired ToolResult carrying the full concatenated stdout.
"""
```

New:

```
"""Tests that the bash tool streams each output line onto the record as a ToolProgress event."""
```

### Content assertions

- `grep -qxF '"""Tests that each tool call receives a ToolContext wired to the state of its producer."""' tests/agents/tool_loop/test_tool_context.py`
- `grep -qxF '"""Tests that the bash tool streams each output line onto the record as a ToolProgress event."""' tests/agents/tool_loop/test_tool_progress.py`
- `python3 -c "import ast,sys; d=[ast.get_docstring(ast.parse(open(p).read())) for p in sys.argv[1:]]; sys.exit(any(x is None or chr(10) in x for x in d))" tests/agents/tool_loop/test_tool_context.py tests/agents/tool_loop/test_tool_progress.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/agents/tool_loop/test_tool_context.py tests/agents/tool_loop/test_tool_progress.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/agents/tool_loop/test_tool_context.py tests/agents/tool_loop/test_tool_progress.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml tests/agents/tool_loop/test_tool_context.py tests/agents/tool_loop/test_tool_progress.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/agents/tool_loop/test_tool_context.py tests/agents/tool_loop/test_tool_progress.py` returns 0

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
