WITHDRAWN 2026-12-17 — do not build (plan, pass 1).

# Sprint 494 — `test_assay_coding.py` and `test_assay_grader_error_and_qualifiers.py` import `substrate.assay_format`

```yaml
---
id: 494
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `fbddbee4`. No card before this one changes either file.

## scope

Change the import of `substrate.evaluation.assay_format` in `research/tests/assay/test_assay_coding.py` (line 59) and `research/tests/assay/test_assay_grader_error_and_qualifiers.py` (line 23) to `substrate.assay_format`. The property to check: neither file names `substrate.evaluation`, and both pass.

## prerequisites

- 485

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `research/tests/assay/test_assay_coding.py` (151 lines)
- `research/tests/assay/test_assay_grader_error_and_qualifiers.py` (131 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the lines named below change; no test is removed or skipped.

## artifact contract

### Files created

- none

### Files modified

- `research/tests/assay/test_assay_coding.py`
- `research/tests/assay/test_assay_grader_error_and_qualifiers.py`

### Steps

1. `research/tests/assay/test_assay_coding.py`, line 59 (inside `test_provenance_detects_a_tampered_margin`, four spaces of indentation).

   Old:

```python
    from substrate.evaluation.assay_format import provenance_status
```

   New:

```python
    from substrate.assay_format import provenance_status
```

2. `research/tests/assay/test_assay_grader_error_and_qualifiers.py`, line 23.

   Old:

```python
from substrate.evaluation.assay_format import Verdict
```

   New:

```python
from substrate.assay_format import Verdict
```

### Content assertions

- `sh -c "! grep -q 'substrate.evaluation' research/tests/assay/test_assay_coding.py research/tests/assay/test_assay_grader_error_and_qualifiers.py"` returns 0.
- `sed -n 59p research/tests/assay/test_assay_coding.py` prints `    from substrate.assay_format import provenance_status`.
- `sed -n 23p research/tests/assay/test_assay_grader_error_and_qualifiers.py` prints `from substrate.assay_format import Verdict`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check research/tests/assay/test_assay_coding.py research/tests/assay/test_assay_grader_error_and_qualifiers.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check research/tests/assay/test_assay_coding.py research/tests/assay/test_assay_grader_error_and_qualifiers.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest research/tests/assay/test_assay_coding.py research/tests/assay/test_assay_grader_error_and_qualifiers.py -q`

No `mypy` command: the files are under `research/`.

## observation contract

- The pytest command passes as at `fbddbee4`.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both files import `substrate.assay_format`, and every command above returns 0.

## notes

- Inventory instances I13 and I14.
- `test_assay_coding.py`'s docstring (line 3) cites "Sprint (review cracks 1, 2, 6)"; not this chunk's file, listed in the deck under "Seen outside the chunk".

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
