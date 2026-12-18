# Sprint 526 — the SWE-bench solver and assay-host tests import language_models

```yaml
---
id: 526
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Models deck row +19. Written against substrate `fbddbee4` as cards 369–391 leave it. Card 171, merged at `fbddbee4`, gave `test_swebench_solver.py` its docstring; no card changes `test_assay_swebench_host.py`.

## scope

Change the `substrate.models` import of `research/tests/swebench/solver/test_swebench_solver.py` and of `research/tests/swebench/test_assay_swebench_host.py` to `substrate.language_models`. The property to check: neither file names `substrate.models`, and both pass.

## prerequisites

- 391 (and through it 375)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `research/tests/swebench/solver/test_swebench_solver.py` (176 lines)
- `research/tests/swebench/test_assay_swebench_host.py` (31 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only one import line changes in each file; no test is added, removed or skipped.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `research/tests/swebench/solver/test_swebench_solver.py`
- `research/tests/swebench/test_assay_swebench_host.py`

### Steps

1. In `research/tests/swebench/solver/test_swebench_solver.py`, replace line 8, and in `research/tests/swebench/test_assay_swebench_host.py`, replace line 6. Both lines read the same.

   Old:

```python
from substrate.models.model_call import ModelRequest, ModelResponse, ModelUsage
```

   New:

```python
from substrate.language_models.model_call import ModelRequest, ModelResponse, ModelUsage
```

2. `uv run --locked --extra dev --python 3.12 ruff format research/tests/swebench/solver/test_swebench_solver.py research/tests/swebench/test_assay_swebench_host.py`.

### Content assertions

- `sh -c "! grep -q 'substrate\.models' research/tests/swebench/solver/test_swebench_solver.py research/tests/swebench/test_assay_swebench_host.py"` returns 0.
- `sed -n 8p research/tests/swebench/solver/test_swebench_solver.py` prints `from substrate.language_models.model_call import ModelRequest, ModelResponse, ModelUsage`.
- `sed -n 6p research/tests/swebench/test_assay_swebench_host.py` prints `from substrate.language_models.model_call import ModelRequest, ModelResponse, ModelUsage`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check research/tests/swebench/solver/test_swebench_solver.py research/tests/swebench/test_assay_swebench_host.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check research/tests/swebench/solver/test_swebench_solver.py research/tests/swebench/test_assay_swebench_host.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest research/tests/swebench/solver/test_swebench_solver.py research/tests/swebench/test_assay_swebench_host.py -q`

No `mypy` command: both files are under `research/`, and `mypy` checks `src/substrate` only.

## observation contract

- The pytest command reports `6 passed`, as at `fbddbee4`.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both tests import from `substrate.language_models`, and every command above returns 0.

## notes

- Inventory instance M1 (importers, I-7). Card 561 (row +25) also runs `test_assay_swebench_host.py`; it changes `research/swebench/host.py`, not this test.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
