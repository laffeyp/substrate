# Sprint 054 — the record reader names the types it takes

---
id: 054
status: pending
phase: 2
pass_kind: architecture
---

## scope

In `record/record_reader.py`, `load_envelopes` names what it accepts, `_is_blob_stub` tells the type checker what a stub is, and `resolve_blob_payload` takes `object`. The checkable property: no parameter in the file is annotated `Any`. The return type of `resolve_blob_payload` stays `Any` here; the notes say why.

## prerequisites

- none

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-2/FORM.md`, section 7
- `src/substrate/record/record_reader.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- `load_envelopes` still raises `TypeError` for a value that is neither a path nor an iterable
- a payload that is not a stub is returned as given

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/record/record_reader.py`

### Edits

Line 11, old:

```python
from typing import Any
```

New:

```python
from typing import Any, TypeGuard
```

Line 48, old:

```python
def load_envelopes(record: Any, *, resolve_blobs: bool = False) -> list[dict[str, Any]]:
```

New:

```python
def load_envelopes(
    record: Path | str | Iterable[dict[str, Any]], *, resolve_blobs: bool = False
) -> list[dict[str, Any]]:
```

Lines 131–135, old:

```python
def _is_blob_stub(payload: Any) -> bool:
    return isinstance(payload, dict) and set(payload) == {"$blob", "bytes"}


def resolve_blob_payload(payload: Any, root: Path | str) -> Any:
```

New:

```python
def _is_blob_stub(payload: object) -> TypeGuard[dict[str, Any]]:
    return isinstance(payload, dict) and set(payload) == {"$blob", "bytes"}


def resolve_blob_payload(payload: object, root: Path | str) -> Any:
```

### Content assertions

- `grep -Fq "record: Path | str | Iterable[dict[str, Any]], *, resolve_blobs: bool = False" src/substrate/record/record_reader.py` returns 0
- `grep -Fq "def _is_blob_stub(payload: object) -> TypeGuard[dict[str, Any]]:" src/substrate/record/record_reader.py` returns 0
- `grep -Fq "def resolve_blob_payload(payload: object, root: Path | str) -> Any:" src/substrate/record/record_reader.py` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/record/record_reader.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/record/record_reader.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/record/test_blob_claim_check.py tests/record/test_read_range.py tests/record/test_record_read_model.py tests/record/test_record_comparator.py` returns 0

## rules

- 12: `TypeGuard`, from the standard library, carries what `_is_blob_stub` proved to the code that reads `payload["$blob"]`.
- 16: `record: Path | str | Iterable[dict[str, Any]]` is the type `Record.of`, `replay` and `view_at` already write for the same argument.

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

Every parameter of the file has its type, and the checks return 0.

## notes

Form section 7: case 1 for `record`, case 4 for `payload`. `TypeGuard` and not `TypeIs`, because a dict that is not a stub is still a dict.

`resolve_blob_payload` returns any JSON value, so case 4 makes its return type `object`. One caller does not compile with that: `runtime/external_event.py:87` is `dict(resolve_blob_payload(opening["payload"], root))`, and `dict` takes no `object`. That file belongs to `events`, whose form section 2 replaces the line. The return type is therefore left, reported to the supervisor and named in the deck, and no check here runs `ANN401`.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
