---
id: 318
status: pending
phase: 1
pass_kind: docs
---

# Sprint 318 — finish the file-tool and record-tool tests

## scope

Finish `tests/agents/tools/test_file_tools.py` and `tests/agents/tools/test_inspect_record.py`: each opens with one plain sentence that says what the module tests. No other line changes.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `tests/agents/tools/test_file_tools.py`
- `tests/agents/tools/test_inspect_record.py`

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

- `tests/agents/tools/test_file_tools.py`
- `tests/agents/tools/test_inspect_record.py`

### Edits

**`tests/agents/tools/test_file_tools.py`**, lines 2–4. Old:

```
# Copyright (C) 2026 Peter Laffey

import pytest
```

New:

```
# Copyright (C) 2026 Peter Laffey
"""Tests the read_file, grep and glob tools: line numbers, offsets, regexes and sorted matches."""

import pytest
```

**`tests/agents/tools/test_inspect_record.py`**, lines 3–8. Old:

```
"""Sprint 227 — inspect_record: five formats, five filters, HMAC cursor,
token-budget cap.

Reads a record the module writes with the kernel under `tmp_path`: forty `Verdict` events, long
enough to page at a 50-token cap.
"""
```

New:

```
"""Tests the inspect_record tool: its formats, filters, signed cursors and token cap."""
```

### Content assertions

- `grep -qxF '"""Tests the read_file, grep and glob tools: line numbers, offsets, regexes and sorted matches."""' tests/agents/tools/test_file_tools.py`
- `grep -qxF '"""Tests the inspect_record tool: its formats, filters, signed cursors and token cap."""' tests/agents/tools/test_inspect_record.py`
- `python3 -c "import ast,sys; d=[ast.get_docstring(ast.parse(open(p).read())) for p in sys.argv[1:]]; sys.exit(any(x is None or chr(10) in x for x in d))" tests/agents/tools/test_file_tools.py tests/agents/tools/test_inspect_record.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/agents/tools/test_file_tools.py tests/agents/tools/test_inspect_record.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/agents/tools/test_file_tools.py tests/agents/tools/test_inspect_record.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml tests/agents/tools/test_file_tools.py tests/agents/tools/test_inspect_record.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/agents/tools/test_file_tools.py tests/agents/tools/test_inspect_record.py` returns 0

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
