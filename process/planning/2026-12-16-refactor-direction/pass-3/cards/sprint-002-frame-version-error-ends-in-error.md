---
id: 002
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 002 — `UnsupportedFrameVersion` becomes `UnsupportedFrameVersionError`

## scope

In `record/exceptions.py`, `UnsupportedFrameVersion` becomes `UnsupportedFrameVersionError`, and the old name stays as an alias of it. `tests/record/test_unsupported_frame_version.py` reads the new name and checks that the public old name is the same class.

## prerequisites

- none

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/PLAN-2026-12-16-refactor-direction-r4.md`, "The code inside the files", pass 3
- `src/substrate/record/exceptions.py`
- `tests/record/test_unsupported_frame_version.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `from substrate.record.exceptions import UnsupportedFrameVersion` keeps working.
- The error keeps its fields `kind`, `version` and `supported`, and its message.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/record/exceptions.py`
- `tests/record/test_unsupported_frame_version.py`

### Edits

**`src/substrate/record/exceptions.py`**, lines 43–55. Old:

```python
class UnsupportedFrameVersion(SubstrateError):
    def __init__(self, kind: str, version: int, supported: int) -> None:
        self.kind = kind
        self.version = version
        self.supported = supported
        super().__init__(
            f"{kind}@{version}: this reader supports {kind} up to version {supported}; "
            f"the record was written by a newer substrate"
        )


class ReplayError(SubstrateError):
    pass
```

New:

```python
class UnsupportedFrameVersionError(SubstrateError):
    def __init__(self, kind: str, version: int, supported: int) -> None:
        self.kind = kind
        self.version = version
        self.supported = supported
        super().__init__(
            f"{kind}@{version}: this reader supports {kind} up to version {supported}; "
            f"the record was written by a newer substrate"
        )


UnsupportedFrameVersion = UnsupportedFrameVersionError


class ReplayError(SubstrateError):
    pass
```

**`tests/record/test_unsupported_frame_version.py`**, line 3. Old:

```python
"""Tests that a lifecycle frame newer than the reader raises `UnsupportedFrameVersion`."""
```

New:

```python
"""Tests that a lifecycle frame newer than the reader raises `UnsupportedFrameVersionError`."""
```

**`tests/record/test_unsupported_frame_version.py`**, line 13. Old:

```python
from substrate.record.exceptions import UnsupportedFrameVersion
```

New:

```python
from substrate.record.exceptions import UnsupportedFrameVersionError
```

**`tests/record/test_unsupported_frame_version.py`**, line 47. Old:

```python
    with pytest.raises(UnsupportedFrameVersion) as info:
```

New:

```python
    with pytest.raises(UnsupportedFrameVersionError) as info:
```

**`tests/record/test_unsupported_frame_version.py`**, lines 57–63. Old:

```python
    with pytest.raises(UnsupportedFrameVersion):
        list(record.events())


def test_the_error_is_public_on_the_api():
    assert substrate.UnsupportedFrameVersion is UnsupportedFrameVersion
    assert "UnsupportedFrameVersion" in substrate.__all__
```

New:

```python
    with pytest.raises(UnsupportedFrameVersionError):
        list(record.events())


def test_the_old_name_is_public_and_is_the_same_error():
    assert substrate.UnsupportedFrameVersion is UnsupportedFrameVersionError
    assert "UnsupportedFrameVersion" in substrate.__all__
```

### Content assertions

- `grep -q "^class UnsupportedFrameVersionError(SubstrateError):$" src/substrate/record/exceptions.py`
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --target-version py312 --select N818 src/substrate/record/exceptions.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/record/exceptions.py tests/record/test_unsupported_frame_version.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/record/exceptions.py tests/record/test_unsupported_frame_version.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/record/test_unsupported_frame_version.py tests/test_exceptions.py tests/test_structure.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 6: an error class name ends in `Error`.
- 12: the old name is a plain alias, as in card 001.

## done criteria

The class ends in `Error`, and the old name is the same class.

## notes

The public test is renamed because it now says what the old name is; its two assertions stay. The new name becomes public in card 015, where `tests/test_public_api.py` covers it.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
