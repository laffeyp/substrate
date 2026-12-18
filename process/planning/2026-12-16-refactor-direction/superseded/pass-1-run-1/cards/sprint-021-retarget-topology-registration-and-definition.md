# Sprint 021 — `topology/registration.py` and `topology/definition.py` leave `_support`

```yaml
---
id: 021
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `2f3fb7fc` as sprints 001, 002, 004, 007, 008, 009 and 010 leave it.

## scope

Change the imports in `src/substrate/topology/registration.py` (one line) and `src/substrate/topology/definition.py` (six lines) that name `substrate._support`, or that take `RegistrationError` from `registration`, so each names the module that now defines the thing. The property to check: neither file contains `_support`.

## prerequisites

- 001 (`describe_error` in `substrate.exceptions`), 002 (`is_reserved` in `substrate.event`), 004 (`substrate.names`)
- 007, 008, 009 (the shapes are defined beside Producer, View and the Trigger's context)
- 010 (`substrate.topology.exceptions`)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/topology/registration.py`
- `src/substrate/topology/definition.py` (268 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the import lines below change. NOTE 2 (inside the docstring of `registration.py`), NOTE 4 (above `class Fragment`) and NOTE 3 (above `class Topology`) stay word for word where they are.
- The `# noqa: F401  (re-export stability)` comment stays on the `always` import.
- `registration.py` keeps the line `from .exceptions import RegistrationError as RegistrationError`.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/topology/registration.py`
- `src/substrate/topology/definition.py`

### Steps

1. In `src/substrate/topology/registration.py`:

   Old:

```python
from .._support.contracts import ProducerShape, TriggerContext, ViewShape
```

   New:

```python
from ..producer.definition import ProducerShape
from ..trigger.context import TriggerContext
from ..view.definition import ViewShape
```

2. In `src/substrate/topology/definition.py`, replace lines 13–21.

   Old:

```python
from .._support.contracts import EmbeddedShape
from .registration import (
    InitialReg,
    ProducerKindReg,
    Registration,
    RegistrationError,
    RouteReg,
    TriggerReg,
)
```

   New:

```python
from ..producer.definition import EmbeddedShape
from .exceptions import RegistrationError
from .registration import (
    InitialReg,
    ProducerKindReg,
    Registration,
    RouteReg,
    TriggerReg,
)
```

3. In the same file, change four of the five lines at 29–33 (the `Subscription` line between them stays).

   Old:

```python
from .._support.kinds import is_reserved as _is_reserved
from .._support.names import _wire_kind
from .._support.errors import describe_error as _describe_error
from ..event import Subscription as _Subscription
from .._support.names import always as _always_pred  # noqa: F401  (re-export stability)
```

   New:

```python
from ..event import is_reserved as _is_reserved
from ..names import _wire_kind
from ..exceptions import describe_error as _describe_error
from ..event import Subscription as _Subscription
from ..names import always as _always_pred  # noqa: F401  (re-export stability)
```

4. `uv run --locked --extra dev --python 3.12 ruff format src/substrate/topology/registration.py src/substrate/topology/definition.py`.

### Content assertions

- `sh -c "! grep -q '_support' src/substrate/topology/registration.py src/substrate/topology/definition.py"` returns 0.
- `grep -c '^from .exceptions import RegistrationError$' src/substrate/topology/definition.py` prints `1`.
- `grep -c '^from ..producer.definition import EmbeddedShape$' src/substrate/topology/definition.py` prints `1`.
- `grep -c '^# NOTE:' src/substrate/topology/definition.py` prints `2`.
- `grep -c '^NOTE: this is a design with too much indirection' src/substrate/topology/registration.py` prints `1`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/topology/registration.py src/substrate/topology/definition.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/topology/registration.py src/substrate/topology/definition.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/topology/registration.py src/substrate/topology/definition.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_to_registration.py tests/kernel/test_typed_topology.py tests/kernel/test_declaration_state_shared.py tests/kernel/test_errors_name_the_value.py tests/topology/test_builder_equivalence.py tests/library/test_composition.py -q`

## observation contract

- No record changes by design. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Neither file names `_support`, `definition.py` takes `RegistrationError` from `topology/exceptions.py`, and every command above returns 0.

## notes

- `producer/definition.py` imports `topology.registration` only under `TYPE_CHECKING` (its line `from ..topology.registration import Budget`), so `registration.py` importing `producer.definition` at module level makes no import cycle at run time. import-linter counts both edges; both modules are in the bottom layer, whose members may import each other.
- `tests/kernel/test_errors_name_the_value.py:95` scans `topology/definition.py` by path; the path does not change.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
