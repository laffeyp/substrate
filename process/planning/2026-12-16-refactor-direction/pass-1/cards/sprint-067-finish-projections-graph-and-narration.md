# Sprint 067 — finish `record/projections/graph.py` and `record/projections/narration.py`

---
id: 067
status: pending
phase: 1
pass_kind: architecture
---

## scope

`src/substrate/record/projections/graph.py` and `src/substrate/record/projections/narration.py` import each name from its home and open with one sentence. The checkable property: neither file names `_support`, and both pass the form checks.

## prerequisites

- 012, 013, 014, 020

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Placement of the rest of `_support/`" and "Docstrings"
- `src/substrate/record/projections/graph.py`
- `src/substrate/record/projections/narration.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- no line below the imports changes
- no module these two import reaches `record/projections/`; no cycle

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/record/projections/graph.py`
- `src/substrate/record/projections/narration.py`

### Edits

`src/substrate/record/projections/graph.py`, lines 3–5, old:

```python
"""Graph projections: `topology_graph(record)` reads the static Producer-kind structure from the
RunStarted manifest; `run_graph(record)` reconstructs the dynamic run-as-graph — every Producer
instance as a node, its spawn link, its lifecycle span, and the events it emitted."""
```

New:

```python
"""Projects a run record onto two graphs: its topology's parts and its Producer instances."""
```

`src/substrate/record/projections/graph.py`, lines 16–31 of the file before this card, old:

```python
from ..._support.kinds import (
    PRODUCER_CANCELLED,
    PRODUCER_COMPLETED,
    PRODUCER_FAILED,
    PRODUCER_STARTED,
    RUN_FINALISED,
    RUN_STARTED,
    TERMINATION_MATCHED,
    TRIGGER_FIRED,
    RunFailureReason,
    RunStatus,
)
from ...event import ProducerRef
from ...runtime.lifecycle_events import TriggerFired
from ..read_model import Record
from ...termination.policy import Decision
```

New:

```python
from ...event import ProducerRef
from ...event.kinds import (
    PRODUCER_CANCELLED,
    PRODUCER_COMPLETED,
    PRODUCER_FAILED,
    PRODUCER_STARTED,
    RUN_FINALISED,
    RUN_STARTED,
    TERMINATION_MATCHED,
    TRIGGER_FIRED,
)
from ...runtime.lifecycle_events import RunFailureReason, TriggerFired
from ...runtime.run_result import RunStatus
from ...termination.policy import Decision
from ..read_model import Record
```

`src/substrate/record/projections/narration.py`, lines 3–5, old:

```python
"""Narration: `narrate` and `narration_summary` render a run's causal beats as prose — one line per
substrate.* beat plus every application event. Suppresses lifecycle bracketing by default
(`lifecycle=True` recovers every frame)."""
```

New:

```python
"""Renders a run record as lines of prose, one for each event told, and as a summary of counts."""
```

`src/substrate/record/projections/narration.py`, lines 15–16 of the file before this card, old:

```python
from ..._support.limits import INITIAL_TRIGGER_ID
from ..._support.kinds import (
```

New:

```python
from ...event import Event, ProducerRef
from ...event.kinds import (
```

`src/substrate/record/projections/narration.py`, lines 30–31 of the file before this card, old:

```python
from ...runtime.lifecycle_events import (
    InjectionApplied,
```

New:

```python
from ...runtime.lifecycle_events import (
    INITIAL_TRIGGER_ID,
    InjectionApplied,
```

`src/substrate/record/projections/narration.py`, lines 42–46 of the file before this card, old:

```python
    TriggerFired,
)
from ...event import Event, ProducerRef
from ..read_model import Record
from ...termination.policy import Decision
```

New:

```python
    TriggerFired,
)
from ...termination.policy import Decision
from ..read_model import Record
```

### Content assertions

- `sh -c '! grep -q "_support" src/substrate/record/projections/graph.py src/substrate/record/projections/narration.py'` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/record/projections/graph.py src/substrate/record/projections/narration.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/record/projections/graph.py src/substrate/record/projections/narration.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml src/substrate/record/projections/graph.py src/substrate/record/projections/narration.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/record/projections/graph.py src/substrate/record/projections/narration.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail -k "projections/graph.py or projections/narration.py"` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/record/test_graph.py tests/record/test_narrate.py tests/record/test_runs_on_a_record.py tests/record/test_topology_manifest.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

Both modules meet the form, and the checks return 0.

## notes

none

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
