# Sprint 044 — finish `topology/__init__.py`

---
id: 044
status: pending
phase: 1
pass_kind: architecture
---

## scope

`src/substrate/topology/__init__.py` opens with one sentence and names every name of the package that code outside it imports: `Join` and the registration types join the four it exports today. The checkable property: the face states the thirteen names and passes the form checks.

## prerequisites

- 032, 043

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Package faces"
- `src/substrate/topology/__init__.py`
- `src/substrate/topology/join.py`
- `src/substrate/topology/registration.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- `topology/join.py` imports `trigger.context` and `view.definition` at run time, and neither reaches `topology`; no cycle
- no module under `src/substrate` imports the package `substrate.topology` itself, only its modules, so `Join` in the face gives no core module an import chain to `topology.join`

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/topology/__init__.py`

### Edits

Lines 2–7, old:

```python
# Copyright (C) 2026 Peter Laffey

from .builder import TopologyBuilder
from .definition import Fragment, Initial, Topology

__all__ = ["Topology", "Fragment", "Initial", "TopologyBuilder"]
```

New:

```python
# Copyright (C) 2026 Peter Laffey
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

### Content assertions

- `uv run --locked --extra dev --python 3.12 python -c "import substrate.topology as t; assert len(t.__all__) == 13 and all(hasattr(t, n) for n in t.__all__)"` returns 0
- `sh -c '! grep -rqE --include="*.py" "from (\.\.?|substrate\.)topology import" src/substrate'` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/topology/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/topology/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml src/substrate/topology/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/topology/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail -k "topology/__init__.py"` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/topology/test_builder_equivalence.py tests/library/test_joins.py tests/kernel/test_to_registration.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

The face meets the form, and the checks return 0.

## notes

Outside `topology/`, `bus`, `runtime`, `cli`, `producer.embedded`, the examples and the topologies import `Budget`, `Cap`, `InitialReg`, `Registrable`, `Registration`, `TriggerReg` and `Join` by module path. `ProducerKindReg` and `RouteReg` are the types `Registration`'s fields hold. `RegistrationError` is the library's, in the top `exceptions.py`.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
