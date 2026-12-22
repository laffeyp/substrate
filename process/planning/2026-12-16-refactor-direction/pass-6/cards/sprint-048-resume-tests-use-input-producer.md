---
id: 048
status: pending
phase: 6
pass_kind: architecture
---

# Sprint 048 — resume runtime tests use an input Producer

## scope

`tests/runtime/test_resume.py` resumes with `resume_with` and an `input_producer` for `ApprovalGranted`, not `resume_event=` or `Topology.external`. The pinned frame stream is regenerated to match. No test is removed except dropping the assertion that `ApprovalGranted` had a null `producer`.

## prerequisites

- 042
- `tests/support/pause_resume.py` without `external=` (deck Cross-package).

## context_files

- `tests/runtime/test_resume.py` as card 042 leaves it
- `tests/fixtures/characterization/resume.frames.json`
- `tests/support/pause_resume.py`
- `tests/topology/test_runtime.py`

## signal contract

### Emits

- none — behavior-preserving on seq continuity and pin

### Consumes

- the files under `context_files`

### Invariants

- Every test name in the file before this card remains.
- `test_resume_frame_stream_is_pinned` still pins against `resume.frames.json`.

## artifact contract

### Files created

- none

### Files modified

- `tests/runtime/test_resume.py`
- `tests/fixtures/characterization/resume.frames.json`

**Imports.** After the existing imports from `tests.support.pause_resume`, add:

```python
from substrate.producer.input_producer import input_producer
```

**Module helpers** (after imports, before `_FIXTURE_DIR`):

```python
_APPROVAL_INPUTS = input_producer(ApprovalGranted)


def _resumable_pause() -> Topology:
    return Topology(
        producers=(_APPROVAL_INPUTS,),
        initial=pause_resume_topology.initial,
        termination=pause_resume_topology.termination,
        includes=(pause_resume_topology,),
    )


def _approval() -> Initial:
    return Initial(_APPROVAL_INPUTS, ApprovalGranted(approved=True))
```

**`test_pause_then_resume_in_fresh_runtime_continues_with_continuous_seq`.** Replace every `pause_resume_topology` argument to `run` / `resume` with `_resumable_pause()`. Replace:

```python
    resumed = await Runtime(root, persistent=True).resume(
        pause_resume_topology, resume_event=ApprovalGranted(approved=True)
    )
```

with:

```python
    resumed = await Runtime(root, persistent=True).resume_with(_resumable_pause(), _approval())
```

Replace the assertion on `approval["producer"]`:

Old:

```python
    assert approval["producer"] is None
```

New:

```python
    assert approval["producer"]["kind"] == _APPROVAL_INPUTS.kind
```

**`_run_pause_resume`.** Use `_resumable_pause()` and:

```python
    await Runtime(root, persistent=True).resume_with(_resumable_pause(), _approval())
```

**`test_resume_requires_persistent_mode`.** Replace the `resume(..., resume_event=...)` call with:

```python
        await rt.resume_with(_resumable_pause(), _approval())
```

**`test_resume_rejects_reserved_kind_event`.** After `run(_resumable_pause())`, replace `resume(..., resume_event=Reserved())` with:

```python
        await Runtime(root, persistent=True).resume_with(
            _resumable_pause(), Initial(_APPROVAL_INPUTS, Reserved())
        )
```

**`_all_completed_pause_topology`.** Remove `external=(ApprovalGranted,)`. Add at the top of the topology definition:

```python
    producers=(_APPROVAL_INPUTS, stage1_producer, stage2_producer),
```

and wrap with `includes` if needed, or define:

```python
_all_completed_pause_topology = Topology(
    producers=(_APPROVAL_INPUTS,),
    initial=pause_resume_topology.initial,
    termination=any_of(
        pause_await_input(paused_when, resume_condition="ApprovalGranted"),
        all_completed(),
    ),
    includes=(pause_resume_topology,),
)
```

Remove the old block that listed `stage1_producer`, `stage2_producer`, `triggers`, and `external=` separately (the included topology already holds those parts).

**`test_resume_on_all_completed_fails_loud_instead_of_hanging`.** Use `_all_completed_pause_topology` as revised and `resume_with(..., _approval())`.

**`resume.frames.json`.** After `test_resume.py` edits, from the substrate repo root run:

```text
uv run --locked --extra dev --python 3.12 pytest tests/runtime/test_resume.py::test_resume_frame_stream_is_pinned -q
```

If the pin fails, replace `tests/fixtures/characterization/resume.frames.json` with the normalized frame list produced by the same helpers as the test (`normalize(list(read_record(root)))` after `_run_pause_resume` on a fresh tmp path). Re-run the pin test until it passes, then commit the updated JSON with the test file.

### Content assertions

- `sh -c '! grep -nE "resume_event=|external=" tests/runtime/test_resume.py'` exits 1.

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/runtime/test_resume.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/runtime/test_resume.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy` returns 0
- `uv run --locked --extra dev --python 3.12 lint-imports` returns 0
- `uv run --locked --extra dev --python 3.12 python scripts/strip_comments.py --check` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/runtime/test_resume.py` returns 0

## observation contract

None.

## rules

- 12: `input_producer`, `Initial`, `resume_with` from pass 3–4.
- 21: pin test still guards the record; fixture update is an unavoidable record-shape change when the Producer is recorded (named in deck).

## done criteria

Resume tests name no `resume_event` and the pin passes.

## notes

Deck records the fixture path as outside CHUNKS but inside the same concept as the pin test (two files, checklist C3).

## self-review checklist

- [x] Two files, one concept (resume through input Producer + pin).