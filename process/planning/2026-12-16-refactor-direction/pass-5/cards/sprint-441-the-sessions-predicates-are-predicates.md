---
id: 441
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 441 — the session's predicates are Predicates

*Committed in substrate-ui.*

## scope

`topologies/session/predicates.py` holds Predicates of substrate and no bare function that answers yes or no. The policy that pauses a session between turns takes one of them.

## prerequisites

- 382 (takes `ToolCallOrigin` from the session's events)
- 430 (the last card of the group before this one)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `WORKING_AGREEMENT.md`, "Comments"
- `topologies/session/predicates.py`, as card 382 leaves it
- `topologies/session/termination.py`
- `topologies/session/views/projections.py`
- `../substrate/src/substrate/predicate/predicate.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Each Predicate answers what the function of its name answered.
- `triggers/factories.py` does not change here: a Predicate is called as the function was.

## artifact contract

### Files created

- none

### Files modified

- `topologies/session/predicates.py`
- `topologies/session/termination.py`

### Edits

**`topologies/session/predicates.py`**, the whole file below its two license lines. New:

```python
"""The session's Predicates: what a Trigger asks of its event and of the session's Views, and what
the policy asks before it pauses the run."""

from __future__ import annotations

from typing import Any

from substrate import Ctx, Predicate
from topologies.session.events import Returned
from topologies.session.events import ToolCallOrigin
from topologies.session.session_vocabulary.kinds import StopReason
from topologies.session.views.projections import RETURNED_TURNS
from topologies.session.views.projections import TURN_STATE
from topologies.session.views.projections import USER_TURNS
from topologies.session.views.turn_state import Phase

type TriggerPredicate = Predicate[Ctx[Any]]


def phase_is(phase: Phase) -> TriggerPredicate:
    return Predicate(lambda context: context[TURN_STATE].phase is phase)


answers_reply: TriggerPredicate = Predicate(
    lambda context: getattr(context.event, "origin", ToolCallOrigin.REPLY) != ToolCallOrigin.MCP
)

turn_open: TriggerPredicate = Predicate(
    lambda context: int(context[RETURNED_TURNS]) < int(context[USER_TURNS])
)

_ends_without_a_tool: TriggerPredicate = Predicate(
    lambda context: getattr(context.event, "stop_reason", "") != StopReason.TOOL_USE
)

final_reply: TriggerPredicate = _ends_without_a_tool & turn_open

turn_has_returned: Predicate[Any] = Predicate(
    lambda context: context.event is not None and context.event.kind == Returned.__name__
)
```

The comment above `phase_is` goes with the code it spoke of (comment 30).

**`topologies/session/termination.py`**, its imports. Old:

```python
from topologies.session.topology_configuration import SessionConfig
from topologies.session.events import ReportWritten
from topologies.session.events import Returned
from topologies.session.events import SessionEnded
from topologies.session.events import UserMessage
```

New:

```python
from topologies.session.topology_configuration import SessionConfig
from topologies.session.events import ReportWritten
from topologies.session.events import SessionEnded
from topologies.session.events import UserMessage
from topologies.session.predicates import turn_has_returned
```

Its last function. Old:

```python
        pause_await_input(
            when=lambda tctx: tctx.event is not None and tctx.event.kind == Returned.__name__,
            resume_condition=UserMessage.__name__,
        ),
```

New:

```python
        pause_await_input(when=turn_has_returned, resume_condition=UserMessage.__name__),
```

### Content assertions

- `sh -c '! grep -nE "^#  ?NOTE|Callable|-> bool" topologies/session/predicates.py'`
- `uv run --project . python -c 'from substrate import Predicate; from topologies.session import predicates as held; from topologies.session.views.turn_state import Phase; assert all(isinstance(rule, Predicate) for rule in (held.phase_is(Phase.TOOL), held.answers_reply, held.turn_open, held.final_reply, held.turn_has_returned))'`

### Command exit codes

- `uv run --project . ruff check topologies/session/predicates.py topologies/session/termination.py` returns 0
- `uv run --project . ruff format --check topologies/session/predicates.py topologies/session/termination.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check topologies/session/predicates.py topologies/session/termination.py` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python -m pytest tests/orchestration/session tests/orchestration/mcp_channel tests/orchestration/turns/test_defect_turn_predicate_budget.py tests/orchestration/session_runs/test_defect_held_run_predicate_budget.py tests/orchestration/test_modules_import_alone.py -k "not real_model" -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 12: `Predicate` and its `&` are substrate's; the two parts of `final_reply` are joined by it.
- 13: a rule that is combined with others is a Predicate, as the kernel spec names it.

## done criteria

Every name of `predicates.py` is a Predicate or gives one.

## notes

`turn_has_returned` reads the context of a TerminationPolicy. Substrate does not name that type among its public names, so the Predicate is typed `Predicate[Any]`. Written inside the call, it has no type mypy can find; a probe of three lines showed it.

`support/slow_predicate.py` puts a slow function in the place of `answers_reply`. The Triggers still call it inside a lambda, so it works until card 442, which changes both.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
