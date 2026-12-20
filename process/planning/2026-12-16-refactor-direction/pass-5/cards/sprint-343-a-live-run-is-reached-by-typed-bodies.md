---
id: 343
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 343 — the tests that reach into a live run import at their top and type their bodies

## scope

`tests/runtime/test_cancel_producer.py` and `test_inject_event.py` import at their top, and the bodies of their Producers read the input they are given, without a default for an input that never comes.

## prerequisites

- none

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `tests/runtime/test_cancel_producer.py`
- `tests/runtime/test_inject_event.py`

## signal contract

### Emits

- none; tests only

### Consumes

- the files under `context_files`

### Invariants

- No test and no assertion changes. `test_inject_event.py` tests `Runtime.inject_event`, the old form, until pass 6.

## artifact contract

### Files created

- none

### Files modified

- `tests/runtime/test_cancel_producer.py`
- `tests/runtime/test_inject_event.py`

### Edits

**`test_cancel_producer.py`**. Old:

```python
import asyncio
import threading
from collections.abc import AsyncIterator
from typing import Any
```

New:

```python
import asyncio
import threading
import time
from collections.abc import AsyncIterator
from functools import partial
from typing import Any
```

Old:

```python
    async def _park(inp: Any) -> AsyncIterator[Park]:
        reason = str(inp.get("reason", "unknown")) if hasattr(inp, "get") else "unknown"
        yield Park(reason=reason)
```

New:

```python
    async def _park(given: dict[str, str]) -> AsyncIterator[Park]:
        yield Park(reason=given["reason"])
```

Old:

```python
    import time
    from functools import partial

    runtime = Runtime(tmp_path / "rec")
```

New:

```python
    runtime = Runtime(tmp_path / "rec")
```

**`test_inject_event.py`**. Old:

```python
import asyncio
from collections.abc import AsyncIterator
from typing import Any
```

New:

```python
import asyncio
import threading
from collections.abc import AsyncIterator
```

Old:

```python
async def _respond(inp: Any) -> AsyncIterator[MarkResponse]:
    label = inp.get("label", "") if hasattr(inp, "get") else ""
    yield MarkResponse(saw=label)


def _inject_topo() -> Any:

    pulse = Producer(_pulse, (Beat,))
```

New:

```python
async def _respond(given: dict[str, str]) -> AsyncIterator[MarkResponse]:
    yield MarkResponse(saw=given["label"])


def _inject_topo() -> Topology:
    pulse = Producer(_pulse, (Beat,))
```

Old:

```python
    import threading

    runtime = Runtime(tmp_path / "rec")
```

New:

```python
    runtime = Runtime(tmp_path / "rec")
```

### Content assertions

- `sh -c '! grep -nE "hasattr|: Any\)|-> Any|^ +(import|from) " tests/runtime/test_cancel_producer.py tests/runtime/test_inject_event.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/runtime/test_cancel_producer.py tests/runtime/test_inject_event.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D104,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,RUF006,ASYNC210,ASYNC230,ASYNC251,PT011 tests/runtime/test_cancel_producer.py tests/runtime/test_inject_event.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/runtime/test_cancel_producer.py tests/runtime/test_inject_event.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/runtime/test_cancel_producer.py tests/runtime/test_inject_event.py tests/test_structure.py` returns 0

## observation contract

None; the tests are the check.

## rules

- 9: imports at the top.
- 16: what a body is given has a type, and the body trusts it.

## done criteria

Neither file has an import inside a function, or asks an input whether it is a dict.

## notes

`"reason"` and `"label"` are the one key that the Trigger of each Producer gives it.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
