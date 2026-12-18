# Sprint 662 — `test_declaration_state_shared.py` and `test_subscription_index.py` open with one plain sentence

```yaml
---
id: 662
status: pending
phase: 1
pass_kind: docs
---
```

Kind: docstring. Written against substrate `fbddbee4`. Card 080, built at `fbddbee4`, changed import lines of `tests/kernel/test_declaration_state_shared.py`; no card after `fbddbee4` changes either file.

## scope

Replace the module docstrings of `tests/kernel/test_declaration_state_shared.py` (lines 3–13, which cite "Card 388" and "Card 365") and `tests/kernel/test_subscription_index.py` (lines 3–14, which cite "card 370") with one plain sentence each, saying what the file tests. The property to check: each file's module docstring is the one line below, names no card, and both test files pass.

## prerequisites

- none

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/kernel/test_declaration_state_shared.py` (66 lines)
- `tests/kernel/test_subscription_index.py` (81 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the docstring lines change; no code changes, and no test is removed or skipped.

## artifact contract

### Files created

- none

### Files modified

- `tests/kernel/test_declaration_state_shared.py`
- `tests/kernel/test_subscription_index.py`

### Steps

1. In `tests/kernel/test_declaration_state_shared.py`, replace lines 3–13 (eleven lines, from `"""Card 388 — a declaration.Producer with ``state=`` keeps state across firings within a run,` to the closing `"""`) with this line:

```python
"""Tests that a Producer's state factory gives one body per run, shared across its firings."""
```

   Line 4 is then blank and line 5 `from __future__ import annotations`. The file is then 56 lines.

2. In `tests/kernel/test_subscription_index.py`, replace lines 3–14 (twelve lines, from `"""The subscription dispatch index returns the scan's subscribers, in the scan's order (card 370).` to the closing `"""`) with this line:

```python
"""Tests that the subscription index selects the same subscribers, in the same order, as a scan."""
```

   Line 4 is then blank and line 5 `from __future__ import annotations`. The file is then 70 lines.

### Content assertions

- `sed -n 3p tests/kernel/test_declaration_state_shared.py` prints `"""Tests that a Producer's state factory gives one body per run, shared across its firings."""`.
- `sed -n 3p tests/kernel/test_subscription_index.py` prints `"""Tests that the subscription index selects the same subscribers, in the same order, as a scan."""`.
- `test -z "$(sed -n 4p tests/kernel/test_declaration_state_shared.py)" && test -z "$(sed -n 4p tests/kernel/test_subscription_index.py)"` returns 0.
- `test "$(wc -l < tests/kernel/test_declaration_state_shared.py | tr -d ' ')" = 56 && test "$(wc -l < tests/kernel/test_subscription_index.py | tr -d ' ')" = 70` returns 0.
- `sh -c "! grep -niE 'card [0-9]' tests/kernel/test_declaration_state_shared.py tests/kernel/test_subscription_index.py"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/kernel/test_declaration_state_shared.py tests/kernel/test_subscription_index.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/kernel/test_declaration_state_shared.py tests/kernel/test_subscription_index.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_declaration_state_shared.py tests/kernel/test_subscription_index.py -q`

No `mypy` command: the files are under `tests/`.

## observation contract

- The pytest command passes as at `fbddbee4` (two and four tests).
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Each file opens, after its licence header, with the one sentence above, and every command above returns 0.

## notes

- Inventory: `DECK-chunk-2-remaining.md`, rows B-1 and B-2 (docstrings that cite card numbers; deck Settled G2: a card id is a sprint id). Old paragraphs go (chunk 1 Settled 9). Each sentence is under 100 columns (`W505`).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
