# Sprint 141 — `ScoringError` gets its errors module

---
id: 141
status: pending
phase: 1
pass_kind: architecture
---

## scope

Create `src/substrate/examples/conversation/instruments/exceptions.py` holding `ScoringError`, make `scoring.py` import it from there, and replace `scoring.py`'s docstring with one plain sentence. The property to check: `ScoringError.__module__` is `substrate.examples.conversation.instruments.exceptions`, and `scoring.py` defines no exception class.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, section "Errors (rule 6)", the row for `ScoringError`
- `src/substrate/examples/conversation/instruments/scoring.py`
- `tests/examples/conversation/test_instruments_scoring.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- `ScoringError` keeps its name and its base `Exception` (the form keeps the bases of the pass-5 packages' errors).
- `from substrate.examples.conversation.instruments.scoring import ScoringError` still works: `scoring.py` raises the class, so it imports it. `test_instruments_scoring.py:13` uses that path.

## artifact contract

### Files created

- `src/substrate/examples/conversation/instruments/exceptions.py`, whole content:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Defines the error the conversation scoring rules raise."""

from __future__ import annotations


class ScoringError(Exception):
    pass
```

### Files modified

- `src/substrate/examples/conversation/instruments/scoring.py`, lines 3–16. Old:

```python
"""Proper scoring rules for participant confidence claims (lifted from the precursor).

A conversation speaker that attaches a probability to a claim is making a forecast. Without a
payoff tied to calibration those numbers are *cheap talk* (Crawford & Sobel 1982): a rational
reader ignores them. A scoring rule fixes that — it is *proper* iff a calibrated reporter
minimises their expected loss by reporting their true belief (Brier 1950, Good 1952, Selten
1998). Score a speaker's round-N confidence claims against what round N+1 observed, accumulate
across the conversation, and suddenly calibration pays.

Three proper rules ship, lower-is-better and normalised so the measurement layer compares runs
without per-rule sign handling: Brier (quadratic, symmetric), LogLoss (penalises overconfident
errors sharply), Spherical (between the two). Adding a rule is one class + one registry entry.
Pure — no LLM, no I/O — so it is fully deterministic and unit-testable.
"""
```

New:

```python
"""Defines three proper scoring rules for confidence claims, and selects one by name."""
```

- The same file, lines 20–31 as they stand before the edit above. Old:

```python
import math
from collections.abc import Callable
from dataclasses import dataclass
from typing import Protocol, runtime_checkable


class ScoringError(Exception):
    pass


@dataclass(frozen=True)
class Prediction:
```

New:

```python
import math
from collections.abc import Callable
from dataclasses import dataclass
from typing import Protocol, runtime_checkable

from substrate.examples.conversation.instruments.exceptions import ScoringError


@dataclass(frozen=True)
class Prediction:
```

### Content assertions

- `sh -c "! grep -q '^class ScoringError' src/substrate/examples/conversation/instruments/scoring.py"`
- `sh -c "! grep -q 'precursor' src/substrate/examples/conversation/instruments/scoring.py"`
- `grep -qx 'class ScoringError(Exception):' src/substrate/examples/conversation/instruments/exceptions.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/examples/conversation/instruments/exceptions.py src/substrate/examples/conversation/instruments/scoring.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/examples/conversation/instruments/exceptions.py src/substrate/examples/conversation/instruments/scoring.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml src/substrate/examples/conversation/instruments/exceptions.py src/substrate/examples/conversation/instruments/scoring.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/examples/conversation/instruments/exceptions.py src/substrate/examples/conversation/instruments/scoring.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail -k "instruments/exceptions.py or instruments/scoring.py"` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/examples/conversation/test_instruments_scoring.py tests/examples/conversation/test_instruments_grader.py` returns 0

## done criteria

The scoring error is defined in the instruments package's errors module, and the scoring tests pass unchanged.

## notes

`scoring.py`'s docstring goes because its first line is a heading, not a sentence, and "lifted from the precursor" is history (rule 8).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] `Emits` invents no tag.
- [x] The artifact contract is gradable.
- [x] No observation contract needed: behavior-preserving.
- [x] At most two files, one concept.
