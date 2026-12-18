# Sprint 503 — the Ollama connection and context-tokens tests import language_models

```yaml
---
id: 503
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Models deck card 394. Written against substrate `fbddbee4` as cards 369–391 leave it; no earlier card changes either file (184, merged at `fbddbee4`, gave `test_ollama_context_tokens.py` its docstring).

## scope

Change every `substrate.models` import and patch string in `tests/agents/models/test_ollama_connection.py` and `tests/agents/models/test_ollama_context_tokens.py` to `substrate.language_models`, taking the exceptions from `substrate.language_models.exceptions`. The connection test then patches the `asyncio` of `substrate.language_models.ollama.connection`, the copy card 383 made, so the old `models/ollama/connection.py` loses its last patcher (deck Settled M3) and row +45 can reduce it to a re-export. The property to check: neither file names `substrate.models`, and both pass.

## prerequisites

- 391 (and through it 369, 375, 379, 383, 385)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/agents/models/test_ollama_connection.py` (306 lines)
- `tests/agents/models/test_ollama_context_tokens.py` (93 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- No test is added, removed or skipped; no assertion changes.
- `ProviderQuota`, `RateLimitedResponder` and `SemaphorePool` come from the one path `substrate.language_models.rate_limit`.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/agents/models/test_ollama_connection.py`
- `tests/agents/models/test_ollama_context_tokens.py`

### Steps

1. In `tests/agents/models/test_ollama_connection.py`, replace lines 14–18.

   Old:

```python
from substrate.models.model_call import ModelRequest, ProviderStatusError
from substrate.models.model_capabilities import IntrospectionUnavailable
from substrate.models.ollama.connection import post_chat, show_model, stream_chat
from substrate.models.ollama.responder import OllamaResponder
from substrate.models.rate_limit import ProviderQuota, RateLimitedResponder, SemaphorePool
```

   New (five lines):

```python
from substrate.language_models.exceptions import IntrospectionUnavailable, ProviderStatusError
from substrate.language_models.model_call import ModelRequest
from substrate.language_models.ollama.connection import post_chat, show_model, stream_chat
from substrate.language_models.ollama.responder import OllamaResponder
from substrate.language_models.rate_limit import ProviderQuota, RateLimitedResponder, SemaphorePool
```

2. In the same file, replace line 46, indented four spaces.

   Old:

```python
    monkeypatch.setattr("substrate.models.ollama.connection.asyncio.sleep", fake)
```

   New:

```python
    monkeypatch.setattr("substrate.language_models.ollama.connection.asyncio.sleep", fake)
```

3. In `tests/agents/models/test_ollama_context_tokens.py`, replace lines 11–12.

   Old:

```python
from substrate.models.model_capabilities import ContextLengthUnknown
from substrate.models.ollama.responder import OllamaResponder
```

   New:

```python
from substrate.language_models.exceptions import ContextLengthUnknown
from substrate.language_models.ollama.responder import OllamaResponder
```

4. `uv run --locked --extra dev --python 3.12 ruff format tests/agents/models/test_ollama_connection.py tests/agents/models/test_ollama_context_tokens.py`.

### Content assertions

- `sh -c "! grep -q 'substrate\.models' tests/agents/models/test_ollama_connection.py tests/agents/models/test_ollama_context_tokens.py"` returns 0.
- `grep -c '"substrate\.language_models\.ollama\.connection\.asyncio\.sleep"' tests/agents/models/test_ollama_connection.py` prints `1`.
- `test "$(wc -l < tests/agents/models/test_ollama_connection.py | tr -d ' ')" = 306` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/agents/models/test_ollama_connection.py tests/agents/models/test_ollama_context_tokens.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/agents/models/test_ollama_connection.py tests/agents/models/test_ollama_context_tokens.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/agents/models/test_ollama_connection.py tests/agents/models/test_ollama_context_tokens.py -q`

No `mypy` command: both files are under `tests/`, and `mypy` checks `src/substrate` only.

## observation contract

- The pytest command reports `25 passed`, as at `fbddbee4`.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both tests import from `substrate.language_models`, the connection test patches the new connection module's `asyncio`, and every command above returns 0.

## notes

- Inventory instance M1 (importers, I-7), including the patch string at `test_ollama_connection.py:46`.
- The patch sets `sleep` on the `asyncio` module object itself, which the new connection, the new rate-limit wrapper and the moved `OllamaResponder` all reach, so `test_the_rate_limiter_is_the_one_retry_for_429` still sees `[3.0]`.
- The longest new line is 99 columns (step 1, last line), within the 100-column limit; `ruff format` leaves it on one line.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
