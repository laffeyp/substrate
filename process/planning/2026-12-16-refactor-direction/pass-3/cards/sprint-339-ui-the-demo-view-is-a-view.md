---
id: 339
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 339 — the failing View of the demo records is a View with `on` and `fold`

## scope

In `../substrate-ui`, `gen_demo_records.py` declares its failing View with `on=Ping` and a fold that raises, and the class `BoomView` goes. `substrate_boundary.py` gives `Subscription` no more, because that was its one use.

## prerequisites

- 338 (the session's projections; installs the substrate of this deck)

## where this card runs

In `../substrate-ui`, on its branch `pass3-run2`, where `git status --short` prints nothing before it begins. Every path and command below is from the root of `../substrate-ui`, unless it begins with `../`.

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `gen_demo_records.py`
- `substrate_boundary.py`
- `../substrate/src/substrate/view/view.py`

## signal contract

### Emits

- none — the generator writes the records it did

### Consumes

- the files under `context_files`

### Invariants

- `demo_failed` ends as failed with the reason `view_failure`, the View `boom` and the text "view aggregation failed".

## artifact contract

### Files created

- none

### Files modified

- `../substrate-ui/gen_demo_records.py`
- `../substrate-ui/substrate_boundary.py`

### Edits

**`gen_demo_records.py`**, lines 35–37. Old:

```python
    Runtime,
    Subscription,
    Topology,
```

New:

```python
    Runtime,
    Topology,
```

**`gen_demo_records.py`**, lines 100–108. Old:

```python
class BoomView:
    subscription = Subscription(kinds=frozenset({"Ping"}))
    deterministic = False

    def update(self, event: Any) -> None:
        raise RuntimeError("view aggregation failed")

    def value(self) -> Any:
        return None
```

New:

```python
def _explode(_state: None, _event: Any) -> None:
    raise RuntimeError("view aggregation failed")
```

**`gen_demo_records.py`**, line 116. Old:

```python
    views=(View(ViewName("boom"), BoomView, lambda raw: raw),),
```

New:

```python
    views=(View(ViewName("boom"), lambda: None, lambda state: state, on=Ping, fold=_explode),),
```

**`substrate_boundary.py`**, line 16, removed. Old:

```python
from substrate.event import Subscription
```

**`substrate_boundary.py`**, lines 210–212. Old:

```python
    "SessionWarning",
    "Subscription",
    "TONE_DEFAULT",
```

New:

```python
    "SessionWarning",
    "TONE_DEFAULT",
```

### Content assertions

- `sh -c '! grep -nwE "Subscription|subscription|BoomView" gen_demo_records.py substrate_boundary.py'`

### Command exit codes

- `uv run --project . ruff check gen_demo_records.py substrate_boundary.py` returns 0
- `uv run --project . ruff format --check gen_demo_records.py substrate_boundary.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python -m pytest tests/test_server.py tests/test_server_composition_111.py tests/test_check_dead_code.py -q -p no:cacheprovider` returns 0

Commit in `../substrate-ui`, through its hook:

```sh
git add gen_demo_records.py substrate_boundary.py
git commit -m "pass 3, card 339: the demo's failing View says what it listens to with on"
```

## observation contract

`tests/conftest.py` runs the generator before the suite, and `tests/test_server.py` reads `demo_failed` over HTTP and expects its failure.

## rules

- 12: the form is that of `_boom` in substrate's `tests/producer/test_composition.py`.
- 15: what has no state is a function, not a class.

## done criteria

The demo record still fails in its View, and the boundary names no `Subscription`.

## notes

`deterministic = False` goes with the class. No code reads that attribute of a projection or of a View.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract names the test that reads the record.
- [x] Two files, one concept.
