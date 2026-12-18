# Sprint 524 — the real-model assay and SWE-bench localize tests import language_models

```yaml
---
id: 524
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Models deck row +17. Written against substrate `fbddbee4` as cards 369–391 leave it. Cards 107 and 108, 169, merged at `fbddbee4`, changed these files earlier; no pending card changes either file.

## scope

Change the `substrate.models` imports of `research/tests/assay/test_assay_realmodel.py` and `research/tests/swebench/solver/test_swebench_localize.py` to `substrate.language_models`. The property to check: neither file names `substrate.models`, and both pass or skip as they do before the card.

## prerequisites

- 391 (and through it 375, 377, 385)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `research/tests/assay/test_assay_realmodel.py` (121 lines)
- `research/tests/swebench/solver/test_swebench_localize.py` (66 lines)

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

- `research/tests/assay/test_assay_realmodel.py`
- `research/tests/swebench/solver/test_swebench_localize.py`

### Steps

1. In `research/tests/assay/test_assay_realmodel.py`, replace line 32 and lines 35–36. Lines 33–34 stay.

   Old (line 32):

```python
from substrate.models.model_call import ModelRequest
```

   New:

```python
from substrate.language_models.model_call import ModelRequest
```

   Old (lines 35–36):

```python
from substrate.models.ollama.responder import OllamaResponder
from substrate.models.model_call import ModelUsage
```

   New:

```python
from substrate.language_models.ollama.responder import OllamaResponder
from substrate.language_models.model_call import ModelUsage
```

2. In `research/tests/swebench/solver/test_swebench_localize.py`, replace lines 11–12.

   Old:

```python
from substrate.models.deterministic_responder import DeterministicResponder
from substrate.models.model_call import ModelUsage
```

   New:

```python
from substrate.language_models.deterministic_responder import DeterministicResponder
from substrate.language_models.model_call import ModelUsage
```

3. `uv run --locked --extra dev --python 3.12 ruff format research/tests/assay/test_assay_realmodel.py research/tests/swebench/solver/test_swebench_localize.py`.

### Content assertions

- `sh -c "! grep -q 'substrate\.models' research/tests/assay/test_assay_realmodel.py research/tests/swebench/solver/test_swebench_localize.py"` returns 0.
- `grep -c '^from substrate\.language_models\.' research/tests/assay/test_assay_realmodel.py` prints `3`.
- `grep -c '^from substrate\.language_models\.' research/tests/swebench/solver/test_swebench_localize.py` prints `2`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check research/tests/assay/test_assay_realmodel.py research/tests/swebench/solver/test_swebench_localize.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check research/tests/assay/test_assay_realmodel.py research/tests/swebench/solver/test_swebench_localize.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest research/tests/assay/test_assay_realmodel.py research/tests/swebench/solver/test_swebench_localize.py -q`

No `mypy` command: both files are under `research/`, and `mypy` checks `src/substrate` only.

## observation contract

- The outcome depends on the machine, as before the card. On the machine the card was written on, with `qwen2.5:7b-instruct` on a reachable Ollama, the command reported `6 passed` at `fbddbee4`: two real-model assay tests and four localize tests. Without the model the two real-model tests skip themselves (`4 passed, 2 skipped`). Either result exits 0; the builder reports which it saw.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both tests import from `substrate.language_models`, and every command above returns 0.

## notes

- Inventory instance M1 (importers, I-7).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
