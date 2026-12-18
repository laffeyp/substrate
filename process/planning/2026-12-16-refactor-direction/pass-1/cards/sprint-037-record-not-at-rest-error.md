# Sprint 037 — `runtime/exceptions.py` holds `RecordNotAtRestError`

---
id: 037
status: pending
phase: 1
pass_kind: architecture
---

## scope

Create `src/substrate/runtime/exceptions.py` with `RecordNotAtRestError`, moved from `src/substrate/runtime/external_event.py`, where it gains `SubstrateError` as a base beside `RuntimeError`. `external_event.py` imports and re-exports it. The checkable property: the class is defined once, in `runtime/exceptions.py`, under both bases.

## prerequisites

- 004

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Errors"
- `src/substrate/runtime/external_event.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- `except RuntimeError` still catches the class, and it still imports from `substrate.runtime.external_event`
- `runtime/exceptions.py` imports only the top `exceptions.py`; no cycle

## artifact contract

### Files created

- `src/substrate/runtime/exceptions.py`

### Files modified

- `src/substrate/runtime/external_event.py`

### Edits

Create `src/substrate/runtime/exceptions.py`:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The errors only the runtime raises."""

from __future__ import annotations

from ..exceptions import SubstrateError


class RecordNotAtRestError(SubstrateError, RuntimeError):
    pass
```

`src/substrate/runtime/external_event.py`, line 29, old:

```python
from ..topology.registration import RegistrationError
```

New:

```python
from ..topology.registration import RegistrationError
from .exceptions import RecordNotAtRestError as RecordNotAtRestError
```

`src/substrate/runtime/external_event.py`, lines 70–77 of the file before this card, old:

```python
        return self.canonicalise()


class RecordNotAtRestError(RuntimeError):
    pass


def _is_pause(envelope: dict[str, Any]) -> bool:
```

New:

```python
        return self.canonicalise()


def _is_pause(envelope: dict[str, Any]) -> bool:
```

### Content assertions

- `grep -q "^class RecordNotAtRestError(SubstrateError, RuntimeError):" src/substrate/runtime/exceptions.py` returns 0
- `sh -c '! grep -q "^class RecordNotAtRestError" src/substrate/runtime/external_event.py'` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/runtime/exceptions.py src/substrate/runtime/external_event.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/runtime/exceptions.py src/substrate/runtime/external_event.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml src/substrate/runtime/exceptions.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/runtime/exceptions.py src/substrate/runtime/external_event.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail -k "runtime/exceptions.py"` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/kernel/test_append_at_rest.py tests/kernel/test_external_event.py tests/test_public_api.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

`RecordNotAtRestError` lives in `runtime/exceptions.py`, its old path gives the same class, and the checks return 0.

## notes

The `record-runtime` group finishes `external_event.py`, its import of `RegistrationError` included. `docs/api.md` says `RecordNotAtRestError` does not derive from `SubstrateError`; that stops being true here, and the closing cards change `docs/api.md`.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
