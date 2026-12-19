---
id: 135
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 135 — two importers leave the old run's names

## scope

`producer/embedded.py` takes a `Topology`, where it took anything with the shape `Registrable`, and takes `Budget` from the Producer. `tests/runtime/test_budget_wall_seconds.py` takes its names from `producer/`. Neither then names what cards 136 and 161 change or remove.

## prerequisites

- 010, 063 (change `producer/embedded.py`)
- 069 (puts `Budget` and `Cap` in `producer/producer.py`)
- 129 (creates `producer/supervisor.py`)
- 131 (creates `topology/topology.py`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate/producer/embedded.py`
- `src/substrate/producer/producer.py`
- `src/substrate/producer/supervisor.py`
- `tests/runtime/test_budget_wall_seconds.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The public names of `producer/embedded.py` and their parameters stay.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/producer/embedded.py`
- `tests/runtime/test_budget_wall_seconds.py`

### Edits

**`src/substrate/producer/embedded.py`**, line 17. Old:

```python
from typing import Any
```

New:

```python
from typing import TYPE_CHECKING, Any
```

**`src/substrate/producer/embedded.py`**, line 25. Old:

```python
from ..topology.registration import Budget, Registrable
from .exceptions import (
```

New:

```python
from .exceptions import (
```

**`src/substrate/producer/embedded.py`**, the last import and the line after it, as card 063 leaves the file. Old:

```python
from .producer import Body, Producer

ExportRule = tuple[type, Callable[[dict[str, Any]], Any]]
```

New:

```python
from .producer import Body, Budget, Producer

if TYPE_CHECKING:
    from ..topology.topology import Topology

ExportRule = tuple[type, Callable[[dict[str, Any]], Any]]
```

**`src/substrate/producer/embedded.py`**, in `EmbeddedSubstrate`. Old:

```python
    topology: Registrable
    exports: Mapping[type, type | ExportRule] = field(default_factory=dict)
```

New:

```python
    topology: Topology
    exports: Mapping[type, type | ExportRule] = field(default_factory=dict)
```

**`src/substrate/producer/embedded.py`**, in `Embedded.of`. Old:

```python
        cls,
        topology: Registrable,
```

New:

```python
        cls,
        topology: Topology,
```

**`src/substrate/producer/embedded.py`**, the head of `embedded_substrate`. Old:

```python
def embedded_substrate(
    topology: Registrable,
```

New:

```python
def embedded_substrate(
    topology: Topology,
```

**`tests/runtime/test_budget_wall_seconds.py`**, line 14. Old:

```python
from substrate.topology.registration import Budget, Cap
from substrate.termination.policy import quiescence
```

New:

```python
from substrate.termination.policy import quiescence
```

**`tests/runtime/test_budget_wall_seconds.py`**, lines 18–22 before the edit above. Old:

```python
from substrate.producer.definition import Producer
from substrate.runtime.producer_supervisor import (
    BUDGET_EXCEEDED_AXIS_WALL_SECONDS,
    BUDGET_EXCEEDED_ERROR_TAG,
)
```

New:

```python
from substrate.producer.producer import Budget, Cap, Producer
from substrate.producer.supervisor import (
    BUDGET_EXCEEDED_AXIS_WALL_SECONDS,
    BUDGET_EXCEEDED_ERROR_TAG,
)
```

### Content assertions

- `sh -c '! grep -n "Registrable" src/substrate/producer/embedded.py'`
- `sh -c '! grep -nE "producer_supervisor|registration import" tests/runtime/test_budget_wall_seconds.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/producer/embedded.py tests/runtime/test_budget_wall_seconds.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/producer/embedded.py tests/runtime/test_budget_wall_seconds.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/producer tests/runtime/test_budget_wall_seconds.py tests/test_structure.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 9: the Producer names the Topology, a layer above it, for a type only, as it named `Registrable`.
- 16: the parameter has the type of what is given.

## done criteria

No module outside `topology/` and `runtime/` names `Registrable`, and no test names `runtime/producer_supervisor.py`.

## notes

Every caller of the three forms passes a `Topology` (`git grep -nE "Embedded\.of|embedded_substrate\(|EmbeddedSubstrate\("` over `src`, `tests`, `research` and substrate-ui).

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
