# Sprint 337 — finish `scripts/gen_topology_records.py` and `scripts/gen_walkthrough_records.py`

---
id: 337
status: pending
phase: 1
pass_kind: architecture
---

## scope

`scripts/gen_topology_records.py` and `scripts/gen_walkthrough_records.py` each open with one sentence saying which records the script writes, with its usage below, no decision or requirement number and no path that does not exist.

## prerequisites

- none

## context_files

- `scripts/gen_topology_records.py`
- `scripts/gen_walkthrough_records.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the two files above

### Invariants

- No line below either docstring changes, and no committed record is regenerated.

## artifact contract

### Files created

- none

### Files modified

- `scripts/gen_topology_records.py`
- `scripts/gen_walkthrough_records.py`

### Edits

`scripts/gen_topology_records.py`, lines 3–13, old:

```python
"""Generate the committed CI-mode run records of the examples and the patterns that ship one.

SINGLE SOURCE: each record is generated from its CI configuration, the same zero-argument
factory its tests and `substrate run --topology-module` use, and is written beside its code:
`examples/ci_configurations.py` for the examples, `agents/patterns/code_review/ci_configuration.py`
for the code_review pattern, `research/swebench/solver/ci_configuration.py` for swebench_repair.

Regenerate with `uv run python scripts/gen_topology_records.py`. The wall-clock `t` varies per
generation (excluded from D-8 log-equivalence); the event SEQUENCE and the decision hashes are
stable (the tests assert those, not `t`).
"""
```

New:

```python
"""Regenerates the committed CI-mode run records of the topologies that have a CI configuration.

Usage:
    uv run python scripts/gen_topology_records.py

It takes no arguments. It runs each topology from its CI configuration and replaces the record
beside its code, the swebench_repair record under research/swebench/solver/records included. The
wall-clock `t`, the run id and the instance ids differ on each run; the event sequence is stable.
"""
```

`scripts/gen_walkthrough_records.py`, lines 3–14, old:

```python
"""Generate the committed CI-mode run records for R-1/R-2/R-3 under docs/walkthroughs/records/.

These records are DETERMINISTIC (deterministic stand-in Producers, no network) and small, so
they can be committed and read back from a fresh checkout — they ARE the durable, replayable
artifact the product is about. `docs/walkthroughs/README.md` points `substrate tail` / `inspect`
/ `replay` at them. Regenerate with `uv run python scripts/gen_walkthrough_records.py` after a
reference-topology change that alters the recorded event shape.

Note: each record's wall-clock `t` field varies per generation (it is excluded from D-8
log-equivalence); the EVENT SEQUENCE is what is stable and asserted by
examples/tests/spec_references/test_reference_topologies.py.
"""
```

New:

```python
"""Writes the deterministic run records of the three reference walkthroughs.

Usage:
    uv run python scripts/gen_walkthrough_records.py

It takes no arguments. It deletes the whole folder docs/walkthroughs/records, its README.md
included, and writes the records there again. The wall-clock `t`, the run id and the instance ids
differ on each run; the event sequence is stable.
"""
```

### Content assertions

- `grep -qxF '"""Regenerates the committed CI-mode run records of the topologies that have a CI configuration.' scripts/gen_topology_records.py` returns 0
- `grep -qxF '    uv run python scripts/gen_topology_records.py' scripts/gen_topology_records.py` returns 0
- `grep -qxF '"""Writes the deterministic run records of the three reference walkthroughs.' scripts/gen_walkthrough_records.py` returns 0
- `grep -qxF '    uv run python scripts/gen_walkthrough_records.py' scripts/gen_walkthrough_records.py` returns 0
- `sh -c '! grep -q "D-8" scripts/gen_topology_records.py scripts/gen_walkthrough_records.py'` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check scripts/gen_topology_records.py scripts/gen_walkthrough_records.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check scripts/gen_topology_records.py scripts/gen_walkthrough_records.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml scripts/gen_topology_records.py scripts/gen_walkthrough_records.py` returns 0
- `uv run --locked --extra dev --python 3.12 python -m py_compile scripts/gen_topology_records.py scripts/gen_walkthrough_records.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

Both scripts open with their sentence and compile.

## notes

No test imports either script; three tests name `gen_topology_records.py` only in a message. Running either script rewrites committed records, so the card compiles them and does not run them. `agents/patterns/code_review/ci_configuration.py` and `examples/tests/spec_references/test_reference_topologies.py`, named in the old text, do not exist.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
