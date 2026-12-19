---
id: 156
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 156 — the Registration says it is deprecated, and the face of `topology/` names the run

## scope

`topology/registration.py` loses `Registrable`, which nothing reads, and its docstring says that no run reads the rest. `topology/__init__.py` takes its names from the modules that define them, drops `Registrable`, and gains `RunOptions`, `RunResult` and `current_record_root`.

## prerequisites

- 069 (changes `topology/registration.py`)
- 135, 136 (remove the readers of `Registrable`)
- 146, 148 (create `topology/run_result.py` and use `RunOptions`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/PLAN-2026-12-16-refactor-direction-r4.md`, pass 3, the row of `Registration`
- `src/substrate/topology/registration.py`
- `src/substrate/topology/__init__.py`
- `src/substrate/topology/runtime.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `Topology.to_registration()` gives the same `Registration`.
- The face loses no name but `Registrable`.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/topology/registration.py`
- `src/substrate/topology/__init__.py`

### Edits

**`src/substrate/topology/registration.py`**, lines 3–18, as card 069 leaves the file. Old:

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
```

New:

```python
"""The Registration, a deprecated second form of the Topology that no run reads."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any

from ..event import Subscription
from ..exceptions import RegistrationError as RegistrationError
from ..producer.producer import Body, Budget as Budget, Cap as Cap
from ..termination.policy import TerminationPolicy
from ..trigger import Cooldown, Ctx, FiringPolicy
from ..view.view import ViewShape
```

**`src/substrate/topology/registration.py`**, the comment over `Registration`. Old:

```python
# NOTE: this is a design with too much indirection. The idea of the Topology as expressed in code
# here is still confused. In the cleanest implementation of this, there would be no registration
# layer the Topology would contain ALL of named theoretical parts, including the Bus (now ownded by
# runtime for some rease), Then the runtime would just runtime.run(topology(bus, views, producers,
# triggers, predicates, events, routes, ... etc)), removing all the uncessary abstraction we have
# here.
@dataclass
class Registration:
```

New:

```python
@dataclass
class Registration:
```

**`src/substrate/topology/registration.py`**, the end of the file. Old:

```python
    external_kinds: frozenset[str] = frozenset()


class Registrable(Protocol):
    def to_registration(self) -> Registration: ...

    def describe(self, registration: Registration) -> TopologyManifest: ...
```

New:

```python
    external_kinds: frozenset[str] = frozenset()
```

**`src/substrate/topology/__init__.py`**, lines 3–33, the rest of the file. Old:

```python
"""Topology, the arrangement of the parts, and what it is declared, built and registered with."""

from .builder import TopologyBuilder
from .definition import Fragment, Initial, Topology
from .join import Join
from .registration import (
    Budget,
    Cap,
    InitialReg,
    ProducerKindReg,
    Registrable,
    Registration,
    RouteReg,
    TriggerReg,
)

__all__ = [
    "Topology",
    "Fragment",
    "Initial",
    "TopologyBuilder",
    "Join",
    "Budget",
    "Cap",
    "InitialReg",
    "ProducerKindReg",
    "Registrable",
    "Registration",
    "RouteReg",
    "TriggerReg",
]
```

New:

```python
"""Topology, the arrangement of the parts, with its run, its Join and its deprecated forms."""

from ..producer.producer import Budget, Cap
from .builder import TopologyBuilder
from .join import Join
from .registration import InitialReg, ProducerKindReg, Registration, RouteReg, TriggerReg
from .run_result import RunResult, current_record_root
from .runtime import RunOptions
from .topology import Fragment, Initial, Topology

__all__ = [
    "Topology",
    "Initial",
    "Join",
    "RunOptions",
    "RunResult",
    "current_record_root",
    "Budget",
    "Cap",
    "Fragment",
    "InitialReg",
    "ProducerKindReg",
    "Registration",
    "RouteReg",
    "TopologyBuilder",
    "TriggerReg",
]
```

### Content assertions

- `sh -c '! git grep -nw "Registrable" -- src research scripts'`
- `sh -c '! git grep -nE "(Registration[^E]|ProducerKindReg|TriggerReg|RouteReg|InitialReg)" -- src/substrate/bus src/substrate/trigger src/substrate/termination src/substrate/producer src/substrate/runtime src/substrate/topology/runtime.py src/substrate/topology/run_start.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/topology/registration.py src/substrate/topology/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/topology/registration.py src/substrate/topology/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/topology tests/runtime tests/cli tests/test_structure.py tests/test_public_api.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 5: the face names the package's public forms from the modules that define them.
- 11: a type nobody reads is deleted.

## done criteria

Only `to_registration()`, its callers and the faces name a `Registration`.

## notes

The `NOTE` is comment 2. The Bus and the run read the Topology's parts, which is its answer. The class, `to_registration()`, `describe(registration)` and the module go after the group `callers` has moved the readers, which `DECK-run.md` lists; the second assertion shows that none is in the core.

`tests/cli/test_command_line.py:372` has the word `Registrable` in text it writes to a file, as a name for a kind of object; it imports nothing of that name.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
