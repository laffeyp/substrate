---
id: 201
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 201 — the three model errors without `Error` gain it

## scope

In `models/exceptions.py`, `IntrospectionUnavailable`, `ContextLengthUnknown` and `ProviderRateLimited` become `IntrospectionUnavailableError`, `ContextLengthUnknownError` and `ProviderRateLimitedError`. Each old name stays as an alias of the renamed class. A new test file, `tests/models/test_exceptions.py`, shows that the old names still catch the errors.

## prerequisites

- none

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/PLAN-2026-12-16-refactor-direction-r4.md`, "The code inside the files", pass 3
- `src/substrate/models/exceptions.py`

## signal contract

### Emits

- none — no event is added; see the second invariant

### Consumes

- the files under `context_files`

### Invariants

- `from substrate.models.exceptions import ContextLengthUnknown, IntrospectionUnavailable, ProviderRateLimited` keeps working, without a warning.
- `ProducerFailed.error` opens with the name of the class that was raised, so for these three errors its text now opens with the new name. The fields and the rest of the text do not change.

## artifact contract

### Files created

- `tests/models/test_exceptions.py`

### Files modified

- `src/substrate/models/exceptions.py`

### Edits

**`src/substrate/models/exceptions.py`**, lines 3–13. Old:

```python
"""The errors the language-model adapters raise."""

from __future__ import annotations


class IntrospectionUnavailable(Exception):
    pass


class ContextLengthUnknown(Exception):
    pass
```

New:

```python
"""The errors the language-model adapters raise; a name without `Error` is a deprecated alias."""

from __future__ import annotations


class IntrospectionUnavailableError(Exception):
    pass


IntrospectionUnavailable = IntrospectionUnavailableError


class ContextLengthUnknownError(Exception):
    pass


ContextLengthUnknown = ContextLengthUnknownError
```

**`src/substrate/models/exceptions.py`**, lines 24–29 before the edit above, the end of the file. Old:

```python
class ProviderRateLimited(RuntimeError):
    def __init__(self, key: str, attempts: int, detail: str = "") -> None:
        super().__init__(f"provider rate-limited after {attempts} attempts on {key}: {detail}")
        self.key = key
        self.attempts = attempts
        self.detail = detail
```

New:

```python
class ProviderRateLimitedError(RuntimeError):
    def __init__(self, key: str, attempts: int, detail: str = "") -> None:
        super().__init__(f"provider rate-limited after {attempts} attempts on {key}: {detail}")
        self.key = key
        self.attempts = attempts
        self.detail = detail


ProviderRateLimited = ProviderRateLimitedError
```

**`tests/models/test_exceptions.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that the old names of the three renamed model errors still catch them."""

import pytest

from substrate.models.exceptions import (
    ContextLengthUnknown,
    ContextLengthUnknownError,
    IntrospectionUnavailable,
    IntrospectionUnavailableError,
    ProviderRateLimited,
    ProviderRateLimitedError,
)


@pytest.mark.parametrize(
    ("old", "error"),
    [
        (IntrospectionUnavailable, IntrospectionUnavailableError("no server")),
        (ContextLengthUnknown, ContextLengthUnknownError("no context length")),
        (ProviderRateLimited, ProviderRateLimitedError("ollama:m", 3, "HTTP 429")),
    ],
)
def test_an_old_name_still_catches_the_renamed_error(old, error):
    with pytest.raises(old) as caught:
        raise error

    assert caught.value is error
```

### Content assertions

- `uv run --locked --extra dev --python 3.12 ruff check --isolated --target-version py312 --select N818 src/substrate/models/exceptions.py`
- `sh -c '! git grep -lE "(IntrospectionUnavailable|ContextLengthUnknown|ProviderRateLimited): " -- "*.jsonl" "*.json" ":!process"'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/models/exceptions.py tests/models/test_exceptions.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/models/exceptions.py tests/models/test_exceptions.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/models/test_exceptions.py tests/models/test_rate_limit.py tests/models/ollama tests/test_structure.py` returns 0

## observation contract

None; the card changes no behavior but the text named above.

## rules

- 6: an error class name ends in `Error`.
- 12: the alias is Python's own, as in cards 001, 002 and 062.
- 21: each case raises the new name and catches the old one, as a caller does.

## done criteria

The three classes end in `Error`, and the old names are the same classes.

## notes

The change in the text of `ProducerFailed.error` is by design (C9). The second assertion shows that no committed record or fixture holds the old text, so no record is regenerated. `research/swebench`'s classifier reads the words "rate" and "limit" from the text, which the new name holds as well.

These names are not in `docs/api.md`, which lists the package root only, so the module's docstring marks them deprecated. Their base classes do not change.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
