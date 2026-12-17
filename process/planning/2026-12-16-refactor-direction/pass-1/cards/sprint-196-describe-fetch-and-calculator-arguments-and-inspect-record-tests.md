# Sprint 196 — `test_fetch_and_calculator_arguments.py` and `test_inspect_record.py` open with one plain sentence

```yaml
---
id: 196
status: pending
phase: 1
pass_kind: docs
---
```

Kind: fold (a description replaces a history). Written against substrate `76feb96b`.

## scope

Replace the module docstring of `tests/agents/tools/test_fetch_and_calculator_arguments.py` (lines 3–8, citing sprints 433 and 437) and of `tests/agents/tools/test_inspect_record.py` (lines 3–8, citing sprint 227) with one plain sentence each, saying what the file tests (PEP 257; deck Settled 9). The property to check: each docstring is one line and cites no sprint, stage, round, section mark, decision or amendment.

## prerequisites

- 096 (changes line 20 of `tests/agents/tools/test_inspect_record.py`; the line count stays 287 and lines 1–8 do not change)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/agents/tools/test_fetch_and_calculator_arguments.py` (100 lines)
- `tests/agents/tools/test_inspect_record.py` (287 lines, as card 096 leaves it: line 20 reads `from substrate.producer import Producer`)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the docstrings change. Lines 1–2 (the SPDX license line and the copyright line) of each file stay word for word, and so does every line after the docstring, the import line card 096 changed included.
- No test is removed, skipped or renamed.

## artifact contract

### Files created

- none

### Files modified

- `tests/agents/tools/test_fetch_and_calculator_arguments.py`
- `tests/agents/tools/test_inspect_record.py`

### Steps

1. In `tests/agents/tools/test_fetch_and_calculator_arguments.py`, replace lines 3–8 with one line. Line 8 ends with the closing `"""`. Line 9 (blank) and line 10 (`from __future__ import annotations`) stay.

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
"""Tests the recorded arguments and results of web_fetch, add and mul, and their schemas."""
```

2. In `tests/agents/tools/test_inspect_record.py`, as card 096 leaves it, replace lines 3–8 with one line. Line 9 (blank) and line 10 (`from __future__ import annotations`) stay.

   Old (lines 3–8):

```python
"""Sprint 227 — inspect_record: five formats, five filters, HMAC cursor,
token-budget cap.

Reads a record the module writes with the kernel under `tmp_path`: forty `Verdict` events, long
enough to page at a 50-token cap.
"""
```

   New (line 3):

```python
"""Tests the inspect_record tool's formats, filters, signed cursors and token cap."""
```

### Content assertions

- `grep -cF '"""Tests the recorded arguments and results of web_fetch, add and mul, and their schemas."""' tests/agents/tools/test_fetch_and_calculator_arguments.py` prints `1`.
- `grep -cF '"""Tests the inspect_record tool'"'"'s formats, filters, signed cursors and token cap."""' tests/agents/tools/test_inspect_record.py` prints `1`.
- `grep -c '^from substrate.producer import Producer$' tests/agents/tools/test_inspect_record.py` prints `1`.
- For each of the two paths, `uv run --locked --extra dev --python 3.12 python -c "import ast, re, sys; d = ast.get_docstring(ast.parse(open(sys.argv[1]).read())); assert d and '\n' not in d and not re.search(r'sprint|stage [0-9]|§|round [0-9]|decision #|amendment|r[0-9]+:', d, re.I)" <path>` returns 0.
- For each of the two paths, `head -2 <path> | grep -c '^# '` prints `2`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/agents/tools/test_fetch_and_calculator_arguments.py tests/agents/tools/test_inspect_record.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/agents/tools/test_fetch_and_calculator_arguments.py tests/agents/tools/test_inspect_record.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/agents/tools/test_fetch_and_calculator_arguments.py tests/agents/tools/test_inspect_record.py -q`

## observation contract

- No record changes by design. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both files open, after their two header lines, with the sentence given, line 15 of `test_inspect_record.py` (line 20 before this card) still reads `from substrate.producer import Producer`, and every command above returns 0.

## notes

- Gap-B list entries 85 and 86.
- Neither file holds a NOTE comment. Card 096 changes `tests/agents/tools/test_inspect_record.py` (line 20, an import) and runs first; card 060 names it only as a test it runs.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
