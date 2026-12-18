# Sprint 071 — finish `runtime/trigger_firing.py` and `runtime/subscription_index.py`

---
id: 071
status: pending
phase: 1
pass_kind: architecture
---

## scope

`src/substrate/runtime/trigger_firing.py` imports each name from its home, and it and `src/substrate/runtime/subscription_index.py` open with one sentence. The checkable property: neither file names `_support`, and both pass the form checks.

## prerequisites

- 002, 012, 029, 030

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Placement of the rest of `_support/`" and "Docstrings"
- `src/substrate/runtime/trigger_firing.py`
- `src/substrate/runtime/subscription_index.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- no line below the imports changes, so the same Triggers fire in the same order
- `trigger/` imports nothing from `runtime/`; no cycle

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/runtime/trigger_firing.py`
- `src/substrate/runtime/subscription_index.py`

### Edits

`src/substrate/runtime/trigger_firing.py`, line 3, old:

```python
"""Firing: append-cycle step 5, evaluating Predicates and firing Triggers (technical §6.2, §10)."""
```

New:

```python
"""Firing: evaluates the matching Triggers' Predicates and schedules the Producers they start."""
```

`src/substrate/runtime/trigger_firing.py`, lines 13–19, old:

```python
from .._support.kinds import INPUT_BUILD_FAILED, PREDICATE_QUARANTINED, TRIGGER_FIRED
from ..event import Event
from .._support.errors import describe_error
from .producer_input import producer_input
from .._support.contracts import TriggerContext
from .subscription_index import SubscriptionIndex
from ..trigger import Logical
```

New:

```python
from ..event import Event
from ..event.kinds import INPUT_BUILD_FAILED, PREDICATE_QUARANTINED, TRIGGER_FIRED
from ..trigger import Logical
from ..trigger.context import TriggerContext
from ..utils import describe_error
from .producer_input import producer_input
from .subscription_index import SubscriptionIndex
```

`src/substrate/runtime/subscription_index.py`, line 3, old:

```python
"""The subscription dispatch index (technical §6.5): which subscribers an event matches."""
```

New:

```python
"""The subscription index: which subscribers an event reaches, by kind and by Producer."""
```

### Content assertions

- `sh -c '! grep -q "_support" src/substrate/runtime/trigger_firing.py src/substrate/runtime/subscription_index.py'` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/runtime/trigger_firing.py src/substrate/runtime/subscription_index.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/runtime/trigger_firing.py src/substrate/runtime/subscription_index.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml src/substrate/runtime/trigger_firing.py src/substrate/runtime/subscription_index.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/runtime/trigger_firing.py src/substrate/runtime/subscription_index.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail -k "runtime/trigger_firing.py or runtime/subscription_index.py"` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/kernel/test_subscription_index.py tests/kernel/test_runtime.py tests/kernel/test_failure_frames.py tests/kernel/test_robustness_storage_and_cooldown.py tests/kernel/test_typed_topology.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

Both modules meet the form, and the checks return 0.

## notes

The `# NOTE:` comments above `class Firing` and `class SubscriptionIndex` stay: the plan gives both to pass 3 (comments 5 and 8).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
