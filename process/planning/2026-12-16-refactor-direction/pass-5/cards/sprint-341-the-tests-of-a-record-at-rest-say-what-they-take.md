---
id: 341
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 341 — the tests of a record at rest say what they take

## scope

`tests/runtime/test_append_at_rest.py` and `test_run_finalised_is_terminal.py` import at their top, and the bodies of their Producers say what they are given and what they yield.

## prerequisites

- 337 (`test_damage_inside_a_record.py` no longer imports `Note` from the first file)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `tests/runtime/test_append_at_rest.py`
- `tests/runtime/test_run_finalised_is_terminal.py`
- `tests/support/pause_resume.py`

## signal contract

### Emits

- none; tests only

### Consumes

- the files under `context_files`

### Invariants

- Both files test `append_at_rest`, the old form, until pass 6. No test and no assertion changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/runtime/test_append_at_rest.py`
- `tests/runtime/test_run_finalised_is_terminal.py`

### Edits

**`test_append_at_rest.py`**. Old:

```python
import asyncio
from pathlib import Path
```

New:

```python
import asyncio
from collections.abc import AsyncIterator
from pathlib import Path
```

Old:

```python
from tests.support.pause_resume import ApprovalGranted, pause_resume_topology
```

New:

```python
from tests.support.pause_resume import ApprovalGranted, Stage1Done, pause_resume_topology
```

Old:

```python
    stage1 = Producer(_stage1, (api_stage1_done(),))
```

New:

```python
    stage1 = Producer(_stage1, (Stage1Done,))
```

Old:

```python
def api_stage1_done() -> type:
    from tests.support.pause_resume import Stage1Done

    return Stage1Done


async def _stage1(_input: Any) -> Any:
    from tests.support.pause_resume import Stage1Done

    yield Stage1Done(value=1)
```

New:

```python
async def _stage1(_input: object) -> AsyncIterator[Stage1Done]:
    yield Stage1Done(value=1)
```

Old:

```python
    async def _waits(_input: Any) -> Any:
        from tests.support.pause_resume import Stage1Done

        entered.set()
        await release.wait()
        yield Stage1Done(value=1)

    from tests.support.pause_resume import Stage1Done

    waits = Producer(_waits, (Stage1Done,))
```

New:

```python
    async def _waits(_input: object) -> AsyncIterator[Stage1Done]:
        entered.set()
        await release.wait()
        yield Stage1Done(value=1)

    waits = Producer(_waits, (Stage1Done,))
```

**`test_run_finalised_is_terminal.py`**. Old:

```python
from pathlib import Path
from typing import Any
```

New:

```python
from collections.abc import AsyncIterator
from pathlib import Path
from typing import Any
```

Old:

```python
async def _answer(input_fields: Any) -> Any:
    yield Answered(text=input_fields["text"])
```

New:

```python
async def _answer(given: dict[str, str]) -> AsyncIterator[Answered]:
    yield Answered(text=given["text"])
```

### Content assertions

- `sh -c '! grep -nE "api_stage1_done|: Any\)|-> Any|^ +from " tests/runtime/test_append_at_rest.py tests/runtime/test_run_finalised_is_terminal.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/runtime/test_append_at_rest.py tests/runtime/test_run_finalised_is_terminal.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D104,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,RUF006,ASYNC210,ASYNC230,ASYNC251,PT011 tests/runtime/test_append_at_rest.py tests/runtime/test_run_finalised_is_terminal.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/runtime/test_append_at_rest.py tests/runtime/test_run_finalised_is_terminal.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/runtime/test_append_at_rest.py tests/runtime/test_run_finalised_is_terminal.py tests/test_structure.py` returns 0

## observation contract

None; the tests are the check.

## rules

- 9: imports at the top.
- 11: `api_stage1_done` only returned a class that can be imported.
- 16: what a body is given and yields has a type.

## done criteria

Neither file has an import inside a function or a body typed `Any`.

## notes

`Any` stays in `list[dict[str, Any]]`, the type of the frames `read_record` gives.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
