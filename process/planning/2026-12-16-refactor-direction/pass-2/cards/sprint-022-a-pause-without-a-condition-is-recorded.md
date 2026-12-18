---
id: 022
status: pending
phase: 2
pass_kind: architecture
---

# Sprint 022 — a test that a pause with no condition records it as null

## scope

`tests/runtime/test_resume.py` gains one test: a run that pauses under a policy with no `resume_condition` records the key with the value `null`.

## prerequisites

- 021 (builds the pause as a `TerminationMatched`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-2/FORM.md`, §2
- `tests/runtime/test_resume.py`
- `src/substrate/termination/policy.py`
- `src/substrate/runtime/run_finalisation.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No other test changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/runtime/test_resume.py`

### Edits

**`tests/runtime/test_resume.py`**, lines 13–20. Old:

```python
from substrate.termination.recipes import (
    all_completed,
    any_of,
    pause_await_input,
    threshold_count,
)
from substrate.topology.definition import Initial, Topology
```

New:

```python
from substrate.termination.policy import Decision, TerminationPolicy
from substrate.termination.recipes import (
    all_completed,
    any_of,
    pause_await_input,
    threshold_count,
)
from substrate.topology.definition import Initial, Topology
```

**`tests/runtime/test_resume.py`**, before `class _Versioned(Struct, frozen=True):`. Old:

```python
class _Versioned(Struct, frozen=True):
    x: int
```

New:

```python
def _pause_when_quiescent(context):
    return Decision.PAUSE_AWAIT_INPUT if context.quiescent else Decision.CONTINUE


async def test_a_pause_with_no_resume_condition_records_it_as_null(tmp_path):
    topology = Topology(
        producers=(stage1_producer,),
        initial=(Initial(stage1_producer, input=None),),
        termination=TerminationPolicy("pause-when-quiescent", _pause_when_quiescent),
    )

    result = await Runtime(tmp_path / "run", persistent=True).run(topology)

    assert result.status == "paused"
    assert list(read_record(tmp_path / "run"))[-1]["payload"] == {
        "policy": "pause-when-quiescent",
        "decision": "pause-await-input",
        "resume_condition": None,
    }


class _Versioned(Struct, frozen=True):
    x: int
```

### Content assertions

- `grep -q "test_a_pause_with_no_resume_condition_records_it_as_null" tests/runtime/test_resume.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/runtime/test_resume.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/runtime/test_resume.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/runtime/test_resume.py` returns 0

## observation contract

None; the card adds a test of the behavior that stands.

## rules

- 21: the test runs a topology and reads its record, as a caller would, and is named for the behavior.

## done criteria

The test passes.

## notes

The old `matched_payload` wrote the key for every pause. With a Struct, whether `null` is written depends on the field's default being `UNSET` and not `None`, and no test covered it.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
