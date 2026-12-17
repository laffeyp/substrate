# Sprint 157 — the confirmatory runner and the flask solve script open with one plain sentence

```yaml
---
id: 157
status: pending
phase: 1
pass_kind: docs
---
```

Kind: docstring. Written against substrate `76feb96b`. No card before this one changes `research/scripts/assay_swebench_confirmatory.py` or `research/scripts/flask_solve.py`.

## scope

Replace the module docstrings of `research/scripts/assay_swebench_confirmatory.py` (which cites sprints 160, 197, 198, 199 and 199b and names `process/assay_smoke/records`, a folder that does not exist) and `research/scripts/flask_solve.py` (which cites "stage 1" and "stage 2") with one plain sentence each, saying what the script does. The property to check: each file's module docstring is one line, equal to the sentence below, both files compile, and the tests that read the runner's source pass.

## prerequisites

- none
- Deck order: after 156.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `research/scripts/assay_swebench_confirmatory.py` (465 lines)
- `research/scripts/flask_solve.py` (176 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Lines 1–2, the license header, are not changed in either file. Neither file has a NOTE comment.
- Only the docstring lines below change; no code, string or default changes. The three tests that read the runner's source look for `ImageRequested`, `ImagePulled`, `ImageMissing`, `"image_pull"`, `timeout_for_instance(`, `budget_for_cell=_budget_for_cell`, `min(` and `RUN_TIMEOUT` and for the absence of an `except BaseException`; every one of these is in the code below the docstring and stays. No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `research/scripts/assay_swebench_confirmatory.py`
- `research/scripts/flask_solve.py`

### Steps

1. In `research/scripts/assay_swebench_confirmatory.py`, replace lines 3–52, the module docstring, from the opening line

```python
"""The confirmatory SWE-bench runner.
```

   to the closing `"""` on its own line at line 52 (the line before it is `models (or a deterministic responder for smoke).`), with this one line:

```python
"""Runs the confirmatory SWE-bench assay over a dataset, or rebuilds its report from the cells."""
```

   The file is then 416 lines; the blank line and `from __future__ import annotations` follow unchanged.

2. In `research/scripts/flask_solve.py`, replace lines 3–10.

   Old:

```python
"""First real solve, gold-fed (controlled): take flask-4045's known fix, reshape it into the
find/replace edits the solver speaks, apply it through our applier on a real flask checkout, and
confirm it round-trips.

Stage 1 (this file, run directly): the diff->SEARCH/REPLACE conversion + a real flask checkout +
apply, proving the known fix survives the trip through our applier. Stage 2 (the full pipeline +
oracle grade) builds on a verified stage 1.
"""
```

   New:

```python
"""Solves pallets__flask-4045 from its known fix through the applier and the solver pipeline."""
```

   The file is then 169 lines; the blank line and `import subprocess` follow unchanged.

### Content assertions

- `sed -n 3p research/scripts/assay_swebench_confirmatory.py` prints `"""Runs the confirmatory SWE-bench assay over a dataset, or rebuilds its report from the cells."""`.
- `sed -n 3p research/scripts/flask_solve.py` prints `"""Solves pallets__flask-4045 from its known fix through the applier and the solver pipeline."""`.
- `test "$(wc -l < research/scripts/assay_swebench_confirmatory.py)" -eq 416 && test "$(wc -l < research/scripts/flask_solve.py)" -eq 169` returns 0.
- `sh -c "! grep -qiE 'sprint|stage [0-9]|assay_smoke' research/scripts/assay_swebench_confirmatory.py research/scripts/flask_solve.py"` returns 0.
- `head -1 research/scripts/assay_swebench_confirmatory.py research/scripts/flask_solve.py | grep -c SPDX` prints `2`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check research/scripts/assay_swebench_confirmatory.py research/scripts/flask_solve.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check research/scripts/assay_swebench_confirmatory.py research/scripts/flask_solve.py`
- `uv run --locked --extra dev --python 3.12 python -m py_compile research/scripts/assay_swebench_confirmatory.py`
- `uv run --locked --extra dev --python 3.12 python -m py_compile research/scripts/flask_solve.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest research/tests/swebench/test_confirmatory_runner_exception_scope.py research/tests/swebench/test_image_pull_events.py research/tests/swebench/test_per_cell_timeout.py -q -m "not realmodel and not swebench_harness"`

No test imports either script; the three test files read the runner's source by path (`research_root / "scripts" / "assay_swebench_confirmatory.py"`). No test reads `flask_solve.py` (`grep -rl flask_solve --include='*.py' tests research/tests` prints nothing at `76feb96b`), so `py_compile` is its check. No `mypy` command: `mypy` checks `src/substrate` only.

## observation contract

- The pytest command reports `10 passed`, as at `76feb96b`; both `py_compile` commands exit 0 and print nothing.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both scripts open, after the license header, with one plain sentence saying what they do, and every command above returns 0.

## notes

- Gap B of the review, entries 7 and 8 of the list in `DECK-chunk-1.md`. The sentence says what the script does when pass 1 ends (deck Settled 9); the sprint and stage citations, the environment table and the usage block go.
- Every environment variable the runner reads stays named in its code, lines 103–127 (`SWEBENCH_MODELS` through `SWEBENCH_PREPULL_IMAGES`), with its default; the `report` argument stays in `main` (line 459). The old table's default for `SWEBENCH_SCRATCH`, `process/assay_smoke/records/`, did not match the code's `process/runs/assays/smoke/records` (line 111).
- `W505` holds docstrings to 100 columns; the new lines are 98 and 96 columns.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
