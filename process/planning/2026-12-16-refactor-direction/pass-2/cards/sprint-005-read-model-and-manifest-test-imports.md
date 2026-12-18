---
id: 005
status: pending
phase: 2
pass_kind: architecture
---

# Sprint 005 — two record tests import from event/lifecycle.py

## scope

`tests/record/test_record_read_model.py` and `tests/record/test_topology_manifest.py` import the lifecycle names from `substrate.event.lifecycle`.

## prerequisites

- 003 (leaves one definition of each Struct)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-2/FORM.md`, §2
- `tests/record/test_record_read_model.py`
- `tests/record/test_topology_manifest.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No test body changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/record/test_record_read_model.py`
- `tests/record/test_topology_manifest.py`

### Edits

**`tests/record/test_record_read_model.py`**, line 24. Old:

```python
from substrate.runtime.lifecycle_events import (
```

New:

```python
from substrate.event.lifecycle import (
```

**`tests/record/test_topology_manifest.py`**, line 16. Old:

```python
from substrate.runtime.lifecycle_events import INITIAL_TRIGGER_ID, TopologyManifest
```

New:

```python
from substrate.event.lifecycle import INITIAL_TRIGGER_ID, TopologyManifest
```

### Content assertions

- `sh -c '! grep -n "lifecycle_events" tests/record/test_record_read_model.py tests/record/test_topology_manifest.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/record/test_record_read_model.py tests/record/test_topology_manifest.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/record/test_record_read_model.py tests/record/test_topology_manifest.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/record/test_record_read_model.py tests/record/test_topology_manifest.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 11: the tests import from the part that owns the events, `from substrate.event.lifecycle import …`.

## done criteria

Neither test names the old path.

## notes

None.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
