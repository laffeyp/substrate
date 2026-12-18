# Sprint 157 — `spec_references/pipeline.py` meets the form

---
id: 157
status: pending
phase: 1
pass_kind: architecture
---

## scope

In `src/substrate/examples/spec_references/pipeline.py`, replace the docstring with one plain sentence and import `PRODUCER_EMITTED_INVALID`, `ViewName` and `kebab` from the modules that define them. The property to check: the module does not name `substrate._support`.

## prerequisites

- 001 (defines `kebab` in `src/substrate/utils.py`)
- 012 (defines `PRODUCER_EMITTED_INVALID` in `src/substrate/event/kinds.py`)
- 028 (defines `ViewName` in `src/substrate/view/definition.py`)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, section "Imports of `_support` outside the library"
- `src/substrate/examples/spec_references/pipeline.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- Only the docstring and import lines change.
- `from substrate.event import Subscription` and `from substrate.event import Event` stay: the `event` package re-exports both.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/examples/spec_references/pipeline.py`, lines 3–37. Old:

```python
"""R-2 — Pipeline with structured error cascade + halt-with-resume (product §8; §0.1), as a frozen
typed ``Topology`` declaration.

This is the integrated error-handling demonstration, run on a PERSISTENT bus so the halt-with-resume
crosses a process boundary. It exercises, on its OWN run record, every mechanism it names:

  1. ProducerEmittedInvalidEvent — the transform stage, on its FIRST attempt at the seeded fault
     row, emits an UNDECLARED event kind. The bus boundary rejects it: no fabricated Transformed
     reaches the log, a substrate.ProducerEmittedInvalidEvent is sequenced instead.
  2. Retry enriched via a Route — a Route subscribed to ProducerEmittedInvalidEvent stages the
     failure reason into a Slot; the retry Trigger's input reads that staged reason and re-fires the
     transform with attempt=2, which succeeds.
  3. RetryExhausted escalation — a per-row invalid-count View bounds retries. Past the cap, the
     retry Trigger stops and an escalation Trigger fires an escalator Producer that emits a
     RetryExhausted application event.
  4. input raise -> InputBuildFailed — a deliberately malformed row makes a guarded input mapping
     raise; the kernel records substrate.InputBuildFailed (no Producer starts) rather than crashing.
  5. pause_await_input -> resume — RetryExhausted trips a pause_await_input TerminationPolicy: the
     run PAUSES awaiting a human decision. A resume injects an OperatorOverride event that fires a
     recovery Producer and the run finalises. Because the bus is persistent, the pause survives a
     process restart.

Converted from the builder-function form at stage 5 of the substrate refactor. The events equal the
pre-conversion builder's under the Golden Master comparator with a derived-name map (only derived
names and ``fingerprint.qualname`` differ). No part is named by an author string: the Producers
derive their kinds from their bodies (``parse``, ``transform``, ``escalate``, ``recover``), the View
from its type (``invalid-by-row``), the Slot from its type (``failure-reason``), and the Triggers
and the Route as ``<what-it-starts-or-stages>-on-<event>``. The retry and escalate Triggers
subscribe to the reserved lifecycle kind ``substrate.ProducerEmittedInvalidEvent`` by naming its
``lifecycle.ProducerEmittedInvalidEvent`` Struct (declared ``external``), which the declaration
layer resolves through the Struct's ``wire_kind``.

CI mode uses deterministic stand-ins so the whole cascade is reproducible; the walkthrough swaps a
real local LLM into the transform stage.
"""
```

New:

```python
"""Reference topology for a pipeline whose invalid emissions retry, escalate, pause and resume."""
```

- The same file, lines 46–59 as they stand before the edit above. Old:

```python
from substrate._support.kinds import PRODUCER_EMITTED_INVALID
from substrate.event import Subscription
from substrate.trigger import PerEvent
from substrate.termination.recipes import any_of, pause_await_input
from substrate.termination.policy import quiescence
from substrate.models.model_call import Responder, ModelRequest
from substrate._support.names import ViewName, kebab
from substrate.producer.definition import Producer
from substrate.route import Route, Slot
from substrate.topology.definition import Initial, Topology
from substrate.trigger import Trigger
from substrate.view.definition import View
from substrate.runtime.lifecycle_events import ProducerEmittedInvalidEvent
from substrate.event import Event
```

New:

```python
from substrate.event.kinds import PRODUCER_EMITTED_INVALID
from substrate.event import Subscription
from substrate.trigger import PerEvent
from substrate.termination.recipes import any_of, pause_await_input
from substrate.termination.policy import quiescence
from substrate.models.model_call import Responder, ModelRequest
from substrate.producer.definition import Producer
from substrate.route import Route, Slot
from substrate.topology.definition import Initial, Topology
from substrate.trigger import Trigger
from substrate.utils import kebab
from substrate.view.definition import View, ViewName
from substrate.runtime.lifecycle_events import ProducerEmittedInvalidEvent
from substrate.event import Event
```

### Content assertions

- `sh -c "! grep -q '_support' src/substrate/examples/spec_references/pipeline.py"`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/examples/spec_references/pipeline.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/examples/spec_references/pipeline.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml src/substrate/examples/spec_references/pipeline.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/examples/spec_references/pipeline.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail -k "spec_references/pipeline.py"` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/examples/spec_references/test_reference_topologies.py` returns 0

## done criteria

The module opens with one plain sentence and imports the three names from their homes.

## notes

None.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] `Emits` invents no tag.
- [x] The artifact contract is gradable.
- [x] No observation contract needed: behavior-preserving.
- [x] At most two files, one concept.
