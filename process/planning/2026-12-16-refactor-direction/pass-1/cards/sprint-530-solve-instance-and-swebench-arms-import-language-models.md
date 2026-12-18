# Sprint 530 — the solve-instance script and the SWE-bench arms import language_models

```yaml
---
id: 530
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Models deck row +23. Written against substrate `fbddbee4` as cards 369–391 leave it. Card 159, merged at `fbddbee4`, gave `solve_instance.py` its docstring; no card changes `research/swebench/arms.py`.

## scope

Change the `substrate.models` import of `research/scripts/solve_instance.py` and of `research/swebench/arms.py` to `substrate.language_models`; `arms.py` then takes `SemaphorePool` from `substrate.language_models.rate_limit`, the copy card 379 made. The property to check: neither file names `substrate.models`, the arms tests pass, and the script compiles.

## prerequisites

- 391 (and through it 379, 385)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `research/scripts/solve_instance.py` (131 lines)
- `research/swebench/arms.py` (128 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only one import line changes in each file; no function body changes.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `research/scripts/solve_instance.py`
- `research/swebench/arms.py`

### Steps

1. In `research/scripts/solve_instance.py`, replace line 20.

   Old:

```python
from substrate.models.ollama.responder import OllamaResponder  # noqa: E402
```

   New:

```python
from substrate.language_models.ollama.responder import OllamaResponder  # noqa: E402
```

2. In `research/swebench/arms.py`, replace line 17.

   Old:

```python
from substrate.models.rate_limit import SemaphorePool
```

   New:

```python
from substrate.language_models.rate_limit import SemaphorePool
```

3. `uv run --locked --extra dev --python 3.12 ruff format research/scripts/solve_instance.py research/swebench/arms.py`.

### Content assertions

- `sh -c "! grep -q 'substrate\.models' research/scripts/solve_instance.py research/swebench/arms.py"` returns 0.
- `sed -n 17p research/swebench/arms.py` prints `from substrate.language_models.rate_limit import SemaphorePool`.
- `uv run --locked --extra dev --python 3.12 python -c "import research.swebench.arms as a, substrate.language_models.rate_limit as r; assert a.SemaphorePool is r.SemaphorePool"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check research/scripts/solve_instance.py research/swebench/arms.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check research/scripts/solve_instance.py research/swebench/arms.py`
- `uv run --locked --extra dev --python 3.12 python -m py_compile research/scripts/solve_instance.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest research/tests/swebench/test_assay_swebench_suite.py research/tests/swebench/test_solve_and_grade_arm_and_suite.py -q`

No `mypy` command: both files are under `research/`, and `mypy` checks `src/substrate` only.

## observation contract

- The pytest command reports `8 passed`, as at `fbddbee4`; these are the two test modules that import `research.swebench.arms`. `py_compile` prints nothing: `solve_instance.py` imports `datasets`, which the dev environment does not install, and needs Docker and a live model, and no test imports it.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

The script and the arms module import from `substrate.language_models`, and every command above returns 0.

## notes

- Inventory instance M1 (importers, I-7); deck Settled M3.
- `arms.py` builds a `SemaphorePool` and hands it to `research.swebench.matrix.wrap_ollama`, which wraps each model in a `RateLimitedResponder`. Until card 561 (row +25) retargets `matrix.py`, that wrapper may come from the old `substrate.models.rate_limit` while the pool comes from the new copy. `RateLimitedResponder` only calls `gates.semaphore_for(key, cap)` on the pool (`rate_limit.py`, line 102 at `fbddbee4`), so either pool works; `research/` is not type-checked.
- With this card, 502, 503, 531 and 561, nothing imports the old `substrate.models.rate_limit`; its removal is row +44.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
