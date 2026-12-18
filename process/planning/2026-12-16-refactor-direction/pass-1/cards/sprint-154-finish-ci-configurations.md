# Sprint 154 — `ci_configurations.py` opens with one plain sentence

---
id: 154
status: pending
phase: 1
pass_kind: architecture
---

## scope

Replace the module docstring of `src/substrate/examples/ci_configurations.py`, whose first line breaks off mid-sentence, with one plain sentence. The property to check: the docstring is one line ending in a period.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `src/substrate/examples/ci_configurations.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- `CI_CONFIGURATIONS`, `record_path` and the module `__getattr__` stay as they are; the command line loads this file by path and reads an example by attribute.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/examples/ci_configurations.py`, lines 3–10. Old:

```python
"""The CI configuration of each example whose record is committed: zero-argument factories with
deterministic stand-in Producers, no network.

`CI_CONFIGURATIONS` maps an example's name to its factory; `record_path` names the committed
record beside the example. `scripts/gen_topology_records.py` regenerates every record from here.
A module attribute named like an example builds that configuration on access, so
`substrate run --topology-module examples/ci_configurations.py:debate` runs it.
"""
```

New:

```python
"""Builds the ten CI configurations of eight example topologies, with deterministic models."""
```

### Content assertions

- `grep -qxF '"""Builds the ten CI configurations of eight example topologies, with deterministic models."""' src/substrate/examples/ci_configurations.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/examples/ci_configurations.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/examples/ci_configurations.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml src/substrate/examples/ci_configurations.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/examples/ci_configurations.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail -k "examples/ci_configurations.py"` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/examples/test_examples_are_declarations.py tests/examples/test_examples_through_the_command_line.py` returns 0

## done criteria

The module opens with one plain sentence, and every CI configuration still runs from the command line.

## notes

- `CI_CONFIGURATIONS` holds ten entries over eight topology functions: `game_of_life_topology` and `natural_conversation_topology` each appear twice. It leaves out `tool_loop`, whose run record is also committed. What stands in for the real thing is the model (`DeterministicResponder`), not the Producer.
- How to run a configuration from the command line is in `README.md:89` and `docs/adding-a-topology.md`.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] `Emits` invents no tag.
- [x] The artifact contract is gradable.
- [x] No observation contract needed: behavior-preserving.
- [x] At most two files, one concept.
