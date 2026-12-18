WITHDRAWN 2026-12-17 — do not build (plan, pass 1).

# Sprint 498 — `test_log_projection_oracle_producer_failed.py` and `test_solve_and_grade_topology.py` import `substrate.assay_format`

```yaml
---
id: 498
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `fbddbee4`. No card before this one changes either file.

## scope

Change the five imports of `substrate.evaluation.assay_format` in `research/tests/swebench/test_log_projection_oracle_producer_failed.py` (lines 8 and 10) and `research/tests/swebench/test_solve_and_grade_topology.py` (lines 52, 73 and 95) to `substrate.assay_format`. The property to check: neither file names `substrate.evaluation`, and both pass.

## prerequisites

- 485

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `research/tests/swebench/test_log_projection_oracle_producer_failed.py` (141 lines)
- `research/tests/swebench/test_solve_and_grade_topology.py` (108 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the lines named below change; no test is removed or skipped. The two separate imports of lines 8 and 10 stay separate: merging them is not a retarget.

## artifact contract

### Files created

- none

### Files modified

- `research/tests/swebench/test_log_projection_oracle_producer_failed.py`
- `research/tests/swebench/test_solve_and_grade_topology.py`

### Steps

1. `research/tests/swebench/test_log_projection_oracle_producer_failed.py`, line 8.

   Old:

```python
from substrate.evaluation.assay_format import Verdict
```

   New:

```python
from substrate.assay_format import Verdict
```

2. Same file, line 10, the first line of a parenthesized import of four names (lines 11–14, `)` on line 15).

   Old:

```python
from substrate.evaluation.assay_format import (
```

   New:

```python
from substrate.assay_format import (
```

3. `research/tests/swebench/test_solve_and_grade_topology.py`, lines 52, 73 and 95, each inside a test function with four spaces of indentation.

   Old (each of the three lines):

```python
    from substrate.evaluation.assay_format import Verdict
```

   New (each of the three lines):

```python
    from substrate.assay_format import Verdict
```

### Content assertions

- `sh -c "! grep -q 'substrate.evaluation' research/tests/swebench/test_log_projection_oracle_producer_failed.py research/tests/swebench/test_solve_and_grade_topology.py"` returns 0.
- `sed -n 8p research/tests/swebench/test_log_projection_oracle_producer_failed.py` prints `from substrate.assay_format import Verdict`.
- `sed -n 10p research/tests/swebench/test_log_projection_oracle_producer_failed.py` prints `from substrate.assay_format import (`.
- `test "$(sed -n '52p;73p;95p' research/tests/swebench/test_solve_and_grade_topology.py | grep -cx '    from substrate.assay_format import Verdict')" = 3` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check research/tests/swebench/test_log_projection_oracle_producer_failed.py research/tests/swebench/test_solve_and_grade_topology.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check research/tests/swebench/test_log_projection_oracle_producer_failed.py research/tests/swebench/test_solve_and_grade_topology.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest research/tests/swebench/test_log_projection_oracle_producer_failed.py research/tests/swebench/test_solve_and_grade_topology.py -q`

No `mypy` command: the files are under `research/`.

## observation contract

- The pytest command passes as at `fbddbee4`. `test_runner_and_oracle_share_the_classifier` imports `research.swebench.confirmatory`, which still imports the old path until card 499; the re-export serves it.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both files import `substrate.assay_format`, and every command above returns 0.

## notes

- Inventory instances I21 (two lines) and I22 (three lines).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
