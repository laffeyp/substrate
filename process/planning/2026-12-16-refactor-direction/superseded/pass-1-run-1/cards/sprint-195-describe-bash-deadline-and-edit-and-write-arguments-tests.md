# Sprint 195 — `test_bash_deadline.py` and `test_edit_and_write_arguments.py` open with one plain sentence

```yaml
---
id: 195
status: pending
phase: 1
pass_kind: docs
---
```

Kind: fold (a description replaces a history). Written against substrate `76feb96b`.

## scope

Replace the module docstring of `tests/agents/tools/test_bash_deadline.py` (lines 3–10, citing UI sprint 101) and of `tests/agents/tools/test_edit_and_write_arguments.py` (lines 3–8, citing sprints 433 and 437) with one plain sentence each, saying what the file tests (PEP 257; deck Settled 9). The property to check: each docstring is one line and cites no sprint, stage, round, section mark, decision or amendment.

## prerequisites

- none

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/agents/tools/test_bash_deadline.py` (108 lines)
- `tests/agents/tools/test_edit_and_write_arguments.py` (80 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the docstrings change. Lines 1–2 (the SPDX license line and the copyright line) of each file stay word for word, and so does every line after the docstring.
- No test is removed, skipped or renamed.

## artifact contract

### Files created

- none

### Files modified

- `tests/agents/tools/test_bash_deadline.py`
- `tests/agents/tools/test_edit_and_write_arguments.py`

### Steps

1. In `tests/agents/tools/test_bash_deadline.py`, replace lines 3–10 with one line. Line 11 (blank) and line 12 (`from __future__ import annotations`) stay.

   Old (lines 3–10):

```python
"""UI sprint 101: the bash tool's deadline covers the whole command.

2026-10-02, session s_74df6e70…, turn 28: the model ran `node server.js & … kill %1`. In a
non-interactive shell `%1` names no job, so the server kept the tool's stdout pipe open; the
tool's read loop had no deadline (its 60 s limit applied only after stdout closed), and the turn
sat for ten minutes until the daemon's turn cap cancelled it. Cancelling did not stop the tool's
thread, so the server was still listening on :3001 after the turn was cancelled.
"""
```

   New (line 3):

```python
"""Tests that the bash tool's deadline and cancellation end the command and all it started."""
```

2. In `tests/agents/tools/test_edit_and_write_arguments.py`, replace lines 3–8 with one line. Line 8 ends with the closing `"""`. Line 9 (blank) and line 10 (`from __future__ import annotations`) stay.

   Old (lines 3–8):

```python
"""Sprint 433: edit_file, write_file, bash, bash_output, bash_stop, bash_tasks, web_fetch, add and
mul read typed args Structs decoded from the UNCHANGED recorded positional list. For each, the
tables pin what the pre-seam list body produced: the recorded ToolCall.args, the ToolResult payload,
the error type and text; and arguments_schema(Struct) equals the tool's pre-437 schema literal entry
(tests/fixtures/tool_schemas_437.json). Bodies that write or start tasks run against a fresh fixture
per call and pin the resulting file tree as well as the return value."""
```

   New (line 3):

```python
"""Tests the recorded arguments, results and file trees of edit_file and write_file."""
```

### Content assertions

- `grep -cF '"""Tests that the bash tool'"'"'s deadline and cancellation end the command and all it started."""' tests/agents/tools/test_bash_deadline.py` prints `1`.
- `grep -cF '"""Tests the recorded arguments, results and file trees of edit_file and write_file."""' tests/agents/tools/test_edit_and_write_arguments.py` prints `1`.
- For each of the two paths, `uv run --locked --extra dev --python 3.12 python -c "import ast, re, sys; d = ast.get_docstring(ast.parse(open(sys.argv[1]).read())); assert d and '\n' not in d and not re.search(r'sprint|stage [0-9]|§|round [0-9]|decision #|amendment|r[0-9]+:', d, re.I)" <path>` returns 0.
- For each of the two paths, `head -2 <path> | grep -c '^# '` prints `2`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/agents/tools/test_bash_deadline.py tests/agents/tools/test_edit_and_write_arguments.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/agents/tools/test_bash_deadline.py tests/agents/tools/test_edit_and_write_arguments.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/agents/tools/test_bash_deadline.py tests/agents/tools/test_edit_and_write_arguments.py -q`

## observation contract

- No record changes by design. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both files open, after their two header lines, with the sentence given, and every command above returns 0.

## notes

- Gap-B list entries 83 and 84.
- Neither file holds a NOTE comment, and no card of 054–108 changes either file.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
