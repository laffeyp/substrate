---
id: 442
status: pending
phase: 5
pass_kind: functional
---

# Sprint 442 — a Trigger asks whose end it answers

*Committed in substrate-ui.*

## scope

Every `when` of the session's Triggers is a Predicate. The four Triggers that answered the end of any Producer ask whose end it is: the session prompt's for two, the skill fragment's, and the language Producer's.

## prerequisites

- 382 (changes the imports of `factories.py`)
- 441 (the Predicates)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `../substrate/process/planning/2026-12-16-refactor-direction/FORM-substrate-ui.md`, "Input from outside"
- `topologies/session/triggers/factories.py`, as card 382 leaves it
- `topologies/session/triggers/ending_message.py`
- `topologies/session/triggers/inputs.py`
- `topologies/session/predicates.py`, as card 441 leaves it
- `topologies/session/topology_definition.py`
- `tests/orchestration/support/slow_predicate.py`

## signal contract

### Emits

- none; no tag of the trace and no kind of the record changes

### Consumes

- the files under `context_files`

### Invariants

- The order, the ids, the events and the inputs of the Triggers stay.
- Today no other Producer ends in the three phases concerned, so every record stays as it is.

## artifact contract

### Files created

- none

### Files modified

- `topologies/session/triggers/factories.py`
- `topologies/session/triggers/ending_message.py`
- `topologies/session/topology_definition.py`, one argument
- `tests/orchestration/support/slow_predicate.py`, the stand-in of a Predicate

### Edits

1. **`topologies/session/triggers/ending_message.py`**, its docstring and imports. Old:

```python
"""Identify the current live message that ends the session and preserve its reason."""

from __future__ import annotations

from typing import Any

from substrate import Ctx
from topologies.session.triggers.inputs import field_of
```

New:

```python
"""The message that ends a session: why it does, and the Predicates that ask."""

from __future__ import annotations

from typing import Any

from substrate import Ctx, Predicate
from topologies.session.predicates import TriggerPredicate
from topologies.session.triggers.inputs import field_of
```

Its last function. Old:

```python
def ends_session(context: Ctx[Any], max_turns: int) -> bool:
    return ending_reason(context, max_turns) is not None
```

New:

```python
def ends_session(max_turns: int) -> TriggerPredicate:
    return Predicate(lambda context: ending_reason(context, max_turns) is not None)


def ends_session_for(reason: SessionEndReason, max_turns: int) -> TriggerPredicate:
    return Predicate(lambda context: ending_reason(context, max_turns) is reason)
```

2. **`topologies/session/triggers/factories.py`**, its imports. Old:

```python
from substrate import (
    Once,
    PerEvent,
    Producer,
    ProducerCancelled,
```

New:

```python
from substrate import (
    Once,
    PerEvent,
    Predicate,
    Producer,
    ProducerCancelled,
```

Old:

```python
from topologies.session.triggers.ending_message import ending_reason
from topologies.session.triggers.ending_message import ends_session
from topologies.session.predicates import answers_reply
```

New:

```python
from topologies.session.triggers.ending_message import ends_session
from topologies.session.triggers.ending_message import ends_session_for
from topologies.session.predicates import TriggerPredicate
from topologies.session.predicates import answers_reply
```

Below the two constants. Old:

```python
Starter = Producer[Any, Any]
SESSION_ENDERS = (SessionEndReason.DAEMON_SHUTDOWN, SessionEndReason.CALLER_STOP)
```

New:

```python
Starter = Producer[Any, Any]
SESSION_ENDERS = (SessionEndReason.DAEMON_SHUTDOWN, SessionEndReason.CALLER_STOP)

continues_a_session: TriggerPredicate = Predicate(lambda context: is_continued(context.event))
has_had_a_turn: TriggerPredicate = Predicate(lambda context: int(context[USER_TURNS]) > 0)
names_a_skill: TriggerPredicate = Predicate(
    lambda context: skill_of(turn_message(context)) is not None
)
never: TriggerPredicate = Predicate(lambda _context: False)


def is_about(*kinds: SessionProducerKind) -> TriggerPredicate:
    return Predicate(lambda context: producer_kind_of(context) in kinds)


def changes_settings(facts: SessionFacts) -> TriggerPredicate:
    return Predicate(lambda context: bool(pending_changes(context, facts)))


def answers_the_last_step(turn_max_steps: int) -> TriggerPredicate:
    return Predicate(lambda context: step_of(context) + 1 >= turn_max_steps)
```

Then each `when`, in the order of the file. In `session_prompt_change_trigger`. Old:

```python
        when=lambda c: not is_continued(c.event) and bool(pending_changes(c, facts)),
```

New:

```python
        when=~continues_a_session & changes_settings(facts),
```

In `first_message_trigger`. Old:

```python
        when=lambda c: (
            producer_kind_of(c) == SessionProducerKind.SESSION_PROMPT and int(c[USER_TURNS]) == 0
        ),
```

New:

```python
        when=is_about(SessionProducerKind.SESSION_PROMPT) & ~has_had_a_turn,
```

In `skill_on_message_trigger`. Old:

```python
        when=lambda c: skill_of(c.event) is not None and not pending_changes(c, facts),
```

New:

```python
        when=names_a_skill & ~changes_settings(facts),
```

In `skill_on_prompt_trigger`. Old:

```python
        when=lambda c: (
            phase_is(Phase.SESSION_PROMPT)(c)
            and int(c[USER_TURNS]) > 0
            and skill_of(turn_message(c)) is not None
        ),
```

New:

```python
        when=(
            is_about(SessionProducerKind.SESSION_PROMPT)
            & phase_is(Phase.SESSION_PROMPT)
            & has_had_a_turn
            & names_a_skill
        ),
```

In `model_on_prompt_trigger`. Old:

```python
        when=lambda c: (
            phase_is(Phase.SESSION_PROMPT)(c)
            and int(c[USER_TURNS]) > 0
            and skill_of(turn_message(c)) is None
            and not ends_session(c, facts.config.max_turns)
        ),
```

New:

```python
        when=(
            is_about(SessionProducerKind.SESSION_PROMPT)
            & phase_is(Phase.SESSION_PROMPT)
            & has_had_a_turn
            & ~names_a_skill
            & ~ends_session(facts.config.max_turns)
        ),
```

In `model_on_skill_trigger`. Old:

```python
        when=lambda c: (
            phase_is(Phase.SKILL_FRAGMENT)(c) and not ends_session(c, facts.config.max_turns)
        ),
```

New:

```python
        when=(
            is_about(SessionProducerKind.SKILL_FRAGMENT)
            & phase_is(Phase.SKILL_FRAGMENT)
            & ~ends_session(facts.config.max_turns)
        ),
```

In `model_on_result_trigger`. Old:

```python
        when=lambda c: answers_reply(c) and step_of(c) + 1 < turn_max_steps,
```

New:

```python
        when=answers_reply & ~answers_the_last_step(turn_max_steps),
```

In `wrap_up_on_result_trigger`. Old:

```python
        when=lambda c: answers_reply(c) and step_of(c) + 1 >= turn_max_steps,
```

New:

```python
        when=answers_reply & answers_the_last_step(turn_max_steps),
```

In `return_on_language_trigger`. Old:

```python
        when=phase_is(Phase.LANGUAGE),
```

New:

```python
        when=is_about(SessionProducerKind.LANGUAGE) & phase_is(Phase.LANGUAGE),
```

`return_on_reply_trigger`, its first line and its `when`. Old:

```python
def return_on_reply_trigger(return_producer: Starter, language: bool) -> Trigger[Any, Any]:
    return Trigger(
        on=ModelReply,
        start=return_producer,
        when=lambda c: not language and final_reply(c),
```

New:

```python
def return_on_reply_trigger(
    return_producer: Starter, *, awaits_language: bool
) -> Trigger[Any, Any]:
    return Trigger(
        on=ModelReply,
        start=return_producer,
        when=never if awaits_language else final_reply,
```

In `return_on_model_error_trigger`. Old:

```python
        when=lambda c: producer_kind_of(c) == SessionProducerKind.MODEL and turn_open(c),
```

New:

```python
        when=is_about(SessionProducerKind.MODEL) & turn_open,
```

In `return_on_interrupt_trigger`. Old:

```python
        when=lambda c: (
            producer_kind_of(c) in (SessionProducerKind.MODEL, SessionProducerKind.TOOL)
            and turn_open(c)
        ),
```

New:

```python
        when=is_about(SessionProducerKind.MODEL, SessionProducerKind.TOOL) & turn_open,
```

In `model_on_message_trigger`. Old:

```python
        when=lambda c: (
            not is_continued(c.event)
            and skill_of(c.event) is None
            and not pending_changes(c, facts)
            and not ends_session(c, facts.config.max_turns)
        ),
```

New:

```python
        when=(
            ~continues_a_session
            & ~names_a_skill
            & ~changes_settings(facts)
            & ~ends_session(facts.config.max_turns)
        ),
```

In `end_on_exit_trigger`. Old:

```python
        when=lambda c: ending_reason(c, facts.config.max_turns) is SessionEndReason.USER_EXIT,
```

New:

```python
        when=ends_session_for(SessionEndReason.USER_EXIT, facts.config.max_turns),
```

In `end_on_turn_cap_trigger`. Old:

```python
        when=lambda c: ending_reason(c, facts.config.max_turns) is SessionEndReason.TURN_CAP,
```

New:

```python
        when=ends_session_for(SessionEndReason.TURN_CAP, facts.config.max_turns),
```

3. **`topologies/session/topology_definition.py`**, in `session_triggers`. Old:

```python
        return_on_reply_trigger(p.returned, config.language),
```

New:

```python
        return_on_reply_trigger(p.returned, awaits_language=config.language),
```

4. **`tests/orchestration/support/slow_predicate.py`**. Old:

```python
from substrate import Topology
```

New:

```python
from substrate import Predicate, Topology
```

Old:

```python
    monkeypatch.setattr(triggers, "answers_reply", slowed)
```

New:

```python
    monkeypatch.setattr(triggers, "answers_reply", Predicate(slowed))
```

### Content assertions

- `sh -c '! grep -nE "when=lambda" topologies/session/triggers/factories.py topologies/session/termination.py'`
- Each `when` of a full session is a Predicate:

```
uv run --project . python -c '
from pathlib import Path
from substrate import Predicate
from substrate_language_models.deterministic_responder import DeterministicResponder
from topologies.session.build_and_review_runs.run_specification import RunSpec
from topologies.session.topology_configuration import SessionConfig
from topologies.session.topology_definition import session_topology
run = RunSpec(worktree=Path("/none"), base="", first_message="first")
session = session_topology(SessionConfig(driver=DeterministicResponder(0), driver_name="deterministic", driver_context_tokens=4096, seed="", tools={}, session_id="s_when", workspace_path="/none", language=True, run=run))
assert all(isinstance(trigger.when, Predicate) for trigger in session.triggers)
'
```

### Command exit codes

- `uv run --project . ruff check topologies/session tests/orchestration/support/slow_predicate.py` returns 0
- `uv run --project . ruff format --check topologies/session tests/orchestration/support/slow_predicate.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check topologies/session/triggers/factories.py topologies/session/triggers/ending_message.py` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python scripts/check_file_size.py` returns 0
- `uv run --project . python -m pytest tests/orchestration/session tests/orchestration/prompts tests/orchestration/skills tests/orchestration/language tests/orchestration/mcp_channel tests/orchestration/turns/test_defect_turn_predicate_budget.py tests/orchestration/session_runs/test_defect_held_run_predicate_budget.py tests/orchestration/applications/test_golden_master.py tests/orchestration/test_modules_import_alone.py -k "not real_model" -q -p no:cacheprovider` returns 0

## observation contract

The committed records are the observation. `test_golden_master.py` and the five pinned frame streams run the session again and compare every event.

Whose end is asked has no test of its own here, because nothing yet ends in those phases but the right Producer. Card 447 ends a session, saves a file, and ends it again, and finds no model started.

## rules

- 12: the Predicates are joined by substrate's `&` and `~`.
- 14: each Predicate asks one thing; `awaits_language` is given by name.
- 16: the same question, "does the message name a skill", is asked once, of the turn's message.
- 17: a Predicate reads as yes or no.

## done criteria

No Trigger of the session starts a step because some other Producer ended.

## notes

For an event that is a `UserMessage`, `turn_message` is that message: the Views take an event before the Triggers answer it (`bus/open_bus.py`, `_deliver`), and `USER_MESSAGES` holds it whole. So `names_a_skill` serves the Triggers on a message and those on an end.

The Predicates that read a message or the settings go through `triggers/inputs.py`, and stand beside the Triggers that use them. In `predicates.py` they would make that module import this folder, whose face imports these Triggers, which import that module (card 455).

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two modules, one argument of a caller and a test's stand-in, one concept.
