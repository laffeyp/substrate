# Sprint 563 — retarget the solver's localize and repair phases to language_models

```yaml
---
id: 563
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Models deck row +27. Written against substrate `fbddbee4` as cards 369–391 leave it; no earlier card changes either file.

## scope

Change the `substrate.models.model_call` import of `research/swebench/solver/localize.py` and `research/swebench/solver/repair.py` to `substrate.language_models.model_call`. The property to check: neither file names `substrate.models`, and the localize and repair tests pass.

## prerequisites

- 391 (and through it 375: `substrate.language_models.model_call`)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `research/swebench/solver/localize.py` (78 lines)
- `research/swebench/solver/repair.py` (123 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only one import line in each file changes.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `research/swebench/solver/localize.py`
- `research/swebench/solver/repair.py`

### Steps

1. In `research/swebench/solver/localize.py`, replace line 11.

   Old:

```python
from substrate.models.model_call import Responder, ModelRequest
```

   New:

```python
from substrate.language_models.model_call import Responder, ModelRequest
```

2. In `research/swebench/solver/repair.py`, replace line 28.

   Old:

```python
from substrate.models.model_call import Responder, ModelRequest
```

   New:

```python
from substrate.language_models.model_call import Responder, ModelRequest
```

3. `uv run --locked --extra dev --python 3.12 ruff format research/swebench/solver/localize.py research/swebench/solver/repair.py`.

### Content assertions

- `sh -c "! grep -q 'substrate\.models' research/swebench/solver/localize.py research/swebench/solver/repair.py"` returns 0.
- `grep -c '^from substrate\.language_models\.model_call import Responder, ModelRequest$' research/swebench/solver/localize.py research/swebench/solver/repair.py` prints `research/swebench/solver/localize.py:1` and `research/swebench/solver/repair.py:1`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check research/swebench/solver/localize.py research/swebench/solver/repair.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check research/swebench/solver/localize.py research/swebench/solver/repair.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest research/tests/swebench/solver/test_swebench_localize.py research/tests/swebench/solver/test_swebench_repair.py research/tests/swebench/solver/test_swebench_solver.py -q`

No `mypy` command: the files are under `research/`, which `mypy` does not check (`pyproject.toml`, `files = ["src/substrate"]`), as cards 488–492 do.

## observation contract

- No record changes by design. The run records, the full suite and the project-wide gates run at chunk close (checklist G), not in this card (direction 25).

## done criteria

Both modules import from `substrate.language_models.model_call`, and every command above returns 0.

## notes

- Inventory instance M1 (importers), I-7.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
