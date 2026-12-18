# Sprint 169 — the localize and repair tests open with one plain sentence

```yaml
---
id: 169
status: pending
phase: 1
pass_kind: docs
---
```

Kind: docstring. Written against substrate `76feb96b`. Card 108 changes line 12 of `research/tests/swebench/solver/test_swebench_localize.py` and leaves its docstring as quoted below; no card before this one changes `research/tests/swebench/solver/test_swebench_repair.py`.

## scope

Replace the module docstrings of `research/tests/swebench/solver/test_swebench_localize.py` (which cites sprint 138) and `research/tests/swebench/solver/test_swebench_repair.py` (which cites sprint 137) with one plain sentence each, saying what the file tests. The property to check: each file's module docstring is one line, equal to the sentence below, and both files pass their six tests.

## prerequisites

- 108 (changes line 12 of `test_swebench_localize.py`, `from substrate.producer.definition import Producer` to `from substrate.producer import Producer`; the file stays 68 lines and lines 1–5 are as quoted in step 1)
- Deck order: after 168.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `research/tests/swebench/solver/test_swebench_localize.py` (68 lines after 108)
- `research/tests/swebench/solver/test_swebench_repair.py` (125 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Lines 1–2, the license header, are not changed in either file. Neither file has a NOTE comment.
- Only the docstring lines below change; no import, test or helper changes. No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `research/tests/swebench/solver/test_swebench_localize.py`
- `research/tests/swebench/solver/test_swebench_repair.py`

### Steps

1. In `research/tests/swebench/solver/test_swebench_localize.py`, replace lines 3–5.

   Old:

```python
"""Observation contract for LOCALIZE (sprint 138). The parser + recall@k are pure units; the
producer is run in a minimal topology and the SuspectFiles / EditLocations records are the
observable (#24)."""
```

   New:

```python
"""Tests the localizer's suspect-file parser, its recall at k, and its records in a run."""
```

   The file is then 66 lines; the blank line and `from substrate.termination.recipes import any_of, threshold_count` follow unchanged.

2. In `research/tests/swebench/solver/test_swebench_repair.py`, replace lines 3–11.

   Old:

```python
"""Observation contract for the REPAIR phase (sprint 137).

Runs the shared best-of-N + correction loop with the swebench drafter (deterministic stand-in
responders)
+ the applier-as-validator (real git clones of a fixture repo). The record is the observable (#24):
  a
candidate's SEARCH/REPLACE edit is applied to a pristine clone and an AppliedPatch with the git-diff
lands.
"""
```

   New:

```python
"""Tests the repair loop: a drafted edit is applied to a clone, and a failed edit is corrected."""
```

   The file is then 117 lines; the blank line and `import subprocess` follow unchanged.

### Content assertions

- `sed -n 3p research/tests/swebench/solver/test_swebench_localize.py` prints `"""Tests the localizer's suspect-file parser, its recall at k, and its records in a run."""`.
- `sed -n 3p research/tests/swebench/solver/test_swebench_repair.py` prints `"""Tests the repair loop: a drafted edit is applied to a clone, and a failed edit is corrected."""`.
- `test "$(wc -l < research/tests/swebench/solver/test_swebench_localize.py)" -eq 66 && test "$(wc -l < research/tests/swebench/solver/test_swebench_repair.py)" -eq 117` returns 0.
- `sh -c "! grep -qiE 'sprint|#24' research/tests/swebench/solver/test_swebench_localize.py research/tests/swebench/solver/test_swebench_repair.py"` returns 0.
- `head -1 research/tests/swebench/solver/test_swebench_localize.py research/tests/swebench/solver/test_swebench_repair.py | grep -c SPDX` prints `2`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check research/tests/swebench/solver/test_swebench_localize.py research/tests/swebench/solver/test_swebench_repair.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check research/tests/swebench/solver/test_swebench_localize.py research/tests/swebench/solver/test_swebench_repair.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest research/tests/swebench/solver/test_swebench_localize.py research/tests/swebench/solver/test_swebench_repair.py -q -m "not realmodel and not swebench_harness"`

No `mypy` command: both files are under `research/tests/`, and `mypy` checks `src/substrate` only.

## observation contract

- The pytest command reports `6 passed` (4 and 2), as at `76feb96b`. No network or model is used; the repair tests make git fixture repositories under `tmp_path`.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both files open, after the license header, with one plain sentence saying what they test, and every command above returns 0.

## notes

- Gap B of the review, entries 31 and 32 of the list in `DECK-chunk-1.md`. The sentence says what the file tests when pass 1 ends (deck Settled 9); the sprint numbers and the "#24" mark go.
- `W505` holds docstrings to 100 columns; both new lines are within it.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
