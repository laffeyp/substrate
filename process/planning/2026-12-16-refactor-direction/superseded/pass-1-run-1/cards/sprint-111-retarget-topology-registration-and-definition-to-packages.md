# Sprint 111 — `topology/registration.py` and `topology/definition.py` import the parts by package path

```yaml
---
id: 111
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `93d58d4c` as sprints 021, 040, 041, 046 and 051–053 leave it.

## scope

Change the imports in `src/substrate/topology/registration.py` (three lines) and `src/substrate/topology/definition.py` (four lines) that name `.definition` or `.context` modules of the Producer, Trigger and View packages, so each names the package. The property to check: neither file names `producer.definition`, `trigger.context` or `view.definition`.

## prerequisites

- 021 (the import lines of both files are as that card leaves them)
- 046 (`View`, `ViewShape` in `substrate.view`), 051 (`Producer`, `Body`, `ProducerShape`, `EmbeddedShape` in `substrate.producer`), 052 (`Ctx`, `TriggerContext` in `substrate.trigger`), 053

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/topology/registration.py`
- `src/substrate/topology/definition.py`

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the seven import lines below change. NOTE 2 (inside the docstring of `registration.py`), NOTE 4 (above `class Fragment`) and NOTE 3 (above `class Topology`) stay word for word where they are.
- The path `substrate.topology.definition`, which substrate-ui imports, does not change.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/topology/registration.py`
- `src/substrate/topology/definition.py`

### Steps

1. In `src/substrate/topology/registration.py`, change three consecutive lines.

   Old:

```python
from ..producer.definition import ProducerShape
from ..trigger.context import TriggerContext
from ..view.definition import ViewShape
```

   New:

```python
from ..producer import ProducerShape
from ..trigger import TriggerContext
from ..view import ViewShape
```

   The line `from ..trigger import Cooldown, FiringPolicy`, three lines below, stays as it is.
2. In `src/substrate/topology/definition.py`, change four lines.

   Old, the first import after `from typing import Any`:

```python
from ..producer.definition import EmbeddedShape
```

   New:

```python
from ..producer import EmbeddedShape
```

   Old:

```python
from ..producer.definition import Body as _Body, Producer as _Producer
from ..route import Route as _Route
from ..trigger.context import Ctx as _Ctx
```

   New:

```python
from ..producer import Body as _Body, Producer as _Producer
from ..route import Route as _Route
from ..trigger import Ctx as _Ctx
```

   Old, the last import of the file:

```python
from ..view.definition import View as _View
```

   New:

```python
from ..view import View as _View
```

### Content assertions

- `sh -c "! grep -qE '(producer|trigger|view|predicate)\.(definition|context|standard)' src/substrate/topology/registration.py src/substrate/topology/definition.py"` returns 0.
- `grep -c '^from ..trigger import' src/substrate/topology/registration.py` prints `2`.
- `grep -c '^from ..producer import' src/substrate/topology/definition.py` prints `2`.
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

Both files import Producer, the Trigger's context and View from their packages, and every command above returns 0.

## notes

- `registration.py` then has two imports from `..trigger`: `TriggerContext`, and `Cooldown, FiringPolicy`. They are left as two statements so that each change is one line.
- `substrate.producer` imports `substrate.topology.registration` only under `TYPE_CHECKING` (`Budget`), so `registration.py` importing `substrate.producer` at module level makes no cycle at run time.
- `ProducerShape`, `EmbeddedShape`, `TriggerContext` and `ViewShape` are not in their packages' `__all__`; each is defined in the package file it is imported from, so the imports resolve at run time and under `mypy --strict`.
- `tests/kernel/test_errors_name_the_value.py:95` scans `topology/definition.py` by path; the path does not change.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
