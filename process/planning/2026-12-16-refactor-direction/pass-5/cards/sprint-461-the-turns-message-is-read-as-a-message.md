---
id: 461
status: pending
phase: 5
pass_kind: finish
---

# Sprint 461 — the turn's message is read as a message

*Committed in substrate-ui.*

## scope

`turn_message` in `triggers/inputs.py` gives the turn's `UserMessage`. The questions asked of it, whether it continues another session, which skill it names, which driver command it carries and whether it ends the session, read its fields. No function there takes a dict or a Struct as `Any`.

## prerequisites

- 442 (the Predicates that ask)
- 460 (leaves `inputs.py` as this card quotes it, and the parameter `driver_command`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `topologies/session/triggers/inputs.py`, as card 460 leaves it
- `topologies/session/triggers/factories.py` and `ending_message.py`, as card 442 leaves them
- `topologies/session/events.py`, `UserMessage`
- `tests/orchestration/session/test_session_exit_no_model_call.py`
- `tests/test_driver_slash_pass_through_123.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Each Trigger fires where it fired, with the input it had. Every committed record stays.

## artifact contract

### Files created

- none

### Files modified

- `topologies/session/triggers/inputs.py`
- `topologies/session/triggers/ending_message.py`
- `topologies/session/triggers/factories.py`, five reads

### Edits

1. **`topologies/session/triggers/inputs.py`**, its imports. Old:

```python
from msgspec import Struct

from substrate import Ctx
```

New:

```python
import msgspec
from msgspec import Struct

from substrate import Ctx
```

Old:

```python
from topologies.session.model_drivers.response_execution import streams_events
from topologies.session.views.projections import FRAGMENT_COHORT
```

New:

```python
from topologies.session.events import UserMessage
from topologies.session.model_drivers.response_execution import streams_events
from topologies.session.views.projections import FRAGMENT_COHORT
```

The five functions from `field_of` to `driver_command_of` become four. Old:

```python
def field_of(message: Any, field: str, default: Any) -> Any:
    if isinstance(message, dict):
        return message.get(field, default)
    value = getattr(message, field, default)
    return default if value is None else value


def slash_source_of(message: Any) -> str:
    return str(field_of(message, "slash_source", "") or "")


def is_continued(message: Any) -> bool:
    return slash_source_of(message) == CONTINUED_SLASH_SOURCE


def skill_of(message: Any) -> str | None:
    source = slash_source_of(message)
    return source[len(SKILL_SLASH_PREFIX) :] if source.startswith(SKILL_SLASH_PREFIX) else None


def driver_command_of(message: Any) -> dict[str, str]:
    if slash_source_of(message) == DRIVER_SLASH_SOURCE:
        return {"driver_command": str(field_of(message, "text", ""))}
    return {}
```

New:

```python
def turn_message(c: Ctx[Any]) -> UserMessage | None:
    messages = c[USER_MESSAGES]
    return msgspec.convert(messages[-1], UserMessage) if messages else None


def is_continued(message: UserMessage | None) -> bool:
    return message is not None and message.slash_source == CONTINUED_SLASH_SOURCE


def skill_of(message: UserMessage | None) -> str | None:
    source = "" if message is None else message.slash_source or ""
    return source[len(SKILL_SLASH_PREFIX) :] if source.startswith(SKILL_SLASH_PREFIX) else None


def driver_command_of(message: UserMessage | None) -> str:
    if message is None or message.slash_source != DRIVER_SLASH_SOURCE:
        return ""
    return message.text
```

The old `turn_message`, below `turn_index_of`, goes:

```python
def turn_message(c: Ctx[Any]) -> dict[str, Any]:
    messages = c[USER_MESSAGES]
    return dict(messages[-1]) if messages else {}


```

2. **`topologies/session/triggers/ending_message.py`**, its imports. Old:

```python
from topologies.session.triggers.inputs import field_of
from topologies.session.triggers.inputs import is_continued
from topologies.session.triggers.inputs import turn_message
from topologies.session.views.projections import USER_TURNS
from topologies.session.events import UserMessage
```

New:

```python
from topologies.session.triggers.inputs import is_continued
from topologies.session.triggers.inputs import turn_message
from topologies.session.views.projections import USER_TURNS
```

In `ending_reason`. Old:

```python
    message = context.event if isinstance(context.event, UserMessage) else turn_message(context)
    if is_continued(message):
        return None
    if str(field_of(message, "text", "")).strip() == END_ON_EXIT_SENTINEL:
        return SessionEndReason.USER_EXIT
```

New:

```python
    message = turn_message(context)
    if message is None or is_continued(message):
        return None
    if message.text.strip() == END_ON_EXIT_SENTINEL:
        return SessionEndReason.USER_EXIT
```

3. **`topologies/session/triggers/factories.py`**, the first Predicate. Old:

```python
continues_a_session: TriggerPredicate = Predicate(lambda context: is_continued(context.event))
```

New:

```python
continues_a_session: TriggerPredicate = Predicate(
    lambda context: is_continued(turn_message(context))
)
```

In `skill_on_message_trigger`. Old:

```python
        input=lambda c: {"name": skill_of(c.event)},
```

New:

```python
        input=lambda c: {"name": skill_of(turn_message(c))},
```

In `model_on_prompt_trigger`. Old:

```python
        input=lambda c: first_step_input(c, facts, **driver_command_of(turn_message(c))),
```

New:

```python
        input=lambda c: first_step_input(c, facts, driver_command_of(turn_message(c))),
```

In `model_on_message_trigger`. Old:

```python
        input=lambda c: first_step_input(c, facts, **driver_command_of(c.event)),
```

New:

```python
        input=lambda c: first_step_input(c, facts, driver_command_of(turn_message(c))),
```

### Content assertions

- `sh -c '! git grep -nE "field_of|slash_source_of" -- topologies'`
- `git diff --exit-code -- tests/orchestration/fixtures harness/fixtures`
- The committed messages are messages of today's type:

```
uv run --project . python -c '
from pathlib import Path
import msgspec
from substrate import read_record
from topologies.session.events import UserMessage
roots = [Path("harness/fixtures/golden_master/records") / name / "record" for name in ("scripted-session", "shape-new", "shape-old")]
roots += [Path("tests/orchestration/fixtures/parked_session.record"), Path("tests/orchestration/fixtures/records/session/ci_mode.record")]
messages = [e["payload"] for root in roots for e in read_record(root, resolve_blobs=True) if e["kind"] == "UserMessage"]
assert messages and all(msgspec.convert(message, UserMessage) for message in messages)
'
```

### Command exit codes

- `uv run --project . ruff check topologies/session/triggers` returns 0
- `uv run --project . ruff format --check topologies/session/triggers` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select ANN401,FBT001,SLF001,D100,D400 topologies/session/triggers` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check topologies/session/triggers/inputs.py topologies/session/triggers/ending_message.py topologies/session/triggers/factories.py` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python -m pytest tests/orchestration/session tests/orchestration/prompts tests/orchestration/skills tests/orchestration/language tests/orchestration/mcp_channel tests/orchestration/turns tests/orchestration/session_runs/test_defect_held_run_predicate_budget.py tests/orchestration/applications/test_golden_master.py tests/orchestration/test_modules_import_alone.py tests/test_driver_slash_pass_through_123.py -k "not real_model" -q -p no:cacheprovider` returns 0

## observation contract

No record changes; the pinned streams and the golden master compare whole runs. `test_session_exit_no_model_call.py` ends a session by its message, `tests/orchestration/skills` starts a skill by one, `test_continued_as_history.py` continues a session, and `test_driver_slash_pass_through_123.py` sends a driver's command.

## rules

- 14: each function asks one thing of the message.
- 16: the message has the type it was written with. One function turns the recorded fields into it.

## done criteria

No code of the standard is broken in `topologies/session/triggers/`.

## notes

For an event that is a `UserMessage`, `turn_message` gives that message: the Views take an event before the Triggers answer it, as card 442 says. So one read serves the Triggers on a message and those on an end.

The message read is the last one sent. Every message of the committed records, those of the older shape among them, converts to today's `UserMessage`; the third assertion holds that.

`SessionFacts` is the module's older `@dataclass` and stays until the annotations come out.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One module and its two readers, one concept.
