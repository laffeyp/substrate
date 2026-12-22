---
id: 049
status: pending
phase: 6
pass_kind: architecture
---

# Sprint 049 — run-finalised terminal tests use append_input and resume_with

## scope

`tests/runtime/test_run_finalised_is_terminal.py` drops `append_at_rest`, `resume_event=`, and `Topology.external`; it uses `append_input`, `resume_with`, and input Producers like cards 044 and 048.

## prerequisites

- 042
- 044
- 081 (`tests.support.pause_resume` exports `approver`; no `external=`)

## context_files

- `tests/runtime/test_append_at_rest.py` as card 044 leaves it (`_NOTE_INPUTS`, `_APPROVAL_INPUTS`, `_resumable_with_notes`)
- `tests/runtime/test_run_finalised_is_terminal.py` as card 042 leaves it

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- All five async test names in the file remain.

## artifact contract

### Files created

- none

### Files modified

- `tests/runtime/test_run_finalised_is_terminal.py`

**Imports.** Remove `substrate.runtime.external_event`. Add:

```python
from substrate.producer.input_producer import input_producer
from substrate.topology.at_rest import append_input
```

Import `Initial`, `Topology`, `Runtime` from their pass-6 homes (card 042 already did). Add `approver` to the import from `tests.support.pause_resume`. Do not add a second `input_producer(ApprovalGranted)`.

Add after `Note` struct:

```python
_NOTE_INPUTS = input_producer(Note)
_ASKED_INPUTS = input_producer(Asked)


def _resumable_pause() -> Topology:
    return pause_resume_topology
```

(Move `Asked` / `Answered` class definitions above `_ASKED_INPUTS` if needed.)

**`_finalised` and `_delivered_twice`.** Use `_resumable_pause()` and `resume_with(..., Initial(approver, ApprovalGranted(approved=True)))` instead of `resume_event=`.

**`test_an_append_to_a_finalised_record_writes_a_new_run_started_first`.** Replace `append_at_rest(root, Note(...))` with `append_input(root, Initial(_NOTE_INPUTS, Note(...)))`. Quote the new checks (do not keep `added[1]["seq"] == seq`; that index is no longer the Note):

```python
    seq = append_input(root, Initial(_NOTE_INPUTS, Note(text="after-end")))
    after = list(read_record(root))
    added = after[len(before) :]
    assert [e["kind"] for e in added][:4] == [
        RUN_STARTED,
        TRIGGER_FIRED,
        PRODUCER_STARTED,
        "Note",
    ]
    assert after[seq]["kind"] == "Note"
```

**`_threshold_topology`.** Remove `external=(Asked,)`. Add `_ASKED_INPUTS` to `producers` and declare a Trigger on `Asked` unchanged. Initial input stays on `_answerer`.

**`test_a_threshold_count_run_started_after_a_run_finalised_counts_from_zero`.** Replace `resume(..., resume_event=Asked(...))` with:

```python
    second = await Runtime(root, persistent=True).resume_with(
        _threshold_topology(),
        Initial(_ASKED_INPUTS, Asked(text="second")),
    )
```

where `_threshold_topology()` is the topology without `external=`.

### Content assertions

- `sh -c '! grep -nE "append_at_rest|resume_event|external=|substrate\\.runtime" tests/runtime/test_run_finalised_is_terminal.py'` exits 0.

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/runtime/test_run_finalised_is_terminal.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/runtime/test_run_finalised_is_terminal.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy` returns 0
- `uv run --locked --extra dev --python 3.12 lint-imports` returns 0
- `uv run --locked --extra dev --python 3.12 python scripts/strip_comments.py --check` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/runtime/test_run_finalised_is_terminal.py` returns 0

## observation contract

None.

## rules

- 12: reuses helpers from card 044.

## done criteria

The run-finalised module names no deprecated runtime or external-event API.

## self-review checklist

- [x] One file.