# Sprint 383 — the language_models.ollama package and its connection module

```yaml
---
id: 383
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: move (first half: the package and the connection module are put at the new place; the old `connection.py` stays whole until its importers have moved). Written against substrate `fbddbee4` as cards 369, 372 and 375 leave it.

## scope

Create the package `src/substrate/language_models/ollama/`: an `__init__.py` that states the connection's five public functions, and `connection.py`, a copy of `src/substrate/models/ollama/connection.py` with a one-sentence description and its exceptions taken from `..exceptions`. The old file is not changed. The property to check: `substrate.language_models.ollama.__all__` names the five functions, and the new module's `ProviderStatusError` is `substrate.language_models.exceptions.ProviderStatusError`.

## prerequisites

- 369, 372, 375 (the copy's `from ..model_call import parse_retry_after` needs `language_models/model_call.py`)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/models/ollama/connection.py` (132 lines, as card 372 leaves it)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the file above, read only

### Invariants

- `process/signals/current.json` is not modified.
- `src/substrate/models/ollama/connection.py` is not changed.
- In the copy, nothing below the imports changes; `_ServerError` stays in it.

## artifact contract

### Files created

- `src/substrate/language_models/ollama/__init__.py`
- `src/substrate/language_models/ollama/connection.py`

### Files modified

- none

### Steps

1. `test ! -e src/substrate/language_models/ollama` returns 0, then `mkdir src/substrate/language_models/ollama`.
2. `cp src/substrate/models/ollama/connection.py src/substrate/language_models/ollama/connection.py`.
3. In `src/substrate/language_models/ollama/connection.py`, replace line 3, which is blank, with two lines: the docstring below and a blank line.

```python
"""HTTP calls to an Ollama server's chat and show endpoints, with retries and back-off."""

```

4. In the same file, replace the exceptions import (line 12 after step 3).

   Old:

```python
from ...language_models.exceptions import IntrospectionUnavailable, ProviderStatusError
```

   New:

```python
from ..exceptions import IntrospectionUnavailable, ProviderStatusError
```

   The line after it, `from ..model_call import parse_retry_after`, stays.
5. Create `src/substrate/language_models/ollama/__init__.py` with exactly this content:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The Ollama adapter: its Responder, its HTTP connection and its model introspection."""

from .connection import (
    is_ollama_cloud_model,
    ollama_base_url,
    post_chat,
    show_model,
    stream_chat,
)

__all__ = [
    "is_ollama_cloud_model",
    "ollama_base_url",
    "post_chat",
    "show_model",
    "stream_chat",
]
```

6. `uv run --locked --extra dev --python 3.12 ruff format src/substrate/language_models/ollama/__init__.py src/substrate/language_models/ollama/connection.py`.

### Content assertions

- `grep -c '^from \.\.exceptions import IntrospectionUnavailable, ProviderStatusError$' src/substrate/language_models/ollama/connection.py` prints `1`.
- `grep -c '^from \.\.model_call import parse_retry_after$' src/substrate/language_models/ollama/connection.py` prints `1`.
- `git diff --quiet -- src/substrate/models/ollama/connection.py` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate.language_models.ollama as p, substrate.language_models.ollama.connection as c, substrate.language_models.exceptions as x; assert sorted(p.__all__) == ['is_ollama_cloud_model', 'ollama_base_url', 'post_chat', 'show_model', 'stream_chat'] and c.ProviderStatusError is x.ProviderStatusError and c.IntrospectionUnavailable is x.IntrospectionUnavailable"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/language_models/ollama/__init__.py src/substrate/language_models/ollama/connection.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/language_models/ollama/__init__.py src/substrate/language_models/ollama/connection.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/language_models/ollama/__init__.py src/substrate/language_models/ollama/connection.py`

## observation contract

- No record changes by design. The run records, the full suite and the project-wide gates run at chunk close (checklist G), not in this card (direction 25).

## done criteria

`substrate.language_models.ollama` exists, states the connection's five functions, holds a described copy of the connection, and every command above returns 0.

## notes

- Inventory instances D7 (no description) and M1, for this module; deck Settled M3 (why a copy here).
- `tests/agents/models/test_ollama_connection.py:46` patches `"substrate.models.ollama.connection.asyncio.sleep"`, which needs an `asyncio` attribute on the old module; a re-export has none. The old file stays whole until that test moves to the new path; then it becomes a re-export, since substrate-ui imports `substrate.models.ollama.connection` (deck rows).
- Card 389 adds the Responder and the introspection functions to this `__init__.py` once they have moved (384, 385).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
