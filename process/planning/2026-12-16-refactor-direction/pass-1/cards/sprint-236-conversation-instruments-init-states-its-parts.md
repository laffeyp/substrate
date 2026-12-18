# Sprint 236 — `conversation/instruments/__init__.py` states the package's parts

```yaml
---
id: 236
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: change (an `__init__.py` that states its package). Written against substrate `fbddbee4`. No card before this one changes the file.

## scope

Replace the docstring-only `src/substrate/examples/conversation/instruments/__init__.py` (its docstring cites "Wave 13") with one plain sentence, imports of the sixteen names that modules outside the package take from it, and an `__all__` listing them. The property to check: the file has an `import` and an `__all__`, `__all__` holds exactly the sixteen names, each is the object its submodule defines, and the conversation tests pass.

## prerequisites

- 235 (`ScoringError` lives in `instruments/exceptions.py`, and `scoring.py` no longer re-exports it)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/examples/conversation/instruments/__init__.py` (13 lines)
- `src/substrate/examples/conversation/instruments/common_ground.py`, `exceptions.py`, `grader.py`, `repair.py`, `scoring.py` (read only; the names imported)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the files above

### Invariants

- `process/signals/current.json` is not modified.
- Lines 1–2, the licence header, are not changed.
- No submodule of the package changes; every importer keeps importing from the submodule it names today.
- No file other than the one named below changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/examples/conversation/instruments/__init__.py`

### Steps

1. Replace lines 3–13 (the whole docstring).

   Old:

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

   New (lines 3–39; the file becomes 39 lines):

```python
"""Conversation side Producers (grader, repair, common ground) and the proper scoring rules."""

from substrate.examples.conversation.instruments.common_ground import (
    CommonGround,
    common_ground_factory,
)
from substrate.examples.conversation.instruments.exceptions import ScoringError
from substrate.examples.conversation.instruments.grader import Grade, grader_factory, score_grades
from substrate.examples.conversation.instruments.repair import REPAIR_OK, Repair, repair_factory
from substrate.examples.conversation.instruments.scoring import (
    REGISTRY,
    BrierScore,
    LogLossScore,
    Outcome,
    Prediction,
    SphericalScore,
    select_scoring_rule,
)

__all__ = [
    "REGISTRY",
    "REPAIR_OK",
    "BrierScore",
    "CommonGround",
    "Grade",
    "LogLossScore",
    "Outcome",
    "Prediction",
    "Repair",
    "ScoringError",
    "SphericalScore",
    "common_ground_factory",
    "grader_factory",
    "repair_factory",
    "score_grades",
    "select_scoring_rule",
]
```

### Content assertions

- `sed -n 3p src/substrate/examples/conversation/instruments/__init__.py` prints `"""Conversation side Producers (grader, repair, common ground) and the proper scoring rules."""`.
- `test "$(wc -l < src/substrate/examples/conversation/instruments/__init__.py | tr -d ' ')" = 39` returns 0.
- `sh -c "grep -qE '^(from|import) ' src/substrate/examples/conversation/instruments/__init__.py && grep -q '__all__' src/substrate/examples/conversation/instruments/__init__.py"` returns 0.
- `sh -c "! grep -qi 'wave' src/substrate/examples/conversation/instruments/__init__.py"` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "import importlib; p = importlib.import_module('substrate.examples.conversation.instruments'); m = {n: importlib.import_module('substrate.examples.conversation.instruments.' + n) for n in ('common_ground', 'exceptions', 'grader', 'repair', 'scoring')}; assert len(p.__all__) == 16 == len(set(p.__all__)); assert all(any(getattr(p, x) is getattr(s, x, None) for s in m.values()) for x in p.__all__)"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/examples/conversation/instruments/__init__.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/examples/conversation/instruments/__init__.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/examples/conversation/instruments/__init__.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/examples/conversation -q -m "not realmodel"`

## observation contract

- The pytest command reports `31 passed`, as at `fbddbee4`.
- No record changes by design: the CI configurations that use the instruments import the same objects from the same submodules. The full suite, the project-wide gates and the record comparison run at chunk close (checklist G), not by this card (direction 25).

## done criteria

The package's `__init__.py` opens with one plain sentence, imports its sixteen public names and lists them in `__all__`, and every command above returns 0.

## notes

- Direction 6 and the plan, pass 1: "A folder is a package only if its `__init__.py` imports the package's public parts and lists them in `__all__`", and a package is kept "where a folder holds several modules"; this one holds five after 234. This deck's Settled 2 says which names are stated and why.
- The sixteen names are those imported from the package's submodules by modules outside it, found with `git grep -nE "from substrate\.examples\.conversation\.instruments\.[a-z_]+ import" -- '*.py'` at `fbddbee4`: `natural_conversation.py:30-35` (`CommonGround`, `common_ground_factory`, `Grade`, `grader_factory`, `REPAIR_OK`, `Repair`, `repair_factory`), `engine.py:57-59` (`REPAIR_OK`), `tests/examples/conversation/test_instruments_grader.py:14-15` (`Grade`, `grader_factory`, `score_grades`, `select_scoring_rule`), `tests/examples/conversation/test_instruments_scoring.py:7-16` (`REGISTRY`, `BrierScore`, `LogLossScore`, `Outcome`, `Prediction`, `ScoringError`, `SphericalScore`, `select_scoring_rule`).
- Import order cannot cycle: no instruments submodule imports `engine` or the package itself.
- The `__all__` order is isort's (constants, classes, functions), and its trailing comma keeps `ruff format` from joining it.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 1 file, one concept.
