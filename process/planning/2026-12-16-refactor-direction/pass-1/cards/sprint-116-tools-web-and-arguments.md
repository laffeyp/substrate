# Sprint 116 — Finish `tools/web_tools.py` and `tools/tool_arguments.py`

---
id: 116
status: pending
phase: 1
pass_kind: architecture
---

## scope

Finish `src/substrate/tools/web_tools.py` and `src/substrate/tools/tool_arguments.py`: each opens with one plain sentence. Verifiable property: both modules pass the structure test and the form lint.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `src/substrate/tools/web_tools.py`
- `src/substrate/tools/tool_arguments.py`

## signal contract

### Emits

none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No line below the module docstring changes.

## artifact contract

### Files created

none

### Files modified

- `src/substrate/tools/web_tools.py`
- `src/substrate/tools/tool_arguments.py`

### Steps

**1.** `src/substrate/tools/web_tools.py`, lines 2–6, old:

```python
# Copyright (C) 2026 Peter Laffey

from __future__ import annotations

import urllib.parse
```

new:

```python
# Copyright (C) 2026 Peter Laffey
"""Defines the `web_fetch` tool, which returns the start of a URL's response body, decoded."""

from __future__ import annotations

import urllib.parse
```

**2.** `src/substrate/tools/tool_arguments.py`, lines 2–6, old:

```python
# Copyright (C) 2026 Peter Laffey

from __future__ import annotations

import json
```

new:

```python
# Copyright (C) 2026 Peter Laffey
"""Turns a model's tool call into a tool's arguments, and builds the schemas a model is shown."""

from __future__ import annotations

import json
```

### Content assertions

- `grep -q '^"""Defines the .web_fetch. tool' src/substrate/tools/web_tools.py`
- `grep -q '^"""Turns a model.s tool call into' src/substrate/tools/tool_arguments.py`

### Command exit codes

Each returns 0. `RUN` stands for `uv run --locked --extra dev --python 3.12`.

- `RUN ruff check src/substrate/tools/web_tools.py src/substrate/tools/tool_arguments.py`
- `RUN ruff format --check src/substrate/tools/web_tools.py src/substrate/tools/tool_arguments.py`
- `RUN ruff check --config ruff-form.toml src/substrate/tools/web_tools.py src/substrate/tools/tool_arguments.py`
- `RUN mypy src/substrate/tools/web_tools.py src/substrate/tools/tool_arguments.py`
- `RUN pytest tests/test_structure.py --runxfail -k "tools/web_tools.py or tools/tool_arguments.py"`
- `RUN pytest tests/agents/tools/test_fetch_and_calculator_arguments.py tests/agents/tools/test_tool_schemas.py tests/agents/tools/test_argument_decode.py`

## done criteria

Both modules meet the form.

## notes

none

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] `Emits` names no tag; the card is behavior-preserving.
- [x] Assertions and commands run as written.
- [x] Observation contract not required (`architecture`).
- [x] Two files, one concept.
