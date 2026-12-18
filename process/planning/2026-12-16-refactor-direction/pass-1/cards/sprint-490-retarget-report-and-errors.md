WITHDRAWN 2026-12-17 — do not build (plan, pass 1).

# Sprint 490 — `research/assay/report.py` and `research/swebench/errors.py` import `substrate.assay_format`

```yaml
---
id: 490
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `fbddbee4`. No card before this one changes either file.

## scope

Change the three imports of `substrate.evaluation.assay_format` in `research/assay/report.py` (lines 21 and 183) and `research/swebench/errors.py` (line 7) to `substrate.assay_format`. The property to check: neither file names `substrate.evaluation`, and the tests that reach them pass.

## prerequisites

- 485

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `research/assay/report.py` (323 lines)
- `research/swebench/errors.py` (51 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the lines named below change; each keeps its indentation and the names it imports. In `errors.py` the five names on lines 8–12 and the `)` on line 13 stay.

## artifact contract

### Files created

- none

### Files modified

- `research/assay/report.py`
- `research/swebench/errors.py`

### Steps

1. `research/assay/report.py`, line 21.

   Old:

```python
from substrate.evaluation.assay_format import REASON_HARNESS_ERROR
```

   New:

```python
from substrate.assay_format import REASON_HARNESS_ERROR
```

2. `research/assay/report.py`, line 183 (inside `build_report`, eight spaces of indentation).

   Old:

```python
        from substrate.evaluation.assay_format import Verdict as _V
```

   New:

```python
        from substrate.assay_format import Verdict as _V
```

3. `research/swebench/errors.py`, line 7.

   Old:

```python
from substrate.evaluation.assay_format import (
```

   New:

```python
from substrate.assay_format import (
```

### Content assertions

- `sh -c "! grep -q 'substrate.evaluation' research/assay/report.py research/swebench/errors.py"` returns 0.
- `sed -n 21p research/assay/report.py` prints `from substrate.assay_format import REASON_HARNESS_ERROR`.
- `sed -n 183p research/assay/report.py` prints `        from substrate.assay_format import Verdict as _V`.
- `sed -n 7p research/swebench/errors.py` prints `from substrate.assay_format import (`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check research/assay/report.py research/swebench/errors.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check research/assay/report.py research/swebench/errors.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest research/tests/assay/test_assay_report_unpublishable.py research/tests/assay/test_assay_stats.py research/tests/swebench/test_confirmatory_runner_exception_scope.py -q`

No `mypy` command: the files are under `research/`.

## observation contract

- The pytest command passes as at `fbddbee4`. The first two modules import `research.assay.report`; `test_confirmatory_runner_exception_scope.py` reaches `research.swebench.errors` through `research.swebench.confirmatory:24`.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both files import `substrate.assay_format`, and every command above returns 0.

## notes

- Inventory instances I5 (two lines) and I6.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
