---
id: 086
status: pending
phase: 6
pass_kind: architecture
---

# Sprint 086 — record runs resume_with

## scope

`tests/record/test_record_runs.py` imports `Runtime` from `topology.runtime` and resumes the pause-resume topology with `resume_with` and `Initial(approver, ...)`, not `resume_event=`.

## prerequisites

- 081

## context_files

- `tests/record/test_record_runs.py`
- `tests/support/pause_resume.py` as card 081 leaves it

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `test_a_follower_started_before_the_first_run_receives_every_frame_of_both_runs` still expects every seq from `read_record(root)`.

## artifact contract

### Files created

- none

### Files modified

- `tests/record/test_record_runs.py`

### Edits

**Imports.** Old:

```python
from substrate.runtime.execution import Runtime
from tests.support.pause_resume import ApprovalGranted, pause_resume_topology
```

New:

```python
from substrate.topology.runtime import Runtime
from substrate.topology.topology import Initial
from tests.support.pause_resume import ApprovalGranted, approver, pause_resume_topology
```

**`test_a_follower_started_before_the_first_run_receives_every_frame_of_both_runs`**, the two `resume(` calls. Old:

```python
        finished = await Runtime(root, persistent=True).resume(
            pause_resume_topology, resume_event=ApprovalGranted(approved=True)
        )
```

New:

```python
        finished = await Runtime(root, persistent=True).resume_with(
            pause_resume_topology,
            Initial(approver, ApprovalGranted(approved=True)),
        )
```

Apply the same replacement to the second `resume(` call (`again = await ...`).

### Content assertions

- `sh -c '! git grep -n resume_event tests/record/test_record_runs.py'`
- `sh -c '! git grep -n substrate.runtime tests/record/test_record_runs.py'`
- `grep -q resume_with tests/record/test_record_runs.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/record/test_record_runs.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/record/test_record_runs.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy` returns 0
- `uv run --locked --extra dev --python 3.12 lint-imports` returns 0
- `uv run --locked --extra dev --python 3.12 python scripts/strip_comments.py --check` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/record/test_record_runs.py -q` returns 0

## observation contract

None.

## rules

- 12: `resume_with` and `append_input` are the pass-3 forms (`topology/runtime.py`, `topology/at_rest.py`).
- 21: test still exercises follower behavior through `attach` and public Runtime APIs.

## done criteria

The file names no `resume_event=` and no `substrate.runtime` import.

## self-review checklist

- [x] Prerequisites quote card 081 exports.
- [x] One file, one concept.