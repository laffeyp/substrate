---
id: 003
status: pending
phase: 4
pass_kind: architecture
---

# Sprint 003 — the last two importers use `producer/error_to_event.py`

## scope

`topologies/coding_flow/topology.py` and the test of `on_failure` import the function from its new module. After this card nothing in the repository imports `producer/failure.py`.

## prerequisites

- 001 (creates `producer/error_to_event.py`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate/producer/error_to_event.py`, as card 001 creates it
- `src/substrate/topologies/coding_flow/topology.py`
- `tests/producer/test_on_failure.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No test is added, changed in what it checks, or removed.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/topologies/coding_flow/topology.py`
- `tests/producer/test_on_failure.py`

### Edits

Line numbers are those of the files at `9e291616`.

**`src/substrate/topologies/coding_flow/topology.py`**, line 14. Old:

```python
from ...producer.failure import on_failure
```

New:

```python
from ...producer.error_to_event import on_failure
```

**`tests/producer/test_on_failure.py`**, line 14. Old:

```python
from substrate.producer.failure import on_failure
```

New:

```python
from substrate.producer.error_to_event import on_failure
```

### Content assertions

- `sh -c '! git grep -nE "producer\.failure|from \.failure" -- "src/*.py" "tests/*.py" "scripts/*.py" "research/*.py"'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/topologies/coding_flow/topology.py tests/producer/test_on_failure.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/topologies/coding_flow/topology.py tests/producer/test_on_failure.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/producer/test_on_failure.py tests/topologies/coding_flow` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 10: the test is named for the behavior it checks, `on_failure`, and keeps its name.

## done criteria

Every importer of `on_failure` in the repository names its new module or the package `substrate`.

## notes

`examples/best_of_n_verified.py` and `examples/research_sweep.py` in the package import `on_failure` from `substrate` and do not change. No file of substrate-ui imports it.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
