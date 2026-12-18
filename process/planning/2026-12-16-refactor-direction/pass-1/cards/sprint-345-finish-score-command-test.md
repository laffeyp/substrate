# Sprint 345 — finish `tests/examples/conversation/test_score_command.py`

---
id: 345
status: pending
phase: 1
pass_kind: architecture
---

## scope

`tests/examples/conversation/test_score_command.py` opens with one whole sentence saying what it tests, in place of a heading that names a module path that does not exist.

## prerequisites

- none

## context_files

- `tests/examples/conversation/test_score_command.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- `tests/examples/conversation/test_score_command.py`

### Invariants

- No test or assertion changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/examples/conversation/test_score_command.py`

### Edits

Line 3, old:

```python
"""`python -m examples.conversation.score` — the calibration payoff is surfaced as a result."""
```

New:

```python
"""Tests the conversation score command, which reports the calibration loss of each speaker."""
```

### Content assertions

- `grep -qxF '"""Tests the conversation score command, which reports the calibration loss of each speaker."""' tests/examples/conversation/test_score_command.py` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/examples/conversation/test_score_command.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/examples/conversation/test_score_command.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml tests/examples/conversation/test_score_command.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/examples/conversation/test_score_command.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

The file opens with its sentence and its tests pass.

## notes

The module is `substrate.examples.conversation.score`, as line 56 of the file runs it; `examples.conversation.score` does not exist.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
