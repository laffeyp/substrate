---
id: 008
status: pending
phase: 2
pass_kind: architecture
---

# Sprint 008 — finish the graph and narration projections

## scope

`record/projections/graph.py` and `record/projections/narration.py` import the lifecycle names from `event/lifecycle.py`, ask `is_reserved` whether a kind is reserved, and take `object` where a function accepts any value.

## prerequisites

- 003 (leaves one definition of each Struct)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-2/FORM.md`, §2, §6, §7
- `src/substrate/record/projections/graph.py`
- `src/substrate/record/projections/narration.py`
- `src/substrate/event/kinds.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The same lines, summaries and graphs for every record.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/record/projections/graph.py`
- `src/substrate/record/projections/narration.py`

### Edits

**`src/substrate/record/projections/graph.py`**, lines 22–26. Old:

```python
    TERMINATION_MATCHED,
    TRIGGER_FIRED,
)
from ...runtime.lifecycle_events import RunFailureReason, TriggerFired
from ...runtime.run_result import RunStatus
```

New:

```python
    TERMINATION_MATCHED,
    TRIGGER_FIRED,
    is_reserved,
)
from ...event.lifecycle import RunFailureReason, TriggerFired
from ...runtime.run_result import RunStatus
```

**`src/substrate/record/projections/graph.py`**, line 161 before the edit above. Old:

```python
        elif not kind.startswith("substrate.") and event.producer is not None:
```

New:

```python
        elif not is_reserved(kind) and event.producer is not None:
```

**`src/substrate/record/projections/narration.py`**, lines 22–28. Old:

```python
    PRODUCER_STARTED,
    RUN_FINALISED,
    RUN_STARTED,
    TERMINATION_MATCHED,
    TRIGGER_FIRED,
)
from ...runtime.lifecycle_events import (
```

New:

```python
    PRODUCER_STARTED,
    RESERVED_PREFIX,
    RUN_FINALISED,
    RUN_STARTED,
    TERMINATION_MATCHED,
    TRIGGER_FIRED,
    is_reserved,
)
from ...event.lifecycle import (
```

**`src/substrate/record/projections/narration.py`**, line 78 before the edit above. Old:

```python
def _short(value: Any, *, limit: int = 50) -> str:
```

New:

```python
def _short(value: object, *, limit: int = 50) -> str:
```

**`src/substrate/record/projections/narration.py`**, line 90. Old:

```python
def _fields(payload: Any, *, drop: frozenset[str] = frozenset()) -> str:
    if not isinstance(payload, dict):
        return ""
    bits = [f"{k}={_short(v)}" for k, v in payload.items() if k not in _ELIDE and k not in drop]
    return ", ".join(bits)
```

New:

```python
def _fields(payload: object) -> str:
    if not isinstance(payload, dict):
        return ""
    return ", ".join(f"{k}={_short(v)}" for k, v in payload.items() if k not in _ELIDE)
```

**`src/substrate/record/projections/narration.py`**, lines 177–180. Old:

```python
    if event.kind.startswith("substrate."):
        fields = _fields(event.payload)
        short = event.kind.removeprefix("substrate.")
        return f"{short} ({fields})" if fields else short
```

New:

```python
    if is_reserved(event.kind):
        fields = _fields(event.payload)
        short = event.kind.removeprefix(RESERVED_PREFIX)
        return f"{short} ({fields})" if fields else short
```

**`src/substrate/record/projections/narration.py`**, line 223. Old:

```python
        elif not kind.startswith("substrate."):
```

New:

```python
        elif not is_reserved(kind):
```

### Content assertions

- `sh -c '! grep -n "\"substrate\.\"\|lifecycle_events" src/substrate/record/projections/graph.py src/substrate/record/projections/narration.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/record/projections/graph.py src/substrate/record/projections/narration.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --select ANN401 src/substrate/record/projections/graph.py src/substrate/record/projections/narration.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/record/projections/graph.py src/substrate/record/projections/narration.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/record/projections tests/record/test_runs_on_a_record.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 11: the parameter `drop` of `_fields`, which no caller passes, is gone: `def _fields(payload: object) -> str:`.
- 12: both files use the existing `is_reserved`.
- 16: the prefix is read from its one home, `event.kind.removeprefix(RESERVED_PREFIX)`; any value is `object`, narrowed by `isinstance(payload, dict)`.

## done criteria

Neither file writes the prefix out, names the old path or takes `Any` as a parameter.

## notes

`_fields` is called twice, at lines 178 and 181, and neither call passes `drop`. `Any` stays imported in both files for `dict[str, Any]`, a frame as written, which is not a finding. Both modules are finished here.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
