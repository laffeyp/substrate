# Sprint 218 — finish `tests/kernel/test_cancel_producer.py`

---
id: 218
status: pending
phase: 1
pass_kind: architecture
---

## scope

`tests/kernel/test_cancel_producer.py` imports its kinds from `substrate.event.kinds` and opens with one sentence saying what it tests.

## prerequisites

- The `core` card that creates `src/substrate/event/kinds.py`.

## context_files

- `tests/kernel/test_cancel_producer.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- `tests/kernel/test_cancel_producer.py`

### Invariants

- No test or assertion changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/kernel/test_cancel_producer.py`

### Edits

Lines 3–20, old:

```python
"""Sprint 217c — Runtime.cancel_producer(instance) with the v0.3 provenance annotation.

Nine tests covering the primitive contract:

  1. Cancel a running producer by instance → ProducerRef returned; ProducerCancelled
     lands with cause="external", caller="test".
  2. Cross-thread cancel via loop.call_soon_threadsafe → same envelope shape.
  3. Cancel on an unknown instance → None; no envelope.
  4. Cancel on an already-done instance → None; no envelope.
  5. Cancel a wait_for-wrapped producer (wall budget) → CancelledError propagates cleanly;
     ProducerCancelled carries cause="external", NOT error="budget_exceeded".
  6. Policy path (`_cancel_others`) writes cause="policy", caller=<policy name>.
  7. Topology WITH a park-on-interrupt ProducerCancelled subscriber → Park fires,
     pause_await_input pauses.
  8. Topology WITHOUT any ProducerCancelled subscriber → run ends cleanly at
     quiescence; RunFinalised lands.
  9. Cancel called before Runtime.run/.resume → RuntimeError.
"""
```

New:

```python
"""Tests `Runtime.cancel_producer` and the cause and caller it records on ProducerCancelled."""
```

Line 38, old:

```python
from substrate._support.kinds import PRODUCER_CANCELLED, RUN_FINALISED
```

New:

```python
from substrate.event.kinds import PRODUCER_CANCELLED, RUN_FINALISED
```

### Content assertions

- `grep -qxF '"""Tests `Runtime.cancel_producer` and the cause and caller it records on ProducerCancelled."""' tests/kernel/test_cancel_producer.py` returns 0
- `sh -c '! grep -q "_support" tests/kernel/test_cancel_producer.py'` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/kernel/test_cancel_producer.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/kernel/test_cancel_producer.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml tests/kernel/test_cancel_producer.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/kernel/test_cancel_producer.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

The file names no `_support` module, opens with its sentence, and its tests pass.

## notes

The arrows in the old docstring are the character U+2192.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
