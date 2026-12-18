# Sprint 198 — `test_walking_tools_bounded.py` and `test_command_line.py` open with one plain sentence

```yaml
---
id: 198
status: pending
phase: 1
pass_kind: docs
---
```

Kind: fold (a description replaces a history). Written against substrate `76feb96b`.

## scope

Replace the module docstring of `tests/agents/tools/test_walking_tools_bounded.py` (lines 3–8, citing UI sprint 107) and of `tests/command_line/test_command_line.py` (lines 3–4, citing "design §5" and "§5.1") with one plain sentence each, saying what the file tests (PEP 257; deck Settled 9). The property to check: each docstring is one line and cites no sprint, stage, round, section mark, decision or amendment.

## prerequisites

- 093 (changes lines 12, 27, 199, 300 and 350 of `tests/command_line/test_command_line.py`; the line count stays 459 and lines 1–4 do not change)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/agents/tools/test_walking_tools_bounded.py` (53 lines)
- `tests/command_line/test_command_line.py` (459 lines, as card 093 leaves it: line 12 reads `from substrate.producer import Producer`)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the docstrings change. Lines 1–2 (the SPDX license line and the copyright line) of each file stay word for word, and so does every line after the docstring, the five lines card 093 changed included.
- No test is removed, skipped or renamed: `test_command_line.py` keeps its 26 test functions.

## artifact contract

### Files created

- none

### Files modified

- `tests/agents/tools/test_walking_tools_bounded.py`
- `tests/command_line/test_command_line.py`

### Steps

1. In `tests/agents/tools/test_walking_tools_bounded.py`, replace lines 3–8 with one line. Line 9 (blank) and line 10 (`from __future__ import annotations`) stay.

   Old (lines 3–8):

```python
"""UI sprint 107: glob and grep stop at their caps and at the user's interrupt.

A model in the Axis B shakeout called `glob("**/*", "/")`. The tool sorted every match on the
disk before applying its 200-hit cap (grep sorted `rglob("*")` the same way), and the walk ran in
a worker thread that the interrupt could not reach, so the turn ran past the flow's 300 s limit.
"""
```

   New (line 3):

```python
"""Tests that glob and grep stop at their hit caps and when cancelled."""
```

2. In `tests/command_line/test_command_line.py`, as card 093 leaves it, replace lines 3–4 with one line. Line 4 ends with the closing `"""`. Line 5 (blank) and line 6 (`from click.testing import CliRunner`) stay.

   Old (lines 3–4):

```python
"""CLI tests (design §5; F-CLI-1..6): the commands run end to end over a real run record through
Click's CliRunner, asserting the documented output shapes and exit codes (§5.1)."""
```

   New (line 3):

```python
"""Tests the substrate command line end to end over real run records through Click's CliRunner."""
```

### Content assertions

- `grep -cF '"""Tests that glob and grep stop at their hit caps and when cancelled."""' tests/agents/tools/test_walking_tools_bounded.py` prints `1`.
- `grep -cF '"""Tests the substrate command line end to end over real run records through Click'"'"'s CliRunner."""' tests/command_line/test_command_line.py` prints `1`.
- `grep -c 'substrate.producer import Producer' tests/command_line/test_command_line.py` prints `5`, and `grep -c 'producer\.definition' tests/command_line/test_command_line.py` prints `0`.
- For each of the two paths, `uv run --locked --extra dev --python 3.12 python -c "import ast, re, sys; d = ast.get_docstring(ast.parse(open(sys.argv[1]).read())); assert d and '\n' not in d and not re.search(r'sprint|stage [0-9]|§|round [0-9]|decision #|amendment|r[0-9]+:|F-CLI', d, re.I)" <path>` returns 0.
- For each of the two paths, `head -2 <path> | grep -c '^# '` prints `2`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/agents/tools/test_walking_tools_bounded.py tests/command_line/test_command_line.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/agents/tools/test_walking_tools_bounded.py tests/command_line/test_command_line.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/agents/tools/test_walking_tools_bounded.py tests/command_line/test_command_line.py -q`

## observation contract

- No record changes by design. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both files open, after their two header lines, with the sentence given, the five `substrate.producer import Producer` lines card 093 wrote are unchanged, and every command above returns 0.

## notes

- Gap-B list entries 89 and 90 (the last entry of this range).
- Neither file holds a NOTE comment. Card 093 changes `tests/command_line/test_command_line.py` and runs first; cards 038, 039, 061, 062 and 063 name it only as a test they run, and card 124 only in a search.
- `test_command_line.py` is 459 lines before this card and 458 after; ruff's E501 does not reach the long string lines at 199 and 300 (now 198 and 299), which `ruff check` passes today with the same content.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
