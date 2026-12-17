# Sprint 012 — `RegistrationError` moves to `src/substrate/exceptions.py`

```yaml
---
id: 012
status: pending
phase: 1
pass_kind: architecture
kind: move
---
```

## scope

Move `class RegistrationError(SubstrateError)` from `src/substrate/topology/registration.py` to the end of `src/substrate/exceptions.py`; `registration.py` imports it back under the same name. The property to check: `substrate.topology.registration.RegistrationError is substrate.exceptions.RegistrationError`.

## prerequisites

- 011

## context_files

- `../sdd-kit-3/AGENTS.md`
- `src/substrate/topology/registration.py`
- `src/substrate/exceptions.py`

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `RegistrationError` stays a subclass of `SubstrateError` and stays importable from `substrate.topology.registration` and from `substrate`.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/exceptions.py` — append, after two blank lines:

  ```python
  class RegistrationError(SubstrateError):
      pass
  ```

- `src/substrate/topology/registration.py`:
  - delete the two lines `class RegistrationError(SubstrateError):` and `    pass` and the two blank lines after them;
  - replace the line `from .._support.errors import SubstrateError` with `from ..exceptions import RegistrationError as RegistrationError`.

### Content assertions

- `grep -c "^class RegistrationError" src/substrate/exceptions.py` prints `1`; the same `grep` on `src/substrate/topology/registration.py` prints `0`.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate, substrate.exceptions as n, substrate.topology.registration as o; assert o.RegistrationError is n.RegistrationError is substrate.RegistrationError"` returns 0.

### Command exit codes

Each command is run as `uv run --locked --extra dev --python 3.12 <command>`.

- `python -m pytest tests/kernel/test_to_registration.py tests/kernel/test_error_hierarchy.py tests/test_public_api.py -q` returns 0
- `ruff check .` returns 0
- `ruff format --check .` returns 0
- `mypy` returns 0
- `lint-imports` returns 0

## observation contract

`uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py` returns 0 and its last line is `12 of 12 records match their committed form`. No record changes.

## done criteria

`RegistrationError` is defined once, in `exceptions.py`, and both import paths give the same class.

## notes

The form `import X as X` marks a re-export for `mypy --strict` and `ruff`.

## self-review checklist

- [x] Scope is concrete and bounded (one paragraph; one verifiable property of the artifact).
- [x] `context_files` covers everything the Agent needs to read; no UI, no SDK.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable: content assertions are concrete, command exit codes are runnable.
- [x] `pass_kind: architecture`: the observation contract names the run-record comparison.
- [x] Sprint sweet spot honored: 2 files changed, one concept.
