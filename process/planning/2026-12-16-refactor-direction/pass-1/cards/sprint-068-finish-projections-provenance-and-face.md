# Sprint 068 — finish `record/projections/provenance.py` and `record/projections/__init__.py`

---
id: 068
status: pending
phase: 1
pass_kind: architecture
---

## scope

`src/substrate/record/projections/provenance.py` imports each name from its home and opens with one sentence, and `src/substrate/record/projections/__init__.py` imports the package's twenty-four public names and lists them in `__all__`. The checkable property: both files pass the form checks, and the face gives every name that code outside the package imports.

## prerequisites

- 004, 026, 065, 066, 067

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Package faces", "Errors" and "Docstrings"
- `src/substrate/record/projections/provenance.py`
- `src/substrate/record/projections/__init__.py`
- `src/substrate/record/projections/divergence.py`
- `src/substrate/record/projections/graph.py`
- `src/substrate/record/projections/narration.py`
- `src/substrate/record/projections/summary.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- no line below the imports of `provenance.py` changes
- no module of `record/` or `runtime/` outside `record/projections/` imports a projection, so the face closes no cycle, whichever of `substrate`, `substrate.bus`, `substrate.record` and `substrate.runtime` is imported first
- no module under `src/substrate` imports a name from the package `substrate.record.projections` itself, only from its modules, so the face gives no core module an import chain to a projection

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/record/projections/provenance.py`
- `src/substrate/record/projections/__init__.py`

### Edits

`src/substrate/record/projections/provenance.py`, lines 3–5, old:

```python
"""Provenance queries: `explain_producer`, `trace_ancestry`, `view_at` and `decisions_between` — the
provenance-closure surface. All deterministic and read-only, returning typed structures that cite
sequence numbers."""
```

New:

```python
"""Queries a run record: a Producer's ancestry, a View at a seq, lifecycle events in a range."""
```

`src/substrate/record/projections/provenance.py`, lines 13–16 of the file before this card, old:

```python
from ...event import Event
from ..._support.errors import ProducerNotFound, SequenceOutOfRange
from ..read_model import Explanation, Record
from ..._support.contracts import ViewShape
```

New:

```python
from ...event import Event
from ...exceptions import ProducerNotFound, SequenceOutOfRange
from ...view.definition import ViewShape
from ..read_model import Explanation, Record
```

`src/substrate/record/projections/__init__.py`, lines 3–5, the end of the file, old:

```python
"""The typed read model's views over a run record: graph projections, provenance queries,
the D-8 divergence comparators, and narration. Every function is pure, deterministic and
read-only."""
```

New:

```python
"""Read-only projections of a run record: graphs, provenance, divergence, narration, summary."""

from .divergence import (
    Divergence,
    FrameDiff,
    all_divergences,
    first_divergence,
    frame_sort_key,
)
from .graph import (
    ProducerInstance,
    ProducerNode,
    ProducerStatus,
    RouteEdge,
    RunGraph,
    TopologyGraph,
    TriggerEdge,
    run_graph,
    topology_graph,
)
from .narration import NarrationLine, NarrationSummary, narrate, narration_summary
from .provenance import decisions_between, explain_producer, trace_ancestry, view_at
from .summary import run_name, terminal_output

__all__ = [
    "Divergence",
    "FrameDiff",
    "NarrationLine",
    "NarrationSummary",
    "ProducerInstance",
    "ProducerNode",
    "ProducerStatus",
    "RouteEdge",
    "RunGraph",
    "TopologyGraph",
    "TriggerEdge",
    "all_divergences",
    "decisions_between",
    "explain_producer",
    "first_divergence",
    "frame_sort_key",
    "narrate",
    "narration_summary",
    "run_graph",
    "run_name",
    "terminal_output",
    "topology_graph",
    "trace_ancestry",
    "view_at",
]
```

### Content assertions

- `sh -c '! grep -rq "_support" --include="*.py" src/substrate/record/projections'` returns 0
- `uv run --locked --extra dev --python 3.12 python -c "import substrate.record.projections as p; assert len(p.__all__) == len(set(p.__all__)) == 24 and all(hasattr(p, n) for n in p.__all__)"` returns 0
- `sh -c '! grep -rqE --include="*.py" "from (\.+|substrate\.|\.+record\.|substrate\.record\.)projections import" src/substrate'` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/record/projections/provenance.py src/substrate/record/projections/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/record/projections/provenance.py src/substrate/record/projections/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml src/substrate/record/projections/provenance.py src/substrate/record/projections/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/record/projections/provenance.py src/substrate/record/projections/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail -k "projections/provenance.py or projections/__init__.py"` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/record/test_inspect.py tests/record/test_record_sources_agree.py tests/record/test_record_read_model.py tests/record/test_graph.py tests/record/test_narrate.py tests/test_public_api.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

Both files meet the form, and the checks return 0.

## notes

Outside the package, `substrate/__init__.py`, `cli`, `conformance`, `tools/record_tools.py` and `testing_support/assertions.py` import seventeen of the names. The other seven are the types those functions return, or the types of their fields: `Divergence`, `FrameDiff`, `ProducerInstance`, `ProducerNode`, `ProducerStatus`, `RouteEdge`, `TriggerEdge`. `Explanation`, which `explain_producer` returns, belongs to `record/read_model.py` and stands in the face of `record/` (card 076). `error_sentinel` and `load_name_map` are imported by tests only and stay at `record/projections/divergence.py`.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
