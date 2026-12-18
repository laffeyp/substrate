WITHDRAWN 2026-12-17 — do not build (plan, pass 1).

# Sprint 622 — `test_run_suite_with_salvage.py` imports `substrate.assay_format`

```yaml
---
id: 622
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `fbddbee4`. No card before this one changes the file (cards 107 and 167, built at `fbddbee4`, already changed it).

## scope

Change the import of `substrate.evaluation.assay_format` in `research/tests/assay/test_run_suite_with_salvage.py` (line 16) to `substrate.assay_format`. The property to check: the file does not name `substrate.evaluation`, and it passes. After this card and 488–498 and 621, `git grep -n 'substrate.evaluation' -- research` prints nothing.

## prerequisites

- 485
- 488–498, 621 (only for the last content assertion, which checks the whole of `research/`)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `research/tests/assay/test_run_suite_with_salvage.py` (401 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the file above

### Invariants

- `process/signals/current.json` is not modified.
- Only line 16 changes; no test is removed or skipped.

## artifact contract

### Files created

- none

### Files modified

- `research/tests/assay/test_run_suite_with_salvage.py`

### Steps

1. `research/tests/assay/test_run_suite_with_salvage.py`, line 16.

   Old:

```python
from substrate.evaluation.assay_format import CellSource, Verdict
```

   New:

```python
from substrate.assay_format import CellSource, Verdict
```

### Content assertions

- `sh -c "! grep -q 'substrate.evaluation' research/tests/assay/test_run_suite_with_salvage.py"` returns 0.
- `sed -n 16p research/tests/assay/test_run_suite_with_salvage.py` prints `from substrate.assay_format import CellSource, Verdict`.
- `sh -c "! git grep -q 'substrate.evaluation' -- research"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check research/tests/assay/test_run_suite_with_salvage.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check research/tests/assay/test_run_suite_with_salvage.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest research/tests/assay/test_run_suite_with_salvage.py -q`

No `mypy` command: the file is under `research/`.

## observation contract

- The pytest command passes as at `fbddbee4` (nine tests).
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

The test module imports `substrate.assay_format`, nothing under `research/` names `substrate.evaluation`, and every command above returns 0.

## notes

- Inventory instance I25 of `DECK-chunk-2-conformance-installation-evaluation.md` (row 500 there).
- The third assertion reads the working tree through `git grep`, which searches tracked files as they stand on disk; it needs 488–498 and 621 applied first.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 1 file, one concept.
