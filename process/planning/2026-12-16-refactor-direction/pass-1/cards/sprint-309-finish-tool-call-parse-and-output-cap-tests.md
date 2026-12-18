---
id: 309
status: pending
phase: 1
pass_kind: docs
---

# Sprint 309 — finish the tool-call parse and output-cap tests

## scope

Finish `tests/agents/tool_loop/test_parse_tool_call.py` and `tests/agents/tool_loop/test_tool_output_caps.py`: each gains a one-sentence docstring, and the second imports `canonical_bytes` from `substrate.encoding`, its home in the form. No other line changes.

## prerequisites

- the `core` card (block 001–060) that creates `src/substrate/encoding.py` with `canonical_bytes`

## context_files

- `../sdd-kit-3/AGENTS.md`
- `src/substrate/encoding.py`
- `tests/agents/tool_loop/test_parse_tool_call.py`
- `tests/agents/tool_loop/test_tool_output_caps.py`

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

- `tests/agents/tool_loop/test_parse_tool_call.py`
- `tests/agents/tool_loop/test_tool_output_caps.py`

### Edits

**`tests/agents/tool_loop/test_parse_tool_call.py`**, lines 2–5. Old (two blank lines in the middle):

```
# Copyright (C) 2026 Peter Laffey


from tests.support.tool_loop import SUITE
```

New (one blank line after the docstring):

```
# Copyright (C) 2026 Peter Laffey
"""Tests that parse_tool_call reads native tool calls and JSON tool calls in text."""

from tests.support.tool_loop import SUITE
```

**`tests/agents/tool_loop/test_tool_output_caps.py`**, lines 2–6. Old:

```
# Copyright (C) 2026 Peter Laffey

import pytest

from substrate._support.encoding import canonical_bytes
```

New:

```
# Copyright (C) 2026 Peter Laffey
"""Tests that tool outputs are capped by size and that an image is stored as a blob."""

import pytest

from substrate.encoding import canonical_bytes
```

### Content assertions

- `grep -qxF '"""Tests that parse_tool_call reads native tool calls and JSON tool calls in text."""' tests/agents/tool_loop/test_parse_tool_call.py`
- `grep -qxF '"""Tests that tool outputs are capped by size and that an image is stored as a blob."""' tests/agents/tool_loop/test_tool_output_caps.py`
- `grep -qxF 'from substrate.encoding import canonical_bytes' tests/agents/tool_loop/test_tool_output_caps.py`
- `sh -c '! grep -q "substrate._support" tests/agents/tool_loop/test_tool_output_caps.py'`
- `python3 -c "import ast,sys; d=[ast.get_docstring(ast.parse(open(p).read())) for p in sys.argv[1:]]; sys.exit(any(x is None or chr(10) in x for x in d))" tests/agents/tool_loop/test_parse_tool_call.py tests/agents/tool_loop/test_tool_output_caps.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/agents/tool_loop/test_parse_tool_call.py tests/agents/tool_loop/test_tool_output_caps.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/agents/tool_loop/test_parse_tool_call.py tests/agents/tool_loop/test_tool_output_caps.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml tests/agents/tool_loop/test_parse_tool_call.py tests/agents/tool_loop/test_tool_output_caps.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/agents/tool_loop/test_parse_tool_call.py tests/agents/tool_loop/test_tool_output_caps.py` returns 0

## observation contract

None; the card changes no behavior.

## done criteria

Each module opens with its one sentence, neither imports `substrate._support`, and the checks above exit 0.

## notes

`mypy` covers only `src/substrate`, so it does not run here. Line 94 of `test_tool_output_caps.py`, `from substrate.event import BlobRef`, stays: `substrate.event` is the package face of that name in the form, and the name never lived in `_support`.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
