# Sprint 007 — the top `exceptions.py` holds `NonCanonicalValueError`

---
id: 007
status: pending
phase: 1
pass_kind: architecture
---

## scope

Move `NonCanonicalValueError` from `src/substrate/_support/encoding.py` to `src/substrate/exceptions.py`, where it gains `SubstrateError` as a base beside `ValueError`. `_support/encoding.py` imports it. The checkable property: the class is defined once, in `exceptions.py`, under both bases.

## prerequisites

- 004

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Errors"
- `src/substrate/exceptions.py`
- `src/substrate/_support/encoding.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- `except ValueError` still catches the class, and its message is unchanged
- no module under `src/` catches `SubstrateError` itself, so the added base changes no path

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/exceptions.py`
- `src/substrate/_support/encoding.py`

### Edits

`src/substrate/exceptions.py`, the last two lines as card 004 leaves them, old:

```python
class SequenceOutOfRange(SubstrateError):
    pass
```

New:

```python
class SequenceOutOfRange(SubstrateError):
    pass


class NonCanonicalValueError(SubstrateError, ValueError):
    def __init__(self, message: str, at_path: str) -> None:
        super().__init__(f"{message} (at {at_path})")
        self.at_path = at_path
```

`src/substrate/_support/encoding.py`, lines 31–41, old:

```python
from .limits import JSON_SAFE_INT_MAX, JSON_SAFE_INT_MIN
from .kinds import InvalidReason


class NonCanonicalValueError(ValueError):
    def __init__(self, message: str, at_path: str) -> None:
        super().__init__(f"{message} (at {at_path})")
        self.at_path = at_path


def _check(node: Any, path: str = "$") -> None:
```

New:

```python
from ..exceptions import NonCanonicalValueError
from .limits import JSON_SAFE_INT_MAX, JSON_SAFE_INT_MIN
from .kinds import InvalidReason


def _check(node: Any, path: str = "$") -> None:
```

### Content assertions

- `grep -q "^class NonCanonicalValueError(SubstrateError, ValueError):" src/substrate/exceptions.py` returns 0
- `sh -c '! grep -q "^class NonCanonicalValueError" src/substrate/_support/encoding.py'` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/exceptions.py src/substrate/_support/encoding.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/exceptions.py src/substrate/_support/encoding.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml src/substrate/exceptions.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/exceptions.py src/substrate/_support/encoding.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail -k "[exceptions.py]"` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/record/test_encoding.py tests/kernel/test_robustness_ingestion.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

`NonCanonicalValueError` lives in `exceptions.py` under both bases, and the checks return 0.

## notes

none

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
