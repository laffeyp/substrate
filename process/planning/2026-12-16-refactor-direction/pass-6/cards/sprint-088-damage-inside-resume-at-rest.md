---
id: 088
status: pending
phase: 6
pass_kind: architecture
---

# Sprint 088 — damage inside resume at rest

## scope

`tests/record/test_damage_inside_a_record.py` retargets `Runtime`, replaces `append_at_rest` and `resume_event=` with `append_input` and `resume_with` like card 087.

## prerequisites

- 081

## context_files

- `tests/record/test_damage_inside_a_record.py`
- `tests/record/test_runs_on_a_record.py` as card 087 leaves it (pattern)

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Parametrized damage tests still raise the same exception types.

## artifact contract

### Files created

- none

### Files modified

- `tests/record/test_damage_inside_a_record.py`

### Edits

**Imports:** remove `from substrate.runtime.external_event import append_at_rest` and `from substrate.runtime.execution import Runtime`. Add:

```python
from substrate.producer.input_producer import input_producer
from substrate.topology.at_rest import append_input
from substrate.topology.runtime import Runtime
from substrate.topology.topology import Initial
```

Add `from tests.support.pause_resume import ApprovalGranted, approver, pause_resume_topology` if the file already imports `pause_resume_topology`; extend that import with `approver`.

After `class Note`, add `_NOTE = input_producer(Note)` (same as card 087).

Replace `resume(..., resume_event=ApprovalGranted(approved=True))` with `resume_with(pause_resume_topology, Initial(approver, ApprovalGranted(approved=True)))`.

Replace `append_at_rest(tmp_path / "rec", Note(text="saved"))` (and any similar call) with `append_input(..., Initial(_NOTE, Note(text="saved")))`.

### Content assertions

- `sh -c '! git grep -nE "append_at_rest|resume_event=|substrate\\.runtime" tests/record/test_damage_inside_a_record.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/record/test_damage_inside_a_record.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/record/test_damage_inside_a_record.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy` returns 0
- `uv run --locked --extra dev --python 3.12 lint-imports` returns 0
- `uv run --locked --extra dev --python 3.12 python scripts/strip_comments.py --check` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/record/test_damage_inside_a_record.py -q` returns 0

## observation contract

None.

## self-review checklist

- [x] One file; mirrors 087 pattern.