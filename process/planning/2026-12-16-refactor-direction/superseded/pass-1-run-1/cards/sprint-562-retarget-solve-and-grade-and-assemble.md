# Sprint 562 — retarget the solve-and-grade topology and the solver's assembly to language_models

```yaml
---
id: 562
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Models deck row +26. Written against substrate `fbddbee4` as cards 369–391 leave it; no earlier card changes either file.

## scope

Change the `substrate.models.` imports of `research/swebench/solve_and_grade.py` and `research/swebench/solver/assemble.py` to `substrate.language_models.`. The property to check: neither file names `substrate.models`, and the solve-and-grade and solver tests pass.

## prerequisites

- 391 (and through it 375 and 377: `substrate.language_models.model_call`, `.deterministic_responder`)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `research/swebench/solve_and_grade.py` (76 lines)
- `research/swebench/solver/assemble.py` (267 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only import lines change; no function body changes beyond the import inside `swebench_repair_topology`.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `research/swebench/solve_and_grade.py`
- `research/swebench/solver/assemble.py`

### Steps

1. In `research/swebench/solve_and_grade.py`, replace line 16.

   Old:

```python
from substrate.models.model_call import Responder
```

   New:

```python
from substrate.language_models.model_call import Responder
```

2. In `research/swebench/solver/assemble.py`, replace line 45.

   Old:

```python
from substrate.models.model_call import ModelUsage, Responder
```

   New:

```python
from substrate.language_models.model_call import ModelUsage, Responder
```

3. In the same file, replace line 187 (eight spaces of indent, inside `swebench_repair_topology`).

   Old:

```python
        from substrate.models.deterministic_responder import DeterministicResponder
```

   New:

```python
        from substrate.language_models.deterministic_responder import DeterministicResponder
```

4. `uv run --locked --extra dev --python 3.12 ruff format research/swebench/solve_and_grade.py research/swebench/solver/assemble.py`.

### Content assertions

- `sh -c "! grep -q 'substrate\.models' research/swebench/solve_and_grade.py research/swebench/solver/assemble.py"` returns 0.
- `grep -c 'from substrate\.language_models\.' research/swebench/solver/assemble.py` prints `2`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check research/swebench/solve_and_grade.py research/swebench/solver/assemble.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check research/swebench/solve_and_grade.py research/swebench/solver/assemble.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest research/tests/swebench/test_solve_and_grade_topology.py research/tests/swebench/solver/test_swebench_solver.py research/tests/swebench/solver/test_swebench_repair_topology_dual_mode.py -q`

No `mypy` command: the files are under `research/`, which `mypy` does not check (`pyproject.toml`, `files = ["src/substrate"]`), as cards 488–492 do.

## observation contract

- No record changes by design. The run records, the full suite and the project-wide gates run at chunk close (checklist G), not in this card (direction 25).

## done criteria

Both modules import from `substrate.language_models`, and every command above returns 0.

## notes

- Inventory instance M1 (importers), I-7.
- `DeterministicResponder` is one class at both paths (card 377), so the topology's default responders are unchanged.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
