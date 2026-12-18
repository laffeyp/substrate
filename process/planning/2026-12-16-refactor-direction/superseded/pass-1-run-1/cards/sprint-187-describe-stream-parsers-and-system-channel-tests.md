# Sprint 187 — `test_stream_parsers.py` and `test_system_channel_requests.py` open with one plain sentence

```yaml
---
id: 187
status: pending
phase: 1
pass_kind: docs
---
```

Kind: fold (a description replaces a history). Written against substrate `76feb96b`.

## scope

Replace the module docstring of `tests/agents/models/test_stream_parsers.py` (lines 3–8, citing K283 and "session vocabulary § Q") and of `tests/agents/models/test_system_channel_requests.py` (lines 3–8, citing K272 and "session vocabulary § P.3") with one plain sentence each, saying what the file tests (PEP 257; deck Settled 9). The property to check: each docstring is one line and cites no sprint, stage, round, section mark, decision or amendment.

## prerequisites

- none

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/agents/models/test_stream_parsers.py` (260 lines)
- `tests/agents/models/test_system_channel_requests.py` (35 lines)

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

- `tests/agents/models/test_stream_parsers.py`
- `tests/agents/models/test_system_channel_requests.py`

### Steps

1. In `tests/agents/models/test_stream_parsers.py`, replace lines 3–8 with one line. Line 9 (blank) and line 10 (`from __future__ import annotations`) stay.

   Old (lines 3–8):

```python
"""K283: reading a harness driver's stream (session vocabulary § Q).

The fixtures are real streams from 2026-10-10: each CLI, with the flags Substrate uses, was asked
to "Create a file named a.txt containing ok, then run the shell command: ls. Then reply done."
`codex-tools-off.jsonl` is Codex with its shell features disabled, which still wrote the file.
"""
```

   New (line 3):

```python
"""Tests the parsers that read the Claude, Codex and Cursor command-line streams."""
```

2. In `tests/agents/models/test_system_channel_requests.py`, replace lines 3–8 with one line. Line 9 (blank) and line 10 (`from __future__ import annotations`) stay.

   Old (lines 3–8):

```python
"""K272: the system channel (session vocabulary § P.3).

A bundle's style goes on the driver's system channel. A driver with one (`system_channel = True`)
receives it as `system=`; any other receives it ahead of the prompt with a blank line between.
Either way `PromptComposed.system` and `.text` are what the driver read.
"""
```

   New (line 3):

```python
"""Tests how CommandLineResponder and OllamaResponder pass a call's system prompt."""
```

### Content assertions

- `grep -cF '"""Tests the parsers that read the Claude, Codex and Cursor command-line streams."""' tests/agents/models/test_stream_parsers.py` prints `1`.
- `grep -cF '"""Tests how CommandLineResponder and OllamaResponder pass a call'"'"'s system prompt."""' tests/agents/models/test_system_channel_requests.py` prints `1`.
- For each of the two paths, `uv run --locked --extra dev --python 3.12 python -c "import ast, re, sys; d = ast.get_docstring(ast.parse(open(sys.argv[1]).read())); assert d and '\n' not in d and not re.search(r'sprint|stage [0-9]|§|round [0-9]|decision #|amendment|r[0-9]+:|\bK[0-9]+', d, re.I)" <path>` returns 0.
- For each of the two paths, `head -2 <path> | grep -c '^# '` prints `2`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/agents/models/test_stream_parsers.py tests/agents/models/test_system_channel_requests.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/agents/models/test_stream_parsers.py tests/agents/models/test_system_channel_requests.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/agents/models/test_stream_parsers.py tests/agents/models/test_system_channel_requests.py -q`

## observation contract

- No record changes by design. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both files open, after their two header lines, with the sentence given, and every command above returns 0.

## notes

- Gap-B list entries 67 and 68.
- Neither file holds a NOTE comment, and no card of 054–108 changes either file.
- `test_a_real_harness_write_is_read_from_its_stream` skips unless `SUBSTRATE_LIVE_DRIVER_TESTS=1`; pytest still returns 0.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
