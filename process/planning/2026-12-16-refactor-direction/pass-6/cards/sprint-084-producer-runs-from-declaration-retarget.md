---
id: 084
status: pending
phase: 6
pass_kind: architecture
---

# Sprint 084 — producer runs from declaration retarget

## scope

`tests/producer/test_producer_runs_from_declaration.py` drops the test that names `ProducerFactory` from `producer/definition.py`; the run tests stay on `substrate.producer.producer.Producer`.

## prerequisites

- Pass 6 src cards that delete `src/substrate/producer/definition.py` (deck `DECK-src.md`).

## context_files

- `/Users/peterlaffey/Documents/Claude/Projects/Agent Orchestration/standards/python-form.md`
- `/Users/peterlaffey/Documents/Claude/Projects/Agent Orchestration/sdd-kit-3/AGENTS.md`
- `tests/producer/test_producer_runs_from_declaration.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `test_a_declared_producer_records_the_events_of_its_body` and `test_the_manifest_names_the_body_itself` stay.

## artifact contract

### Files created

- none

### Files modified

- `tests/producer/test_producer_runs_from_declaration.py`

### Edits

Remove the line:

```python
from substrate.producer.definition import ProducerFactory
```

Remove the entire function `test_the_old_name_of_a_factory_of_bodies_is_public`.

### Content assertions

- `sh -c '! git grep -n producer.definition tests/producer/test_producer_runs_from_declaration.py'`
- `sh -c '! git grep -n ProducerFactory tests/producer/test_producer_runs_from_declaration.py'`
- `grep -q test_a_declared_producer_records_the_events_of_its_body tests/producer/test_producer_runs_from_declaration.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/producer/test_producer_runs_from_declaration.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/producer/test_producer_runs_from_declaration.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy` returns 0
- `uv run --locked --extra dev --python 3.12 lint-imports` returns 0
- `uv run --locked --extra dev --python 3.12 python scripts/strip_comments.py --check` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/producer/test_producer_runs_from_declaration.py -q` returns 0

## observation contract

None.

## rules

- C12: removed test names only a path deleted in pass 6.
- 21: remaining tests use `Topology.run` and `read_record` as today.

## done criteria

The file imports no deprecated producer path and keeps two async behavior tests.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] Artifact contract is gradable.