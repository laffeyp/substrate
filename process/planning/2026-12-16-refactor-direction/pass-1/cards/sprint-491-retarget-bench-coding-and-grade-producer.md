WITHDRAWN 2026-12-17 — do not build (plan, pass 1).

# Sprint 491 — `research/scripts/bench_coding.py` and `research/swebench/grade_producer.py` import `substrate.assay_format`

```yaml
---
id: 491
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `fbddbee4`. No card before this one changes either file.

## scope

Change the three imports of `substrate.evaluation.assay_format` in `research/scripts/bench_coding.py` (lines 45 and 141) and `research/swebench/grade_producer.py` (line 16) to `substrate.assay_format`. The property to check: neither file names `substrate.evaluation`, `bench_coding` imports, and the grade-producer tests pass.

## prerequisites

- 485

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `research/scripts/bench_coding.py` (315 lines)
- `research/swebench/grade_producer.py` (104 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the lines named below change; each keeps its indentation, the names it imports and its trailing `# noqa: E402` where it has one.

## artifact contract

### Files created

- none

### Files modified

- `research/scripts/bench_coding.py`
- `research/swebench/grade_producer.py`

### Steps

1. `research/scripts/bench_coding.py`, line 45.

   Old:

```python
from substrate.evaluation.assay_format import CellSource  # noqa: E402
```

   New:

```python
from substrate.assay_format import CellSource  # noqa: E402
```

2. `research/scripts/bench_coding.py`, line 141 (inside `_print_report`, four spaces of indentation).

   Old:

```python
    from substrate.evaluation.assay_format import read_rows
```

   New:

```python
    from substrate.assay_format import read_rows
```

3. `research/swebench/grade_producer.py`, line 16.

   Old:

```python
from substrate.evaluation.assay_format import Verdict as _V
```

   New:

```python
from substrate.assay_format import Verdict as _V
```

### Content assertions

- `sh -c "! grep -q 'substrate.evaluation' research/scripts/bench_coding.py research/swebench/grade_producer.py"` returns 0.
- `sed -n 45p research/scripts/bench_coding.py` prints `from substrate.assay_format import CellSource  # noqa: E402`.
- `sed -n 141p research/scripts/bench_coding.py` prints `    from substrate.assay_format import read_rows`.
- `sed -n 16p research/swebench/grade_producer.py` prints `from substrate.assay_format import Verdict as _V`.
- `uv run --locked --extra dev --python 3.12 python -c "import research.scripts.bench_coding as b; assert b.CellSource.RUN.value == 'run'"` returns 0. Importing the script runs no sweep: `main()` runs only under `__name__ == "__main__"`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check research/scripts/bench_coding.py research/swebench/grade_producer.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check research/scripts/bench_coding.py research/swebench/grade_producer.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest research/tests/swebench/test_grade_producer.py -q`

No `mypy` command: the files are under `research/`.

## observation contract

- The pytest command passes as at `fbddbee4`. No test imports `bench_coding.py` (`git grep -l bench_coding -- '*.py'` prints the script and two research modules that name it in text), so the import check above stands in for one.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both files import `substrate.assay_format`, and every command above returns 0.

## notes

- Inventory instances I7 (two lines) and I8.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
