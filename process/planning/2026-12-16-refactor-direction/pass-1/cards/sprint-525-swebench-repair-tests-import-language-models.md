# Sprint 525 — the SWE-bench repair tests import language_models

```yaml
---
id: 525
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Models deck row +18. Written against substrate `fbddbee4` as cards 369–391 leave it. Cards 169 and 170, merged at `fbddbee4`, changed these files earlier; no pending card changes either file.

## scope

Change the `substrate.models` imports of `research/tests/swebench/solver/test_swebench_repair.py` and `research/tests/swebench/solver/test_swebench_repair_topology_dual_mode.py` to `substrate.language_models`. The property to check: neither file names `substrate.models`, and both pass.

## prerequisites

- 391 (and through it 375, 377)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `research/tests/swebench/solver/test_swebench_repair.py` (117 lines)
- `research/tests/swebench/solver/test_swebench_repair_topology_dual_mode.py` (79 lines)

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

- `research/tests/swebench/solver/test_swebench_repair.py`
- `research/tests/swebench/solver/test_swebench_repair_topology_dual_mode.py`

### Steps

1. In `research/tests/swebench/solver/test_swebench_repair.py`, replace line 8 and line 14.

   Old (line 8):

```python
from substrate.models.model_call import ModelRequest, ModelResponse, ModelUsage
```

   New:

```python
from substrate.language_models.model_call import ModelRequest, ModelResponse, ModelUsage
```

   Old (line 14):

```python
from substrate.models.deterministic_responder import DeterministicResponder
```

   New:

```python
from substrate.language_models.deterministic_responder import DeterministicResponder
```

2. In `research/tests/swebench/solver/test_swebench_repair_topology_dual_mode.py`, replace line 62, indented four spaces (an import inside `test_responders_explicit_list_still_works`).

   Old:

```python
    from substrate.models.deterministic_responder import DeterministicResponder
```

   New:

```python
    from substrate.language_models.deterministic_responder import DeterministicResponder
```

3. `uv run --locked --extra dev --python 3.12 ruff format research/tests/swebench/solver/test_swebench_repair.py research/tests/swebench/solver/test_swebench_repair_topology_dual_mode.py`.

### Content assertions

- `sh -c "! grep -q 'substrate\.models' research/tests/swebench/solver/test_swebench_repair.py research/tests/swebench/solver/test_swebench_repair_topology_dual_mode.py"` returns 0.
- `grep -c '^from substrate\.language_models\.' research/tests/swebench/solver/test_swebench_repair.py` prints `2`.
- `sed -n 62p research/tests/swebench/solver/test_swebench_repair_topology_dual_mode.py` prints `    from substrate.language_models.deterministic_responder import DeterministicResponder`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check research/tests/swebench/solver/test_swebench_repair.py research/tests/swebench/solver/test_swebench_repair_topology_dual_mode.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check research/tests/swebench/solver/test_swebench_repair.py research/tests/swebench/solver/test_swebench_repair_topology_dual_mode.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest research/tests/swebench/solver/test_swebench_repair.py research/tests/swebench/solver/test_swebench_repair_topology_dual_mode.py -q`

No `mypy` command: both files are under `research/`, and `mypy` checks `src/substrate` only.

## observation contract

- The pytest command reports `4 passed`, as at `fbddbee4`.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both tests import from `substrate.language_models`, and every command above returns 0.

## notes

- Inventory instance M1 (importers, I-7). `research/swebench/solver/assemble.py` and `repair.py`, which these tests reach, are retargeted in rows +26 and +27 (cards 562, 563); the names are the same objects at both paths until then.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
