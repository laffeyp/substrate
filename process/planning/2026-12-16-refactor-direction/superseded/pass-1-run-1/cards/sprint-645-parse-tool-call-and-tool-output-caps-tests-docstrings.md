# Sprint 645 — `test_parse_tool_call.py` and `test_tool_output_caps.py` open with one plain sentence

```yaml
---
id: 645
status: pending
phase: 1
pass_kind: docs
---
```

Kind: docstring. Written against substrate `fbddbee4`. No written card before this one changes either file.

## scope

Give `tests/agents/tool_loop/test_parse_tool_call.py` and `tests/agents/tool_loop/test_tool_output_caps.py`, which have no module docstring, a one-sentence docstring on line 3. The property to check: `ast.get_docstring` of each file returns the sentence below, and both pass.

## prerequisites

- none

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/agents/tool_loop/test_parse_tool_call.py` (66 lines)
- `tests/agents/tool_loop/test_tool_output_caps.py` (133 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the files above

### Invariants

- `process/signals/current.json` is not modified.
- No code changes; no test is removed or skipped.

## artifact contract

### Files created

- none

### Files modified

- `tests/agents/tool_loop/test_parse_tool_call.py`
- `tests/agents/tool_loop/test_tool_output_caps.py`

### Steps

1. In `tests/agents/tool_loop/test_parse_tool_call.py`, lines 3 and 4 are blank and line 5 is `from tests.support.tool_loop import SUITE`. Replace line 3 (blank) with this line; line 4 stays blank.

```python
"""Tests that `parse_tool_call` reads native tool calls and JSON tool calls in text."""
```

   The file stays 66 lines.

2. In `tests/agents/tool_loop/test_tool_output_caps.py`, line 3 is blank and line 4 is `import pytest`. After line 2 (`# Copyright (C) 2026 Peter Laffey`), insert this one line; the blank line 3 then follows it.

```python
"""Tests that tool outputs are capped by size, and an image is stored as a blob."""
```

   The file is then 134 lines.

### Content assertions

- `sed -n 3p tests/agents/tool_loop/test_parse_tool_call.py` prints `"""Tests that `parse_tool_call` reads native tool calls and JSON tool calls in text."""`.
- `sed -n 5p tests/agents/tool_loop/test_parse_tool_call.py` prints `from tests.support.tool_loop import SUITE`.
- `sed -n 3p tests/agents/tool_loop/test_tool_output_caps.py` prints `"""Tests that tool outputs are capped by size, and an image is stored as a blob."""`.
- `test "$(wc -l < tests/agents/tool_loop/test_parse_tool_call.py | tr -d ' ')" = 66 && test "$(wc -l < tests/agents/tool_loop/test_tool_output_caps.py | tr -d ' ')" = 134` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/agents/tool_loop/test_parse_tool_call.py tests/agents/tool_loop/test_tool_output_caps.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/agents/tool_loop/test_parse_tool_call.py tests/agents/tool_loop/test_tool_output_caps.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/agents/tool_loop/test_parse_tool_call.py tests/agents/tool_loop/test_tool_output_caps.py -q`

No `mypy` command: the files are under `tests/`.

## observation contract

- The pytest command passes as at `fbddbee4`; `test_read_image_stores_pixels_in_blob_not_inline` skips where `sips` is absent, as before.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Each file opens, after its licence header, with the one sentence above, and every command above returns 0.

## notes

- Inventory: `DECK-chunk-2-remaining.md`, group 4, rows G4-33 and G4-34 (no module docstring). Step 1 replaces a blank line instead of inserting, so that one blank line, not two, separates the docstring from the import, which is the form `ruff format` keeps. Each sentence is under 100 columns (`W505`).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
