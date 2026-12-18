# Sprint 117 — Finish `tools/record_tools.py` and `tools/suite.py`

---
id: 117
status: pending
phase: 1
pass_kind: architecture
---

## scope

Finish `src/substrate/tools/record_tools.py` and `src/substrate/tools/suite.py`: each opens with one plain sentence, and `record_tools.py` imports the argument helpers from `tools/utils.py`. Verifiable property: both modules pass the structure test and the form lint.

## prerequisites

- 114 (creates `src/substrate/tools/utils.py`)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `src/substrate/tools/record_tools.py`
- `src/substrate/tools/suite.py`

## signal contract

### Emits

none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Below the module docstrings, only import lines change.

## artifact contract

### Files created

none

### Files modified

- `src/substrate/tools/record_tools.py`
- `src/substrate/tools/suite.py`

### Steps

**1.** `src/substrate/tools/record_tools.py`, lines 3–6, old:

```python
"""The `inspect_record` tool: a model reads any record, a page at a time. Five formats
(summary, narrate, events, first_divergence, run_graph), five filters (kinds, seq_range,
producer, application, time_range), a token cap of `min(1024, 0.25 * context tokens)`, and an
HMAC-signed cursor for the next page."""
```

new:

```python
"""Defines the `inspect_record` tool, with which a model reads a run record a page at a time."""
```

**2.** `src/substrate/tools/record_tools.py`, lines 22–28, old:

```python
from substrate.tools.tool import (
    TOOL_NAME_INSPECT_RECORD,
    Tool,
    ToolContext,
    positive_integer,
    require_argument,
)
```

new:

```python
from substrate.tools.tool import TOOL_NAME_INSPECT_RECORD, Tool, ToolContext
from substrate.tools.utils import positive_integer, require_argument
```

**3.** `src/substrate/tools/suite.py`, lines 2–6, old:

```python
# Copyright (C) 2026 Peter Laffey

from __future__ import annotations

from functools import partial
```

new:

```python
# Copyright (C) 2026 Peter Laffey
"""Builds the suite of file, image, web and shell tools for one root folder and one owner."""

from __future__ import annotations

from functools import partial
```

### Content assertions

- `grep -q '^"""Defines the .inspect_record. tool' src/substrate/tools/record_tools.py`
- `grep -qx 'from substrate.tools.utils import positive_integer, require_argument' src/substrate/tools/record_tools.py`
- `grep -q '^"""Builds the suite of file, image, web and shell tools' src/substrate/tools/suite.py`

### Command exit codes

Each returns 0. `RUN` stands for `uv run --locked --extra dev --python 3.12`.

- `RUN ruff check src/substrate/tools/record_tools.py src/substrate/tools/suite.py`
- `RUN ruff format --check src/substrate/tools/record_tools.py src/substrate/tools/suite.py`
- `RUN ruff check --config ruff-form.toml src/substrate/tools/record_tools.py src/substrate/tools/suite.py`
- `RUN mypy src/substrate/tools/record_tools.py src/substrate/tools/suite.py`
- `RUN pytest tests/test_structure.py --runxfail -k "tools/record_tools.py or tools/suite.py"`
- `RUN pytest tests/agents/tools/test_inspect_record.py tests/agents/tools/test_tool_schemas.py`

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
