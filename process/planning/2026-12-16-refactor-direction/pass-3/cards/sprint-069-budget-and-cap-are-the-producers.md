---
id: 069
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 069 — `Budget` and `Cap` are the Producer's

## scope

`Budget` and `Cap` move from `topology/registration.py` to `producer/producer.py`, beside the Producer that declares them. The old module imports both from there, and its `ProducerKindReg.factory` returns a `Body`, so the module no longer names `ProducerShape`.

## prerequisites

- 061 (creates `producer/producer.py`)
- 063 (changes `producer/producer.py`)
- 068 (gives `_build_body` a return type that is a `Body`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/PLAN-2026-12-16-refactor-direction-r4.md`, "The code inside the files", pass 3
- `src/substrate/topology/registration.py`
- `src/substrate/producer/producer.py`
- `src/substrate/topology/definition.py`, `_build_body` and `_fixed_factory`
- `src/substrate/runtime/producer_supervisor.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `from substrate.topology.registration import Budget, Cap` gives the same classes as before.
- `Budget` and `Cap` stay frozen, with the same fields and defaults.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/producer/producer.py`
- `src/substrate/topology/registration.py`

### Edits

**`src/substrate/producer/producer.py`**, lines 3–17, as card 061 leaves the file. Old:

```python
"""Producer, the declaration of a computation, and the typed body it is declared from."""

from __future__ import annotations

from collections.abc import AsyncIterator, Callable
from dataclasses import dataclass
from enum import StrEnum
from typing import NewType, Protocol, TYPE_CHECKING

from ..utils import kebab

if TYPE_CHECKING:
    from ..topology.registration import Budget

ProducerKind = NewType("ProducerKind", str)
```

New:

```python
"""Producer, the declaration of a computation, with its typed body and its Budget."""

from __future__ import annotations

from collections.abc import AsyncIterator, Callable
from dataclasses import dataclass
from enum import StrEnum
from typing import NewType, Protocol

from msgspec import Struct

from ..utils import kebab

ProducerKind = NewType("ProducerKind", str)


class Cap(Struct, frozen=True):
    limit: int | float
    reason: str


class Budget(Struct, frozen=True):
    wall_seconds: Cap | None = None
    event_counts: dict[str, Cap] | None = None
```

**`src/substrate/topology/registration.py`**, lines 3–40. Old:

```python
"""The Registration a Topology lowers to, and the Budget and Cap a Producer declares."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any, Protocol

from msgspec import Struct

from ..event import Subscription
from ..event.lifecycle import TopologyManifest
from ..exceptions import RegistrationError as RegistrationError
from ..producer.definition import ProducerShape
from ..termination.policy import TerminationPolicy
from ..trigger import Cooldown, Ctx, FiringPolicy
from ..view.definition import ViewShape


class Cap(Struct, frozen=True):
    limit: int | float
    reason: str


class Budget(Struct, frozen=True):
    wall_seconds: Cap | None = None
    event_counts: dict[str, Cap] | None = None


@dataclass(frozen=True)
class ProducerKindReg:
    kind: str
    schemas: dict[str, tuple[type, int]]
    factory: Callable[[], ProducerShape[Any]]
    deterministic: bool
    author_version: str | None
    export_map: dict[str, str] | None = None
    budget: Budget | None = None
```

New:

```python
"""The Registration a Topology lowers to, which the Bus and the run read."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any, Protocol

from ..event import Subscription
from ..event.lifecycle import TopologyManifest
from ..exceptions import RegistrationError as RegistrationError
from ..producer.producer import Body, Budget as Budget, Cap as Cap
from ..termination.policy import TerminationPolicy
from ..trigger import Cooldown, Ctx, FiringPolicy
from ..view.definition import ViewShape


@dataclass(frozen=True)
class ProducerKindReg:
    kind: str
    schemas: dict[str, tuple[type, int]]
    factory: Callable[[], Body[Any, Any]]
    deterministic: bool
    author_version: str | None
    export_map: dict[str, str] | None = None
    budget: Budget | None = None
```

### Content assertions

- `uv run --locked --extra dev --python 3.12 python -c "from substrate.producer import producer as new; from substrate.topology import registration as old; raise SystemExit(old.Budget is not new.Budget or old.Cap is not new.Cap)"`
- `sh -c 'test "$(git grep -nE "^class (Budget|Cap)\(" -- src/substrate | wc -l)" -eq 2'`
- `sh -c '! git grep -n ProducerShape -- src/substrate/topology'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/producer/producer.py src/substrate/topology/registration.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/producer/producer.py src/substrate/topology/registration.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/runtime/test_budget.py tests/runtime/test_budget_wall_seconds.py tests/runtime/test_cancel_producer.py tests/runtime/test_producer_timeout_error.py tests/runtime/test_runtime_liveness.py tests/producer tests/topology tests/test_structure.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 9: the Producer no longer imports from the Topology, the layer that holds it, even for a type.
- 11: what one Producer may spend is declared by the Producer, and its module holds it.
- 12: the two classes move; none is written.

## done criteria

`Budget` and `Cap` are defined in `producer/producer.py` and nowhere else.

## notes

Eight files still import one or both from `topology.registration`: `topology/__init__.py`, `runtime/producer_supervisor.py`, `producer/embedded.py`, and in `tests/runtime/` `test_budget.py`, `test_budget_wall_seconds.py`, `test_cancel_producer.py`, `test_producer_timeout_error.py` and `test_runtime_liveness.py`. They move when the group `run` removes the module. Card 078 moves `src/substrate/__init__.py`.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
