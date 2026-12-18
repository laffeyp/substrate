WITHDRAWN 2026-12-17 — do not build (plan, pass 1).

# Sprint 488 — `research/assay/arm_measures.py` and `oracle.py` import `substrate.assay_format`

```yaml
---
id: 488
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `fbddbee4`. No card before this one changes either file.

## scope

Change the import of `substrate.evaluation.assay_format` in `research/assay/arm_measures.py` and `research/assay/oracle.py` to `substrate.assay_format`. The property to check: neither file names `substrate.evaluation`, and the tests that import them pass.

## prerequisites

- 485

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `research/assay/arm_measures.py` (107 lines)
- `research/assay/oracle.py` (91 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the lines named below change; each keeps its indentation and the names it imports.

## artifact contract

### Files created

- none

### Files modified

- `research/assay/arm_measures.py`
- `research/assay/oracle.py`

### Steps

1. `research/assay/arm_measures.py`, line 13 (inside `cell_passed`, four spaces of indentation).

   Old:

```python
    from substrate.evaluation.assay_format import Verdict
```

   New:

```python
    from substrate.assay_format import Verdict
```

2. `research/assay/oracle.py`, line 12.

   Old:

```python
from substrate.evaluation.assay_format import Verdict
```

   New:

```python
from substrate.assay_format import Verdict
```

### Content assertions

- `sh -c "! grep -q 'substrate.evaluation' research/assay/arm_measures.py research/assay/oracle.py"` returns 0.
- `sed -n 13p research/assay/arm_measures.py` prints `    from substrate.assay_format import Verdict`.
- `sed -n 12p research/assay/oracle.py` prints `from substrate.assay_format import Verdict`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check research/assay/arm_measures.py research/assay/oracle.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check research/assay/arm_measures.py research/assay/oracle.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest research/tests/assay/test_assay_report_reproduction.py research/tests/assay/test_assay_oracle.py research/tests/assay/test_assay_report_arm_fields.py -q`

No `mypy` command: the files are under `research/`, and `mypy` checks `src/substrate` only.

## observation contract

- The pytest command passes as at `fbddbee4`. `test_assay_report_reproduction.py` imports `research.assay.arm_measures`; all three import `research.assay.oracle`.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both files import `substrate.assay_format`, and every command above returns 0.

## notes

- Inventory instances I1 and I2.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
