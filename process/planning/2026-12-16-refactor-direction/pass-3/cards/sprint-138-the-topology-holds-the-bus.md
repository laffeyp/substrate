---
id: 138
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 138 — the Topology holds the Bus

## scope

`Topology` has a field `bus`, the `Bus` made of its own Producers, Views, Triggers and Routes when the Topology is declared. The `Runtime` opens `topology.bus` for a run and no longer builds a Bus itself.

## prerequisites

- 132 (changes `topology/topology.py`)
- 134, 137 (write the `Runtime` and the declared `Bus`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/PLAN-2026-12-16-refactor-direction-r4.md`, pass 3, the row "The Topology holds the Bus"
- `src/substrate/topology/topology.py`
- `src/substrate/topology/runtime.py`
- `src/substrate/bus/bus.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Two Topologies with the same parts are still equal, and no caller passes a `bus`.
- The run records do not change.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/topology/topology.py`
- `src/substrate/topology/runtime.py`

### Edits

**`src/substrate/topology/topology.py`**, the first import of the package, as card 131 leaves the file. Old:

```python
from ..event import Event, Subscription as _Subscription
```

New:

```python
from ..bus import Bus
from ..event import Event, Subscription as _Subscription
```

**`src/substrate/topology/topology.py`**, the comment over `Topology`. Old:

```python
# NOTE: here we see that the Topology is still not expressed as simply as possible. some of its
# parts have been taken away from it, in a sense - the bus for example, should be here. It is part
# of the topolgy, not part of the runtime.
@_dc(frozen=True)
class Topology:
```

New:

```python
@_dc(frozen=True)
class Topology:
```

**`src/substrate/topology/topology.py`**, the last field. Old:

```python
    external: tuple[type[Any], ...] = ()

    def __post_init__(self) -> None:
```

New:

```python
    external: tuple[type[Any], ...] = ()
    bus: Bus = _field(init=False, repr=False, compare=False)

    def __post_init__(self) -> None:
```

**`src/substrate/topology/topology.py`**, the end of `__post_init__`. Old:

```python
        if not self.initial:
            raise ValueError("topology has no initial producer (nothing to do)")
```

New:

```python
        if not self.initial:
            raise ValueError("topology has no initial producer (nothing to do)")
        bus = Bus(self.producers, self.views, self.triggers, self.routes)
        object.__setattr__(self, "bus", bus)
```

**`src/substrate/topology/runtime.py`**, the imports of the open Bus and of `Firing`, as card 134 writes them. Old:

```python
from ..trigger.firing import Firing
from ..utils import describe_error
```

New:

```python
from ..utils import describe_error
```

**`src/substrate/topology/runtime.py`**, in `_open`. Old:

```python
        bus = OpenBus(
            record,
            producers=topology.producers,
            views=topology.views,
            routes=topology.routes,
            firings=[
                Firing(
                    trigger,
                    record,
                    budget_us=self._budget_us,
                    hysteresis_k=self._hysteresis_k,
                    diagnostics=diagnostics,
                )
                for trigger in topology.triggers
            ],
            admission=self._admission,
        )
```

New:

```python
        bus = topology.bus.open(
            record,
            admission=self._admission,
            budget_us=self._budget_us,
            hysteresis_k=self._hysteresis_k,
            diagnostics=diagnostics,
        )
```

**`src/substrate/topology/runtime.py`**, the import of `Message` and `OpenBus`, which only annotations now name. Old:

```python
from ..bus.open_bus import Message, OpenBus
from ..bus.phase import RunPhase
```

New:

```python
from ..bus.phase import RunPhase
```

**`src/substrate/topology/runtime.py`**, the type-checking imports. Old:

```python
if TYPE_CHECKING:
    from ..producer.producer import Body
```

New:

```python
if TYPE_CHECKING:
    from ..bus.open_bus import Message, OpenBus
    from ..producer.producer import Body
```

### Content assertions

- `grep -q "topology.bus.open(" src/substrate/topology/runtime.py`
- `sh -c '! git grep -n "OpenBus(" -- src/substrate ":!src/substrate/bus"'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/topology/topology.py src/substrate/topology/runtime.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/topology/topology.py src/substrate/topology/runtime.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/topology tests/runtime tests/producer tests/record tests/test_structure.py` returns 0

## observation contract

None beyond the tests; every run opens its Bus through the Topology.

## rules

- 11: the Runtime no longer knows how a Bus is made.
- 15: the Topology is complete once it is made, its Bus included.
- 16: the Bus is worked out from the parts; `compare=False` leaves the parts to say whether two Topologies are equal.

## done criteria

`topology.bus` is the Bus of every run of that Topology.

## notes

`object.__setattr__` in `__post_init__` is how the Python documentation says a frozen dataclass sets a field it works out. `dataclasses.replace` makes a Topology with a Bus of its own parts, because the field is not given to `__init__`.

This is comment 3. `topology.runtime` is loaded by `topology.topology` only from card 148, and `bus/` imports nothing of `topology/`, so no cycle forms.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
