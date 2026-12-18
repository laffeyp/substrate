# Sprint 523 — the assay control-plane and grader-error tests import language_models

```yaml
---
id: 523
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Models deck row +16. Written against substrate `4c110175`, where cards 369–391 are built. No unbuilt card before this one changes either file; card 494 is withdrawn, so line 23 of `test_assay_grader_error_and_qualifiers.py` stays `from substrate.evaluation.assay_format import Verdict`.

## scope

Change the three `substrate.models` imports of `research/tests/assay/test_assay_control_plane.py` and the three of `research/tests/assay/test_assay_grader_error_and_qualifiers.py` to `substrate.language_models`. The property to check: neither file names `substrate.models`, and both pass.

## prerequisites

- none (cards 375, 377 and 391 are built at `4c110175`)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `research/tests/assay/test_assay_control_plane.py` (155 lines)
- `research/tests/assay/test_assay_grader_error_and_qualifiers.py` (131 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only import lines change; no test is added, removed or skipped.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `research/tests/assay/test_assay_control_plane.py`
- `research/tests/assay/test_assay_grader_error_and_qualifiers.py`

### Steps

1. In each of the two files, replace the same three lines, at the same numbers: 24, 27 and 28. Lines 25–26 stay.

   Old (line 24):

```python
from substrate.models.model_call import ModelRequest
```

   New:

```python
from substrate.language_models.model_call import ModelRequest
```

   Old (lines 27–28):

```python
from substrate.models.deterministic_responder import DeterministicResponder
from substrate.models.model_call import ModelUsage
```

   New:

```python
from substrate.language_models.deterministic_responder import DeterministicResponder
from substrate.language_models.model_call import ModelUsage
```

2. `uv run --locked --extra dev --python 3.12 ruff format research/tests/assay/test_assay_control_plane.py research/tests/assay/test_assay_grader_error_and_qualifiers.py`.

### Content assertions

- `sh -c "! grep -q 'substrate\.models' research/tests/assay/test_assay_control_plane.py research/tests/assay/test_assay_grader_error_and_qualifiers.py"` returns 0.
- `test "$(grep -c '^from substrate\.language_models\.' research/tests/assay/test_assay_control_plane.py)" = 3` returns 0.
- `test "$(grep -c '^from substrate\.language_models\.' research/tests/assay/test_assay_grader_error_and_qualifiers.py)" = 3` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check research/tests/assay/test_assay_control_plane.py research/tests/assay/test_assay_grader_error_and_qualifiers.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check research/tests/assay/test_assay_control_plane.py research/tests/assay/test_assay_grader_error_and_qualifiers.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest research/tests/assay/test_assay_control_plane.py research/tests/assay/test_assay_grader_error_and_qualifiers.py -q`

No `mypy` command: both files are under `research/`, and `mypy` checks `src/substrate` only.

## observation contract

- The pytest command reports `10 passed`, as at `4c110175`.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both tests import from `substrate.language_models`, and every command above returns 0.

## notes

- Inventory instance M1 (importers, I-7). The assay counts `ModelUsage` envelopes by kind name, which does not change.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
