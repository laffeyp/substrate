---
id: 347
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 347 — two tests of a run import at their top

## scope

`tests/runtime/test_failure_frames.py` and `test_robustness_storage_and_cooldown.py` import every module at their top.

## prerequisites

- 112 (changes two imports of the first file)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `tests/runtime/test_failure_frames.py`
- `tests/runtime/test_robustness_storage_and_cooldown.py`

## signal contract

### Emits

- none; tests only

### Consumes

- the files under `context_files`

### Invariants

- No test and no assertion changes. The committed frames hold the names of the bodies in `test_failure_frames.py`, and none is renamed.

## artifact contract

### Files created

- none

### Files modified

- `tests/runtime/test_failure_frames.py`
- `tests/runtime/test_robustness_storage_and_cooldown.py`

### Edits

**`test_failure_frames.py`**. Old:

```python
from collections.abc import AsyncIterator, Callable
```

New:

```python
import json
from collections.abc import AsyncIterator, Callable
```

Old:

```python
from substrate_testing.assertions import normalize
from substrate_testing.assertions import pin_frames
```

New:

```python
from substrate_testing.assertions import normalize, pin_frames
```

Old:

```python
async def _count_three(_input: object) -> object:
```

New:

```python
async def _count_three(_input: object) -> AsyncIterator[Ok]:
```

Old:

```python
    import json

    root = tmp_path / "planted"
```

New:

```python
    root = tmp_path / "planted"
```

**`test_robustness_storage_and_cooldown.py`**. Old:

```python
import pytest

from substrate.exceptions import BusLockedError
from substrate.record.record_reader import read_record
```

New:

```python
import time

import pytest

from substrate.exceptions import BusLockedError
from substrate.record import locking
from substrate.record.record_reader import read_record
```

Old:

```python
    root = tmp_path / "persist"
    import time as _time

    from substrate.record import locking

    fd = locking.acquire_lock(root, start_time=_time.time())
```

New:

```python
    root = tmp_path / "persist"
    fd = locking.acquire_lock(root, start_time=time.time())
```

### Content assertions

- `sh -c '! grep -nE "^ +(import|from) " tests/runtime/test_failure_frames.py tests/runtime/test_robustness_storage_and_cooldown.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/runtime/test_failure_frames.py tests/runtime/test_robustness_storage_and_cooldown.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D104,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,RUF006,ASYNC210,ASYNC230,ASYNC251,PT011 tests/runtime/test_failure_frames.py tests/runtime/test_robustness_storage_and_cooldown.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/runtime/test_failure_frames.py tests/runtime/test_robustness_storage_and_cooldown.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/runtime/test_failure_frames.py tests/runtime/test_robustness_storage_and_cooldown.py tests/test_structure.py` returns 0

## observation contract

None; the tests are the check.

## rules

- 9: imports at the top.

## done criteria

Neither file has an import inside a function.

## notes

`_count_three` is an async generator, and its type said `object`.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
