# Sprint 635 — `test_inject_event.py` and `test_tool_progress.py` open with one plain sentence

```yaml
---
id: 635
status: pending
phase: 1
pass_kind: docs
---
```

Kind: docstring. Written against substrate `fbddbee4`. Cards of other chunks may retarget import lines of these two files before this card runs; this card quotes only the docstring lines (3–11 and 3–19), which no such card touches, and its line counts assume one-line import retargets that keep each file's length.

## scope

Replace the module docstrings of `tests/kernel/test_inject_event.py` (lines 3–11, which cite "Phase-8 item 7") and `tests/agents/tool_loop/test_tool_progress.py` (lines 3–19, which open "Phase 8 item 8") with one plain sentence each, saying what the file tests. The property to check: each file's module docstring is the one line below, and both pass.

## prerequisites

- none

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/kernel/test_inject_event.py` (140 lines)
- `tests/agents/tool_loop/test_tool_progress.py` (138 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the docstring lines change; no test is removed or skipped.

## artifact contract

### Files created

- none

### Files modified

- `tests/kernel/test_inject_event.py`
- `tests/agents/tool_loop/test_tool_progress.py`

### Steps

1. In `tests/kernel/test_inject_event.py`, replace lines 3–11.

   Old:

```python
"""Runtime.inject_event — peer to cancel_producer on the daemon-facing surface.

Where cancel_producer stops a live Producer, inject_event records an external
decision on the run's record so triggers subscribed to its kind fire. The frame
appends with producer=null (externally supplied, same as the resume path in
_resume_bootstrap). This is the primitive Phase-8 item 7 uses to write
InterruptRequested onto a live session record; item 8's ToolProgress emission
uses the same primitive from the tool runner's worker thread.
"""
```

   New:

```python
"""Tests `Runtime.inject_event`: an external event lands with no producer and fires its Trigger."""
```

   Line 4 stays blank and line 5 is then `from __future__ import annotations`. The file is then 132 lines.

2. In `tests/agents/tool_loop/test_tool_progress.py`, replace lines 3–19.

   Old:

```python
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

```python
"""Tests that the bash tool streams each output line onto the record as a `ToolProgress` event."""
```

   Line 4 stays blank and line 5 is then `from __future__ import annotations`. The file is then 122 lines.

### Content assertions

- `sed -n 3p tests/kernel/test_inject_event.py` prints `"""Tests `Runtime.inject_event`: an external event lands with no producer and fires its Trigger."""`.
- `sed -n 3p tests/agents/tool_loop/test_tool_progress.py` prints `"""Tests that the bash tool streams each output line onto the record as a `ToolProgress` event."""`.
- `test "$(wc -l < tests/kernel/test_inject_event.py | tr -d ' ')" = 132 && test "$(wc -l < tests/agents/tool_loop/test_tool_progress.py | tr -d ' ')" = 122` returns 0.
- `sh -c "! grep -qiE 'phase[- ]8' tests/kernel/test_inject_event.py tests/agents/tool_loop/test_tool_progress.py"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/kernel/test_inject_event.py tests/agents/tool_loop/test_tool_progress.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/kernel/test_inject_event.py tests/agents/tool_loop/test_tool_progress.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_inject_event.py tests/agents/tool_loop/test_tool_progress.py -q`

No `mypy` command: the files are under `tests/`.

## observation contract

- The pytest command passes as at `fbddbee4` (four tests in each file).
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Each file's docstring is the one sentence above, and every command above returns 0.

## notes

- Inventory: `DECK-chunk-2-remaining.md`, group 4, rows G4-13 and G4-14. "Phase 8 item N" names a stage of an old plan; Settled G2 of that deck counts it with "stage".
- Old paragraphs go (chunk 1 Settled 9). Each sentence is under 100 columns (`W505`).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
