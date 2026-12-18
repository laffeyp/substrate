WITHDRAWN 2026-12-17 — do not build (plan, pass 1).

# Sprint 489 — `research/assay/cells.py` and `run.py` import `substrate.assay_format`

```yaml
---
id: 489
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `fbddbee4`. No card before this one changes either file.

## scope

Change the import of `substrate.evaluation.assay_format` in `research/assay/cells.py` and `research/assay/run.py` to `substrate.assay_format`. The property to check: neither file names `substrate.evaluation`, and the tests that import them pass.

## prerequisites

- 485

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `research/assay/cells.py` (194 lines)
- `research/assay/run.py` (255 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the lines named below change. In `cells.py` the nine imported names on lines 20–28 and the closing `)` on line 29 stay.

## artifact contract

### Files created

- none

### Files modified

- `research/assay/cells.py`
- `research/assay/run.py`

### Steps

1. `research/assay/cells.py`, line 19, the first line of a parenthesized import of nine names.

   Old:

```python
from substrate.evaluation.assay_format import (
```

   New:

```python
from substrate.assay_format import (
```

2. `research/assay/run.py`, line 19.

   Old:

```python
from substrate.evaluation.assay_format import CellSource, Verdict
```

   New:

```python
from substrate.assay_format import CellSource, Verdict
```

### Content assertions

- `sh -c "! grep -q 'substrate.evaluation' research/assay/cells.py research/assay/run.py"` returns 0.
- `sed -n 19p research/assay/cells.py` prints `from substrate.assay_format import (`.
- `sed -n 19p research/assay/run.py` prints `from substrate.assay_format import CellSource, Verdict`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check research/assay/cells.py research/assay/run.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check research/assay/cells.py research/assay/run.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest research/tests/assay/test_assay_cells.py research/tests/assay/test_run_suite_with_salvage.py research/tests/assay/test_assay_report_reproduction.py -q`

No `mypy` command: the files are under `research/`.

## observation contract

- The pytest command passes as at `fbddbee4`. `test_assay_cells.py` imports `research.assay.cells`; the other two import `research.assay.run`.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both files import `substrate.assay_format`, and every command above returns 0.

## notes

- Inventory instances I3 and I4.
- `cells.py`'s docstring (lines 3–10) names "the substrate-ui server" and is several paragraphs long; it is not this card's concern, and `cells.py` is not a file of this chunk. It is listed in the deck under "Seen outside the chunk".

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
