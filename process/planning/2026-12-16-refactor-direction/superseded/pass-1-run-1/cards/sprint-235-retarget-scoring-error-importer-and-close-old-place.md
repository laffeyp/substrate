# Sprint 235 — the scoring test imports `ScoringError` from its home, and `scoring.py` stops re-exporting it

```yaml
---
id: 235
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `fbddbee4`. Card 234 changes `scoring.py` first; no card before this one changes the test.

## scope

In `tests/examples/conversation/test_instruments_scoring.py`, import `ScoringError` from `substrate.examples.conversation.instruments.exceptions` instead of from `scoring`; then, with no importer left, turn the re-export in `src/substrate/examples/conversation/instruments/scoring.py` into a plain import. The property to check: no file imports `ScoringError` from `scoring`, and the scoring and grader tests pass.

## prerequisites

- 234 (`exceptions.py` exists; `scoring.py` line 25 is the re-export)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/examples/conversation/test_instruments_scoring.py` (65 lines)
- `src/substrate/examples/conversation/instruments/scoring.py` as 234 leaves it (98 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the files above

### Invariants

- `process/signals/current.json` is not modified.
- No test function changes; only the import block of the test.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/examples/conversation/test_instruments_scoring.py`
- `src/substrate/examples/conversation/instruments/scoring.py`

### Steps

1. In the test, replace lines 7–16.

   Old:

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

   The test stays 65 lines.

2. In `scoring.py`, replace line 25.

   Old:

```python
from substrate.examples.conversation.instruments.exceptions import ScoringError as ScoringError
```

   New:

```python
from substrate.examples.conversation.instruments.exceptions import ScoringError
```

### Content assertions

- `sed -n 7p tests/examples/conversation/test_instruments_scoring.py` prints `from substrate.examples.conversation.instruments.exceptions import ScoringError`.
- `sed -n 25p src/substrate/examples/conversation/instruments/scoring.py` prints `from substrate.examples.conversation.instruments.exceptions import ScoringError`.
- `sh -c "! git grep -nE 'ScoringError as ScoringError|^    ScoringError,' -- '*.py'"` returns 0.
- `test "$(wc -l < tests/examples/conversation/test_instruments_scoring.py | tr -d ' ')" = 65` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/examples/conversation/test_instruments_scoring.py src/substrate/examples/conversation/instruments/scoring.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/examples/conversation/test_instruments_scoring.py src/substrate/examples/conversation/instruments/scoring.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/examples/conversation/instruments/scoring.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/examples/conversation/test_instruments_scoring.py tests/examples/conversation/test_instruments_grader.py -q`

## observation contract

- The pytest command reports `15 passed` (13 and 2).
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

`ScoringError` is imported from its exceptions module everywhere, `scoring.py` no longer re-exports it, and every command above returns 0.

## notes

- The old place is closed in the same card as its one importer moves: one concept (where `ScoringError` is imported from), two files. Deck-chunk-1 Settled 13 removes an old place once nothing imports it.
- Card 236 states `ScoringError` in `instruments/__init__.py` from `exceptions`, not from `scoring`.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
