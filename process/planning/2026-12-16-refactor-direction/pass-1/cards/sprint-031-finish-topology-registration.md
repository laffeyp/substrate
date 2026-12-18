# Sprint 031 — finish `topology/registration.py`: `RegistrationError` moves to `exceptions.py`

---
id: 031
status: pending
phase: 1
pass_kind: architecture
---

## scope

Move `RegistrationError` from `src/substrate/topology/registration.py` to `src/substrate/exceptions.py`, take the module's other imports from their homes, and give it its one-sentence docstring. `topology/registration.py` re-exports `RegistrationError`. The checkable property: the class is defined once, in `exceptions.py`, and `topology/registration.py` imports nothing from `_support`.

## prerequisites

- 007, 025, 028, 029

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Errors" and "Docstrings"
- `src/substrate/exceptions.py`
- `src/substrate/topology/registration.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- `from substrate.topology.registration import RegistrationError` keeps working
- `producer.definition`, `trigger.context` and `view.definition` import `topology` at most under `TYPE_CHECKING`; no cycle

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/exceptions.py`
- `src/substrate/topology/registration.py`

### Edits

`src/substrate/exceptions.py`, the last four lines as card 007 leaves them, old:

```python
class NonCanonicalValueError(SubstrateError, ValueError):
    def __init__(self, message: str, at_path: str) -> None:
        super().__init__(f"{message} (at {at_path})")
        self.at_path = at_path
```

New:

```python
class NonCanonicalValueError(SubstrateError, ValueError):
    def __init__(self, message: str, at_path: str) -> None:
        super().__init__(f"{message} (at {at_path})")
        self.at_path = at_path


class RegistrationError(SubstrateError):
    pass
```

`src/substrate/topology/registration.py`, lines 3–37, old:

```python
"""The registration set (design §4.1).

A topology is a `declaration.Topology` value. `Topology.to_registration()` lowers it to the
`Registration` defined here (the producer kinds, views, triggers, routes, initials, termination
and baseline), which the runtime reads to drive the run. The kernel sits below `declaration`, so
it names the one method it calls as the `Registrable` Protocol; a `Topology` satisfies it.

NOTE: this is a design with too much indirection. The idea of the Topology as expressed in code here
is still confused. In the cleanest implementation of this, there would be no registration layer the
Topology would contain ALL of named theoretical parts, including the Bus (now ownded by runtime for
some rease), Then the runtime would just runtime.run(topology(bus, views, producers, triggers,
predicates, events, routes, ... etc)), removing all the uncessary abstraction we have here.

"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any, Protocol

from msgspec import Struct

from .._support.errors import SubstrateError
from .._support.contracts import ProducerShape, TriggerContext, ViewShape
from ..event import Subscription
from ..termination.policy import TerminationPolicy
from ..trigger import Cooldown, FiringPolicy


class RegistrationError(SubstrateError):
    pass


class Cap(Struct, frozen=True):
```

New:

```python
"""The Registration a Topology lowers to, and the Budget and Cap a Producer declares."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any, Protocol

from msgspec import Struct

from ..event import Subscription
from ..exceptions import RegistrationError as RegistrationError
from ..producer.definition import ProducerShape
from ..termination.policy import TerminationPolicy
from ..trigger import Cooldown, FiringPolicy
from ..trigger.context import TriggerContext
from ..view.definition import ViewShape


class Cap(Struct, frozen=True):
```

`src/substrate/topology/registration.py`, lines 80–84 of the file before this card, old:

```python
    input: Any


@dataclass
class Registration:
```

New:

```python
    input: Any


# NOTE: this is a design with too much indirection. The idea of the Topology as expressed in code
# here is still confused. In the cleanest implementation of this, there would be no registration
# layer the Topology would contain ALL of named theoretical parts, including the Bus (now ownded by
# runtime for some rease), Then the runtime would just runtime.run(topology(bus, views, producers,
# triggers, predicates, events, routes, ... etc)), removing all the uncessary abstraction we have
# here.
@dataclass
class Registration:
```

### Content assertions

- `grep -q "^class RegistrationError(SubstrateError):" src/substrate/exceptions.py` returns 0
- `sh -c '! grep -qE "_support|^class RegistrationError" src/substrate/topology/registration.py'` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/exceptions.py src/substrate/topology/registration.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/exceptions.py src/substrate/topology/registration.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml src/substrate/exceptions.py src/substrate/topology/registration.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/exceptions.py src/substrate/topology/registration.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail -k "[exceptions.py] or topology/registration.py"` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/kernel/test_budget.py tests/kernel/test_to_registration.py tests/kernel/test_error_hierarchy.py tests/kernel/test_external_event.py tests/kernel/test_typed_topology.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

Both files meet the form, `RegistrationError` has one definition, and the checks return 0.

## notes

The Architect's NOTE sat in the module docstring, which now holds one sentence. It moves, word for word, to a `# NOTE:` comment above the class it is about. `exceptions.py` is finished here.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
