---
id: 247
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 247 — the code review's CI configuration imports the Topology from its module

## scope

`topologies/code_review/ci_configuration.py` imports `Topology` from `topology/topology.py`. No module of `conformance/` or `topologies/` then imports from an old `definition.py`.

## prerequisites

- 131 (creates `topology/topology.py`)
- 210 to 212, 223 to 225, 228 (move the other modules of the two packages)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate/topology/topology.py`
- `src/substrate/topologies/code_review/ci_configuration.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The committed record `code_review/records/ci_mode.record` does not change.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/topologies/code_review/ci_configuration.py`

### Edits

**`src/substrate/topologies/code_review/ci_configuration.py`**, line 13. Old:

```python
from substrate.topology.definition import Topology
```

New:

```python
from substrate.topology.topology import Topology
```

### Content assertions

- `sh -c '! git grep -nE "\.definition import" -- src/substrate/conformance src/substrate/topologies'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/topologies/code_review/ci_configuration.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/topologies/code_review/ci_configuration.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/topologies/code_review tests/test_structure.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 11: the importer names the module that has the definition.

## done criteria

`conformance/` and `topologies/` import every part from the module that defines it.

## notes

`DECK-callers.md` settles that imports move throughout `conformance/` and `topologies/`. This file was the one left.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
