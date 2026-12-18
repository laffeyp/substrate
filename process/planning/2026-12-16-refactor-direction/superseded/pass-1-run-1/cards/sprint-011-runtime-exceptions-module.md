# Sprint 011 — the runtime package's exceptions module

```yaml
---
id: 011
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: move. Written against substrate `2f3fb7fc`.

## scope

Create `src/substrate/runtime/exceptions.py` holding `RecordNotAtRestError`, and make `src/substrate/runtime/external_event.py` import the class from there under the same name. The property to check: `substrate.runtime.external_event.RecordNotAtRestError is substrate.runtime.exceptions.RecordNotAtRestError`, and it is still a subclass of `RuntimeError`.

## prerequisites

- none

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/runtime/external_event.py` (157 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- `src/substrate/runtime/external_event.py`

### Invariants

- `process/signals/current.json` is not modified.
- NOTE 11, the three comment lines above `class ExternalEvent`, stays word for word where it is.
- The three `raise RecordNotAtRestError(...)` statements in `append_at_rest` are unchanged.
- No file other than the two named below changes.

## artifact contract

### Files created

- `src/substrate/runtime/exceptions.py`

### Files modified

- `src/substrate/runtime/external_event.py`

### Steps

1. Create `src/substrate/runtime/exceptions.py` with exactly this content:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The exceptions the runtime package raises."""


class RecordNotAtRestError(RuntimeError):
    pass
```

2. In `src/substrate/runtime/external_event.py`, add one import line under line 29, so that lines 29–30 read:

```python
from ..topology.registration import RegistrationError
from .exceptions import RecordNotAtRestError as RecordNotAtRestError
```

3. In the same file, delete the class and the two blank lines after it:

```python
class RecordNotAtRestError(RuntimeError):
    pass
```

   `def _is_pause(envelope: dict[str, Any]) -> bool:` then follows the `validate` method of `ExternalEvent` after two blank lines.
4. `uv run --locked --extra dev --python 3.12 ruff format src/substrate/runtime/exceptions.py src/substrate/runtime/external_event.py`.

### Content assertions

- `grep -c '^class RecordNotAtRestError(RuntimeError):$' src/substrate/runtime/exceptions.py` prints `1`.
- `sh -c "! grep -q '^class RecordNotAtRestError' src/substrate/runtime/external_event.py"` returns 0.
- `grep -c 'raise RecordNotAtRestError(' src/substrate/runtime/external_event.py` prints `3`.
- `grep -c '# NOTE:' src/substrate/runtime/external_event.py` prints `1`.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate, substrate.runtime.external_event as o, substrate.runtime.exceptions as n; assert o.RecordNotAtRestError is n.RecordNotAtRestError is substrate.RecordNotAtRestError and issubclass(n.RecordNotAtRestError, RuntimeError)"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/runtime/exceptions.py src/substrate/runtime/external_event.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/runtime/exceptions.py src/substrate/runtime/external_event.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/runtime/exceptions.py src/substrate/runtime/external_event.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_append_at_rest.py tests/kernel/test_external_event.py tests/test_public_api.py -q`

## observation contract

- No record changes by design. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

`runtime/exceptions.py` defines `RecordNotAtRestError`, `external_event.py` re-exports it, and every command above returns 0.

## notes

- Inventory instance X3. `_EventCapExceeded` in `runtime/producer_supervisor.py:46` is private to one function and stays where it is (deck, Settled 4).
- `substrate.runtime` is named as a whole package in the import contracts (`pyproject.toml:196,220`), so the new module is covered without a change there.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
