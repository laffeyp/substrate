# Sprint 370 — model_call and model_capabilities take their exceptions from the exceptions module

```yaml
---
id: 370
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: move (second half, for three of the four classes). Written against substrate `fbddbee4` as card 369 leaves it.

## scope

Delete the class `ProviderStatusError` from `src/substrate/models/model_call.py` and the classes `IntrospectionUnavailable` and `ContextLengthUnknown` from `src/substrate/models/model_capabilities.py`; each module imports the class from `substrate.language_models.exceptions` under the same name instead. The property to check: `substrate.models.model_call.ProviderStatusError is substrate.language_models.exceptions.ProviderStatusError`, and the same for the two other names in `model_capabilities`.

## prerequisites

- 369

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/models/model_call.py` (57 lines)
- `src/substrate/models/model_capabilities.py` (60 lines)
- `src/substrate/language_models/exceptions.py` (from 369)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the three files above

### Invariants

- `process/signals/current.json` is not modified.
- Every importer of the three names from the two old modules keeps working.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/models/model_call.py`
- `src/substrate/models/model_capabilities.py`

### Steps

1. In `src/substrate/models/model_call.py`, delete lines 39–46: `class ProviderStatusError(RuntimeError):`, its five body lines (40–44), and the two blank lines after it (45–46), so that `def parse_retry_after(header: str | None) -> float | None:` follows `async def respond(...)` of `Responder` after two blank lines.
2. In the same file, replace line 8.

   Old:

```python
from msgspec import Struct
```

   New (three lines):

```python
from msgspec import Struct

from ..language_models.exceptions import ProviderStatusError as ProviderStatusError
```

3. In `src/substrate/models/model_capabilities.py`, delete lines 12–19: `class IntrospectionUnavailable(Exception):`, `    pass`, two blank lines, `class ContextLengthUnknown(Exception):`, `    pass`, two blank lines; `@runtime_checkable` above `class ToolCallingResponder(Protocol):` then follows the imports after two blank lines.
4. In the same file, replace line 9.

   Old:

```python
from .model_call import ModelUsage
```

   New (three lines):

```python
from ..language_models.exceptions import ContextLengthUnknown as ContextLengthUnknown
from ..language_models.exceptions import IntrospectionUnavailable as IntrospectionUnavailable
from .model_call import ModelUsage
```

5. `uv run --locked --extra dev --python 3.12 ruff format src/substrate/models/model_call.py src/substrate/models/model_capabilities.py`.

### Content assertions

- `sh -c "! grep -qE '^class (ProviderStatusError|IntrospectionUnavailable|ContextLengthUnknown)' src/substrate/models/model_call.py src/substrate/models/model_capabilities.py"` returns 0.
- `grep -c '^from \.\.language_models\.exceptions import ProviderStatusError as ProviderStatusError$' src/substrate/models/model_call.py` prints `1`.
- `grep -c '^from \.\.language_models\.exceptions import' src/substrate/models/model_capabilities.py` prints `2`.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate.models.model_call as a, substrate.models.model_capabilities as b, substrate.language_models.exceptions as x; assert a.ProviderStatusError is x.ProviderStatusError and b.IntrospectionUnavailable is x.IntrospectionUnavailable and b.ContextLengthUnknown is x.ContextLengthUnknown"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/models/model_call.py src/substrate/models/model_capabilities.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/models/model_call.py src/substrate/models/model_capabilities.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/models/model_call.py src/substrate/models/model_capabilities.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/agents/models -q`

## observation contract

- No record changes by design. The run records, the full suite and the project-wide gates run at chunk close (checklist G), not in this card (direction 25).

## done criteria

The two modules define no exception class, re-export the three from `substrate.language_models.exceptions`, and every command above returns 0.

## notes

- Inventory instances X1, X2, X3.
- `import X as X` is the form `mypy --strict` reads as an export (deck chunk 1, Settled 6). Neither module has an `__all__`.
- `tests/agents/models` holds the tests that import the three names: `test_ollama_connection.py`, `test_rate_limit.py`, `test_ollama_context_tokens.py`; it passed 125 with 3 skipped at `fbddbee4`.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
