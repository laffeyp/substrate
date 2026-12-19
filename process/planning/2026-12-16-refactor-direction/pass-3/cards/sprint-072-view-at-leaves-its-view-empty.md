---
id: 072
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 072 — `view_at` folds a fresh View

## scope

`view_at` in `record/projections/provenance.py` takes a declared `View` and folds the record into `view.for_new_run()`, so asking twice about one View gives one answer. An old projection, such as `KindCount("CountReached")`, is still taken and folded as it is. `tests/record/test_inspect.py` covers the View.

## prerequisites

- 003 (changes `provenance.py`)
- 012 (changes `test_inspect.py`)
- 061 (creates `producer/producer.py`)
- 064 (creates `view/view.py`)
- 071 (adds `kind_count`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `docs/specs/technical_spec/draft6.md`, §16, `Record.view_at`
- `src/substrate/record/projections/provenance.py`
- `src/substrate/view/view.py`
- `src/substrate/view/standard.py`
- `tests/record/test_inspect.py`

## signal contract

### Emits

- none — the function reads a record and writes nothing

### Consumes

- the files under `context_files`

### Invariants

- The answer for an old projection does not change, and neither does the error for a `seq` outside the record.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/record/projections/provenance.py`
- `tests/record/test_inspect.py`

### Edits

**`src/substrate/record/projections/provenance.py`**, line 16. Old:

```python
from ...view.definition import ViewShape
```

New:

```python
from ...view.view import View, ViewShape
```

**`src/substrate/record/projections/provenance.py`**, lines 43–58, as card 003 leaves the file. Old:

```python
def view_at(
    record: Record | Path | str | Iterable[dict[str, Any]], seq: int, view: ViewShape
) -> object:
    rec = Record.of(record)
    max_seq = max((int(e["seq"]) for e in rec.events_raw() if "seq" in e), default=-1)
    if seq < 0 or seq > max_seq:
        raise SequenceOutOfRangeError(
            f"seq {seq} is outside the record [0, {max_seq}] (view_at fidelity, §14)"
        )
    sub = view.subscription
    for event in rec.events():
        if event.seq > seq:
            break
        if sub.matches(event):
            view.update(event)
    return view.value()
```

New:

```python
def view_at(
    record: Record | Path | str | Iterable[dict[str, Any]],
    seq: int,
    view: View[Any] | ViewShape,
) -> object:
    rec = Record.of(record)
    max_seq = max((int(e["seq"]) for e in rec.events_raw() if "seq" in e), default=-1)
    if seq < 0 or seq > max_seq:
        raise SequenceOutOfRangeError(
            f"seq {seq} is outside the record [0, {max_seq}] (view_at fidelity, §14)"
        )
    folded = view.for_new_run() if isinstance(view, View) else view
    subscription = folded.subscription
    for event in rec.events():
        if event.seq > seq:
            break
        if subscription.matches(event):
            folded.update(event)
    return folded.value()
```

**`tests/record/test_inspect.py`**, line 18 before card 012's edits. Old:

```python
from substrate.view.standard import KindCount
```

New:

```python
from substrate.view.standard import KindCount, kind_count
```

**`tests/record/test_inspect.py`**, line 20 before card 012's edits. Old:

```python
from substrate.producer.definition import Producer
```

New:

```python
from substrate.producer.producer import Producer
```

**`tests/record/test_inspect.py`**, the end of `test_view_at_matches_state_observed_during_run`, lines 144–145 before card 012's edits. Old:

```python
    last = max(e["seq"] for e in envs)
    assert view_at(tmp_path / "run", last, KindCount("CountReached")) == 3
```

New:

```python
    last = max(e["seq"] for e in envs)
    assert view_at(tmp_path / "run", last, KindCount("CountReached")) == 3


async def test_view_at_gives_one_view_the_same_answer_twice(tmp_path):
    counts = kind_count(CountReached)
    await Runtime(tmp_path / "run").run(_doubler_topo)
    last = max(e["seq"] for e in read_record(tmp_path / "run"))

    answers = [view_at(tmp_path / "run", last, counts) for _ in range(2)]

    assert answers == [3, 3]
```

### Content assertions

- `grep -q "folded = view.for_new_run() if isinstance(view, View) else view" src/substrate/record/projections/provenance.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/record/projections/provenance.py tests/record/test_inspect.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/record/projections/provenance.py tests/record/test_inspect.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/record tests/conformance tests/test_structure.py` returns 0

## observation contract

None beyond the tests.

## rules

- 14: the query answers a question and changes nothing it is given.
- 21: the new test asks as a caller does, twice.

## done criteria

`view_at` gives a declared View's value at a `seq` and leaves the View as it was.

## notes

A declared View is often a module's constant, which every run and every query shares, so a query must not fold into it. An old projection is made at the call, so folding into it harmed nothing. Its branch goes in pass 6 with the projections.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
