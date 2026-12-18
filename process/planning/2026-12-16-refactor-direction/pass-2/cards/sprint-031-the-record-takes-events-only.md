---
id: 031
status: pending
phase: 2
pass_kind: architecture
---

# Sprint 031 — frame and RecordWriter.append take an Event only

## scope

`framing.frame` and `RecordWriter.append` take an `Event` alone, in the signature and in the body. This ends the parallel change cards 012 and 013 began, and finishes both files.

## prerequisites

- 014, 015, 018, 020 (move every caller to Events)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-2/FORM.md`, §1
- `src/substrate/record/framing.py`
- `src/substrate/record/record_writer.py`
- `src/substrate/encoding.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The same bytes for the same event.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/record/framing.py`
- `src/substrate/record/record_writer.py`

### Edits

**`src/substrate/record/framing.py`**, the imports as card 012 leaves them. Old:

```python
from typing import Any, NoReturn, cast

import rfc8785

from ..encoding import CanonicalValue, to_canonical_builtins
```

New:

```python
from typing import Any, NoReturn

import rfc8785

from ..encoding import canonical_bytes, to_canonical_builtins
```

**`src/substrate/record/framing.py`**, the guards as card 012 leaves them. Old:

```python
def _refuse_fields_the_crc_cannot_precede(fields: dict[str, CanonicalValue]) -> None:
```

New:

```python
def _refuse_fields_the_crc_cannot_precede(fields: tuple[str, ...]) -> None:
```

**`src/substrate/record/framing.py`**, the start of `frame` as card 012 leaves it. Old:

```python
def frame(event: Event | dict[str, Any]) -> bytes:
    fields = cast("dict[str, CanonicalValue]", to_canonical_builtins(event))
    _refuse_fields_the_crc_cannot_precede(fields)
    hashed = rfc8785.dumps(fields)
```

New:

```python
def frame(event: Event) -> bytes:
    _refuse_fields_the_crc_cannot_precede(type(event).__struct_fields__)
    hashed = canonical_bytes(event)
```

**`src/substrate/record/record_writer.py`**, `append` as card 013 leaves it. Old:

```python
    def append(self, event: Event | dict[str, Any]) -> None:
        line = framing.frame(event)
        os.write(self._fd, line)
        self._seg_bytes += len(line)
        seq = event.seq if isinstance(event, Event) else int(event["seq"])
        if self._first_seq is None:
            self._first_seq = seq
        self._last_seq = seq
        self._maybe_fsync()
```

New:

```python
    def append(self, event: Event) -> None:
        line = framing.frame(event)
        os.write(self._fd, line)
        self._seg_bytes += len(line)
        if self._first_seq is None:
            self._first_seq = event.seq
        self._last_seq = event.seq
        self._maybe_fsync()
```

### Content assertions

- `grep -q "^def frame(event: Event) -> bytes:$" src/substrate/record/framing.py`
- `grep -q "    def append(self, event: Event) -> None:$" src/substrate/record/record_writer.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/record/framing.py src/substrate/record/record_writer.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --select ANN401 src/substrate/record/framing.py src/substrate/record/record_writer.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/record/framing.py src/substrate/record/record_writer.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/record tests/runtime/test_append_at_rest.py` returns 0
- `uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 12: the existing `canonical_bytes` encodes the Event, `hashed = canonical_bytes(event)`.
- 16: an event has one form when it is written, `def append(self, event: Event) -> None:`; its type says its fields, `type(event).__struct_fields__`, and the `cast` goes.

## done criteria

No signature on the writing path accepts a dict.

## notes

`canonical_bytes(event)` is `rfc8785.dumps(to_canonical_builtins(event))` (`encoding.py`), the pipeline the form names. The guards ask which fields the Event's type has, and msgspec gives them in `__struct_fields__`. `verify_line` keeps the other two imports.

A dict given to `frame` now fails. Three tests of substrate-ui give it one: `test_lazy_turn_index.py`, `test_session_turn_numbering.py` and `test_boot_scan_restart.py`. Cards 041, 042 and 039 change them.

`Any` stays imported in both files, for the frames `verify_line` and `recover` return and for the manifest.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
