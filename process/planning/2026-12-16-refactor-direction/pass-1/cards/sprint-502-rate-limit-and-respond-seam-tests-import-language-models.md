# Sprint 502 — the rate-limit and respond-seam tests import language_models

```yaml
---
id: 502
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Models deck card 393. Written against substrate `fbddbee4` as cards 369–391 leave it; no earlier card changes either file (186, which gave both their one-sentence docstrings, is merged at `fbddbee4`).

## scope

Change every `substrate.models` import and patch string in `tests/agents/models/test_rate_limit.py` and `tests/agents/models/test_respond_seam.py` to `substrate.language_models`, taking `ProviderStatusError` and `ProviderRateLimited` from `substrate.language_models.exceptions`. The rate-limit test then patches the `asyncio` of `substrate.language_models.rate_limit`, the copy card 379 made, so the old `models/rate_limit.py` loses its last patcher (deck Settled M3). The property to check: neither file names `substrate.models`, and both pass.

## prerequisites

- 391 (and through it 369, 375, 378, 379, 387: the new modules these lines import)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/agents/models/test_rate_limit.py` (316 lines)
- `tests/agents/models/test_respond_seam.py` (98 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- No test is added, removed or skipped; no assertion changes.
- In each file every rate-limit name (`OllamaQuota`, `ProviderQuota`, `RateLimitedResponder`, `SemaphorePool`) comes from the one path `substrate.language_models.rate_limit`, since until card +44's removal the old and new modules hold distinct classes.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/agents/models/test_rate_limit.py`
- `tests/agents/models/test_respond_seam.py`

### Steps

1. In `tests/agents/models/test_rate_limit.py`, replace lines 12–19.

   Old:

```python
from substrate.models.model_call import ModelRequest, ModelResponse, ModelUsage, ProviderStatusError
from substrate.models.rate_limit import (
    OllamaQuota,
    ProviderQuota,
    ProviderRateLimited,
    RateLimitedResponder,
    SemaphorePool,
)
```

   New (eight lines):

```python
from substrate.language_models.exceptions import ProviderRateLimited, ProviderStatusError
from substrate.language_models.model_call import ModelRequest, ModelResponse, ModelUsage
from substrate.language_models.rate_limit import (
    OllamaQuota,
    ProviderQuota,
    RateLimitedResponder,
    SemaphorePool,
)
```

2. In the same file, replace line 116 and line 173, each the same line, indented eight spaces.

   Old:

```python
        import substrate.models.rate_limit as rl_module
```

   New:

```python
        import substrate.language_models.rate_limit as rl_module
```

3. In the same file, replace line 278 and line 303, each the same line, indented four spaces.

   Old:

```python
    monkeypatch.setattr("substrate.models.rate_limit.asyncio.sleep", fake_sleep)
```

   New:

```python
    monkeypatch.setattr("substrate.language_models.rate_limit.asyncio.sleep", fake_sleep)
```

4. In `tests/agents/models/test_respond_seam.py`, replace lines 9–13.

   Old:

```python
from substrate.models.command_line.responder import CommandLineResponder
from substrate.models.ensemble_responder import EnsembleResponder
from substrate.models.rate_limit import ProviderQuota, RateLimitedResponder
from substrate.models.model_call import ModelRequest, ModelResponse, ModelUsage
from substrate.models.rate_limit import SemaphorePool
```

   New:

```python
from substrate.language_models.command_line.responder import CommandLineResponder
from substrate.language_models.ensemble_responder import EnsembleResponder
from substrate.language_models.rate_limit import ProviderQuota, RateLimitedResponder
from substrate.language_models.model_call import ModelRequest, ModelResponse, ModelUsage
from substrate.language_models.rate_limit import SemaphorePool
```

   Line 14, `from tests.support.frozen_model_calls import call_responder_metered`, stays.

5. `uv run --locked --extra dev --python 3.12 ruff format tests/agents/models/test_rate_limit.py tests/agents/models/test_respond_seam.py`.

### Content assertions

- `sh -c "! grep -q 'substrate\.models' tests/agents/models/test_rate_limit.py tests/agents/models/test_respond_seam.py"` returns 0.
- `grep -c 'substrate\.language_models\.rate_limit' tests/agents/models/test_rate_limit.py` prints `5`.
- `grep -c '^from substrate\.language_models\.' tests/agents/models/test_respond_seam.py` prints `5`.
- `test "$(wc -l < tests/agents/models/test_rate_limit.py | tr -d ' ')" = 316` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/agents/models/test_rate_limit.py tests/agents/models/test_respond_seam.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/agents/models/test_rate_limit.py tests/agents/models/test_respond_seam.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/agents/models/test_rate_limit.py tests/agents/models/test_respond_seam.py -q`

No `mypy` command: both files are under `tests/`, and `mypy` checks `src/substrate` only.

## observation contract

- The pytest command reports `17 passed`, as at `fbddbee4`.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both tests import from `substrate.language_models`, the rate-limit test patches the new module's `asyncio`, and every command above returns 0.

## notes

- Inventory instance M1 (importers, search I-7), including the patch strings at `test_rate_limit.py:278, 303` and the module imports at `:116, :173`.
- Every new line is at most 89 columns (measured with `awk '{print length}'` on the typed lines), so `ruff format` leaves it on one line.
- After this card, card 503 (`test_ollama_connection.py`), cards 530 and 531 (rows +23, +24) and card 561 (row +25), nothing imports the old `substrate.models.rate_limit`, and the removal (row +44) can run.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
