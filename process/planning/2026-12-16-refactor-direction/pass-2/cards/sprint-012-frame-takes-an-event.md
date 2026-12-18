---
id: 012
status: pending
phase: 2
pass_kind: architecture
---

# Sprint 012 — frame takes an Event

## scope

`framing.frame` encodes an `Event`. Until card 031 its signature accepts the envelope dict beside it. Its two guards stay, and `tests/record/test_framing.py` builds Events and reaches the guards with subclasses of `Event`.

## prerequisites

- 009 (changes `record/framing.py`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-2/FORM.md`, §1
- `docs/specs/technical_spec/draft6.md`, §3.3 and §4.1
- `src/substrate/record/framing.py`
- `src/substrate/event/event.py`
- `src/substrate/encoding.py`
- `tests/record/test_framing.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The same bytes for the same event, given as an Event or as its dict.
- The two guards raise `ValueError` with the text they have.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/record/framing.py`
- `tests/record/test_framing.py`

### Edits

**`src/substrate/record/framing.py`**, lines 9–15 as card 009 leaves them. Old:

```python
from typing import Any, cast

import rfc8785

from ..encoding import CanonicalValue, to_canonical_builtins
from ..exceptions import CRCMismatchError
from .exceptions import FrameTooLargeError, SegmentDamagedError, TornFrameError
```

New:

```python
from typing import Any, NoReturn, cast

import rfc8785

from ..encoding import CanonicalValue, to_canonical_builtins
from ..event import Event
from ..exceptions import CRCMismatchError
from .exceptions import FrameTooLargeError, SegmentDamagedError, TornFrameError
```

**`src/substrate/record/framing.py`**, lines 24–48 as card 009 leaves them. Old:

```python
def frame(envelope: dict[str, Any]) -> bytes:
    if "crc" in envelope:
        raise ValueError("frame() expects an envelope WITHOUT a crc field (§3.3)")
    builtins = cast("dict[str, CanonicalValue]", to_canonical_builtins(envelope))
    bad = [k for k in builtins if str(k) < "crc"]
    if bad:
        raise ValueError(
            f"frame() crc-splice precondition violated: top-level envelope key(s) {bad} sort "
            f"before 'crc' under JCS — the splice would emit non-canonical bytes. A new "
            f"envelope key sorting before 'crc' must use a full re-encode, not the splice."
        )
    b_hash = rfc8785.dumps(builtins)
    crc = _crc8(b_hash)
    b_disk = b'{"crc":"' + crc.encode("ascii") + b'",' + b_hash[1:]
    line = b_disk + b"\n"
    if len(line) > FRAME_MAX_BYTES:
        raise FrameTooLargeError(
            f"frame is {len(line)} bytes > FRAME_MAX_BYTES ({FRAME_MAX_BYTES}); "
            f"oversized payloads belong in the blob store (§3.7)"
        )
    return line


def _reject_constant(name: str) -> Any:
    raise ValueError(f"non-JSON constant {name} in a frame")
```

New:

```python
def _refuse_fields_the_crc_cannot_precede(fields: dict[str, CanonicalValue]) -> None:
    if "crc" in fields:
        raise ValueError("frame() expects an envelope WITHOUT a crc field (§3.3)")
    bad = [name for name in fields if name < "crc"]
    if bad:
        raise ValueError(
            f"frame() crc-splice precondition violated: top-level envelope key(s) {bad} sort "
            f"before 'crc' under JCS — the splice would emit non-canonical bytes. A new "
            f"envelope key sorting before 'crc' must use a full re-encode, not the splice."
        )


def frame(event: Event | dict[str, Any]) -> bytes:
    fields = cast("dict[str, CanonicalValue]", to_canonical_builtins(event))
    _refuse_fields_the_crc_cannot_precede(fields)
    hashed = rfc8785.dumps(fields)
    line = b'{"crc":"' + _crc8(hashed).encode("ascii") + b'",' + hashed[1:] + b"\n"
    if len(line) > FRAME_MAX_BYTES:
        raise FrameTooLargeError(
            f"frame is {len(line)} bytes > FRAME_MAX_BYTES ({FRAME_MAX_BYTES}); "
            f"oversized payloads belong in the blob store (§3.7)"
        )
    return line


def _reject_constant(name: str) -> NoReturn:
    raise ValueError(f"non-JSON constant {name} in a frame")
```

**`tests/record/test_framing.py`**, lines 5–41. Old:

```python
import pytest
from hypothesis import given
from hypothesis import strategies as st

import substrate.record.framing as framing
from substrate.exceptions import CRCMismatchError
from substrate.record.exceptions import FrameTooLargeError, TornFrameError


def _env(seq, payload=None):
    return {
        "seq": seq,
        "kind": "K",
        "schema": "K@1",
        "producer": None,
        "t": 0.0,
        "payload": payload if payload is not None else {"n": seq},
    }


def test_frame_is_one_terminated_line_and_verifies():
    line = framing.frame(_env(1))
    assert line.endswith(b"\n") and line.count(b"\n") == 1
    env = framing.verify_line(line[:-1])
    assert env == _env(1)
    assert "crc" not in env


def test_frame_rejects_preexisting_crc():
    with pytest.raises(ValueError):
        framing.frame({**_env(1), "crc": "deadbeef"})


def test_frame_too_large(monkeypatch):
    monkeypatch.setattr(framing, "FRAME_MAX_BYTES", 32)
    with pytest.raises(FrameTooLargeError):
        framing.frame(_env(1, payload={"big": "x" * 100}))
```

New:

```python
import msgspec
import pytest
from hypothesis import given
from hypothesis import strategies as st

import substrate.record.framing as framing
from substrate.event import Event, ProducerRef
from substrate.exceptions import CRCMismatchError
from substrate.record.exceptions import FrameTooLargeError, TornFrameError


class _EventWithCrc(Event, frozen=True):
    crc: str


class _EventWithAlpha(Event, frozen=True):
    alpha: str


def _event(seq, payload=None):
    return Event(
        seq=seq,
        kind="K",
        schema="K@1",
        producer=None,
        t=0.0,
        payload=payload if payload is not None else {"n": seq},
    )


def test_frame_is_one_terminated_line_and_verifies():
    line = framing.frame(_event(1))
    assert line.endswith(b"\n") and line.count(b"\n") == 1
    fields = framing.verify_line(line[:-1])
    assert fields == msgspec.to_builtins(_event(1))
    assert "crc" not in fields


def test_frame_rejects_preexisting_crc():
    event = _EventWithCrc(
        seq=1, kind="K", schema="K@1", producer=None, t=0.0, payload={}, crc="deadbeef"
    )
    with pytest.raises(ValueError, match="WITHOUT a crc field"):
        framing.frame(event)


def test_frame_too_large(monkeypatch):
    monkeypatch.setattr(framing, "FRAME_MAX_BYTES", 32)
    with pytest.raises(FrameTooLargeError):
        framing.frame(_event(1, payload={"big": "x" * 100}))
```

**`tests/record/test_framing.py`**, lines 45–95 before the edit above. On the lines 45, 57, 65, 66, 73, 74, 81, 82, 84, 88, 90 and 95 every `_env(` becomes `_event(`. Nothing else on those lines changes. For example, old:

```python
    good = framing.frame(_env(1)) + framing.frame(_env(2)) + framing.frame(_env(3))
```

New:

```python
    good = framing.frame(_event(1)) + framing.frame(_event(2)) + framing.frame(_event(3))
```

**`tests/record/test_framing.py`**, lines 101–130 before the edits above, up to the line before `"unicode"`. Old:

```python
def test_crc_splice_is_byte_identical_to_full_reencode():
    import rfc8785

    from substrate.encoding import to_canonical_builtins

    cases = [
        {
            "seq": 0,
            "kind": "substrate.RunStarted",
            "schema": "substrate.RunStarted@1",
            "producer": None,
            "t": 1.0,
            "payload": {"a": 1, "z": [1, 2], "m": {"k": "v"}},
        },
        {
            "seq": 7,
            "kind": "CountReached",
            "schema": "CountReached@1",
            "producer": {"kind": "c", "instance": "01ABC", "parent": None},
            "t": 1.5,
            "payload": {"n": 3},
        },
        {"seq": 99, "kind": "X", "schema": "X@1", "producer": None, "t": 0.0, "payload": {}},
        {
            "seq": 5,
            "kind": "Note",
            "schema": "Note@1",
            "producer": None,
            "t": 2.0,
            "payload": {
```

New:

```python
def test_crc_splice_is_byte_identical_to_full_reencode():
    import rfc8785

    from substrate.encoding import to_canonical_builtins

    cases = [
        Event(
            seq=0,
            kind="substrate.RunStarted",
            schema="substrate.RunStarted@1",
            producer=None,
            t=1.0,
            payload={"a": 1, "z": [1, 2], "m": {"k": "v"}},
        ),
        Event(
            seq=7,
            kind="CountReached",
            schema="CountReached@1",
            producer=ProducerRef(kind="c", instance="01ABC", parent=None),
            t=1.5,
            payload={"n": 3},
        ),
        Event(seq=99, kind="X", schema="X@1", producer=None, t=0.0, payload={}),
        Event(
            seq=5,
            kind="Note",
            schema="Note@1",
            producer=None,
            t=2.0,
            payload={
```

Lines 131–135, the five strings of that payload, stay as they are.

**`tests/record/test_framing.py`**, lines 136–160 before the edits above, from the line after `"u2028"` to the end of the file. Old:

```python
            },
        },
    ]
    for env in cases:
        line = framing.frame(env)
        b_disk = line[:-1]
        builtins = to_canonical_builtins(env)
        crc = b_disk[len(b'{"crc":"') :].split(b'"', 1)[0]
        full = rfc8785.dumps({**builtins, "crc": crc.decode()})
        assert b_disk == full, f"splice diverged from full re-encode for {env['kind']}"
        assert framing.verify_line(b_disk)["seq"] == env["seq"]


def test_frame_fails_loud_if_a_key_sorts_before_crc():
    bad_env = {
        "seq": 0,
        "kind": "X",
        "schema": "X@1",
        "producer": None,
        "t": 0.0,
        "payload": {},
        "alpha": "a key that sorts before crc",
    }
    with pytest.raises(ValueError, match="sort before 'crc'"):
        framing.frame(bad_env)
```

New:

```python
            },
        ),
    ]
    for event in cases:
        line = framing.frame(event)
        b_disk = line[:-1]
        builtins = to_canonical_builtins(event)
        crc = b_disk[len(b'{"crc":"') :].split(b'"', 1)[0]
        full = rfc8785.dumps({**builtins, "crc": crc.decode()})
        assert b_disk == full, f"splice diverged from full re-encode for {event.kind}"
        assert framing.verify_line(b_disk)["seq"] == event.seq


def test_frame_fails_loud_if_a_key_sorts_before_crc():
    event = _EventWithAlpha(
        seq=0, kind="X", schema="X@1", producer=None, t=0.0, payload={}, alpha="sorts first"
    )
    with pytest.raises(ValueError, match="sort before 'crc'"):
        framing.frame(event)
```

### Content assertions

- `sh -c '! grep -n "_env(\|bad_env" tests/record/test_framing.py'`
- `uv run --locked --extra dev --python 3.12 python -c "t = open('tests/record/test_framing.py', encoding='utf-8').read(); raise SystemExit(not (chr(0x2028) in t and chr(0x2029) in t))"`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/record/framing.py tests/record/test_framing.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --select ANN401 src/substrate/record/framing.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/record/framing.py tests/record/test_framing.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/record tests/runtime/test_failure_frames.py` returns 0
- `uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 12: the Event goes through the existing `to_canonical_builtins`, which takes a Struct.
- 14: the guards are one named step, `_refuse_fields_the_crc_cannot_precede(fields)`, and `frame` builds the line.
- 16: a function that only raises says so, `def _reject_constant(name: str) -> NoReturn:`.
- 21: the guard tests go through `frame` with an event that breaks the rule, `_EventWithCrc(…)`.

## done criteria

`frame` gives the same bytes for an Event as for its dict, and the framing tests build Events.

## notes

The line is spliced, not encoded twice: `crc` sorts first, so the canonical bytes with it are the canonical bytes without it and one field in front. Both guards now read the plain form, not the argument, which lets one body serve an Event and a dict. That also keeps `substrate-ui/tests/orchestration/registry/test_boot_scan_restart.py:105–120` working after card 031: it calls `frame`, by way of `substrate.testing_support.assertions`, with a dict, and that test may not change. `json.loads` declares `parse_constant` as a callable that returns any value, which a `NoReturn` function fits. The file's test for the second guard used a sentence as the value of `alpha`; the value is not read.

Line 135 of the old test holds a U+2028 and a U+2029 character inside its string, which the test needs. The edits leave that line and its four neighbours alone.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
