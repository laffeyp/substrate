---
id: 337
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 337 — two tests read `kinds` and `producers`

## scope

The projection in `tests/topology/test_validate.py` that listens to nothing names empty `kinds` and `producers`, and `tests/view/test_standard.py` reads `producers` from the View.

## prerequisites

- 331 (a View reads `kinds` and `producers` from the projection it makes)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `tests/topology/test_validate.py`
- `tests/view/test_standard.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Both tests check what they did.

## artifact contract

### Files created

- none

### Files modified

- `tests/topology/test_validate.py`
- `tests/view/test_standard.py`

### Edits

**`tests/topology/test_validate.py`**, line 12, removed. Old:

```python
from substrate.event import Subscription
```

**`tests/topology/test_validate.py`**, lines 34–40. Old:

```python
@dataclass
class _DeafProjection:
    subscription: Subscription = Subscription()
    deterministic: bool = True

    def value(self) -> None:
        return None
```

New:

```python
@dataclass
class _DeafProjection:
    kinds: frozenset[str] = frozenset()
    producers: frozenset[str] = frozenset()

    def value(self) -> None:
        return None
```

**`tests/view/test_standard.py`**, line 86. Old:

```python
    assert producer_buffer(_WRITER).subscription.producers == {"writer"}
```

New:

```python
    assert producer_buffer(_WRITER).producers == {"writer"}
```

### Content assertions

- `sh -c '! grep -niw subscription tests/topology/test_validate.py tests/view/test_standard.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/topology/test_validate.py tests/view/test_standard.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/topology/test_validate.py tests/view/test_standard.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/topology/test_validate.py tests/view/test_standard.py` returns 0

## observation contract

None beyond the tests.

## rules

- 21: both tests ask the View through the names it offers.

## done criteria

No test of the View or of the Topology's refusals names `Subscription`.

## notes

A View in the new form cannot listen to nothing, because its constructor refuses an empty `on` beside a `fold`. Only a projection can, so this test keeps the old form until pass 6 takes it out.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
