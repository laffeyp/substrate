# Sprint 354 — finish `tests/examples/test_topology_replay.py`

---
id: 354
status: pending
phase: 1
pass_kind: architecture
---

## scope

`tests/examples/test_topology_replay.py` opens with one sentence saying what it tests, with no phase, requirement or decision number.

## prerequisites

- none

## context_files

- `tests/examples/test_topology_replay.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- `tests/examples/test_topology_replay.py`

### Invariants

- No test or assertion changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/examples/test_topology_replay.py`

### Edits

Lines 3–9, old:

```python
"""Level-2 replay verification for the bundled Phase-2 topologies (S-11 tail).

Each topology's CI-mode record replays at Level 2 — every substrate.TriggerFired's recorded
resolved input re-hashes to its recorded input_sha256 (D-5). Level 3(b) byte-identity is the
deferred A1.1 item (replay(level="3b") raises NotImplementedError, conformance check 6); these
topologies ship the same tier the runtime ships: Level 1/2 + 3(a) precondition.
"""
```

New:

```python
"""Tests that three bundled topologies replay at Level 2 and that Level 3b is not implemented."""
```

### Content assertions

- `grep -qxF '"""Tests that three bundled topologies replay at Level 2 and that Level 3b is not implemented."""' tests/examples/test_topology_replay.py` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/examples/test_topology_replay.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/examples/test_topology_replay.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml tests/examples/test_topology_replay.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/examples/test_topology_replay.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

The file opens with its sentence and its tests pass.

## notes

"Level 2" and "Level 3b" are the replay levels the code takes as arguments (`assert_replayable(root, "2")`, `replay(root, "3b")`).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
