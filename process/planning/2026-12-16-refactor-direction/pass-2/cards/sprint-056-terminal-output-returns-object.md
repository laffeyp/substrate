# Sprint 056 — `terminal_output` returns `object` and asks `is_reserved`

---
id: 056
status: pending
phase: 2
pass_kind: architecture
---

## scope

`terminal_output` in `record/projections/summary.py` returns the payload of the last event whose kind is not reserved, typed `object`. A new test file covers it, since no test in this repository does. The checkable property: `ANN401` finds nothing in `summary.py`, and the two new tests pass.

## prerequisites

- none

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-2/FORM.md`, sections 6 and 7
- `src/substrate/event/kinds.py`
- `src/substrate/record/projections/summary.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- an unreadable record and a record with no application event still give `None`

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
    except Exception:  # noqa: BLE001 — a torn record is a real state; no output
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

from msgspec import Struct

from substrate.producer.definition import Producer
from substrate.record.projections.summary import terminal_output
from substrate.runtime.execution import Runtime
from substrate.termination.policy import quiescence
from substrate.topology.definition import Initial, Topology


class Counted(Struct, frozen=True):
    n: int


async def count_to_three(_input):
    for n in (1, 2, 3):
        yield Counted(n=n)


_counter = Producer(count_to_three, (Counted,))
_counting = Topology(
    producers=(_counter,),
    initial=(Initial(_counter, input=None),),
    termination=quiescence(),
)


async def test_terminal_output_is_the_last_application_payload(tmp_path: Path) -> None:
    root = tmp_path / "run"
    await Runtime(root).run(_counting)

    output = terminal_output(str(root))

    assert output == {"n": 3}


def test_terminal_output_of_a_folder_with_no_record_is_none(tmp_path: Path) -> None:
    assert terminal_output(str(tmp_path)) is None
```

### Content assertions

- `grep -Fq "def terminal_output(record_root: str) -> object:" src/substrate/record/projections/summary.py` returns 0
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
- 21: `test_terminal_output_is_the_last_application_payload` runs a topology and reads the result through the public function.

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

`terminal_output` is at the form and tested, and the checks return 0.

## notes

Form section 7, case 4. The `noqa` and its reason stay as they are. The one caller outside this repository, `topologies/session/session_tools/run_topology.py:123` in substrate-ui, puts the value in a dict and calls nothing on it. Card 063 corrects the return type in `docs/api.md`.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
