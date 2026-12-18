# Sprint 561 — retarget the SWE-bench host and matrix modules to language_models

```yaml
---
id: 561
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Models deck row +25. Written against substrate `fbddbee4` as cards 369–391 leave it; no earlier card changes either file.

## scope

Change the `substrate.models.` imports of `research/swebench/host.py` and `research/swebench/matrix.py` to `substrate.language_models.`, the package that holds the modules since cards 375, 379 and 385. The property to check: neither file names `substrate.models`, and the SWE-bench host, matrix and solve-and-grade-arm tests pass.

## prerequisites

- 391 (and through it 375, 379, 385: `substrate.language_models.model_call`, `.rate_limit`, `.ollama.responder`)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `research/swebench/host.py` (84 lines)
- `research/swebench/matrix.py` (288 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only import lines change; no function body changes.
- `matrix.py` now takes `OllamaQuota`, `ProviderQuota`, `RateLimitedResponder` and `SemaphorePool` from `substrate.language_models.rate_limit`, the copy card 379 made; the old `substrate.models.rate_limit` stays until card 580 removes it (deck Settled M3).
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `research/swebench/host.py`
- `research/swebench/matrix.py`

### Steps

1. In `research/swebench/host.py`, replace line 22.

   Old:

```python
from substrate.models.model_call import ModelRequest, ModelResponse
```

   New:

```python
from substrate.language_models.model_call import ModelRequest, ModelResponse
```

2. In `research/swebench/matrix.py`, replace lines 35–37.

   Old:

```python
from substrate.models.model_call import Responder
from substrate.models.ollama.responder import OllamaResponder
from substrate.models.rate_limit import (
```

   New:

```python
from substrate.language_models.model_call import Responder
from substrate.language_models.ollama.responder import OllamaResponder
from substrate.language_models.rate_limit import (
```

   Lines 38–42 (the four names and the closing parenthesis) stay.

3. `uv run --locked --extra dev --python 3.12 ruff format research/swebench/host.py research/swebench/matrix.py`.

### Content assertions

- `sh -c "! grep -q 'substrate\.models' research/swebench/host.py research/swebench/matrix.py"` returns 0.
- `grep -c '^from substrate\.language_models\.' research/swebench/matrix.py` prints `3`.
- `uv run --locked --extra dev --python 3.12 python -c "import research.swebench.matrix as m, substrate.language_models.rate_limit as r, substrate.language_models.ollama.responder as o; assert m.SemaphorePool is r.SemaphorePool and m.OllamaResponder is o.OllamaResponder"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check research/swebench/host.py research/swebench/matrix.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check research/swebench/host.py research/swebench/matrix.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest research/tests/swebench/test_assay_swebench_host.py research/tests/swebench/test_assay_swebench_matrix.py research/tests/swebench/test_container_solve_and_grade_arm.py -q`

No `mypy` command: the files are under `research/`, which `mypy` does not check (`pyproject.toml`, `files = ["src/substrate"]`), as cards 488–492 do.

## observation contract

- No record changes by design. The run records, the full suite and the project-wide gates run at chunk close (checklist G), not in this card (direction 25).

## done criteria

Both modules import from `substrate.language_models`, and every command above returns 0.

## notes

- Inventory instance M1 (importers), I-7.
- `research/swebench/arms.py` (row +23, card 530) passes its own `SemaphorePool` to `swebench_repair_arm`; until that card runs the pool may come from the old copy. The function only stores and passes the pool on, so either copy works.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
