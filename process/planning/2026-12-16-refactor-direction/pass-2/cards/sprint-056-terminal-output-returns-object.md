# Sprint 056 — `terminal_output` returns `object` and catches what a bad record raises

---
id: 056
status: pending
phase: 2
pass_kind: architecture
---

## scope

`terminal_output` in `record/projections/summary.py` returns the payload of the last event whose kind is not reserved, typed `object`. It returns `None` for the errors an unreadable or damaged record raises, and lets any other error pass. A new test file covers it, since no test in this repository does. The checkable property: `ANN401` finds nothing in `summary.py`, `terminal_output` has no blind `except`, and the new tests pass.

## prerequisites

- none

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-2/FORM.md`, sections 6 and 7
- `src/substrate/event/kinds.py`
- `src/substrate/exceptions.py`
- `src/substrate/record/exceptions.py`
- `src/substrate/record/framing.py`
- `src/substrate/record/record_reader.py`
- `src/substrate/record/projections/summary.py`

## signal contract

### Emits

- none

### Consumes

- the context files

### Invariants

- an unreadable record, a damaged record and a record with no application event still give `None`

## artifact contract

### Files created

- `tests/record/projections/test_summary.py`

### Files modified

- `src/substrate/record/projections/summary.py`

### Edits

`src/substrate/record/projections/summary.py`, lines 7–11, old:

```python
from pathlib import Path
from typing import Any

from ...event.kinds import RUN_STARTED
from ..record_reader import read_first_envelope, read_record
```

New:

```python
from pathlib import Path

from ...event.kinds import RUN_STARTED, is_reserved
from ...exceptions import SubstrateError
from ..record_reader import read_first_envelope, read_record
```

`src/substrate/record/projections/summary.py`, lines 26–35, old:

```python
def terminal_output(record_root: str) -> Any:
    try:
        envelopes = list(read_record(Path(record_root)))
    except Exception:  # noqa: BLE001 — a torn record is a real state; no output
        return None
    for envelope in reversed(envelopes):
        if str(envelope.get("kind", "")).startswith("substrate."):
            continue
        return envelope.get("payload")
    return None
```

New:

```python
def terminal_output(record_root: str) -> object:
    try:
        envelopes = list(read_record(Path(record_root)))
    except (OSError, SubstrateError, ValueError):
        return None
    for envelope in reversed(envelopes):
        if not is_reserved(str(envelope.get("kind", ""))):
            return envelope.get("payload")
    return None
```

`tests/record/projections/test_summary.py`, the whole file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that `terminal_output` gives the last payload a run's application emitted."""

from pathlib import Path

import pytest
from msgspec import Struct

from substrate.producer.definition import Producer
from substrate.record.projections.summary import terminal_output
from substrate.runtime.execution import Runtime
from substrate.termination.policy import quiescence
from substrate.topology.definition import Initial, Topology


class Said(Struct, frozen=True):
    text: str


async def speak(_input):
    for text in ("one", "two", "한"):
        yield Said(text=text)


_speaker = Producer(speak, (Said,))
_speaking = Topology(
    producers=(_speaker,),
    initial=(Initial(_speaker, input=None),),
    termination=quiescence(),
)


async def test_terminal_output_is_the_last_application_payload(tmp_path: Path) -> None:
    root = tmp_path / "run"
    await Runtime(root).run(_speaking)

    output = terminal_output(str(root))

    assert output == {"text": "한"}


def test_terminal_output_of_a_folder_with_no_record_is_none(tmp_path: Path) -> None:
    assert terminal_output(str(tmp_path)) is None


@pytest.mark.parametrize(
    ("written", "damaged"),
    [(b'"two"', b'"twx"'), ("한".encode(), b"\xed\xb5\x9c")],
    ids=["a-changed-letter", "one-bit-makes-a-lone-surrogate"],
)
async def test_terminal_output_of_a_damaged_record_is_none(
    tmp_path: Path, written: bytes, damaged: bytes
) -> None:
    root = tmp_path / "run"
    await Runtime(root).run(_speaking)
    (segment,) = root.glob("events-*.jsonl")
    segment.write_bytes(segment.read_bytes().replace(written, damaged))

    output = terminal_output(str(root))

    assert output is None
```

### Content assertions

- `grep -Fq "def terminal_output(record_root: str) -> object:" src/substrate/record/projections/summary.py` returns 0
- `grep -Fq "except (OSError, SubstrateError, ValueError):" src/substrate/record/projections/summary.py` returns 0
- `sh -c '! grep -Fq "\"substrate.\"" src/substrate/record/projections/summary.py'` returns 0
- `test -s tests/record/projections/test_summary.py` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/record/projections/summary.py tests/record/projections/test_summary.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/record/projections/summary.py tests/record/projections/test_summary.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --select ANN401 src/substrate/record/projections/summary.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/record/projections/test_summary.py` returns 0

## rules

- 12: `is_reserved(str(envelope.get("kind", "")))` calls the test `event/kinds.py` has.
- 14: the loop returns at the first application event from the end, with no `continue`.
- 16: `-> object` says the payload may be any value.
- 19: `except (OSError, SubstrateError, ValueError)` names what a bad record raises, around the one line that reads it.
- 21: `test_terminal_output_of_a_damaged_record_is_none` damages a real record and reads it through the public function.

## observation contract

Not required: `pass_kind: architecture`. What a readable, an unreadable and a damaged record give is unchanged, and the tests check it.

## done criteria

`terminal_output` is at the form and tested, and the checks return 0.

## notes

Form section 7, case 4. What `read_record` raises for a bad record, with blobs left unresolved:

- `OSError`: a segment that cannot be opened or read.
- `SubstrateError`: `RecordGapError`, `CRCMismatchError` and its subclass `SegmentDamagedError`, and `NonCanonicalValueError`, which `verify_line` lets through when a damaged number leaves the canonical range.
- `ValueError`: `rfc8785.CanonicalizationError`, and `UnicodeEncodeError` for a key. `json.loads` decodes bytes with `surrogatepass`, so one changed bit in a character such as `한` (`ED 95 9C` to `ED B5 9C`) parses as a lone surrogate. `verify_line` then calls `rfc8785.dumps` outside its `try`, and that refuses the string. Neither error is a `SubstrateError`.

`verify_line` in `record/framing.py` is the better home for the third: it could raise `TornFrameError` for any line it cannot encode. That file belongs to `events`, so the point is reported, and the second case of the damage test holds before and after such a change.

`run_name` in the same file is not touched. The one caller outside this repository, `topologies/session/session_tools/run_topology.py:123` in substrate-ui, puts the value in a dict and calls nothing on it. Card 063 corrects the return type in `docs/api.md`.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
