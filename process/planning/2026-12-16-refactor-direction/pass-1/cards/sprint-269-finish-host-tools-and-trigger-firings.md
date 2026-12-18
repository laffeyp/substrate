# Sprint 269 — finish the host-tool mark and the trigger-firings helper

---
id: 269
status: pending
phase: 1
pass_kind: architecture
---

## scope

Open `tests/support/host_tools.py` and `tests/support/trigger_firings.py` each with one plain sentence. Neither has a docstring today. No other line changes.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, section "Docstrings (rule 8)"
- `tests/support/host_tools.py`
- `tests/support/trigger_firings.py`

## signal contract

### Emits

none — behavior-preserving

### Consumes

- the context files

### Invariants

- The condition of the `requires_sips` mark does not change.

## artifact contract

### Files created

none

### Files modified

- `tests/support/host_tools.py`
- `tests/support/trigger_firings.py`

### Edits

1. `tests/support/host_tools.py`, lines 2–3. Old:

```python
# Copyright (C) 2026 Peter Laffey
from __future__ import annotations
```

New:

```python
# Copyright (C) 2026 Peter Laffey
"""A pytest mark that skips a test where the macOS `sips` tool is absent."""

from __future__ import annotations
```

2. `tests/support/trigger_firings.py`, lines 2–3. Old:

```python
# Copyright (C) 2026 Peter Laffey
from __future__ import annotations
```

New:

```python
# Copyright (C) 2026 Peter Laffey
"""Picks out the `TriggerFired` events of one Trigger from a record's events."""

from __future__ import annotations
```

### Content assertions

Each line exits 0.

```sh
grep -Fxq '"""A pytest mark that skips a test where the macOS `sips` tool is absent."""' tests/support/host_tools.py
grep -Fq '"""Picks out the `TriggerFired` events of one Trigger from a record' tests/support/trigger_firings.py
```

### Command exit codes

Each line exits 0.

```sh
uv run --locked --extra dev --python 3.12 ruff check tests/support/host_tools.py tests/support/trigger_firings.py
uv run --locked --extra dev --python 3.12 ruff format --check tests/support/host_tools.py tests/support/trigger_firings.py
uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml tests/support/host_tools.py tests/support/trigger_firings.py
uv run --locked --extra dev --python 3.12 pytest tests/agents/tool_loop/test_tool_output_caps.py tests/agents/tools/test_read_tool_arguments.py tests/agents/patterns/test_code_review_join.py tests/examples/code_evolution/test_code_evolution_join.py
```

## done criteria

Each file opens with its sentence, and the four test files that import them pass.

## notes

None.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] No signal tag is named.
- [x] Assertions and commands run as written.
- [x] Not a functional or observation card; no observation contract is needed.
- [x] At most two files, one concept.
