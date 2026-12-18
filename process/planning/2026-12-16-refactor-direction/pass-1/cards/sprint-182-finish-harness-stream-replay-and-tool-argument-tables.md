---
id: 182
status: pending
phase: 1
pass_kind: docs
---

# Sprint 182 — finish harness_stream_replay and tool_argument_tables

## scope

Finish `src/substrate/testing_support/harness_stream_replay.py` and `src/substrate/testing_support/tool_argument_tables.py`: each opens with one plain sentence that says what the module does. No other line changes.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `src/substrate/testing_support/harness_stream_replay.py`
- `src/substrate/testing_support/tool_argument_tables.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No code line changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/testing_support/harness_stream_replay.py`
- `src/substrate/testing_support/tool_argument_tables.py`

### Edits

**`src/substrate/testing_support/harness_stream_replay.py`**, lines 2–3. Old:

```
# Copyright (C) 2026 Peter Laffey
from __future__ import annotations
```

New:

```
# Copyright (C) 2026 Peter Laffey
"""A command-line Responder that replays a recorded harness stream from `harness_streams/`."""

from __future__ import annotations
```

**`src/substrate/testing_support/tool_argument_tables.py`**, lines 2–3. Old:

```
# Copyright (C) 2026 Peter Laffey
from __future__ import annotations
```

New:

```
# Copyright (C) 2026 Peter Laffey
"""Reads pinned tool-argument tables from JSON files into rows for parametrized tests."""

from __future__ import annotations
```

### Content assertions

- `grep -qxF '"""A command-line Responder that replays a recorded harness stream from `harness_streams/`."""' src/substrate/testing_support/harness_stream_replay.py`
- `grep -qxF '"""Reads pinned tool-argument tables from JSON files into rows for parametrized tests."""' src/substrate/testing_support/tool_argument_tables.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/testing_support/harness_stream_replay.py src/substrate/testing_support/tool_argument_tables.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/testing_support/harness_stream_replay.py src/substrate/testing_support/tool_argument_tables.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml src/substrate/testing_support/harness_stream_replay.py src/substrate/testing_support/tool_argument_tables.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/testing_support/harness_stream_replay.py src/substrate/testing_support/tool_argument_tables.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail -k "testing_support/harness_stream_replay.py or testing_support/tool_argument_tables.py"` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/agents/models/test_stream_parsers.py tests/agents/tools/test_bash_arguments.py tests/agents/tools/test_edit_and_write_arguments.py tests/agents/tools/test_fetch_and_calculator_arguments.py` returns 0

## observation contract

None; the card changes no behavior.

## done criteria

Each module opens with its one sentence, and the checks above exit 0.

## notes

None.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
