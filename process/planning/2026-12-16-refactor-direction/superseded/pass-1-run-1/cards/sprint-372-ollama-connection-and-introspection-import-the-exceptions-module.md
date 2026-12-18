# Sprint 372 — the Ollama connection and introspection import the exceptions module

```yaml
---
id: 372
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `fbddbee4` as cards 369 and 370 leave it.

## scope

Change the import lines of `src/substrate/models/ollama/connection.py` and `src/substrate/models/ollama/introspection.py` so that `ProviderStatusError`, `IntrospectionUnavailable` and `ContextLengthUnknown` come from `substrate.language_models.exceptions`, their home since 369, not through the re-exports in `model_call` and `model_capabilities`. The property to check: neither file imports from `..model_capabilities`, and both import their exceptions from `...language_models.exceptions`.

## prerequisites

- 369, 370

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/models/ollama/connection.py` (132 lines)
- `src/substrate/models/ollama/introspection.py` (30 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only import lines change; no function body changes.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/models/ollama/connection.py`
- `src/substrate/models/ollama/introspection.py`

### Steps

1. In `src/substrate/models/ollama/connection.py`, replace lines 11–12.

   Old:

```python
from ..model_call import ProviderStatusError, parse_retry_after
from ..model_capabilities import IntrospectionUnavailable
```

   New:

```python
from ...language_models.exceptions import IntrospectionUnavailable, ProviderStatusError
from ..model_call import parse_retry_after
```

2. In `src/substrate/models/ollama/introspection.py`, replace line 6.

   Old:

```python
from ..model_capabilities import ContextLengthUnknown
```

   New:

```python
from ...language_models.exceptions import ContextLengthUnknown
```

3. `uv run --locked --extra dev --python 3.12 ruff format src/substrate/models/ollama/connection.py src/substrate/models/ollama/introspection.py`.

### Content assertions

- `sh -c "! grep -q 'model_capabilities' src/substrate/models/ollama/connection.py src/substrate/models/ollama/introspection.py"` returns 0.
- `grep -c '^from \.\.\.language_models\.exceptions import IntrospectionUnavailable, ProviderStatusError$' src/substrate/models/ollama/connection.py` prints `1`.
- `grep -c '^from \.\.\.language_models\.exceptions import ContextLengthUnknown$' src/substrate/models/ollama/introspection.py` prints `1`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/models/ollama/connection.py src/substrate/models/ollama/introspection.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/models/ollama/connection.py src/substrate/models/ollama/introspection.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/models/ollama/connection.py src/substrate/models/ollama/introspection.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/agents/models/test_ollama_connection.py tests/agents/models/test_ollama_context_tokens.py tests/agents/models/test_metadata_probes.py tests/agents/models/test_capability_protocols.py -q`

## observation contract

- No record changes by design. The run records, the full suite and the project-wide gates run at chunk close (checklist G), not in this card (direction 25).

## done criteria

Both Ollama modules take their exceptions from `substrate.language_models.exceptions`, and every command above returns 0.

## notes

- Inventory instances X1–X3, the in-package importers.
- `ollama/connection.py:28` `_ServerError` stays where it is: it is private, raised by `_check_status` and caught by `post_chat` and `stream_chat` in the same module (deck Settled M2; chunk 1, Settled 4, on `_EventCapExceeded`).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
