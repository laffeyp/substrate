# Sprint 018 — the producer modules import `names` and the kind vocabulary from their new places

```yaml
---
id: 018
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `2f3fb7fc` as sprints 002, 004 and 012 leave it.

## scope

Change the one import in `src/substrate/producer/definition.py` and the one import in `src/substrate/producer/embedded.py` that still name `substrate._support`, so they name `substrate.names` and `substrate.event`. The property to check: neither file contains `_support`.

## prerequisites

- 002 (the kind vocabulary is in `substrate.event`)
- 004 (`substrate.names` exists)
- 012 (`embedded.py` no longer imports `_support.errors`)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/producer/definition.py`
- `src/substrate/producer/embedded.py`

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- One line changes in each file. NOTE 13 in `embedded.py` and, if sprint 013 has run, NOTE 14 in `definition.py` stay word for word where they are.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/producer/definition.py`
- `src/substrate/producer/embedded.py`

### Steps

1. In `src/substrate/producer/definition.py`:

   Old:

```python
from .._support.names import ProducerKind, kebab
```

   New:

```python
from ..names import ProducerKind, kebab
```

2. In `src/substrate/producer/embedded.py`:

   Old:

```python
from .._support.kinds import RUN_FINALISED, RUN_STARTED, RunStatus
```

   New:

```python
from ..event import RUN_FINALISED, RUN_STARTED, RunStatus
```

### Content assertions

- `grep -c '^from ..names import ProducerKind, kebab$' src/substrate/producer/definition.py` prints `1`.
- `grep -c '^from ..event import RUN_FINALISED, RUN_STARTED, RunStatus$' src/substrate/producer/embedded.py` prints `1`.
- `sh -c "! grep -q '_support' src/substrate/producer/definition.py src/substrate/producer/embedded.py"` returns 0.
- `grep -c '^# NOTE:' src/substrate/producer/embedded.py` prints `1`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/producer/definition.py src/substrate/producer/embedded.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/producer/definition.py src/substrate/producer/embedded.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/producer/definition.py src/substrate/producer/embedded.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_typed_topology.py tests/kernel/test_producer_runs_from_declaration.py tests/library/test_composition.py -q`

## observation contract

- No record changes by design; a Producer's derived kind comes from the same `kebab`. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Neither producer module names `_support`, and every command above returns 0.

## notes

- `producer/definition.py` is imported by `trigger/definition.py`, which `tests/kernel/test_typed_topology.py` imports first and alone; `substrate.names` imports nothing from the package.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
