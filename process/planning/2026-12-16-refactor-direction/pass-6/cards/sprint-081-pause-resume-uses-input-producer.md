---
id: 081
status: pending
phase: 6
pass_kind: architecture
---

# Sprint 081 — pause_resume uses input_producer

## scope

`tests/support/pause_resume.py` stops naming `Topology.external` and exports an `input_producer` approver so record tests can call `Runtime.resume_with` with an `Initial` instead of `resume_event=`.

## prerequisites

- Pass 6 src cards that remove `Topology.external` from the library (deck `DECK-src.md`, cards 001–040).

## context_files

- `/Users/peterlaffey/Documents/Claude/Projects/Agent Orchestration/standards/python-form.md`
- `/Users/peterlaffey/Documents/Claude/Projects/Agent Orchestration/sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/PLAN-2026-12-16-refactor-direction-r4.md`, pass 6
- `tests/support/pause_resume.py`
- `tests/substrate_command_line/test_resume.py`
- `tests/topology/test_at_rest.py`
- `src/substrate/producer/input_producer.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The topology still pauses after `Stage1Done` and still completes after an `ApprovalGranted` event with `approved=True`.

## artifact contract

### Files created

- none

### Files modified

- `tests/support/pause_resume.py`

### Edits

**`tests/support/pause_resume.py`**, imports after the `msgspec` import. Add:

```python
from substrate.producer.input_producer import input_producer
```

**`tests/support/pause_resume.py`**, after `stage2_producer = Producer(...)`. Add:

```python
approver = input_producer(ApprovalGranted)
```

**`tests/support/pause_resume.py`**, the `pause_resume_topology = Topology(...)` block. Old:

```python
pause_resume_topology = Topology(
    producers=(stage1_producer, stage2_producer),
    initial=(Initial(stage1_producer, input=None),),
    triggers=(on_approval_trigger(),),
    termination=any_of(
        pause_await_input(paused_when, resume_condition="ApprovalGranted"),
        quiescence(),
    ),
    external=(ApprovalGranted,),
)
```

New:

```python
pause_resume_topology = Topology(
    producers=(stage1_producer, stage2_producer, approver),
    initial=(Initial(stage1_producer, input=None),),
    triggers=(on_approval_trigger(),),
    termination=any_of(
        pause_await_input(paused_when, resume_condition="ApprovalGranted"),
        quiescence(),
    ),
)
```

### Content assertions

- `sh -c '! git grep -n "external=" tests/support/pause_resume.py'`
- `grep -q 'approver = input_producer' tests/support/pause_resume.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/support/pause_resume.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/support/pause_resume.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy` returns 0
- `uv run --locked --extra dev --python 3.12 lint-imports` returns 0
- `uv run --locked --extra dev --python 3.12 python scripts/strip_comments.py --check` returns 0
Do not pytest `tests/substrate_command_line/test_resume.py` or `tests/record/test_record_runs.py` on this card. The CLI file still declares a second `input_producer(ApprovalGranted)` until card 263; the record file still calls `resume_event=` until card 086. This card's checks are ruff, format, mypy, lint-imports, and strip-comments on `tests/support/pause_resume.py` only.

## observation contract

None; tests-only fixture.

## rules

- 12: uses `input_producer` and the `Initial` pattern from `test_resume.py` and `test_at_rest.py`.
- 21: behavior tests unchanged in intent; only the outside path to supply `ApprovalGranted` changes.

## done criteria

The shared pause-resume topology no longer sets `external=` and exposes `approver` for `resume_with`.

## notes

Cross-package (deck A6). Record tests in this group import `pause_resume_topology` and are updated in cards 086–088.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers fixture and models of the new form.
- [x] Signal contract: none — behavior-preserving.
- [x] Artifact contract is gradable.
- [x] ≤2 files, one concept.