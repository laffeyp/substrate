---
id: 004
status: pending
phase: 3
pass_kind: functional
---

# Sprint 004 — a line that cannot be encoded is a torn frame

## scope

`verify_line` in `record/framing.py` raises `TornFrameError` for a line that parses as JSON and has no canonical encoding: one that holds a lone surrogate, in a value or in a key, or a number outside the canonical range. Today the encoder's own error comes out, with no segment or line in it, because the readers catch only `TornFrameError` and `CRCMismatchError`.

## prerequisites

- none

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/PLAN-2026-12-16-refactor-direction-r4.md`, "The code inside the files", pass 3
- `src/substrate/record/framing.py`
- `src/substrate/encoding.py`
- `src/substrate/record/record_reader.py`
- `tests/record/test_framing.py`

## signal contract

### Emits

- none; the card reads records and writes none

### Consumes

- the files under `context_files`

### Invariants

- A good line gives the same fields, and a line with a wrong checksum still raises `CRCMismatchError`.
- The bytes `frame` writes do not change.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/record/framing.py`
- `tests/record/test_framing.py`

### Edits

**`src/substrate/record/framing.py`**, lines 13–15. Old:

```python
from ..encoding import canonical_bytes, to_canonical_builtins
from ..event import Event
from ..exceptions import CRCMismatchError
```

New:

```python
from ..encoding import canonical_bytes
from ..event import Event
from ..exceptions import CRCMismatchError, NonCanonicalValueError
```

**`src/substrate/record/framing.py`**, lines 53–65. Old:

```python
def verify_line(line: bytes) -> dict[str, Any]:
    try:
        obj = json.loads(line, parse_constant=_reject_constant)
    except (json.JSONDecodeError, ValueError) as exc:
        raise TornFrameError(f"unparseable frame line: {exc}") from exc
    if not isinstance(obj, dict) or "crc" not in obj:
        raise TornFrameError("frame line is not an object or has no crc field")
    stored_crc = obj["crc"]
    rest = {k: v for k, v in obj.items() if k != "crc"}
    recomputed = _crc8(rfc8785.dumps(to_canonical_builtins(rest)))
    if recomputed != stored_crc:
        raise CRCMismatchError(f"crc mismatch: stored {stored_crc!r}, recomputed {recomputed!r}")
    return rest
```

New:

```python
def _parse_line(line: bytes) -> dict[str, Any]:
    try:
        fields = json.loads(line, parse_constant=_reject_constant)
    except ValueError as exc:
        raise TornFrameError(f"unparseable frame line: {exc}") from exc
    if not isinstance(fields, dict) or "crc" not in fields:
        raise TornFrameError("frame line is not an object or has no crc field")
    return fields


def _compute_crc(fields: dict[str, Any]) -> str:
    try:
        return _crc8(canonical_bytes(fields))
    except (NonCanonicalValueError, rfc8785.CanonicalizationError, UnicodeEncodeError) as exc:
        raise TornFrameError(f"frame line has no canonical encoding: {exc}") from exc


def verify_line(line: bytes) -> dict[str, Any]:
    fields = _parse_line(line)
    stored_crc = fields.pop("crc")
    recomputed = _compute_crc(fields)
    if recomputed != stored_crc:
        raise CRCMismatchError(f"crc mismatch: stored {stored_crc!r}, recomputed {recomputed!r}")
    return fields
```

**`tests/record/test_framing.py`**, lines 64–66. Old:

```python
def test_verify_unparseable_is_torn():
    with pytest.raises(TornFrameError):
        framing.verify_line(b"{not json")
```

New:

```python
def test_verify_unparseable_is_torn():
    with pytest.raises(TornFrameError):
        framing.verify_line(b"{not json")


_PAYLOADS_WITHOUT_AN_ENCODING = {
    "a lone surrogate in a value": rb'"\ud800"',
    "a lone surrogate in a key": rb'{"\ud800":1}',
    "an integer out of range": b"9007199254740992",
    "a float out of range": b"1e999",
}


@pytest.mark.parametrize(
    "payload",
    _PAYLOADS_WITHOUT_AN_ENCODING.values(),
    ids=_PAYLOADS_WITHOUT_AN_ENCODING.keys(),
)
def test_verify_a_line_without_a_canonical_encoding_is_torn(payload):
    with pytest.raises(TornFrameError, match="no canonical encoding"):
        framing.verify_line(b'{"crc":"00000000","payload":' + payload + b"}")


def test_recover_names_the_line_without_a_canonical_encoding():
    first = framing.frame(_event(1))
    bad = rb'{"crc":"00000000","payload":"\ud800"}' + b"\n"

    with pytest.raises(CRCMismatchError, match="line 1"):
        framing.recover(first + bad + framing.frame(_event(3)))
```

### Content assertions

- `sh -c '! grep -n "to_canonical_builtins" src/substrate/record/framing.py'`
- `uv run --locked --extra dev --python 3.12 pytest tests/record/test_framing.py -k "canonical_encoding"`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/record/framing.py tests/record/test_framing.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/record/framing.py tests/record/test_framing.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/record tests/test_structure.py` returns 0

## observation contract

### UI driving steps

- none; the input is a frame line written in the test

### Expected log substrings

- none

### Expected runtime signals

- none; `framing.recover` raises `SegmentDamagedError` with "line 1" for such a line between two good ones

### Expected screenshot / visual state

- none

## rules

- 12: the line is encoded by the existing `canonical_bytes`, as `frame` encodes it.
- 14: `verify_line` names its steps, `_parse_line` and `_compute_crc`.
- 19: the three errors the encoder raises are named, caught around the one call, and kept as the cause.
- 21: the tests give `verify_line` and `recover` bytes and read the error.

## done criteria

Every line `verify_line` cannot encode raises `TornFrameError`, and recovery names its line.

## notes

A probe of the installed `rfc8785` gave the errors: a lone surrogate in a value raises `CanonicalizationError`, in a key `UnicodeEncodeError`; an integer or a float out of range is stopped first by `to_canonical_builtins`, which `canonical_bytes` calls, with `NonCanonicalValueError`. Their messages escape the surrogate, so the new message prints anywhere. `json.JSONDecodeError` is a `ValueError`, so the old tuple named one error twice.

`read_record` turns a `TornFrameError` in a sealed segment into a `CRCMismatchError` that names the segment and the line, `record_reader.py:188`; it needs no change.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two files, one concept.
