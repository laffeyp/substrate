WITHDRAWN 2026-12-17 — do not build (plan, pass 1).

# Sprint 492 — `research/swebench/harness.py` and `oracles.py` import `substrate.assay_format`

```yaml
---
id: 492
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `fbddbee4`. No card before this one changes either file.

## scope

Change the import of `substrate.evaluation.assay_format` in `research/swebench/harness.py` (line 27) and `research/swebench/oracles.py` (line 13) to `substrate.assay_format`. The property to check: neither file names `substrate.evaluation`, and the SWE-bench tests that import them pass.

## prerequisites

- 485

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `research/swebench/harness.py` (352 lines)
- `research/swebench/oracles.py` (343 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the lines named below change. In `harness.py` the eight names on lines 28–35 and the `)` on line 36 stay. `test_harness_events.py` reads `harness.py`'s source for five event-kind strings; none is on the changed line.

## artifact contract

### Files created

- none

### Files modified

- `research/swebench/harness.py`
- `research/swebench/oracles.py`

### Steps

1. `research/swebench/harness.py`, line 27.

   Old:

```python
from substrate.evaluation.assay_format import (
```

   New:

```python
from substrate.assay_format import (
```

2. `research/swebench/oracles.py`, line 13.

   Old:

```python
from substrate.evaluation.assay_format import REASON_HARNESS_ERROR, Verdict, classify_reason_string
```

   New:

```python
from substrate.assay_format import REASON_HARNESS_ERROR, Verdict, classify_reason_string
```

### Content assertions

- `sh -c "! grep -q 'substrate.evaluation' research/swebench/harness.py research/swebench/oracles.py"` returns 0.
- `sed -n 27p research/swebench/harness.py` prints `from substrate.assay_format import (`.
- `sed -n 13p research/swebench/oracles.py` prints `from substrate.assay_format import REASON_HARNESS_ERROR, Verdict, classify_reason_string`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check research/swebench/harness.py research/swebench/oracles.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check research/swebench/harness.py research/swebench/oracles.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest research/tests/swebench/test_assay_swebench.py research/tests/swebench/test_harness_events.py research/tests/swebench/test_log_projection_oracle_producer_failed.py research/tests/swebench/test_solve_and_grade_topology.py -q`

No `mypy` command: the files are under `research/`.

## observation contract

- The pytest command passes as at `fbddbee4`.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both files import `substrate.assay_format`, and every command above returns 0.

## notes

- Inventory instances I9 and I10. `oracles.py:13` shortens from 99 to 88 columns; `ruff format` leaves a line under 100 as it is.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
