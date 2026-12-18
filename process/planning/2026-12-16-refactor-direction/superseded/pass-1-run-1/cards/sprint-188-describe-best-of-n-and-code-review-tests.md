# Sprint 188 — `test_best_of_n.py` and `test_code_review.py` open with one plain sentence

```yaml
---
id: 188
status: pending
phase: 1
pass_kind: docs
---
```

Kind: fold (a description replaces a history). Written against substrate `76feb96b`.

## scope

Replace the module docstring of `tests/agents/patterns/test_best_of_n.py` (lines 3–10, citing sprint 136 and Wave-0) and of `tests/agents/patterns/test_code_review.py` (lines 3–10, citing sprint 130) with one plain sentence each, saying what the file tests (PEP 257; deck Settled 9). The property to check: each docstring is one line and cites no sprint, stage, wave, round, section mark, decision or amendment.

## prerequisites

- none

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/agents/patterns/test_best_of_n.py` (101 lines)
- `tests/agents/patterns/test_code_review.py` (124 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the docstrings change. Lines 1–2 (the SPDX license line and the copyright line) of each file stay word for word, and so does every line after the docstring.
- No test is removed, skipped or renamed.

## artifact contract

### Files created

- none

### Files modified

- `tests/agents/patterns/test_best_of_n.py`
- `tests/agents/patterns/test_code_review.py`

### Steps

1. In `tests/agents/patterns/test_best_of_n.py`, replace lines 3–10 with one line. Line 11 (blank) and line 12 (`from collections.abc import AsyncIterator`) stay.

   Old (lines 3–10):

```python
"""Observation contract for the extracted best-of-N + correction loop (sprint 136, Wave-0).

Proves the SHARED builder works standalone with deterministic stand-in factories — select-passing,
correction-then-pass, exhausted — and the validator-extra-schema path (swebench's AppliedPatch is
emitted by the validator alongside the Verdict; this proves an extra validator schema reaches the
record). Mirrors coding_flow's CI-outcome tests on the extracted module; the record is the
observable (#24/#38).
"""
```

   New (line 3):

```python
"""Tests the best-of-N loop: a passing pick, a correction round, exhaustion, an extra schema."""
```

2. In `tests/agents/patterns/test_code_review.py`, replace lines 3–10 with one line. Line 11 (blank) and line 12 (`import pytest`) stay.

   Old (lines 3–10):

```python
"""Code review topology — CI MODE structural tests (Sprint 130).

Deterministic stand-in reviewers (no network), asserting the wiring the topology exists to
exercise: role-distinct reviewers run concurrently, a Bus-view predicate fires the judge once
at quorum, the verdict is grounded in the critiques on the bus, and cancel-all-others cancels
the reviewers still running when the judge completes. CI mode proves the WIRING; the real
role-distinct critique quality is the walkthrough (run separately against local LLMs).
"""
```

   New (line 3):

```python
"""Tests the code_review topology in CI mode: quorum, the judge's verdict and cancellation."""
```

### Content assertions

- `grep -cF '"""Tests the best-of-N loop: a passing pick, a correction round, exhaustion, an extra schema."""' tests/agents/patterns/test_best_of_n.py` prints `1`.
- `grep -cF '"""Tests the code_review topology in CI mode: quorum, the judge'"'"'s verdict and cancellation."""' tests/agents/patterns/test_code_review.py` prints `1`.
- For each of the two paths, `uv run --locked --extra dev --python 3.12 python -c "import ast, re, sys; d = ast.get_docstring(ast.parse(open(sys.argv[1]).read())); assert d and '\n' not in d and not re.search(r'sprint|stage [0-9]|wave|§|round [0-9]|decision #|amendment|r[0-9]+:', d, re.I)" <path>` returns 0.
- For each of the two paths, `head -2 <path> | grep -c '^# '` prints `2`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/agents/patterns/test_best_of_n.py tests/agents/patterns/test_code_review.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/agents/patterns/test_best_of_n.py tests/agents/patterns/test_code_review.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/agents/patterns/test_best_of_n.py tests/agents/patterns/test_code_review.py -q`

## observation contract

- No record changes by design. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both files open, after their two header lines, with the sentence given, and every command above returns 0.

## notes

- Gap-B list entries 69 and 70.
- Neither file holds a NOTE comment. Card 066 names both files only as tests it runs; it changes `src/substrate/topologies/best_of_n/__init__.py` and `src/substrate/topologies/code_review/__init__.py`, not these files. No card of 054–108 changes either file.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
