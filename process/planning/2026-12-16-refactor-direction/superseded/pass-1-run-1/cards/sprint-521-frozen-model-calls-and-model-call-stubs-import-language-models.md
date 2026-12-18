# Sprint 521 — the frozen model calls and the model-call stubs import language_models

```yaml
---
id: 521
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Models deck row +14. Written against substrate `fbddbee4` as cards 369–391 leave it; no card changes either file before this one.

## scope

Change the `substrate.models` imports of the test helpers `tests/support/frozen_model_calls.py` and `tests/support/model_call_stubs.py` to `substrate.language_models`. The property to check: neither file names `substrate.models`, and the three tests that import them pass.

## prerequisites

- 391 (and through it 375, 377)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/support/frozen_model_calls.py` (48 lines)
- `tests/support/model_call_stubs.py` (30 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only import lines change. The frozen seam's function bodies stay byte for byte; its docstring asks that it not track live code, and an import path is not its behavior.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/support/frozen_model_calls.py`
- `tests/support/model_call_stubs.py`

### Steps

1. In `tests/support/frozen_model_calls.py`, replace lines 9–10.

   Old:

```python
from substrate.models.deterministic_responder import DeterministicResponder
from substrate.models.model_call import ModelUsage, Responder, joined_prompt
```

   New:

```python
from substrate.language_models.deterministic_responder import DeterministicResponder
from substrate.language_models.model_call import ModelUsage, Responder, joined_prompt
```

2. In `tests/support/model_call_stubs.py`, replace line 8.

   Old:

```python
from substrate.models.model_call import ModelRequest, ModelResponse, ModelUsage
```

   New:

```python
from substrate.language_models.model_call import ModelRequest, ModelResponse, ModelUsage
```

3. `uv run --locked --extra dev --python 3.12 ruff format tests/support/frozen_model_calls.py tests/support/model_call_stubs.py`.

### Content assertions

- `sh -c "! grep -q 'substrate\.models' tests/support/frozen_model_calls.py tests/support/model_call_stubs.py"` returns 0.
- `grep -c '^from substrate\.language_models\.' tests/support/frozen_model_calls.py` prints `2`.
- `sed -n 8p tests/support/model_call_stubs.py` prints `from substrate.language_models.model_call import ModelRequest, ModelResponse, ModelUsage`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/support/frozen_model_calls.py tests/support/model_call_stubs.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/support/frozen_model_calls.py tests/support/model_call_stubs.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/agents/models/test_model_request.py tests/agents/models/test_respond_seam.py tests/agents/patterns/test_coding_flow_drafter_failure.py -q`

No `mypy` command: both files are under `tests/`, and `mypy` checks `src/substrate` only.

## observation contract

- The pytest command reports `12 passed`, as at `fbddbee4`. These are the three test modules that import the two helpers (`git grep -lE 'frozen_model_calls|model_call_stubs' -- '*.py'`).
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both helpers import from `substrate.language_models`, and every command above returns 0.

## notes

- Inventory instance M1 (importers, I-7).
- `model_call_stubs.py` has no module docstring; that is a docstring-pass instance outside this deck.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
