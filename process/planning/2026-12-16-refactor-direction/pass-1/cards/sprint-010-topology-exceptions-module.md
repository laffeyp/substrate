# Sprint 010 — the topology package's exceptions module

```yaml
---
id: 010
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: move. Written against substrate `2f3fb7fc` as sprint 001 leaves it.

## scope

Create `src/substrate/topology/exceptions.py` holding `RegistrationError`, and make `src/substrate/topology/registration.py` import the class from there under the same name. The property to check: `substrate.topology.registration.RegistrationError is substrate.topology.exceptions.RegistrationError`, and it is still a subclass of `SubstrateError`.

## prerequisites

- 001 (`substrate.exceptions.SubstrateError`)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/topology/registration.py` (97 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- `src/substrate/topology/registration.py`

### Invariants

- `process/signals/current.json` is not modified.
- The docstring of `registration.py`, lines 3–16, with NOTE 2 at lines 10–14, is not touched.
- Every importer of `RegistrationError` from `substrate.topology.registration` keeps working.
- No file other than the two named below changes.

## artifact contract

### Files created

- `src/substrate/topology/exceptions.py`

### Files modified

- `src/substrate/topology/registration.py`

### Steps

1. Create `src/substrate/topology/exceptions.py` with exactly this content:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The exceptions the topology package raises."""

from ..exceptions import SubstrateError


class RegistrationError(SubstrateError):
    pass
```

2. In `src/substrate/topology/registration.py`, change line 26.

   Old:

```python
from .._support.errors import SubstrateError
```

   New:

```python
from .exceptions import RegistrationError as RegistrationError
```

3. In the same file, delete lines 33–36: `class RegistrationError(SubstrateError):`, its body `    pass`, and the two blank lines after it, so that `class Cap(Struct, frozen=True):` follows the imports after two blank lines.
4. `uv run --locked --extra dev --python 3.12 ruff format src/substrate/topology/exceptions.py src/substrate/topology/registration.py`.

### Content assertions

- `grep -c '^class RegistrationError(SubstrateError):$' src/substrate/topology/exceptions.py` prints `1`.
- `sh -c "! grep -qE '^class RegistrationError|SubstrateError' src/substrate/topology/registration.py"` returns 0.
- `grep -c '^NOTE: this is a design with too much indirection' src/substrate/topology/registration.py` prints `1`.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate, substrate.topology.registration as o, substrate.topology.exceptions as n, substrate.exceptions as x; assert o.RegistrationError is n.RegistrationError is substrate.RegistrationError and issubclass(n.RegistrationError, x.SubstrateError)"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/topology/exceptions.py src/substrate/topology/registration.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/topology/exceptions.py src/substrate/topology/registration.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/topology/exceptions.py src/substrate/topology/registration.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_error_hierarchy.py tests/kernel/test_to_registration.py tests/kernel/test_inject_event.py tests/kernel/test_resume.py tests/test_public_api.py -q`

## observation contract

- No record changes by design. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

`topology/exceptions.py` defines `RegistrationError`, `registration.py` re-exports it and no longer imports `SubstrateError`, and every command above returns 0.

## notes

- Inventory instance X2.
- `import X as X` is the form `mypy --strict` reads as an export; `src/substrate/trigger/__init__.py:11-19` already uses it. Four chunk-1 files and nine files outside the chunk import `RegistrationError` from `registration`; they move in later cards.
- `topology/` stays a package through pass 1 because substrate-ui imports `substrate.topology.definition` (deck, Settled 2), so it has an exceptions module of its own (deck, Settled 4).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
