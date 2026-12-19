---
id: 217
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 217 — the cancel and timeout tests import the Budget from the Producer

## scope

`tests/runtime/test_cancel_producer.py` and `tests/runtime/test_producer_timeout_error.py` import `Budget` and `Cap` from `producer/producer.py`. No test then imports from `topology/registration.py`.

## prerequisites

- 069 (moves the two classes)
- 215, 216 (move the other tests that import from there)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate/producer/producer.py`
- `tests/runtime/test_cancel_producer.py`
- `tests/runtime/test_producer_timeout_error.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No test changes but for its imports.

## artifact contract

### Files created

- none

### Files modified

- `tests/runtime/test_cancel_producer.py`
- `tests/runtime/test_producer_timeout_error.py`

### Edits

**`tests/runtime/test_cancel_producer.py`**, lines 16–18. Old:

```python
from substrate.runtime.execution import Runtime
from substrate.topology.registration import Budget, Cap
from substrate.trigger import PerEvent
```

New:

```python
from substrate.runtime.execution import Runtime
from substrate.trigger import PerEvent
```

**`tests/runtime/test_cancel_producer.py`**, line 23 before the edit above. Old:

```python
from substrate.producer.definition import Producer
```

New:

```python
from substrate.producer.producer import Budget, Cap, Producer
```

**`tests/runtime/test_producer_timeout_error.py`**, lines 15–17. Old:

```python
from substrate.runtime.execution import Runtime
from substrate.topology.registration import Budget, Cap
from substrate.termination.policy import quiescence
```

New:

```python
from substrate.runtime.execution import Runtime
from substrate.termination.policy import quiescence
```

**`tests/runtime/test_producer_timeout_error.py`**, line 19 before the edit above. Old:

```python
from substrate.producer.definition import Producer
```

New:

```python
from substrate.producer.producer import Budget, Cap, Producer
```

### Content assertions

- `sh -c '! git grep -nE "topology\.registration" -- tests research scripts'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/runtime/test_cancel_producer.py tests/runtime/test_producer_timeout_error.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/runtime/test_cancel_producer.py tests/runtime/test_producer_timeout_error.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/runtime/test_cancel_producer.py tests/runtime/test_producer_timeout_error.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 11: the tests import the Budget from the part that declares it.

## done criteria

No test imports from `topology/registration.py`.

## notes

Neither file is in `CHUNKS.md`; `DECK-run.md` names both for this group.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
