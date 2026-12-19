---
id: 214
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 214 — the composition tests read the Topology's Producers

## scope

`tests/producer/test_composition.py` reads an export map from the Topology's own Producers and its manifest, not from a `Registration`. Its View that raises is a `View` with a fold, and it catches `InnerRootRequiredError`.

## prerequisites

- 062 (renames the error)
- 064, 065 (the one View)
- 132 (gives the Topology `bodies_for_run` and `manifest`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate/producer/embedded.py`
- `src/substrate/producer/producer.py`
- `src/substrate/topology/topology.py`
- `src/substrate/view/view.py`
- `tests/producer/test_composition.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No test is removed or renamed, and no run changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/producer/test_composition.py`

### Edits

**`tests/producer/test_composition.py`**, lines 9–11. Old:

```python
from substrate.producer.embedded import Embedded, EmbeddedSubstrate
from substrate.event import Subscription
from substrate.record.record_reader import read_record
```

New:

```python
from substrate.producer.embedded import Embedded, EmbeddedSubstrate
from substrate.record.record_reader import read_record
```

**`tests/producer/test_composition.py`**, line 17 before the edit above. Old:

```python
from substrate.view.definition import View, ViewName
```

New:

```python
from substrate.view.view import View, ViewName
```

**`tests/producer/test_composition.py`**, lines 131–149 before the edits above. Old:

```python
class BoomView:
    deterministic = True

    def __init__(self):
        self.subscription = Subscription(kinds=frozenset({"Tick"}))

    def update(self, event):
        raise RuntimeError("inner view exploded")

    def value(self):
        return None


_inner_run_failure_topo = Topology(
    producers=(_ticker,),
    views=(View(ViewName("boom"), BoomView, lambda raw: raw),),
    initial=(Initial(_ticker, input=None),),
    termination=quiescence(),
)
```

New:

```python
def _explode(_state, _event):
    raise RuntimeError("inner view exploded")


_boom = View(ViewName("boom"), lambda: None, lambda state: state, on=Tick, fold=_explode)

_inner_run_failure_topo = Topology(
    producers=(_ticker,),
    views=(_boom,),
    initial=(Initial(_ticker, input=None),),
    termination=quiescence(),
)
```

**`tests/producer/test_composition.py`**, lines 226–231 before the edits above. Old:

```python
_inner_view_failure_topo = Topology(
    producers=(_ticker,),
    views=(View(ViewName("boom"), BoomView, lambda raw: raw),),
    initial=(Initial(_ticker, input=None),),
    termination=quiescence(),
)
```

New:

```python
_inner_view_failure_topo = Topology(
    producers=(_ticker,),
    views=(_boom,),
    initial=(Initial(_ticker, input=None),),
    termination=quiescence(),
)
```

**`tests/producer/test_composition.py`**, lines 294–300 before the edits above. Old:

```python
    emb = Embedded(body=start_fn, emits=(OuterTick,), name=_Kind.EMBEDDED, substrate=Spy())
    topology = Topology(producers=(emb,), initial=(Initial(emb, input=None),))
    reg = topology.to_registration().producer_kinds["embedded"]
    assert reg.export_map == {"Tick": "OuterTick"}
    assert built == ["start"]
    reg.factory()
    assert built == ["start"]
```

New:

```python
    emb = Embedded(body=start_fn, emits=(OuterTick,), name=_Kind.EMBEDDED, substrate=Spy())
    topology = Topology(producers=(emb,), initial=(Initial(emb, input=None),))
    assert topology.producers[0].export_map == {"Tick": "OuterTick"}
    assert built == []
    bodies = topology.bodies_for_run()
    assert built == ["start"]
    assert topology.manifest(bodies).exports == {"Tick": "OuterTick"}
    assert built == ["start"]
```

**`tests/producer/test_composition.py`**, lines 309–311 before the edits above. Old:

```python
    plain = Producer(start, (OuterTick,), name=_Kind.EMBEDDED)
    topology = Topology(producers=(plain,), initial=(Initial(plain, input=None),))
    assert topology.to_registration().producer_kinds["embedded"].export_map is None
```

New:

```python
    plain = Producer(start, (OuterTick,), name=_Kind.EMBEDDED)
    topology = Topology(producers=(plain,), initial=(Initial(plain, input=None),))
    (described,) = topology.manifest(topology.bodies_for_run()).producer_kinds
    assert described.export_map is None
```

**`tests/producer/test_composition.py`**, line 379 before the edits above. Old:

```python
    from substrate.producer.exceptions import InnerRootRequired
```

New:

```python
    from substrate.producer.exceptions import InnerRootRequiredError
```

**`tests/producer/test_composition.py`**, line 384 before the edits above. Old:

```python
        with pytest.raises(InnerRootRequired):
```

New:

```python
        with pytest.raises(InnerRootRequiredError):
```

### Content assertions

- `sh -c '! grep -nE "to_registration|Subscription|view\.definition|InnerRootRequired\b" tests/producer/test_composition.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/producer/test_composition.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/producer/test_composition.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/producer/test_composition.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 12: the two topologies that need a View that raises share one; each run folds into a View of its own.
- 21: the export map is read where a run reads it, from the Producer and the manifest.

## done criteria

The file names no `Registration` and no projection of its own.

## notes

The two tests on the export map say the same as before: it is read from the declaration, the inner body is built once for a run, and an attribute on a body's function is not read. The first now also shows that reading the map builds nothing.

The embedding these tests run is deprecated and stays until pass 6, so they stay with it. `tests/producer/test_topology_producer.py` covers the new form.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
