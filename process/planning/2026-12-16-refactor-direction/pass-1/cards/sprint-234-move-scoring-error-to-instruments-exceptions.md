# Sprint 234 — `ScoringError` moves to the instruments package's exceptions module

```yaml
---
id: 234
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: move. Written against substrate `fbddbee4`. No card before this one changes `scoring.py`; `exceptions.py` does not exist.

## scope

Create `src/substrate/examples/conversation/instruments/exceptions.py` holding `ScoringError`, and reduce its definition in `src/substrate/examples/conversation/instruments/scoring.py` to an import of it that `scoring.py` re-exports. The property to check: `scoring.ScoringError is exceptions.ScoringError`, `scoring.py` defines no exception class, and the scoring and grader tests pass unchanged.

## prerequisites

- none. Deck order: after 233; 235 needs it.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/examples/conversation/instruments/scoring.py` (100 lines)
- `tests/examples/conversation/test_instruments_scoring.py` (65 lines; read only)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the files above

### Invariants

- `process/signals/current.json` is not modified.
- `ScoringError` keeps its name, its base `Exception` and its empty body; the three `raise ScoringError(...)` lines of `scoring.py` are unchanged.
- `from substrate.examples.conversation.instruments.scoring import ScoringError` still works (the test uses it until 235).
- No file other than the two named below changes.

## artifact contract

### Files created

- `src/substrate/examples/conversation/instruments/exceptions.py`, exactly these 9 lines:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The exception the conversation scoring rules raise."""

from __future__ import annotations


class ScoringError(Exception):
    pass
```

### Files modified

- `src/substrate/examples/conversation/instruments/scoring.py`

### Steps

1. Create `exceptions.py` as above.
2. In `scoring.py`, replace lines 24–29 (the blank line after `from typing import Protocol, runtime_checkable`, the next blank line, the class, its `pass`, and the two blank lines before `@dataclass(frozen=True)`).

   Old (lines 23–30 shown; 23 and 30 stay):

```python
from typing import Protocol, runtime_checkable


class ScoringError(Exception):
    pass


@dataclass(frozen=True)
```

   New:

```python
from typing import Protocol, runtime_checkable

from substrate.examples.conversation.instruments.exceptions import ScoringError as ScoringError


@dataclass(frozen=True)
```

   The file becomes 98 lines. The import line is 95 columns.

### Content assertions

- `test "$(wc -l < src/substrate/examples/conversation/instruments/exceptions.py | tr -d ' ')" = 9` returns 0.
- `sed -n 25p src/substrate/examples/conversation/instruments/scoring.py` prints `from substrate.examples.conversation.instruments.exceptions import ScoringError as ScoringError`.
- `sh -c "! grep -q '^class ScoringError' src/substrate/examples/conversation/instruments/scoring.py"` returns 0.
- `test "$(grep -c 'raise ScoringError(' src/substrate/examples/conversation/instruments/scoring.py)" = 3` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "from substrate.examples.conversation.instruments import exceptions as e, scoring as s; assert s.ScoringError is e.ScoringError and e.ScoringError.__bases__ == (Exception,)"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/examples/conversation/instruments/exceptions.py src/substrate/examples/conversation/instruments/scoring.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/examples/conversation/instruments/exceptions.py src/substrate/examples/conversation/instruments/scoring.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/examples/conversation/instruments/exceptions.py src/substrate/examples/conversation/instruments/scoring.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/examples/conversation/test_instruments_scoring.py tests/examples/conversation/test_instruments_grader.py -q`

## observation contract

- The pytest command reports `15 passed` (13 and 2), as at `fbddbee4`.
- No record changes by design: no CI configuration raises `ScoringError`. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

`ScoringError` is defined in the instruments package's exceptions module, `scoring.py` imports and re-exports it, and every command above returns 0.

## notes

- Plan, pass 1, the row "exceptions … One exceptions module per package"; deck-chunk-1 Settled 4 (one exceptions module per package, as requests `exceptions.py`, httpx `_exceptions.py`). This deck's Settled 4 says why the module is the instruments package's.
- The re-export form `import X as X` is deck-chunk-1 Settled 6; 235 moves the one outside importer and drops the `as ScoringError`.
- `git grep -n ScoringError` at `fbddbee4` finds only `scoring.py` and `tests/examples/conversation/test_instruments_scoring.py` (substrate-ui: none).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
