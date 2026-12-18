# Sprint 531 — the confirmatory runner and the container agent import language_models

```yaml
---
id: 531
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Models deck row +24. Written against substrate `fbddbee4` as cards 369–391 leave it. Card 160, merged at `fbddbee4`, gave `container_agent.py` its docstring. No written card changes `research/swebench/confirmatory.py`; the unwritten card 499 (evaluation deck) changes its line 15 in place, which leaves line 31 where it is, so this card holds whichever of the two runs first.

## scope

Change the `substrate.models` import of `research/swebench/confirmatory.py` and of `research/swebench/container_agent.py` to `substrate.language_models`. `confirmatory.py` takes `ProviderRateLimited` from `substrate.language_models.exceptions` and `SemaphorePool` from `substrate.language_models.rate_limit`, on two lines. The property to check: neither file names `substrate.models`, and the tests that import them pass.

## prerequisites

- 391 (and through it 369, 375, 379)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `research/swebench/confirmatory.py` (397 lines)
- `research/swebench/container_agent.py` (127 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only import lines change; no function body changes. `classify_cell_error` still maps a `ProviderRateLimited` to `REASON_RATE_LIMITED`: the class is the one at both paths (cards 369, 371, 379).
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `research/swebench/confirmatory.py`
- `research/swebench/container_agent.py`

### Steps

1. In `research/swebench/confirmatory.py`, replace line 31.

   Old:

```python
from substrate.models.rate_limit import ProviderRateLimited, SemaphorePool
```

   New (two lines):

```python
from substrate.language_models.exceptions import ProviderRateLimited
from substrate.language_models.rate_limit import SemaphorePool
```

   Line 32, `from research.swebench.solver.firewall import FirewallViolation`, stays and becomes line 33. The file becomes 398 lines.

2. In `research/swebench/container_agent.py`, replace line 11.

   Old:

```python
from substrate.models.model_call import ModelRequest, ModelResponse
```

   New:

```python
from substrate.language_models.model_call import ModelRequest, ModelResponse
```

3. `uv run --locked --extra dev --python 3.12 ruff format research/swebench/confirmatory.py research/swebench/container_agent.py`.

### Content assertions

- `sh -c "! grep -q 'substrate\.models' research/swebench/confirmatory.py research/swebench/container_agent.py"` returns 0.
- `grep -c '^from substrate\.language_models\.' research/swebench/confirmatory.py` prints `2`.
- `test "$(wc -l < research/swebench/confirmatory.py | tr -d ' ')" = 398` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "import research.swebench.confirmatory as c, substrate.language_models.exceptions as x; assert c.ProviderRateLimited is x.ProviderRateLimited and c.classify_cell_error(x.ProviderRateLimited('k', 1)) == ('rate_limited', False)"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check research/swebench/confirmatory.py research/swebench/container_agent.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check research/swebench/confirmatory.py research/swebench/container_agent.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest research/tests/swebench/test_confirmatory_runner_exception_scope.py research/tests/swebench/test_log_projection_oracle_producer_failed.py research/tests/swebench/test_assay_swebench_agent.py -q`

No `mypy` command: both files are under `research/`, and `mypy` checks `src/substrate` only.

## observation contract

- The pytest command reports `15 passed`, as at `fbddbee4`. The first two modules import `research.swebench.confirmatory`; the third imports `research.swebench.container_agent`. None starts Docker.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both modules import from `substrate.language_models`, `confirmatory.py` takes its exception from the exceptions module, and every command above returns 0.

## notes

- Inventory instance M1 (importers, I-7); deck "Not written": a retarget takes exception names from the exceptions modules. `research/swebench/confirmatory.py:31` is the importer card 371's note names.
- `confirmatory.py` passes its `SemaphorePool` to `swebench_solver_arm`, `swebench_repair_arm` and `swebench_solve_and_grade_arm`; card 530's note on the pool applies here too.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
