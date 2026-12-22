---
id: 087
status: pending
phase: 6
pass_kind: architecture
---

# Sprint 087 — runs on a record at rest

## scope

`tests/record/test_runs_on_a_record.py` retargets imports, resumes with `resume_with`, and appends between runs with `append_input` and an `input_producer`, not `append_at_rest` or `resume_event=`.

## prerequisites

- 081

## context_files

- `tests/record/test_runs_on_a_record.py`
- `tests/topology/test_at_rest.py`
- `tests/support/pause_resume.py` as card 081 leaves it

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `test_narration_summary_on_two_runs_reports_the_latest_run` still expects `summary.application_events["Note"] == 1` after the at-rest helper runs.

## artifact contract

### Files created

- none

### Files modified

- `tests/record/test_runs_on_a_record.py`

### Edits

**Imports.** Replace the block from `from substrate.runtime.external_event` through `from tests.support.pause_resume` with:

```python
from substrate.bus.phase import RunStatus
from substrate.event.kinds import RUN_FINALISED, RUN_STARTED
from substrate.producer.input_producer import input_producer
from substrate.record.read_model import Record
from substrate.record.record_reader import read_record
from substrate.record.projections.graph import ProducerStatus, run_graph
from substrate.record.projections.narration import narrate, narration_summary
from substrate.record.replay import replay
from substrate.topology.at_rest import append_input
from substrate.topology.runtime import Runtime
from substrate.topology.topology import Initial
from tests.support.pause_resume import ApprovalGranted, approver, pause_resume_topology
```

**After `class Note`**, add:

```python
_NOTE = input_producer(Note)
```

**`_two_finalised_runs` and `_finalised_then_at_rest`**: replace every

```python
        result = await Runtime(root, persistent=True).resume(
            pause_resume_topology, resume_event=ApprovalGranted(approved=True)
        )
```

and the single-line `await Runtime(...).resume(pause_resume_topology, resume_event=...)` forms with:

```python
        result = await Runtime(root, persistent=True).resume_with(
            pause_resume_topology,
            Initial(approver, ApprovalGranted(approved=True)),
        )
```

**`_finalised_then_at_rest`**: replace `append_at_rest(root, Note(text="between runs"))` with:

```python
    append_input(root, Initial(_NOTE, Note(text="between runs")))
```

### Content assertions

- `sh -c '! git grep -nE "append_at_rest|resume_event=|substrate\\.runtime" tests/record/test_runs_on_a_record.py'`
- `grep -q append_input tests/record/test_runs_on_a_record.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/record/test_runs_on_a_record.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/record/test_runs_on_a_record.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy` returns 0
- `uv run --locked --extra dev --python 3.12 lint-imports` returns 0
- `uv run --locked --extra dev --python 3.12 python scripts/strip_comments.py --check` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/record/test_runs_on_a_record.py -q` returns 0

## observation contract

None.

## rules

- 12: `append_input`, `input_producer`, `resume_with` are the established replacements (plan pass 6, T0).

## done criteria

The module names no deleted runtime path or API.

## self-review checklist

- [x] One file; one concept (outside-input migration).