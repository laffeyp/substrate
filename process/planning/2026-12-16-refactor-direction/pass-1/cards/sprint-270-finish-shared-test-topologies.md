# Sprint 270 — finish the shared test topologies

---
id: 270
status: pending
phase: 1
pass_kind: architecture
---

## scope

Open `tests/support/pause_resume.py` and `tests/support/typed_ensemble.py` each with one plain sentence. Neither has a docstring today. No other line changes.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, section "Docstrings (rule 8)"
- `tests/support/pause_resume.py`
- `tests/support/typed_ensemble.py`

## signal contract

### Emits

none — behavior-preserving

### Consumes

- the context files

### Invariants

- No topology changes, so every record the tests compare stays the same.

## artifact contract

### Files created

none

### Files modified

- `tests/support/pause_resume.py`
- `tests/support/typed_ensemble.py`

### Edits

1. `tests/support/pause_resume.py`, lines 2–3. Old:

```python
# Copyright (C) 2026 Peter Laffey
from enum import StrEnum
```

New:

```python
# Copyright (C) 2026 Peter Laffey
"""A two-stage topology that pauses for an `ApprovalGranted` event and resumes on it."""

from enum import StrEnum
```

2. `tests/support/typed_ensemble.py`, lines 2–3. Old:

```python
# Copyright (C) 2026 Peter Laffey
from __future__ import annotations
```

New:

```python
# Copyright (C) 2026 Peter Laffey
"""A typed ensemble topology: members answer, and a judge picks one at a quorum."""

from __future__ import annotations
```

### Content assertions

Each line exits 0.

```sh
grep -Fxq '"""A two-stage topology that pauses for an `ApprovalGranted` event and resumes on it."""' tests/support/pause_resume.py
grep -Fxq '"""A typed ensemble topology: members answer, and a judge picks one at a quorum."""' tests/support/typed_ensemble.py
```

### Command exit codes

Each line exits 0.

```sh
uv run --locked --extra dev --python 3.12 ruff check tests/support/pause_resume.py tests/support/typed_ensemble.py
uv run --locked --extra dev --python 3.12 ruff format --check tests/support/pause_resume.py tests/support/typed_ensemble.py
uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml tests/support/pause_resume.py tests/support/typed_ensemble.py
uv run --locked --extra dev --python 3.12 pytest tests/command_line/test_damaged_record.py tests/kernel/test_append_at_rest.py tests/kernel/test_external_event.py tests/kernel/test_hold_resumed_run_start.py tests/kernel/test_record_runs.py tests/kernel/test_resume.py tests/kernel/test_run_finalised_is_terminal.py tests/kernel/test_typed_topology.py tests/record/test_damage_inside_a_record.py tests/record/test_runs_on_a_record.py
```

## done criteria

Each file opens with its sentence, and the ten test files that use them pass.

## notes

`tests/kernel/typed_topology_negatives.py` also imports `typed_ensemble.py`; `tests/kernel/test_typed_topology.py` runs mypy over it.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] No signal tag is named.
- [x] Assertions and commands run as written.
- [x] Not a functional or observation card; no observation contract is needed.
- [x] At most two files, one concept.
