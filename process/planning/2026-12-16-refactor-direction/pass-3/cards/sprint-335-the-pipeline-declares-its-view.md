---
id: 335
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 335 — the pipeline example declares its View with `on` and `fold`

## scope

In `examples/spec_references/pipeline.py` the View that counts invalid emissions by row says what it listens to with `on`, and a function folds. The class `_InvalidByRow`, with its `Subscription`, goes.

## prerequisites

- none

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate/examples/spec_references/pipeline.py`
- `src/substrate/view/view.py`
- `src/substrate/event/lifecycle.py`, `ProducerEmittedInvalidEvent`
- `tests/examples/spec_references/test_reference_topologies.py`

## signal contract

### Emits

- none — the example emits what it did

### Consumes

- the files under `context_files`

### Invariants

- The View's recorded name stays `invalid-by-row`, as in `docs/walkthroughs/records/r2`.
- The example retries and escalates the same rows.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/examples/spec_references/pipeline.py`

### Edits

**`src/substrate/examples/spec_references/pipeline.py`**, lines 10–14. Old:

```python
from msgspec import Struct

from substrate.event.kinds import PRODUCER_EMITTED_INVALID
from substrate.event import Subscription
from substrate.trigger import PerEvent
```

New:

```python
from msgspec import Struct, convert

from substrate.trigger import PerEvent
```

**`src/substrate/examples/spec_references/pipeline.py`**, lines 21–24. Old:

```python
from substrate.trigger import Trigger
from substrate.utils import kebab
from substrate.view.definition import View, ViewName
from substrate.event.lifecycle import ProducerEmittedInvalidEvent
```

New:

```python
from substrate.trigger import Trigger
from substrate.view.view import View, ViewName
from substrate.event.lifecycle import ProducerEmittedInvalidEvent
```

**`src/substrate/examples/spec_references/pipeline.py`**, lines 68–83. Old:

```python
class _InvalidByRow:
    deterministic = True

    def __init__(self) -> None:
        self.subscription = Subscription(kinds=frozenset({PRODUCER_EMITTED_INVALID}))
        self._by_row: dict[int, int] = {}

    def update(self, event: Event) -> None:
        payload = event.payload if isinstance(event.payload, dict) else {}
        raw = payload.get("raw_payload")
        row = raw.get("row") if isinstance(raw, dict) else None
        if isinstance(row, int):
            self._by_row[row] = self._by_row.get(row, 0) + 1

    def value(self) -> dict[int, int]:
        return dict(self._by_row)
```

New:

```python
def _count_invalid_row(by_row: dict[int, int], event: Event) -> dict[int, int]:
    raw = convert(event.payload, ProducerEmittedInvalidEvent).raw_payload
    row = raw.get("row") if isinstance(raw, dict) else None
    if not isinstance(row, int):
        return by_row
    return {**by_row, row: by_row.get(row, 0) + 1}
```

**`src/substrate/examples/spec_references/pipeline.py`**, lines 161–165. Old:

```python
    invalid_view = View(
        ViewName(kebab(_InvalidByRow.__name__.lstrip("_"))),
        _InvalidByRow,
        lambda v: v,
    )
```

New:

```python
    invalid_view = View(
        ViewName("invalid-by-row"),
        dict[int, int],
        lambda by_row: by_row,
        on=ProducerEmittedInvalidEvent,
        fold=_count_invalid_row,
    )
```

### Content assertions

- `sh -c '! grep -nE "Subscription|_InvalidByRow|kebab|PRODUCER_EMITTED_INVALID" src/substrate/examples/spec_references/pipeline.py'`
- `grep -q "fold=_count_invalid_row," src/substrate/examples/spec_references/pipeline.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/examples/spec_references/pipeline.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/examples/spec_references/pipeline.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/examples/spec_references` returns 0

## observation contract

`tests/examples/spec_references/test_reference_topologies.py` runs the pipeline with one row that fails once and one that fails twice. It expects the retry of the first, one `RetryExhausted` for the second, the pause, and the run finalised after the operator's event.

## rules

- 12: `View` folds with a function; `convert` gives the payload its own type, as `kind_latest` does.
- 14: the bad case returns first.
- 16: the payload is read as a `ProducerEmittedInvalidEvent`, not by the names of its keys.
- 18: the fold takes a value and returns a value.

## done criteria

The example has no class for its View and names no `Subscription`.

## notes

The name was derived from the class, which goes, so it is written out. `DECK-callers.md` settles that in a file a card changes the View moves to its new form. The bare functions given as `when` stay for pass 4, with the rest of the example.

No record that `scripts/diff_regenerated_records.py` compares is made by this example.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract names the test that runs the example.
- [x] One file, one concept.
