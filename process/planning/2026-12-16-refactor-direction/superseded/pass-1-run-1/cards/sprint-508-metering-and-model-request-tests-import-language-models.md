# Sprint 508 — the metering and model-request tests import language_models

```yaml
---
id: 508
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Models deck row +1. Written against substrate `fbddbee4` as cards 369–391 leave it. Cards 095 and 183 (`test_metering.py`) and 184 (`test_model_request.py`), merged at `fbddbee4`, changed these files earlier; the lines below are as they left them.

## scope

Change the `substrate.models` imports of `tests/agents/models/test_metering.py` and `tests/agents/models/test_model_request.py` to `substrate.language_models`. The property to check: neither file names `substrate.models`, and both pass.

## prerequisites

- 391 (and through it 375, 377, 385)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/agents/models/test_metering.py` (104 lines)
- `tests/agents/models/test_model_request.py` (46 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only import lines change; no test is added, removed or skipped.
- `ModelUsage` keeps its kind name, so the record's `"ModelUsage"` envelopes the metering test reads are unchanged.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/agents/models/test_metering.py`
- `tests/agents/models/test_model_request.py`

### Steps

1. In `tests/agents/models/test_metering.py`, replace line 11 and lines 14–16. Lines 12–13 stay.

   Old (line 11):

```python
from substrate.models.model_call import ModelRequest
```

   New:

```python
from substrate.language_models.model_call import ModelRequest
```

   Old (lines 14–16):

```python
from substrate.models.deterministic_responder import DeterministicResponder
from substrate.models.ollama.responder import OllamaResponder
from substrate.models.model_call import ModelUsage
```

   New:

```python
from substrate.language_models.deterministic_responder import DeterministicResponder
from substrate.language_models.ollama.responder import OllamaResponder
from substrate.language_models.model_call import ModelUsage
```

2. In `tests/agents/models/test_model_request.py`, replace lines 9–10. Line 11, `from tests.support.frozen_model_calls import call_responder_metered`, stays.

   Old:

```python
from substrate.models.deterministic_responder import DeterministicResponder
from substrate.models.model_call import ModelRequest, ModelResponse, ModelUsage
```

   New:

```python
from substrate.language_models.deterministic_responder import DeterministicResponder
from substrate.language_models.model_call import ModelRequest, ModelResponse, ModelUsage
```

3. `uv run --locked --extra dev --python 3.12 ruff format tests/agents/models/test_metering.py tests/agents/models/test_model_request.py`.

### Content assertions

- `sh -c "! grep -q 'substrate\.models' tests/agents/models/test_metering.py tests/agents/models/test_model_request.py"` returns 0.
- `grep -c '^from substrate\.language_models\.' tests/agents/models/test_metering.py` prints `4`.
- `grep -c '^from substrate\.language_models\.' tests/agents/models/test_model_request.py` prints `2`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/agents/models/test_metering.py tests/agents/models/test_model_request.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/agents/models/test_metering.py tests/agents/models/test_model_request.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/agents/models/test_metering.py tests/agents/models/test_model_request.py -q`

No `mypy` command: both files are under `tests/`, and `mypy` checks `src/substrate` only.

## observation contract

- The pytest command reports `9 passed`, as at `fbddbee4`.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both tests import from `substrate.language_models`, and every command above returns 0.

## notes

- Inventory instance M1 (importers, I-7).
- `test_model_request.py` compares against `tests/support/frozen_model_calls.py`, which still imports the old paths until card 521; the names are the same objects at both paths (cards 375, 377), so the byte-identity check is unchanged.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
