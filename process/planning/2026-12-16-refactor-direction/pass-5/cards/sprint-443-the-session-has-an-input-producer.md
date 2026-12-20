---
id: 443
status: pending
phase: 5
pass_kind: functional
---

# Sprint 443 — the session has an input Producer

*Committed in substrate-ui.*

## scope

`SESSION_INPUT`, in `topologies/session/session_inputs/input_producer.py`, is the Producer of the five events that come from outside a run: `UserMessage`, `SessionEndRequested`, `InterruptRequested`, `FileWritten` and `TopologyRunStarted`. The session registers it, as `"session_input"`, after its other Producers. `scripts/gen_kinds.py` stops adding the two kinds no Producer declared. Nothing sends an event through it yet.

## prerequisites

- 388, 393 (change `registrations.py`, `events.py` and the seven fixtures)
- 414 (leaves the `gen_kinds.py` this card quotes)
- 425, 429 (change `.importlinter` and `test_modules_import_alone.py`)
- 442 (no Trigger answers the end of this Producer)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `../substrate/process/planning/2026-12-16-refactor-direction/FORM-substrate-ui.md`, "Input from outside" and "Events"
- `../substrate/src/substrate/producer/input_producer.py`
- `topologies/session/producers/registrations.py`, as card 388 leaves it
- `topologies/session/session_vocabulary/kinds.py`
- `scripts/gen_kinds.py`, as card 414 leaves it
- `.importlinter`, the contracts `session-layers` and `members-topologies-session-session_inputs`

## signal contract

### Emits

- none; no event comes from the new Producer before card 447

### Consumes

- the files under `context_files`

### Invariants

- The other Producers keep their order.
- The four files `gen_kinds.py` writes are the same, byte for byte.

## artifact contract

### Files created

- `topologies/session/session_inputs/input_producer.py`

### Files modified

- `topologies/session/producers/registrations.py`
- `topologies/session/session_vocabulary/kinds.py`, one member
- `scripts/gen_kinds.py`
- `.importlinter`, two lines; `tests/orchestration/test_modules_import_alone.py`, one line of its list
- `tests/orchestration/session/test_session_vocabulary_constants.py`, `test_session_declared.py`, `test_session_topology_order.py`, where each lists every Producer
- written again by their own commands, step 7: the seven fixtures of card 388
- `WORKING_AGREEMENT.md`, a new row

### Edits

1. **`topologies/session/session_vocabulary/kinds.py`**, in `SessionProducerKind`. Old:

```python
    LANGUAGE = "language"
    REPORT = "report"
```

New:

```python
    LANGUAGE = "language"
    SESSION_INPUT = "session_input"
    REPORT = "report"
```

2. **`topologies/session/session_inputs/input_producer.py`**, new:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""`SESSION_INPUT`, the Producer of every event that reaches a session from outside its run."""

from __future__ import annotations

from substrate import Producer, input_producer
from topologies.session.events import FileWritten
from topologies.session.events import InterruptRequested
from topologies.session.events import SessionEndRequested
from topologies.session.events import TopologyRunStarted
from topologies.session.events import UserMessage
from topologies.session.session_vocabulary.kinds import SessionProducerKind

type SessionInput = (
    UserMessage | SessionEndRequested | InterruptRequested | FileWritten | TopologyRunStarted
)

SESSION_INPUT: Producer[SessionInput, SessionInput] = input_producer(
    UserMessage,
    SessionEndRequested,
    InterruptRequested,
    FileWritten,
    TopologyRunStarted,
    name=SessionProducerKind.SESSION_INPUT,
)
```

3. **`topologies/session/producers/registrations.py`**. Old:

```python
from topologies.session.prompt_assembly.model_skills.skills import skill_fragment_producer_factory
from topologies.session.triggers.inputs import SessionFacts
```

New:

```python
from topologies.session.prompt_assembly.model_skills.skills import skill_fragment_producer_factory
from topologies.session.session_inputs.input_producer import SESSION_INPUT
from topologies.session.triggers.inputs import SessionFacts
```

In `SessionProducers.registered`. Old:

```python
            *([self.language] if self.language is not None else []),
        ]
```

New:

```python
            *([self.language] if self.language is not None else []),
            SESSION_INPUT,
        ]
```

4. **`scripts/gen_kinds.py`**, in its docstring. Old:

```
  - the same for a run session, and the run start written into a caller's record,
```

New:

```
  - the same for a run session,
```

In `session_kinds`. Old:

```python
    from topologies.session.events import (
        LEGACY_SESSION_KINDS,
        TURN_END_KINDS,
        FileWritten,
        TopologyRunStarted,
    )
```

New:

```python
    from topologies.session.events import LEGACY_SESSION_KINDS, TURN_END_KINDS
```

Old:

```python
    kinds.add(TopologyRunStarted.__name__)
    kinds.add(FileWritten.__name__)
    kinds.update(LIFECYCLE_KINDS)
```

New:

```python
    kinds.update(LIFECYCLE_KINDS)
```

5. **`.importlinter`**, in `session-layers`. Old:

```ini
	events : exceptions : prompt_assembly.resource_names : session_management.state_folders :
```

New:

```ini
	events : exceptions : prompt_assembly.resource_names : session_inputs.input_producer : session_management.state_folders :
```

The rest of the line stays. In `members-topologies-session-session_inputs`. Old:

```ini
	append : attachments : cancel_wait : interrupt
```

New:

```ini
	append : attachments : cancel_wait : input_producer : interrupt
```

The first contract holds the same four names with their folder before each, so this text stands once.

6. The tests. **`tests/orchestration/test_modules_import_alone.py`**. Old:

```python
        "topologies.session.session_inputs.cancel_wait",
```

New:

```python
        "topologies.session.session_inputs.cancel_wait",
        "topologies.session.session_inputs.input_producer",
```

**`tests/orchestration/session/test_session_vocabulary_constants.py`**. Old:

```python
        SessionProducerKind.LANGUAGE,
        "report",
```

New:

```python
        SessionProducerKind.LANGUAGE,
        "session_input",
        "report",
```

**`tests/orchestration/session/test_session_declared.py`**, in `_PRODUCER_KINDS`. Old:

```python
    "interrupt_fragment",
    "skill_fragment",
]
```

New:

```python
    "interrupt_fragment",
    "skill_fragment",
    "session_input",
]
```

**`tests/orchestration/session/test_session_topology_order.py`**, the Producers of its four sessions. In `"plain"`. Old:

```python
            "session_prompt",
            "interrupt_fragment",
            "skill_fragment",
        ],
```

New:

```python
            "session_prompt",
            "interrupt_fragment",
            "skill_fragment",
            "session_input",
        ],
```

In `"full"`. Old:

```python
            "skill_fragment",
            "language",
        ],
```

New:

```python
            "skill_fragment",
            "language",
            "session_input",
        ],
```

In `"run"`. Old:

```python
            "skill_fragment",
            "report",
        ],
```

New:

```python
            "skill_fragment",
            "session_input",
            "report",
        ],
```

In `"ci"`. Old:

```python
            "skill_fragment",
            "driver_stepper",
        ],
```

New:

```python
            "skill_fragment",
            "session_input",
            "driver_stepper",
        ],
```

7. The fixtures, by the two commands of card 388, step 3:

```
uv run --project . python scripts/gen_ci_records.py
SUBSTRATE_REGENERATE_FIXTURES=1 uv run --project . python -m pytest -q -p no:cacheprovider \
  tests/orchestration/mcp_channel/test_mcp_channel.py::test_mcp_frame_stream_is_pinned \
  tests/orchestration/session/test_interrupt_end_to_end.py::test_interrupt_frame_stream_is_pinned \
  tests/orchestration/session/test_settings_change.py::test_settings_change_frame_stream_is_pinned \
  tests/orchestration/language/test_language_producer.py::test_language_frame_stream_is_pinned \
  tests/orchestration/prompts/test_fragment_source_failure.py::test_fragment_failure_frame_stream_is_pinned
```

8. **`WORKING_AGREEMENT.md`**, a new row above the row of `EventAppender`:

```
| `SESSION_INPUT`: the Producer of every event from outside a run, `UserMessage`, `SessionEndRequested`, `InterruptRequested`, `FileWritten` and `TopologyRunStarted`, and their type `SessionInput` | `topologies/session/session_inputs/input_producer.py` | Hides which events a session takes from outside and the kind they are recorded under, `session_input`. Writes no state. |
```

### Content assertions

- `git diff --exit-code -- web/vocabulary`
- The seven fixtures differ from the committed ones in one thing, the declaration of the new Producer. This runs before the commit:

```
before=$(mktemp -d)
git archive HEAD tests/orchestration/fixtures | tar -x -C "$before"
uv run --project . python - "$before" <<'PY'
import json
import sys
from pathlib import Path

from substrate import all_divergences, read_record

FIXTURES = Path("tests/orchestration/fixtures")


def events_of(path):
    return list(read_record(path)) if path.is_dir() else json.loads(path.read_text())


paths = sorted(
    [*FIXTURES.glob("records/*/ci_mode.record"), *FIXTURES.glob("characterization/*.frames.json")]
)
assert len(paths) == 7, paths
for path in paths:
    written = events_of(path)
    (started,) = [event for event in written if event["kind"] == "substrate.RunStarted"]
    declared = started["payload"]["topology"]["producer_kinds"]
    (session_input,) = [producer for producer in declared if producer["kind"] == "session_input"]
    assert len(session_input["schemas"]) == 5
    declared.remove(session_input)
    assert all_divergences(written, events_of(Path(sys.argv[1]) / path)) == [], path
PY
```

### Command exit codes

- `uv run --project . ruff check topologies scripts tests/orchestration` returns 0
- `uv run --project . ruff format --check topologies scripts tests/orchestration` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check topologies/session/session_inputs/input_producer.py topologies/session/producers/registrations.py` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/gen_kinds.py --check` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python scripts/check_server_refs.py` returns 0
- `uv run --project . python -m pytest tests/orchestration/session tests/orchestration/mcp_channel tests/orchestration/language tests/orchestration/prompts/test_fragment_source_failure.py tests/orchestration/applications/test_golden_master.py tests/orchestration/test_modules_import_alone.py tests/test_envelope_kinds_generated_096.py -k "not real_model" -q -p no:cacheprovider` returns 0

## observation contract

The records the tests write name nine Producers where they named eight. The Structure page of a new session lists `session_input` among its Producers, and no longer lists `SessionEndRequested` and `InterruptRequested` as coming from outside.

## rules

- 9: the module imports the events and the names, and stands in their layer, so that the dispatcher, below the other modules of its folder, may import it.
- 12: `input_producer` is substrate's.
- 16: the events from outside are listed once; `SessionInput` is their type.

## done criteria

A session declares each event it takes from outside, and the Producer it comes from.

## notes

The committed records change by design (C9): a `RunStarted` holds every Producer of the run. `parked_session.record` and the records under `harness/fixtures/golden_master/` stand for earlier versions and are not written again.

A probe showed mypy takes `input_producer` with several event types for the Producer of their union.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One new module and where it is registered, with the lists that name every Producer: one concept.
