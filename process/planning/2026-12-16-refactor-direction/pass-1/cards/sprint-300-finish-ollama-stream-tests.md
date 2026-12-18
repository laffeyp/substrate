---
id: 300
status: pending
phase: 1
pass_kind: docs
---

# Sprint 300 — finish the Ollama stream tests

## scope

Finish `tests/agents/models/test_ollama_stream.py` and `tests/agents/models/test_ollama_stream_tools.py`: each opens with one plain sentence that says what the module tests. No other line changes.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `tests/agents/models/test_ollama_stream.py`
- `tests/agents/models/test_ollama_stream_tools.py`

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

- `tests/agents/models/test_ollama_stream.py`
- `tests/agents/models/test_ollama_stream_tools.py`

### Edits

**`tests/agents/models/test_ollama_stream.py`**, lines 3–9. Old:

```
"""The pure members of OllamaResponder's streaming read (sprint 554a).

`thinking` and `streamed_reply` are the no-I/O halves of the 554a streaming
addition: the public read of the `think` flag, and the assembly of a streamed
reply's accumulated `content` with its final NDJSON line. The network path —
`astream_chat` against a live daemon — is covered by the session test in 554b.
"""
```

New:

```
"""Tests OllamaResponder.thinking and streamed_reply, the parts of its stream with no I/O."""
```

**`tests/agents/models/test_ollama_stream_tools.py`**, lines 2–4. Old:

```
# Copyright (C) 2026 Peter Laffey

from __future__ import annotations
```

New:

```
# Copyright (C) 2026 Peter Laffey
"""Tests the streamed tool turn of OllamaResponder: deltas, tool calls, usage and truncation."""

from __future__ import annotations
```

### Content assertions

- `grep -qxF '"""Tests OllamaResponder.thinking and streamed_reply, the parts of its stream with no I/O."""' tests/agents/models/test_ollama_stream.py`
- `grep -qxF '"""Tests the streamed tool turn of OllamaResponder: deltas, tool calls, usage and truncation."""' tests/agents/models/test_ollama_stream_tools.py`
- `python3 -c "import ast,sys; d=[ast.get_docstring(ast.parse(open(p).read())) for p in sys.argv[1:]]; sys.exit(any(x is None or chr(10) in x for x in d))" tests/agents/models/test_ollama_stream.py tests/agents/models/test_ollama_stream_tools.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/agents/models/test_ollama_stream.py tests/agents/models/test_ollama_stream_tools.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/agents/models/test_ollama_stream.py tests/agents/models/test_ollama_stream_tools.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml tests/agents/models/test_ollama_stream.py tests/agents/models/test_ollama_stream_tools.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/agents/models/test_ollama_stream.py tests/agents/models/test_ollama_stream_tools.py` returns 0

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
