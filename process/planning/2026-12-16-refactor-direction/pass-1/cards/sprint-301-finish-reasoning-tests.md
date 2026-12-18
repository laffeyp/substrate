---
id: 301
status: pending
phase: 1
pass_kind: docs
---

# Sprint 301 — finish the two reasoning tests

## scope

Finish `tests/agents/models/test_ollama_reasoning_effort.py` and `tests/agents/models/test_stream_parsers_reasoning.py`: each gains a docstring of one plain sentence that says what the module tests. No other line changes.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `tests/agents/models/test_ollama_reasoning_effort.py`
- `tests/agents/models/test_stream_parsers_reasoning.py`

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

- `tests/agents/models/test_ollama_reasoning_effort.py`
- `tests/agents/models/test_stream_parsers_reasoning.py`

### Edits

**`tests/agents/models/test_ollama_reasoning_effort.py`**, lines 2–4. Old:

```
# Copyright (C) 2026 Peter Laffey

from __future__ import annotations
```

New:

```
# Copyright (C) 2026 Peter Laffey
"""Tests how OllamaResponder maps a reasoning effort to the think field of its request."""

from __future__ import annotations
```

**`tests/agents/models/test_stream_parsers_reasoning.py`**, lines 2–3. Old:

```
# Copyright (C) 2026 Peter Laffey
from __future__ import annotations
```

New:

```
# Copyright (C) 2026 Peter Laffey
"""Tests that the stream parsers read thinking, interim text, tool calls and usage."""

from __future__ import annotations
```

### Content assertions

- `grep -qxF '"""Tests how OllamaResponder maps a reasoning effort to the think field of its request."""' tests/agents/models/test_ollama_reasoning_effort.py`
- `grep -qxF '"""Tests that the stream parsers read thinking, interim text, tool calls and usage."""' tests/agents/models/test_stream_parsers_reasoning.py`
- `python3 -c "import ast,sys; d=[ast.get_docstring(ast.parse(open(p).read())) for p in sys.argv[1:]]; sys.exit(any(x is None or chr(10) in x for x in d))" tests/agents/models/test_ollama_reasoning_effort.py tests/agents/models/test_stream_parsers_reasoning.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/agents/models/test_ollama_reasoning_effort.py tests/agents/models/test_stream_parsers_reasoning.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/agents/models/test_ollama_reasoning_effort.py tests/agents/models/test_stream_parsers_reasoning.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml tests/agents/models/test_ollama_reasoning_effort.py tests/agents/models/test_stream_parsers_reasoning.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/agents/models/test_ollama_reasoning_effort.py tests/agents/models/test_stream_parsers_reasoning.py` returns 0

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
