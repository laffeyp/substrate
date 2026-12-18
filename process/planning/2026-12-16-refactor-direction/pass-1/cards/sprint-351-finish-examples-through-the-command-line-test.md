# Sprint 351 — finish `tests/examples/test_examples_through_the_command_line.py`

---
id: 351
status: pending
phase: 1
pass_kind: architecture
---

## scope

`tests/examples/test_examples_through_the_command_line.py` opens with one sentence that is true of its tests and names no path that does not exist.

## prerequisites

- none

## context_files

- `tests/examples/test_examples_through_the_command_line.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- `tests/examples/test_examples_through_the_command_line.py`

### Invariants

- No test or assertion changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/examples/test_examples_through_the_command_line.py`

### Edits

Lines 3–8, old:

```python
"""Each example runs through `substrate run --topology-module`, replays, and its record is current.

`examples/ci_configurations.py:<name>` builds the CI configuration of an example on access, so the
command line names an example by its module path, with no registry: each resolves, runs to a
record, and exits 0 with no network and no config.
"""
```

New:

```python
"""Tests that each example runs and tails from the command line and its record is current."""
```

### Content assertions

- `grep -qxF '"""Tests that each example runs and tails from the command line and its record is current."""' tests/examples/test_examples_through_the_command_line.py` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/examples/test_examples_through_the_command_line.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/examples/test_examples_through_the_command_line.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml tests/examples/test_examples_through_the_command_line.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/examples/test_examples_through_the_command_line.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

The file opens with its sentence and its tests pass.

## notes

The old text says each example replays; no test in the file replays one, and `test_tail_a_committed_record` tails it. `examples/ci_configurations.py` does not exist; the module is `src/substrate/examples/ci_configurations.py`.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
