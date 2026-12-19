---
id: 230
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 230 — the blob tests read the large event through `kind_latest`

## scope

`tests/record/test_blob_claim_check.py` and `tests/record/test_record_read_model.py` declare their View of the large event as `kind_latest(Big)` and read its typed field. Neither names `PerKindLatest`.

## prerequisites

- 012, 013 (change the two files)
- 071, 072 (`kind_latest`, and `view_at` with a View)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate/view/standard.py`
- `src/substrate/record/projections/provenance.py`, `view_at`
- `tests/record/test_blob_claim_check.py`
- `tests/record/test_record_read_model.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No test is removed or renamed, and no run changes but for the name of the View in its description.

## artifact contract

### Files created

- none

### Files modified

- `tests/record/test_blob_claim_check.py`
- `tests/record/test_record_read_model.py`

### Edits

**`tests/record/test_blob_claim_check.py`**, line 12 before card 013. Old:

```python
from substrate.view.standard import PerKindLatest
```

New:

```python
from substrate.view.standard import kind_latest
```

**`tests/record/test_blob_claim_check.py`**, lines 16–19 before card 013. Old:

```python
from substrate.producer.definition import Producer
from substrate.view.definition import View, ViewName

BLOB_LEN = BLOB_THRESHOLD_BYTES + 1
```

New:

```python
from substrate.producer.producer import Producer

BLOB_LEN = BLOB_THRESHOLD_BYTES + 1
```

**`tests/record/test_blob_claim_check.py`**, lines 50–54 before card 013. Old:

```python
_big_view = View(ViewName("big"), lambda: PerKindLatest("Big"), lambda raw: raw)


def _blob_len(c: Ctx) -> int:
    return len(c[_big_view]["blob"])
```

New:

```python
_latest_big = kind_latest(Big)


def _blob_len(c: Ctx) -> int:
    return len(c[_latest_big].blob)
```

**`tests/record/test_blob_claim_check.py`**, line 63 before card 013. Old:

```python
    views=(_big_view,),
```

New:

```python
    views=(_latest_big,),
```

**`tests/record/test_blob_claim_check.py`**, line 133 before card 013, the end of the file. Old:

```python
    assert view_at(root, big["seq"], PerKindLatest("Big")) == {"blob": "x" * BLOB_LEN}
```

New:

```python
    assert view_at(root, big["seq"], _latest_big) == Big(blob="x" * BLOB_LEN)
```

**`tests/record/test_record_read_model.py`**, line 16 before card 012. Old:

```python
from substrate.view.standard import PerKindLatest
```

New:

```python
from substrate.view.standard import kind_latest
```

**`tests/record/test_record_read_model.py`**, lines 20–22 before card 012. Old:

```python
from substrate.producer.definition import Producer
from substrate.trigger import Trigger
from substrate.view.definition import View, ViewName
```

New:

```python
from substrate.producer.producer import Producer
from substrate.trigger import Trigger
```

**`tests/record/test_record_read_model.py`**, lines 120–129 before card 012. Old:

```python
_big_view = View(ViewName("big"), lambda: PerKindLatest("Big"), lambda raw: raw)

_topo = Topology(
    producers=(_emit, _saw_producer),
    views=(_big_view,),
    initial=(Initial(_emit, input=None),),
    triggers=(
        Trigger(
            on=Big,
            when=lambda c: len(c[_big_view]["blob"]) == BLOB_LEN,
```

New:

```python
_latest_big = kind_latest(Big)

_topo = Topology(
    producers=(_emit, _saw_producer),
    views=(_latest_big,),
    initial=(Initial(_emit, input=None),),
    triggers=(
        Trigger(
            on=Big,
            when=lambda c: len(c[_latest_big].blob) == BLOB_LEN,
```

### Content assertions

- `sh -c '! grep -nE "PerKindLatest|view\.definition" tests/record/test_blob_claim_check.py tests/record/test_record_read_model.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/record/test_blob_claim_check.py tests/record/test_record_read_model.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/record/test_blob_claim_check.py tests/record/test_record_read_model.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/record/test_blob_claim_check.py tests/record/test_record_read_model.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 12: `kind_latest` is the View both files made by hand.
- 16: the event is read as a `Big`.

## done criteria

Both files pass and name no projection class.

## notes

The question of the first file is whether a View is ever given the stub of a blob. It still fails if one is: a stub does not decode to a `Big`, so the Predicate that reads the View raises and is quarantined, and the test refuses a `PredicateQuarantined`.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
