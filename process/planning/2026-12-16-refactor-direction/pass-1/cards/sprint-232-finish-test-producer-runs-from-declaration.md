# Sprint 232 — finish `tests/kernel/test_producer_runs_from_declaration.py`

---
id: 232
status: pending
phase: 1
pass_kind: architecture
---

## scope

`tests/kernel/test_producer_runs_from_declaration.py` imports `ProducerFactory` from `substrate.producer.definition` and opens with one sentence saying what it tests.

## prerequisites

- The `core` card that defines `ProducerFactory` in `src/substrate/producer/definition.py`.

## context_files

- `tests/kernel/test_producer_runs_from_declaration.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- `tests/kernel/test_producer_runs_from_declaration.py`

### Invariants

- No test or assertion changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/kernel/test_producer_runs_from_declaration.py`

### Edits

Lines 3–9, old:

```python
"""Authoring-API surface: Responder on substrate.api, the public ProducerFactory alias, and a
`Producer(body)` declaration running with the manifest naming the real producer body.

The tests pin: a declared Producer RUNS and emits its events, the RunStarted manifest names the
actual producer body (not an opaque wrapper), and the promoted types are reachable on the public
surface and behave structurally.
"""
```

New:

```python
"""Tests that a declared Producer runs and that the run manifest names its own body."""
```

Lines 15–20, old:

```python
from substrate.record.record_reader import read_record
from substrate._support.contracts import ProducerFactory
from substrate.runtime.execution import Runtime
from substrate.termination.policy import quiescence
from substrate.topology.definition import Initial, Topology
from substrate.producer.definition import Producer
```

New:

```python
from substrate.record.record_reader import read_record
from substrate.runtime.execution import Runtime
from substrate.termination.policy import quiescence
from substrate.topology.definition import Initial, Topology
from substrate.producer.definition import Producer, ProducerFactory
```

### Content assertions

- `grep -qxF '"""Tests that a declared Producer runs and that the run manifest names its own body."""' tests/kernel/test_producer_runs_from_declaration.py` returns 0
- `sh -c '! grep -q "substrate\._support" tests/kernel/test_producer_runs_from_declaration.py'` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/kernel/test_producer_runs_from_declaration.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/kernel/test_producer_runs_from_declaration.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml tests/kernel/test_producer_runs_from_declaration.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/kernel/test_producer_runs_from_declaration.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

The file names no `substrate._support` module, opens with its sentence, and its tests pass.

## notes

`substrate.api`, named in the old docstring, does not exist.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
