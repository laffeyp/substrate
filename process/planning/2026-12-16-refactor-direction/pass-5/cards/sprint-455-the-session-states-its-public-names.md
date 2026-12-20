---
id: 455
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 455 — the session states its public names

*Committed in substrate-ui.*

## scope

The face of `topologies/session/` names `SessionTopology`, its configuration and its events. The faces of `producers/`, `triggers/` and `views/`, whose modules stand in one layer, import and list what code outside each folder uses. The line of `WORKING_AGREEMENT.md` that asks for an empty `__init__.py` goes.

## prerequisites

- 442 (the Predicates of the Triggers; no Predicate imports `triggers/`)
- 444 (leaves the events)
- 453 (the class)
- 454

## context_files

- `../standards/python-form.md`, rule 5
- `../sdd-kit-3/AGENTS.md`
- `../substrate/process/planning/2026-12-16-refactor-direction/FORM-substrate-ui.md`, "Faces"
- `topologies/session/events.py`, its `__all__`
- `topologies/session/topology.py`
- `topologies/session/triggers/factories.py`, `topologies/session/views/projections.py`, `topologies/session/producers/registrations.py`
- `tests/orchestration/test_modules_import_alone.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Every module of the program still imports alone.
- Importers keep the module paths they use.

## artifact contract

### Files created

- none

### Files modified

- `topologies/session/__init__.py`
- `topologies/session/producers/__init__.py`
- `topologies/session/triggers/__init__.py`
- `topologies/session/views/__init__.py`
- `WORKING_AGREEMENT.md`, one row

### Edits

1. **`topologies/session/__init__.py`**, the whole file. New; its comment goes (comment 29):

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The session, a conversation with a model that may use tools: its topology, what the topology is
built from, and the events on its record."""

from topologies.session.configuration import SessionConfig
from topologies.session.events import (
    LEGACY_SESSION_KINDS,
    MODEL_REPLY,
    SESSION_KINDS,
    TURN_END_KINDS,
    Attachment,
    BackgroundTaskEnded,
    FileWritten,
    FinalAnswer,
    HarnessToolCall,
    HarnessToolResult,
    InterruptRequested,
    LanguageDrift,
    LanguageProfile,
    ModelReply,
    ModelReplyFragment,
    ModelThinking,
    Park,
    PromptComposed,
    PromptFragment,
    ReportWritten,
    Returned,
    RunSession,
    SessionChanged,
    SessionEnded,
    SessionEndRequested,
    SessionStarted,
    SessionWarning,
    ToolCall,
    ToolCallOrigin,
    ToolProgress,
    ToolResult,
    TopologyRunEnded,
    TopologyRunStarted,
    TranscriptCompacted,
    UserMessage,
    is_session_kind,
)
from topologies.session.topology import SessionTopology

__all__ = [
    "LEGACY_SESSION_KINDS",
    "MODEL_REPLY",
    "SESSION_KINDS",
    "TURN_END_KINDS",
    "Attachment",
    "BackgroundTaskEnded",
    "FileWritten",
    "FinalAnswer",
    "HarnessToolCall",
    "HarnessToolResult",
    "InterruptRequested",
    "LanguageDrift",
    "LanguageProfile",
    "ModelReply",
    "ModelReplyFragment",
    "ModelThinking",
    "Park",
    "PromptComposed",
    "PromptFragment",
    "ReportWritten",
    "Returned",
    "RunSession",
    "SessionChanged",
    "SessionConfig",
    "SessionEndRequested",
    "SessionEnded",
    "SessionStarted",
    "SessionTopology",
    "SessionWarning",
    "ToolCall",
    "ToolCallOrigin",
    "ToolProgress",
    "ToolResult",
    "TopologyRunEnded",
    "TopologyRunStarted",
    "TranscriptCompacted",
    "UserMessage",
    "is_session_kind",
]
```

2. **`topologies/session/producers/__init__.py`**, which is empty. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The Producers of a session, built from its configuration."""

from topologies.session.producers.registrations import SessionProducers, session_producers

__all__ = ["SessionProducers", "session_producers"]
```

3. **`topologies/session/triggers/__init__.py`**, which is empty. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The Triggers of a session, one function for each, and the facts they are built from."""

from topologies.session.triggers.factories import (
    end_on_exit_trigger,
    end_on_request_trigger,
    end_on_turn_cap_trigger,
    first_message_trigger,
    interrupt_fragment_trigger,
    language_on_reply_trigger,
    model_on_message_trigger,
    model_on_prompt_trigger,
    model_on_result_trigger,
    model_on_skill_trigger,
    return_on_interrupt_trigger,
    return_on_language_trigger,
    return_on_model_error_trigger,
    return_on_reply_trigger,
    session_prompt_change_trigger,
    session_started_trigger,
    skill_on_message_trigger,
    skill_on_prompt_trigger,
    tool_on_call_trigger,
    wrap_up_on_result_trigger,
)
from topologies.session.triggers.inputs import SessionFacts, session_facts

__all__ = [
    "SessionFacts",
    "end_on_exit_trigger",
    "end_on_request_trigger",
    "end_on_turn_cap_trigger",
    "first_message_trigger",
    "interrupt_fragment_trigger",
    "language_on_reply_trigger",
    "model_on_message_trigger",
    "model_on_prompt_trigger",
    "model_on_result_trigger",
    "model_on_skill_trigger",
    "return_on_interrupt_trigger",
    "return_on_language_trigger",
    "return_on_model_error_trigger",
    "return_on_reply_trigger",
    "session_facts",
    "session_prompt_change_trigger",
    "session_started_trigger",
    "skill_on_message_trigger",
    "skill_on_prompt_trigger",
    "tool_on_call_trigger",
    "wrap_up_on_result_trigger",
]
```

4. **`topologies/session/views/__init__.py`**, which is empty. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The Views of a session: what its Triggers read of the events so far."""

from topologies.session.views.projections import (
    FRAGMENT_COHORT,
    RESULTS,
    RETURNED_TURNS,
    SESSION_SETTINGS,
    SESSION_VIEWS,
    TURN_HISTORY,
    TURN_STATE,
    USER_MESSAGES,
    USER_TURNS,
    HistoryState,
)
from topologies.session.views.turn_state import Phase, TurnState

__all__ = [
    "FRAGMENT_COHORT",
    "RESULTS",
    "RETURNED_TURNS",
    "SESSION_SETTINGS",
    "SESSION_VIEWS",
    "TURN_HISTORY",
    "TURN_STATE",
    "USER_MESSAGES",
    "USER_TURNS",
    "HistoryState",
    "Phase",
    "TurnState",
]
```

5. **`WORKING_AGREEMENT.md`**, the row of the session package, as card 453 leaves it. Old:

```
| The session package's marker | `topologies/session/__init__.py` | Empty. Every importer names the module that owns the name it uses (`topologies/session/events.py` for an event, `topologies/session/topology.py` for `SessionTopology`); the vocabulary no longer sits in this package. Holds no code and writes no state. |
```

New:

```
| The face of the session: `SessionTopology`, `SessionConfig` and the events | `topologies/session/__init__.py`; the faces of `producers/`, `triggers/` and `views/` beside it | No `__init__.py` is empty. A face imports what code outside its folder uses and lists it in `__all__`; a folder whose modules stand in more than one layer lists its modules and imports none. Inside the session an importer names the module that owns the name. Holds no code and writes no state. |
```

### Content assertions

- `sh -c '! find topologies/__init__.py topologies/session/__init__.py topologies/session/producers topologies/session/triggers topologies/session/views -name "__init__.py" -size 0 | grep .'`
- The face names every event the module declares, and nothing hides a module:

```
uv run --project . python -c '
import topologies.session as session
from topologies.session import events
assert set(events.__all__) | {"MODEL_REPLY", "Attachment"} <= set(session.__all__)
assert sorted(session.__all__) == sorted(set(session.__all__))
assert all(hasattr(session, name) for name in session.__all__)
assert session.SessionTopology.__module__ == "topologies.session.topology"
'
```

### Command exit codes

- `uv run --project . ruff check topologies` returns 0
- `uv run --project . ruff format --check topologies` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select D104,D400,F401 topologies/session/__init__.py topologies/session/producers/__init__.py topologies/session/triggers/__init__.py topologies/session/views/__init__.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check topologies/session/__init__.py topologies/session/producers/__init__.py topologies/session/triggers/__init__.py topologies/session/views/__init__.py` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python scripts/check_private_imports.py` returns 0
- `uv run --project . python scripts/check_server_refs.py` returns 0
- `uv run --project . python scripts/gen_kinds.py --check` returns 0
- `uv run --project . python -m pytest tests --collect-only -q -p no:cacheprovider` returns 0
- `uv run --project . python -m pytest tests/orchestration/test_modules_import_alone.py tests/orchestration/session/test_session_errors_name_the_value.py tests/orchestration/session/test_session_topology_order.py tests/orchestration/prompts/test_prompt_vocabulary.py tests/test_language_in_child_722.py tests/test_server.py tests/test_server_composition_111.py tests/orchestration/command_line -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior. `test_modules_import_alone.py` takes each of the 100 and more modules and imports it with nothing of the program loaded. `test_language_in_child_722.py` starts a child process that loads the session's face.

## rules

- 5: each package states its public names, and no name is that of one of its modules.
- 9: a face adds no import between modules of two layers.

## done criteria

No `__init__.py` of the group is empty, and `from topologies.session import SessionTopology` gives the class.

## notes

Importing any module of the session now loads the topology first. The modules of the topology import each other without a cycle, so the order they load in does not matter, and no module imports this face.

The language child loads the topology with it. Today the child loads 410 modules and the topology adds 55, so its start grows by little beside the seconds it works. The topology does not load `child_process` itself, so `python -m` starts it without a warning.

`topologies/session/` has modules in many layers, and still has a full face: the form names it apart, because it is the entry of the folder (comments 28 and 29).

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Four files that held nothing, one concept.
