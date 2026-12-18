# Sprint 669 — `test_score_command.py` and `test_assay_stats.py` open with one plain sentence

```yaml
---
id: 669
status: pending
phase: 1
pass_kind: docs
---
```

Kind: docstring. Written against substrate `fbddbee4`. No card changes either file.

## scope

Replace the module docstrings of `tests/examples/conversation/test_score_command.py` (line 3, which names `python -m examples.conversation.score`, a module path that does not exist) and `research/tests/assay/test_assay_stats.py` (lines 3–8, which cite "the external review") with one plain sentence each, saying what the file tests. The property to check: each file's module docstring is the one line below, and both test files pass.

## prerequisites

- none

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/examples/conversation/test_score_command.py` (63 lines)
- `research/tests/assay/test_assay_stats.py` (177 lines)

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

- `tests/examples/conversation/test_score_command.py`
- `research/tests/assay/test_assay_stats.py`

### Steps

1. In `tests/examples/conversation/test_score_command.py`, replace line 3.

   Old:

```python
"""`python -m examples.conversation.score` — the calibration payoff is surfaced as a result."""
```

   New:

```python
"""Tests the conversation score command, which reports each speaker's calibration loss."""
```

   The file stays 63 lines; line 4 is blank and line 5 `import re`.

2. In `research/tests/assay/test_assay_stats.py`, replace lines 3–8.

   Old:

```python
"""Corrected statistics — pass^k, paired bootstrap Δ-CI, TOST equivalence, BH-FDR.

Deterministic (the bootstrap is seeded, so the Report is repeatable). These pin the properties the
external review demanded: pass^k is the subset estimator; non-significance is NOT equivalence (a
TOST verdict against a margin); the bootstrap carries trial variance; FDR controls the arm matrix.
"""
```

   New:

```python
"""Tests the assay statistics: pass^k, the bootstrap interval, equivalence verdicts and BH-FDR."""
```

   Line 4 is then blank and line 5 `import math`. The file is then 172 lines.

### Content assertions

- `sed -n 3p tests/examples/conversation/test_score_command.py` prints `"""Tests the conversation score command, which reports each speaker's calibration loss."""`.
- `sed -n 3p research/tests/assay/test_assay_stats.py` prints `"""Tests the assay statistics: pass^k, the bootstrap interval, equivalence verdicts and BH-FDR."""`.
- `test -z "$(sed -n 4p tests/examples/conversation/test_score_command.py)" && test -z "$(sed -n 4p research/tests/assay/test_assay_stats.py)"` returns 0.
- `test "$(wc -l < tests/examples/conversation/test_score_command.py | tr -d ' ')" = 63 && test "$(wc -l < research/tests/assay/test_assay_stats.py | tr -d ' ')" = 172` returns 0.
- `sh -c "! grep -nE 'python -m examples|external review' tests/examples/conversation/test_score_command.py research/tests/assay/test_assay_stats.py"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/examples/conversation/test_score_command.py research/tests/assay/test_assay_stats.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/examples/conversation/test_score_command.py research/tests/assay/test_assay_stats.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/examples/conversation/test_score_command.py research/tests/assay/test_assay_stats.py -q`

No `mypy` command: the files are under `tests/` and `research/`.

## observation contract

- The pytest command passes as at `fbddbee4` (four and seventeen tests). `test_score_runs_as_a_module` starts a subprocess and takes up to a minute.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Each file opens, after its licence header, with the one sentence above, and every command above returns 0.

## notes

- Inventory: `DECK-chunk-2-remaining.md`, rows B-15 and B-16. `test_assay_stats.py` cites a review (deck Settled G3); `test_score_command.py` names a module path that has not existed since the examples moved under `substrate.examples` (the test itself runs `substrate.examples.conversation.score`, line 56). Old paragraphs go (chunk 1 Settled 9).
- Each sentence is under 100 columns (`W505`).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
