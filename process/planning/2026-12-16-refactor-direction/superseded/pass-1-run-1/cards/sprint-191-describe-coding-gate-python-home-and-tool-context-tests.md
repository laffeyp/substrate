# Sprint 191 — `test_coding_gate_python_home.py` and `test_tool_context.py` open with one plain sentence

```yaml
---
id: 191
status: pending
phase: 1
pass_kind: docs
---
```

Kind: fold (a description replaces a history). Written against substrate `76feb96b`.

## scope

Replace the module docstring of `tests/agents/patterns/test_coding_gate_python_home.py` (lines 3–6, citing UI sprint 177) and of `tests/agents/tool_loop/test_tool_context.py` (lines 3–6, citing sprint 438) with one plain sentence each, saying what the file tests (PEP 257; deck Settled 9). The property to check: each docstring is one line and cites no sprint, stage, round, section mark, decision or amendment.

## prerequisites

- none

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/agents/patterns/test_coding_gate_python_home.py` (31 lines)
- `tests/agents/tool_loop/test_tool_context.py` (69 lines)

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

- `tests/agents/patterns/test_coding_gate_python_home.py`
- `tests/agents/tool_loop/test_tool_context.py`

### Steps

1. In `tests/agents/patterns/test_coding_gate_python_home.py`, replace lines 3–6 with one line. Line 6 ends with the closing `"""`. Line 7 (blank) and line 8 (`from __future__ import annotations`) stay.

   Old (lines 3–6):

```python
"""UI sprint 177: the app's Python home stays with the app. In the packaged app the server starts
with PYTHONHOME pointing into the bundle; a user's `python3` run with it died with "Failed to import
encodings module". After `release_python_home`, a session's bash gets no
PYTHONHOME, and the coding gate, which runs the app's own interpreter, gets it back."""
```

   New (line 3):

```python
"""Tests that the coding gate gets the app's PYTHONHOME back after release_python_home."""
```

2. In `tests/agents/tool_loop/test_tool_context.py`, replace lines 3–6 with one line. Line 6 ends with the closing `"""`. Line 7 (blank) and line 8 (`from __future__ import annotations`) stay.

   Old (lines 3–6):

```python
"""Sprint 438 — the producer builds a `ToolContext` per call and passes it as the body's second
argument. This probe body reads `call_id`, `runtime`, `record_root`, and checks
that `report_progress` reaches the chunk emit (the caller passes the offset and eof) and
`on_cancel` appends to the producer's `cancel_hooks` list."""
```

   New (line 3):

```python
"""Tests that each tool call receives a ToolContext wired to its producer's state."""
```

### Content assertions

- `grep -cF '"""Tests that the coding gate gets the app'"'"'s PYTHONHOME back after release_python_home."""' tests/agents/patterns/test_coding_gate_python_home.py` prints `1`.
- `grep -cF '"""Tests that each tool call receives a ToolContext wired to its producer'"'"'s state."""' tests/agents/tool_loop/test_tool_context.py` prints `1`.
- For each of the two paths, `uv run --locked --extra dev --python 3.12 python -c "import ast, re, sys; d = ast.get_docstring(ast.parse(open(sys.argv[1]).read())); assert d and '\n' not in d and not re.search(r'sprint|stage [0-9]|§|round [0-9]|decision #|amendment|r[0-9]+:', d, re.I)" <path>` returns 0.
- For each of the two paths, `head -2 <path> | grep -c '^# '` prints `2`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/agents/patterns/test_coding_gate_python_home.py tests/agents/tool_loop/test_tool_context.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/agents/patterns/test_coding_gate_python_home.py tests/agents/tool_loop/test_tool_context.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/agents/patterns/test_coding_gate_python_home.py tests/agents/tool_loop/test_tool_context.py -q`

## observation contract

- No record changes by design. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both files open, after their two header lines, with the sentence given, and every command above returns 0.

## notes

- Gap-B list entries 75 and 76.
- Neither file holds a NOTE comment, and no card of 054–108 changes either file.
- `test_the_coding_gate_gets_the_home_back` takes the fixture `released` from a conftest; the card does not touch it.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
