# Sprint 344 — finish `test_instruments_grader.py` and `test_instruments_scoring.py`

---
id: 344
status: pending
phase: 1
pass_kind: architecture
---

## scope

`tests/examples/conversation/test_instruments_grader.py` and `tests/examples/conversation/test_instruments_scoring.py` each open with one whole sentence saying what it tests, in place of a heading, and the scoring test imports `ScoringError` from the errors module that defines it.

## prerequisites

- The `examples` card (141–170) that creates `src/substrate/examples/conversation/instruments/exceptions.py` with `ScoringError`.

## context_files

- `tests/examples/conversation/test_instruments_grader.py`
- `tests/examples/conversation/test_instruments_scoring.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the two files above

### Invariants

- No test or assertion changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/examples/conversation/test_instruments_grader.py`
- `tests/examples/conversation/test_instruments_scoring.py`

### Edits

`tests/examples/conversation/test_instruments_grader.py`, line 3, old:

```python
"""Grader instrument — the cheap-talk loop closes (Grade events on the bus → scored payoff)."""
```

New:

```python
"""Tests that the grader instrument emits Grade events that a scoring rule can score."""
```

`tests/examples/conversation/test_instruments_scoring.py`, line 3, old:

```python
"""Proper scoring rules — formulas, registry, and the properness guarantee."""
```

New:

```python
"""Tests the formulas, input checks, registry and properness of the scoring rules."""
```

`tests/examples/conversation/test_instruments_scoring.py`, lines 7–16, old:

```python
from substrate.examples.conversation.instruments.scoring import (
    REGISTRY,
    BrierScore,
    LogLossScore,
    Outcome,
    Prediction,
    ScoringError,
    SphericalScore,
    select_scoring_rule,
)
```

New:

```python
from substrate.examples.conversation.instruments.exceptions import ScoringError
from substrate.examples.conversation.instruments.scoring import (
    REGISTRY,
    BrierScore,
    LogLossScore,
    Outcome,
    Prediction,
    SphericalScore,
    select_scoring_rule,
)
```

### Content assertions

- `grep -qxF 'from substrate.examples.conversation.instruments.exceptions import ScoringError' tests/examples/conversation/test_instruments_scoring.py` returns 0
- `sh -c '! grep -qx "    ScoringError," tests/examples/conversation/test_instruments_scoring.py'` returns 0
- `grep -qxF '"""Tests that the grader instrument emits Grade events that a scoring rule can score."""' tests/examples/conversation/test_instruments_grader.py` returns 0
- `grep -qxF '"""Tests the formulas, input checks, registry and properness of the scoring rules."""' tests/examples/conversation/test_instruments_scoring.py` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/examples/conversation/test_instruments_grader.py tests/examples/conversation/test_instruments_scoring.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/examples/conversation/test_instruments_grader.py tests/examples/conversation/test_instruments_scoring.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml tests/examples/conversation/test_instruments_grader.py tests/examples/conversation/test_instruments_scoring.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/examples/conversation/test_instruments_grader.py tests/examples/conversation/test_instruments_scoring.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

Both files open with their sentence, the scoring test imports `ScoringError` from its home, and the tests of both files pass.

## notes

`ScoringError` is the only error class of the form that this group's files import.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
