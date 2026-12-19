---
id: 231
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 231 — the record topologies and the isolation test use `kind_buffer`

## scope

`tests/record/record_topologies.py` and `tests/runtime/test_input_isolation.py` declare their last hand-made Views with `kind_buffer`. The first keeps the View's name, which its committed record holds.

## prerequisites

- 071 (`kind_buffer` without a projection)
- 074 (gives `completed` from `predicate/predicate.py`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate/view/standard.py`
- `tests/record/record_topologies.py`
- `tests/runtime/test_input_isolation.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The four topologies still write their committed records.

## artifact contract

### Files created

- none

### Files modified

- `tests/record/record_topologies.py`
- `tests/runtime/test_input_isolation.py`

### Edits

**`tests/record/record_topologies.py`**, lines 13–21. Old:

```python
from substrate.producer.definition import Producer
from substrate.route import Route, Slot
from substrate.termination.policy import quiescence
from substrate.topology.definition import Initial, Topology
from substrate.trigger import Once, PerEvent, Trigger
from substrate.view.definition import View, ViewName
from substrate.predicate.definition import completed
from substrate.termination.recipes import all_completed, any_of, cancel_all_others
from substrate.view.standard import KindBuffer, kind_buffer
```

New:

```python
from substrate.predicate.predicate import completed
from substrate.producer.producer import Producer
from substrate.route import Route, Slot
from substrate.termination.policy import quiescence
from substrate.termination.recipes import all_completed, any_of, cancel_all_others
from substrate.topology.topology import Initial, Topology
from substrate.trigger import Once, PerEvent, Trigger
from substrate.view.standard import kind_buffer
```

**`tests/record/record_topologies.py`**, lines 72–75 before the edit above. Old:

```python
class TriggerName(StrEnum):
    ECHO_STAGED = "echo-staged"
    ECHO_UNSEALABLE = "echo-unsealable"
    ECHO_QUARANTINED = "echo-quarantined"
```

New:

```python
class TriggerName(StrEnum):
    ECHO_STAGED = "echo-staged"
    ECHO_UNSEALABLE = "echo-unsealable"
    ECHO_QUARANTINED = "echo-quarantined"


class LineView(StrEnum):
    TRANSCRIPT = "transcript"
```

**`tests/record/record_topologies.py`**, lines 122–124 before the edits above. Old:

```python
    transcript: View[tuple[Any, ...]] = View(
        ViewName("transcript"), lambda: KindBuffer("Line"), lambda raw: tuple(raw)
    )
```

New:

```python
    transcript = kind_buffer(Line, LineView.TRANSCRIPT)
```

**`tests/runtime/test_input_isolation.py`**, line 11. Old:

```python
from substrate.view.standard import KindBuffer
```

New:

```python
from substrate.view.standard import kind_buffer
```

**`tests/runtime/test_input_isolation.py`**, lines 16–19. Old:

```python
from substrate.topology.definition import Initial, Topology
from substrate.producer.definition import Producer
from substrate.trigger import Trigger
from substrate.view.definition import View, ViewName
```

New:

```python
from substrate.topology.topology import Initial, Topology
from substrate.producer.producer import Producer
from substrate.trigger import Trigger
```

**`tests/runtime/test_input_isolation.py`**, line 88 before the edits above. Old:

```python
_oks: View[Any] = View(ViewName("oks"), lambda: KindBuffer("Ok"), lambda raw: raw)
```

New:

```python
_oks = kind_buffer(Ok)
```

### Content assertions

- `sh -c '! grep -nE "KindBuffer|\.definition" tests/record/record_topologies.py tests/runtime/test_input_isolation.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/record/record_topologies.py tests/runtime/test_input_isolation.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/record/record_topologies.py tests/runtime/test_input_isolation.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/record tests/runtime/test_input_isolation.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 12: `kind_buffer` is the View both files made by hand.

## done criteria

Both files use the new form, and every committed record of `tests/record/` still matches.

## notes

In the isolation test a Trigger's input now holds a tuple of `Ok`s. The Producer is given the copy decoded from the record, a list of dicts as before, and clears it; the next firing still sees both events, which is what the test asks.

`raising_predicate` in `record_topologies.py` stays a bare function. Its Trigger has a pinned name, and the bare form stays until pass 6.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
