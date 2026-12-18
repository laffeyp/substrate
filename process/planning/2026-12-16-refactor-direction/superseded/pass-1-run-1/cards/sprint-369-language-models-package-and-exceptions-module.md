# Sprint 369 — the language_models package and its exceptions module

```yaml
---
id: 369
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: move (first half: the new home is created; cards 370 and 371 reduce the old classes to re-exports). Written against substrate `fbddbee4`.

## scope

Create the package `src/substrate/language_models/` with two files: `__init__.py`, which states the package's exceptions, and `exceptions.py`, which defines `ProviderStatusError`, `IntrospectionUnavailable`, `ContextLengthUnknown` and `ProviderRateLimited` with the bases and bodies they have today in `models/model_call.py`, `models/model_capabilities.py` and `models/rate_limit.py`. The property to check: `import substrate.language_models` succeeds and its `__all__` names the four classes.

## prerequisites

- none

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/models/model_call.py` (57 lines; the class at lines 39–44)
- `src/substrate/models/model_capabilities.py` (60 lines; the classes at lines 12–17)
- `src/substrate/models/rate_limit.py` (123 lines; the class at lines 65–70)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the three files above, read only

### Invariants

- `process/signals/current.json` is not modified.
- No existing file changes. Until cards 370 and 371 run, the four classes exist twice; nothing imports the new ones.

## artifact contract

### Files created

- `src/substrate/language_models/__init__.py`
- `src/substrate/language_models/exceptions.py`

### Files modified

- none

### Steps

1. Check that `src/substrate/language_models` does not exist: `test ! -e src/substrate/language_models` returns 0.
2. Create `src/substrate/language_models/exceptions.py` with exactly this content:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The exceptions the language-model adapters raise."""

from __future__ import annotations


class ProviderStatusError(RuntimeError):
    def __init__(self, status: int, retry_after: float | None, body: str) -> None:
        super().__init__(f"provider returned HTTP {status}: body={body!r}")
        self.status = status
        self.retry_after = retry_after
        self.body = body


class IntrospectionUnavailable(Exception):
    pass


class ContextLengthUnknown(Exception):
    pass


class ProviderRateLimited(RuntimeError):
    def __init__(self, key: str, attempts: int, detail: str = "") -> None:
        super().__init__(f"provider rate-limited after {attempts} attempts on {key}: {detail}")
        self.key = key
        self.attempts = attempts
        self.detail = detail
```

3. Create `src/substrate/language_models/__init__.py` with exactly this content:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Adapters for calling language models: Ollama, command-line programs, and stand-in Responders."""

from .exceptions import (
    ContextLengthUnknown,
    IntrospectionUnavailable,
    ProviderRateLimited,
    ProviderStatusError,
)

__all__ = [
    "ContextLengthUnknown",
    "IntrospectionUnavailable",
    "ProviderRateLimited",
    "ProviderStatusError",
]
```

4. `uv run --locked --extra dev --python 3.12 ruff format src/substrate/language_models/__init__.py src/substrate/language_models/exceptions.py`.

### Content assertions

- `grep -c '^class ' src/substrate/language_models/exceptions.py` prints `4`.
- `grep -c '^__all__ = \[' src/substrate/language_models/__init__.py` prints `1`.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate.language_models as m; assert sorted(m.__all__) == ['ContextLengthUnknown', 'IntrospectionUnavailable', 'ProviderRateLimited', 'ProviderStatusError']; assert issubclass(m.ProviderStatusError, RuntimeError) and issubclass(m.ProviderRateLimited, RuntimeError); assert m.IntrospectionUnavailable.__bases__ == (Exception,) and m.ContextLengthUnknown.__bases__ == (Exception,); e = m.ProviderStatusError(429, 1.5, 'x'); assert (e.status, e.retry_after, e.body, str(e)) == (429, 1.5, 'x', \"provider returned HTTP 429: body='x'\")"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/language_models/__init__.py src/substrate/language_models/exceptions.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/language_models/__init__.py src/substrate/language_models/exceptions.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/language_models/__init__.py src/substrate/language_models/exceptions.py`

## observation contract

- No record changes by design. The run records, the full suite and the project-wide gates run at chunk close (checklist G), not in this card (direction 25).

## done criteria

`substrate.language_models` exists, states its four exceptions in `__all__`, and every command above returns 0.

## notes

- Inventory instances X1–X4 (the four exception classes), first half; deck Settled M1 (the package's name) and M2 (one exceptions module per package).
- The bodies are copied from the three old modules, line for line. The two classes without an `Error` suffix keep their names: pass 1 changes no public name (deck Settled M5).
- No test covers a new file yet; tests run in 370 and 371, where the old classes become these.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
