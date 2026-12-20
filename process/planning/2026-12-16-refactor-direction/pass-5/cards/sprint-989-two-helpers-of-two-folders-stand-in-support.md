---
id: 989
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 989 — two helpers that two folders write stand in support

*Committed in substrate-ui.*

## scope

A topology held by a gate is written in a test of the routes and again in a test of the session's tools. A driver that answers from a list is written in a test of the command line, in one of the session routes and in three of the language analysis. Each gets one home in `tests/support/`. This card changes the three tests of its own folders; card 1017 changes the other four.

## prerequisites

- 407, 409, 419, 560, 617 (change the three tests)
- 945, 946, 948 (the places of the files)
- 961, 965, 971, 972 (change the three tests)

## context_files

- `../standards/python-form.md`, rules 7, 12 and 16
- `../sdd-kit-3/AGENTS.md`
- `tests/backend/runs/test_server_topology_run.py`
- `tests/command_line/test_language_verb.py`
- `tests/backend/sessions/test_language_shift_route.py`
- `tests/topologies/session/session_tools/test_run_topology.py`, its `_held_topology`
- `tests/topologies/session/language_analysis/test_language_lines.py`, its `Scripted`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The held topology gives the events `HeldFirst` and `HeldSecond`, and the second waits for the gate at most 30 seconds.
- The driver is named `scripted`, names its model `Scripted`, and gives its replies in their order.
- The three tests keep their names and their assertions.

## artifact contract

### Files created

- `tests/support/held_topology.py`, `tests/support/scripted_replies.py`

### Files modified

- `tests/backend/runs/test_server_topology_run.py`
- `tests/command_line/test_language_verb.py`
- `tests/backend/sessions/test_language_shift_route.py`

### Edits

1. **`tests/support/held_topology.py`**, new:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""A topology that gives one event at once and holds its second until the test opens a gate."""

from __future__ import annotations

import asyncio
import threading
from collections.abc import AsyncIterator

from msgspec import Struct
from substrate import Initial, PerEvent, Producer, Topology, Trigger, quiescence

HOLD_SECONDS = 30


class HeldFirst(Struct, frozen=True):
    value: int


class HeldSecond(Struct, frozen=True):
    value: int


async def _first(_input: None) -> AsyncIterator[HeldFirst]:
    yield HeldFirst(value=1)


def held_topology(gate: threading.Event) -> Topology:
    async def _second(_input: None) -> AsyncIterator[HeldSecond]:
        await asyncio.to_thread(gate.wait, HOLD_SECONDS)
        yield HeldSecond(value=2)

    first = Producer(_first, (HeldFirst,))
    second = Producer(_second, (HeldSecond,))
    return Topology(
        producers=(first, second),
        triggers=(
            Trigger(
                on=HeldFirst,
                start=second,
                input=lambda context: None,
                policy=PerEvent(),
            ),
        ),
        initial=(Initial(first, None),),
        termination=quiescence(),
    )
```

2. **`tests/support/scripted_replies.py`**, new:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""A driver that answers each prompt with the next reply it was given."""

from __future__ import annotations

from collections.abc import Iterable

from substrate_testing.responders import plain_respond_to


class ScriptedReplies:
    name = "scripted"
    respond = plain_respond_to

    def __init__(self, replies: Iterable[str]) -> None:
        self._model = "Scripted"
        self._replies = iter(replies)

    def _reply(self, _prompt: str) -> str:
        return next(self._replies)
```

3. **`tests/backend/runs/test_server_topology_run.py`**. These go, whole: the classes `HeldFirst`, `HeldSecond` and `HeldVocabulary`, and the function `_held_topology`. With its imports, new:

```python
from support.held_topology import held_topology
```

In `test_clear_during_an_awaited_run_keeps_the_record_being_written`. Old:

```python
        lambda responders, inputs, folder: _held_topology(gate),
```

New:

```python
        lambda responders, inputs, folder: held_topology(gate),
```

4. **`tests/command_line/test_language_verb.py`**. The class `Scripted` goes, whole. With its imports, new:

```python
from support.scripted_replies import ScriptedReplies
```

In `_record`. Old:

```python
    root, driver = tmp_path / "record", Scripted()
```

New:

```python
    root, driver = tmp_path / "record", ScriptedReplies(REPLIES)
```

5. **`tests/backend/sessions/test_language_shift_route.py`**. The class `Scripted` goes, whole. With its imports, new:

```python
from itertools import chain, cycle, islice, repeat

from support.scripted_replies import ScriptedReplies
```

In `test_a_reply_shift_reaches_the_route`. Old:

```python
    scripted = Scripted()
```

New:

```python
    scripted = ScriptedReplies(chain(islice(cycle(SHORT), 22), repeat(LONG)))
```

6. The imports left over, the format, the new files known to git:

```
FILES="tests/support/held_topology.py tests/support/scripted_replies.py tests/backend/runs/test_server_topology_run.py tests/command_line/test_language_verb.py tests/backend/sessions/test_language_shift_route.py"
uv run --project . ruff check --select F401 --fix --quiet $(echo $FILES)
uv run --project . ruff format $(echo $FILES)
git add tests/support
```

### Content assertions

- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select ANN401,SLF001,FBT001,F401,F811,F821 tests/support tests/backend/runs/test_server_topology_run.py tests/backend/sessions/test_language_shift_route.py tests/command_line` returns 0
- `sh -c '! git grep -nE "class (Held|Scripted)|def _held_topology" -- tests/backend tests/command_line'`
- The held topology gives no bare function as a `when`: `sh -c '! grep -n "when=" tests/support/held_topology.py'`

### Command exit codes

- `uv run --project . ruff check tests` returns 0
- `uv run --project . ruff format --check tests` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check` returns 0
- `uv run --project . python scripts/checks/check_names.py` returns 0
- `uv run --project . python -m pytest tests/backend/runs/test_server_topology_run.py tests/command_line/test_language_verb.py tests/backend/sessions/test_language_shift_route.py -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 7: `tests/support/` is for helpers that several folders share, and each module is named for what it holds.
- 12: the copies of each helper would change for the same reason. The Trigger's own default is the Predicate that always says yes, so none is written.

## done criteria

`held_topology` and `ScriptedReplies` each stand once for the folders of this card.

## notes

The Trigger had the name `after-first`, by an enum of one member. No assertion read it, and `Trigger` makes a name from its event.

The copies gave the Trigger `when=lambda context: True`, a bare function, which is a deprecated form. `Trigger.when` is by default `always`, a Predicate with that same answer, and `substrate` does not export the name. No committed record holds this topology: it runs in tests alone.

The second Producer was given an empty mapping it never read. It is given `None`, as the first is.

The driver of `test_language_shift_route.py` reported no tokens under the model `scripted`. `plain_respond_to` counts the words and names the model `Scripted`. The test reads the measure of the replies' words, and no usage.

`plain_respond_to` takes the model's name from `_model`, or from the class when there is none. The other copies are classes named `Scripted`, and the pinned stream `language_producer.frames.json` holds that name twice. The shared driver gives it as its `_model`, so card 1017 leaves the stream as it is.

A script with too few replies raised `IndexError`. It raises `StopIteration`, which a coroutine turns into `RuntimeError`. No test asks for a reply too many.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two helpers that go to their shared home: one concept.
