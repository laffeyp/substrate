# Sprint 162 — the SWE-bench harness adapter and the SEARCH/REPLACE applier open with one plain sentence

```yaml
---
id: 162
status: pending
phase: 1
pass_kind: docs
---
```

Kind: docstring. Written against substrate `76feb96b`. No card before this one changes `research/swebench/harness.py` or `research/swebench/solver/applier.py`.

## scope

Replace the module docstrings of `research/swebench/harness.py` (which cites sprint 5 and "§3", "§5.2", "§6") and `research/swebench/solver/applier.py` (which cites "§4b", "KIT_DIARY finding 11" and "#24") with one plain sentence each, saying what the file does. The property to check: each file's module docstring is one line, equal to the sentence below, and the tests that import the two modules pass.

## prerequisites

- none
- Deck order: after 161.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `research/swebench/harness.py` (375 lines)
- `research/swebench/solver/applier.py` (256 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Lines 1–2, the license header, are not changed in either file. Neither file has a NOTE comment.
- Only the docstring lines below change; no line of code or `__all__` changes. No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `research/swebench/harness.py`
- `research/swebench/solver/applier.py`

### Steps

1. In `research/swebench/harness.py`, replace lines 3–26, the module docstring, from the opening line

```python
"""SWE-bench external-grader Adapter — Sprint 5.
```

   to the closing `"""` on its own line at line 26 (the line before it is `§5.2 / §6).`), with this one line:

```python
"""Runs the official SWE-bench evaluation harness and reads back each instance's verdict."""
```

   The file is then 352 lines; the blank line and `from __future__ import annotations` follow unchanged.

2. In `research/swebench/solver/applier.py`, replace lines 3–33, the module docstring, from the opening line

```python
"""The SEARCH/REPLACE applier — REPAIR's deterministic core (design §4b, KIT_DIARY finding 11).
```

   to the closing `"""` on its own line at line 33 (the line before it is `    >>>>>>> REPLACE`), with this one line:

```python
"""Applies SEARCH/REPLACE edit blocks to a git checkout, all or nothing, and returns the diff."""
```

   The file is then 226 lines; the blank line and `from __future__ import annotations` follow unchanged.

### Content assertions

- `sed -n 3p research/swebench/harness.py` prints `"""Runs the official SWE-bench evaluation harness and reads back each instance's verdict."""`.
- `sed -n 3p research/swebench/solver/applier.py` prints `"""Applies SEARCH/REPLACE edit blocks to a git checkout, all or nothing, and returns the diff."""`.
- `test "$(wc -l < research/swebench/harness.py)" -eq 352 && test "$(wc -l < research/swebench/solver/applier.py)" -eq 226` returns 0.
- `sh -c "! grep -qiE 'sprint|§|KIT_DIARY|#24' research/swebench/harness.py research/swebench/solver/applier.py"` returns 0.
- `head -1 research/swebench/harness.py research/swebench/solver/applier.py | grep -c SPDX` prints `2`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check research/swebench/harness.py research/swebench/solver/applier.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check research/swebench/harness.py research/swebench/solver/applier.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest research/tests/swebench/test_assay_swebench_harness_binding.py research/tests/swebench/test_assay_swebench.py research/tests/swebench/test_grade_producer.py research/tests/swebench/test_harness_events.py research/tests/swebench/test_per_cell_timeout.py research/tests/swebench/solver/test_swebench_applier.py -q -m "not realmodel and not swebench_harness"`

No `mypy` command: both files are under `research/`, and `mypy` checks `src/substrate` only.

## observation contract

- The pytest command reports `51 passed, 1 skipped, 2 deselected`, as at `76feb96b`. The first five files import `research.swebench.harness`; the two deselected tests are the `swebench_harness` tests of `test_assay_swebench_harness_binding.py`, which need Docker. `test_swebench_applier.py` imports `research.swebench.solver.applier` and makes git repositories under `tmp_path`.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both files open, after the license header, with one plain sentence saying what they do, and every command above returns 0.

## notes

- Gap B of the review, entries 17 and 18 of the list in `DECK-chunk-1.md`. The sentence says what the file does when pass 1 ends (deck Settled 9); the sprint, section and diary citations go.
- The applier's block format stays stated in its code: the `_PATH`, `_SEARCH`, `_DIVIDER` and `_REPLACE` markers (lines 40–43 before the card) and `parse_candidate`; `test_swebench_applier.py` exercises every match tier and reject path the old text listed.
- `W505` holds docstrings to 100 columns; the new lines are 92 and 97 columns.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
