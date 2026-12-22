---
id: 089
status: pending
phase: 6
pass_kind: architecture
---

# Sprint 089 — record integrity outside input

## scope

`tests/record/test_record_integrity.py` retargets imports, removes `external=` from `_paused_topology`, supplies `Ask` through an `input_producer`, and resumes with `resume_with`.

## prerequisites

- 081

## context_files

- `tests/record/test_record_integrity.py`
- `tests/topology/test_at_rest.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `test_an_oversized_resume_event_is_offloaded_and_the_record_reads` still asserts the Ask payload is stored as a blob.

## artifact contract

### Files created

- none

### Files modified

- `tests/record/test_record_integrity.py`

### Edits

**Imports:** replace `substrate.runtime.execution`, `substrate.runtime.run_result`, `substrate.topology.definition`, and `substrate.producer.definition` with:

```python
from substrate.topology.runtime import Runtime
from substrate.topology.topology import Initial, Topology
from substrate.producer.producer import Producer
from substrate.producer.input_producer import input_producer
```

Remove `RunStatus` import if only used from run_result; use none or `substrate.bus.phase.RunStatus` if needed.

**After `class Ask`**, add `_ASK = input_producer(Ask)`.

**`_paused_topology`:** add `_ASK` to `producers=`, remove `external=(Ask,)`.

**`test_an_oversized_resume_event_is_offloaded_and_the_record_reads`:** replace

```python
    await Runtime(root, persistent=True).resume(_paused_topology, resume_event=Ask(text=big))
```

with

```python
    await Runtime(root, persistent=True).resume_with(
        _paused_topology,
        Initial(_ASK, Ask(text=big)),
    )
```

Apply the same import retargets to any remaining `Runtime` / `Topology` / `Producer` lines in the file.

### Content assertions

- `sh -c '! git grep -nE "external=|resume_event=|substrate\\.runtime|topology\\.definition|producer\\.definition" tests/record/test_record_integrity.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/record/test_record_integrity.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/record/test_record_integrity.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy` returns 0
- `uv run --locked --extra dev --python 3.12 lint-imports` returns 0
- `uv run --locked --extra dev --python 3.12 python scripts/strip_comments.py --check` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/record/test_record_integrity.py -q` returns 0

## observation contract

None.

## self-review checklist

- [x] One file; outside-input migration for local topology.