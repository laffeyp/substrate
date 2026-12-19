---
id: 155
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 155 — the builder and the Join read the new paths

## scope

`topology/builder.py` and `topology/join.py` import each part from the module that defines it. The builder's docstring says the class is deprecated.

## prerequisites

- 061, 064, 073, 131 (create the modules the two now name)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/PLAN-2026-12-16-refactor-direction-r4.md`, "Comment 31, the form of a topology"
- `src/substrate/topology/builder.py`
- `src/substrate/topology/join.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Neither module gains or loses a name.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/topology/builder.py`
- `src/substrate/topology/join.py`

### Edits

**`src/substrate/topology/builder.py`**, lines 3–15. Old:

```python
"""Incremental authoring for a typed topology declaration."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Self

from ..producer.definition import Producer
from ..route import Route
from ..termination.policy import TerminationPolicy
from ..trigger import Trigger
from ..view.definition import View
from .definition import Initial, Topology
```

New:

```python
"""TopologyBuilder, the deprecated way to declare a Topology one part at a time."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Self

from ..producer.producer import Producer
from ..route import Route
from ..termination.policy import TerminationPolicy
from ..trigger import Trigger
from ..view.view import View
from .topology import Initial, Topology
```

**`src/substrate/topology/join.py`**, line 14. Old:

```python
from ..view.definition import View
```

New:

```python
from ..view.view import View
```

### Content assertions

- `sh -c '! git grep -nE "\.definition import" -- src/substrate/topology/builder.py src/substrate/topology/join.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/topology/builder.py src/substrate/topology/join.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/topology/builder.py src/substrate/topology/join.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/topology tests/test_structure.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 8: the docstring says what the module holds.
- 11: each importer names the module that has the definition.

## done criteria

`topology/builder.py` and `topology/join.py` name no `definition` module.

## notes

`Join` is in the Topology's package already, which is what the plan's row asks; see the settlements in `DECK-run.md`. The plan replaces the builder with a named class that extends `Topology`.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
