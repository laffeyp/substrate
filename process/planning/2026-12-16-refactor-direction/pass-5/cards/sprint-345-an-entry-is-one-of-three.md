---
id: 345
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 345 — an entry is one of three, and a broken factory returns nothing

## scope

The last parameters and results typed `Any` in `tests/runtime/test_external_event.py` and `test_runtime_liveness.py` get their types, and the outcomes of a run and the reasons of a failure are tested apart.

## prerequisites

- none

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `tests/runtime/test_external_event.py`
- `tests/runtime/test_runtime_liveness.py`
- `src/substrate/runtime/external_event.py`, lines 40–50

## signal contract

### Emits

- none; tests only

### Consumes

- the files under `context_files`

### Invariants

- No assertion goes. `test_external_event.py` tests `ExternalEvent`, the old form, until pass 6.

## artifact contract

### Files created

- none

### Files modified

- `tests/runtime/test_external_event.py`
- `tests/runtime/test_runtime_liveness.py`

### Edits

**`test_external_event.py`**. Old:

```python
from pathlib import Path
from typing import Any
```

New:

```python
from pathlib import Path
from typing import Literal
```

Old:

```python
class Beat(Struct, frozen=True):
    n: int
```

New:

```python
type Entry = Literal["resume", "inject", "at_rest"]


class Beat(Struct, frozen=True):
    n: int
```

Old:

```python
def test_a_reserved_kind_is_refused_whichever_door_it_came_by(entry: Any) -> None:
```

New:

```python
def test_a_reserved_kind_is_refused_whichever_door_it_came_by(entry: Entry) -> None:
```

Old:

```python
def test_a_non_canonical_payload_is_refused_whichever_door_it_came_by(entry: Any) -> None:
```

New:

```python
def test_a_non_canonical_payload_is_refused_whichever_door_it_came_by(entry: Entry) -> None:
```

**`test_runtime_liveness.py`**. Old:

```python
from typing import Any

import pytest
```

New:

```python
from typing import Any, NoReturn

import pytest
```

Old:

```python
    def broken() -> Any:
```

New:

```python
    def broken() -> NoReturn:
```

Old:

```python
def test_one_copy_of_the_outcome_strings() -> None:
    for phase, status in (
        (RunPhase.PAUSED, RunStatus.PAUSED),
        (RunPhase.FINALISED, RunStatus.FINALISED),
        (RunPhase.FAILED, RunStatus.FAILED),
    ):
        assert phase.value == status.value
    assert {r.value for r in RunFailureReason} == {
```

New:

```python
@pytest.mark.parametrize(
    ("phase", "status"),
    [
        (RunPhase.PAUSED, RunStatus.PAUSED),
        (RunPhase.FINALISED, RunStatus.FINALISED),
        (RunPhase.FAILED, RunStatus.FAILED),
    ],
)
def test_a_phase_that_ends_a_run_is_named_as_its_status(phase: RunPhase, status: RunStatus) -> None:
    assert phase.value == status.value


def test_the_reasons_of_a_failed_run_read_as_a_record_holds_them() -> None:
    assert {r.value for r in RunFailureReason} == {
```

### Content assertions

- `sh -c '! grep -nE ": Any\)|-> Any" tests/runtime/test_external_event.py tests/runtime/test_runtime_liveness.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/runtime/test_external_event.py tests/runtime/test_runtime_liveness.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D104,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,RUF006,ASYNC210,ASYNC230,ASYNC251,PT011 tests/runtime/test_external_event.py tests/runtime/test_runtime_liveness.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/runtime/test_external_event.py tests/runtime/test_runtime_liveness.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/runtime/test_external_event.py tests/runtime/test_runtime_liveness.py tests/test_structure.py` returns 0

## observation contract

None; the tests are the check.

## rules

- 16: an entry is one of three strings, as the library's own field says.
- 21: the statuses and the reasons are two behaviors.

## done criteria

Neither file types a parameter or a result `Any`.

## notes

The library writes the three entries in the field of `ExternalEvent` and gives them no name. The class goes in pass 6, and the test with it, so the name stands in the test.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
