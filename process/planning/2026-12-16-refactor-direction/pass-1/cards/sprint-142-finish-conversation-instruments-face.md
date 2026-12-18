# Sprint 142 — `conversation/instruments/__init__.py` states its names

---
id: 142
status: pending
phase: 1
pass_kind: architecture
---

## scope

Replace the docstring-only `src/substrate/examples/conversation/instruments/__init__.py` with one that imports the public names of its five modules and lists them in `__all__`. The property to check: every name in `__all__` imports from the package.

## prerequisites

- 141 (creates `instruments/exceptions.py`)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, section "Package faces (rule 5)"
- `src/substrate/examples/conversation/instruments/__init__.py`
- `src/substrate/examples/conversation/instruments/common_ground.py`
- `src/substrate/examples/conversation/instruments/grader.py`
- `src/substrate/examples/conversation/instruments/repair.py`
- `src/substrate/examples/conversation/instruments/scoring.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- No module of the package imports `conversation.engine`, so `engine.py`'s import of `instruments.repair` closes no cycle.
- Each module path keeps working.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/examples/conversation/instruments/__init__.py`, lines 3–13. Old:

```python
"""Reusable conversation instruments (Wave 13, lifted from the recursive_strategy_refinment
precursor's `instruments/`).

Composable application-level components that make the conversation topologies richer and
demonstrate composition: proper scoring rules (close the cheap-talk loop by paying for
calibration), and — as Producer+View+Route patterns — a confidence-claim grader, a repair
detector, and a common-ground extractor. Each is a small composition over substrate's public
primitives, not a runtime change. `scoring` is pure (no LLM, no I/O); the LLM-backed
instruments are non-load-bearing side Producers (a failure emits ProducerFailed and never
aborts the run — substrate gives that for free).
"""
```

New:

```python
"""Exports the conversation's side Producers (grader, repair, common ground) and scoring rules."""

from substrate.examples.conversation.instruments.common_ground import (
    CommonGround,
    common_ground_factory,
)
from substrate.examples.conversation.instruments.exceptions import ScoringError
from substrate.examples.conversation.instruments.grader import Grade, grader_factory, score_grades
from substrate.examples.conversation.instruments.repair import (
    REPAIR_CONTRADICTION,
    REPAIR_MISALIGNED,
    REPAIR_OK,
    Repair,
    repair_factory,
)
from substrate.examples.conversation.instruments.scoring import (
    REGISTRY,
    BrierScore,
    LogLossScore,
    Outcome,
    Prediction,
    ScoringRule,
    SphericalScore,
    select_scoring_rule,
)

__all__ = [
    "REGISTRY",
    "REPAIR_CONTRADICTION",
    "REPAIR_MISALIGNED",
    "REPAIR_OK",
    "BrierScore",
    "CommonGround",
    "Grade",
    "LogLossScore",
    "Outcome",
    "Prediction",
    "Repair",
    "ScoringError",
    "ScoringRule",
    "SphericalScore",
    "common_ground_factory",
    "grader_factory",
    "repair_factory",
    "score_grades",
    "select_scoring_rule",
]
```

### Content assertions

- `uv run --locked --extra dev --python 3.12 python -c "import substrate.examples.conversation.instruments as p; assert len(p.__all__) == 19; [getattr(p, n) for n in p.__all__]"`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/examples/conversation/instruments/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/examples/conversation/instruments/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml src/substrate/examples/conversation/instruments/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/examples/conversation/instruments/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail -k "conversation/instruments/__init__.py"` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/examples/conversation/test_instruments_grader.py tests/examples/conversation/test_instruments_scoring.py tests/examples/conversation/test_score_command.py` returns 0

## done criteria

The instruments package states its 19 public names, and the instrument tests pass.

## notes

The 19 names are every name without a leading underscore that the five modules define (PEP 8, "Public and Internal Interfaces").

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] `Emits` invents no tag.
- [x] The artifact contract is gradable.
- [x] No observation contract needed: behavior-preserving.
- [x] At most two files, one concept.
