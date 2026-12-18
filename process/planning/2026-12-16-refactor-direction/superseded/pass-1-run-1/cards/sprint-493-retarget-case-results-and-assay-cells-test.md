WITHDRAWN 2026-12-17 — do not build (plan, pass 1).

# Sprint 493 — `research/tests/assay/case_results.py` and `test_assay_cells.py` import `substrate.assay_format`

```yaml
---
id: 493
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `fbddbee4`. No card before this one changes either file.

## scope

Change the import of `substrate.evaluation.assay_format` in `research/tests/assay/case_results.py` (line 6) and `research/tests/assay/test_assay_cells.py` (line 20) to `substrate.assay_format`. The property to check: neither file names `substrate.evaluation`, and the tests that use them pass.

## prerequisites

- 485

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `research/tests/assay/case_results.py` (68 lines)
- `research/tests/assay/test_assay_cells.py` (358 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the lines named below change; no test is removed or skipped. In `test_assay_cells.py` the five names on lines 21–25 and the `)` on line 26 stay.

## artifact contract

### Files created

- none

### Files modified

- `research/tests/assay/case_results.py`
- `research/tests/assay/test_assay_cells.py`

### Steps

1. `research/tests/assay/case_results.py`, line 6.

   Old:

```python
from substrate.evaluation.assay_format import Verdict
```

   New:

```python
from substrate.assay_format import Verdict
```

2. `research/tests/assay/test_assay_cells.py`, line 20.

   Old:

```python
from substrate.evaluation.assay_format import (
```

   New:

```python
from substrate.assay_format import (
```

### Content assertions

- `sh -c "! grep -q 'substrate.evaluation' research/tests/assay/case_results.py research/tests/assay/test_assay_cells.py"` returns 0.
- `sed -n 6p research/tests/assay/case_results.py` prints `from substrate.assay_format import Verdict`.
- `sed -n 20p research/tests/assay/test_assay_cells.py` prints `from substrate.assay_format import (`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check research/tests/assay/case_results.py research/tests/assay/test_assay_cells.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check research/tests/assay/case_results.py research/tests/assay/test_assay_cells.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest research/tests/assay/test_assay_cells.py research/tests/assay/test_assay_report_arm_fields.py research/tests/assay/test_assay_report_unpublishable.py research/tests/assay/test_assay_report_reproduction.py -q`

No `mypy` command: the files are under `research/`.

## observation contract

- The pytest command passes as at `fbddbee4`. The last three modules import `research.tests.assay.case_results`.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both files import `substrate.assay_format`, and every command above returns 0.

## notes

- Inventory instances I11 and I12.
- `case_results.py` has no module docstring; it is not a file of this chunk, and it is listed in the deck under "Seen outside the chunk".

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
