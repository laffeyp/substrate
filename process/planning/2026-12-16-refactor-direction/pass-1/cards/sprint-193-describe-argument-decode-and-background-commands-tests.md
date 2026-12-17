# Sprint 193 — `test_argument_decode.py` and `test_background_commands.py` open with one plain sentence

```yaml
---
id: 193
status: pending
phase: 1
pass_kind: docs
---
```

Kind: fold (a description replaces a history). Written against substrate `76feb96b`.

## scope

Replace the module docstring of `tests/agents/tools/test_argument_decode.py` (lines 3–5, citing sprint 431) and of `tests/agents/tools/test_background_commands.py` (lines 3–7, citing UI sprint 103 and naming `process/sprints/sprint-103-supervised-background-commands.md`, which does not exist in this repository) with one plain sentence each, saying what the file tests (PEP 257; deck Settled 9). The property to check: each docstring is one line and cites no sprint, stage, round, section mark, decision or amendment, and names no path.

## prerequisites

- none

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/agents/tools/test_argument_decode.py` (314 lines)
- `tests/agents/tools/test_background_commands.py` (167 lines)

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

- `tests/agents/tools/test_argument_decode.py`
- `tests/agents/tools/test_background_commands.py`

### Steps

1. In `tests/agents/tools/test_argument_decode.py`, replace lines 3–5 with one line. Line 5 ends with the closing `"""`. Line 6 (blank) and line 7 (`from __future__ import annotations`) stay.

   Old (lines 3–5):

```python
"""Sprint 431: the Tool[Args] decode seam. read_file reads a ReadFile Struct decoded from the
UNCHANGED recorded positional list; the recorded ToolCall.args, the ToolResult bytes, the error
text and the model-facing schema are identical to the pre-seam list-taking body."""
```

   New (line 3):

```python
"""Tests that each tool decodes its recorded positional arguments into its argument Struct."""
```

2. In `tests/agents/tools/test_background_commands.py`, replace lines 3–7 with one line. Line 8 (blank) and line 9 (`from __future__ import annotations`) stay.

   Old (lines 3–7):

```python
"""UI sprint 103: supervised background commands for the bash tool.

One test per invariant on process/sprints/sprint-103-supervised-background-commands.md. Reference
behaviour: Claude Code's Bash tool (code.claude.com/docs/en/tools-reference, "Background commands").
"""
```

   New (line 3):

```python
"""Tests the bash tool's background commands: start, read, stop, output cap and ownership."""
```

### Content assertions

- `grep -cF '"""Tests that each tool decodes its recorded positional arguments into its argument Struct."""' tests/agents/tools/test_argument_decode.py` prints `1`.
- `grep -cF '"""Tests the bash tool'"'"'s background commands: start, read, stop, output cap and ownership."""' tests/agents/tools/test_background_commands.py` prints `1`.
- For each of the two paths, `uv run --locked --extra dev --python 3.12 python -c "import ast, re, sys; d = ast.get_docstring(ast.parse(open(sys.argv[1]).read())); assert d and '\n' not in d and not re.search(r'sprint|stage [0-9]|§|round [0-9]|decision #|amendment|r[0-9]+:|/', d, re.I)" <path>` returns 0.
- For each of the two paths, `head -2 <path> | grep -c '^# '` prints `2`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/agents/tools/test_argument_decode.py tests/agents/tools/test_background_commands.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/agents/tools/test_argument_decode.py tests/agents/tools/test_background_commands.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/agents/tools/test_argument_decode.py tests/agents/tools/test_background_commands.py -q`

## observation contract

- No record changes by design. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both files open, after their two header lines, with the sentence given, and every command above returns 0.

## notes

- Gap-B list entries 79 and 80.
- Neither file holds a NOTE comment, and no card of 054–108 changes either file.
- The gap-B list records `docs/en/tools-reference` and `process/sprints/sprint-103-supervised-background-commands.md` as missing paths named by `test_background_commands.py`; both go with the old docstring.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
