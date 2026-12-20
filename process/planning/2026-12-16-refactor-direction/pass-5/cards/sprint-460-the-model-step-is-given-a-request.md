---
id: 460
status: pending
phase: 5
pass_kind: finish
---

# Sprint 460 — the model step is given a request

*Committed in substrate-ui.*

## scope

A Trigger that starts the model step gives it a `StepRequest`, a frozen Struct, with a `HistoryTicket` in it. `producers/model_step.py` reads their fields, and no longer guesses at a dict. What the two modules do for the prompt is cut into one function for each job.

## prerequisites

- 387, 407, 408, 452 (change the imports of `model_step.py`; the last three those of `inputs.py` too)
- 442 (changes the callers in `factories.py`)
- 455 (the face of `triggers/`, which loads `inputs.py`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `topologies/session/producers/model_step.py`, as cards 387, 407, 408 and 452 leave it
- `topologies/session/triggers/inputs.py`, as cards 407, 408 and 452 leave it
- `topologies/session/triggers/factories.py`, as card 442 leaves it: the five Triggers that start the model
- `topologies/session/prompt_assembly/history_window.py`, `plan_history`
- `topologies/session/prompt_assembly/model_prompt.py`, `head_block` and `compose_model_prompt`
- `topologies/session/model_drivers/response_execution.py`, `DriverCall` and `DriverAnswer`
- `../substrate/src/substrate/producer/start.py`, how an input is recorded and handed on
- `tests/orchestration/prompts/test_history_by_reference.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The recorded input of a model step keeps its keys, its values and its hash. `driver_command` is recorded only for a driver's own command, as today.
- The events of a step keep their order: the notices of ended work, the compaction line, the composed prompt, the answer.
- The body is `_model` inside `model_factory`; the record names it.

## artifact contract

### Files created

- none

### Files modified

- `topologies/session/triggers/inputs.py`
- `topologies/session/producers/model_step.py`
- `WORKING_AGREEMENT.md`, two rows

### Edits

1. **`topologies/session/triggers/inputs.py`**, its imports. Old:

```python
import json
from dataclasses import dataclass
from typing import TYPE_CHECKING, Any

from substrate import Ctx
```

New:

```python
import json
from dataclasses import dataclass
from typing import TYPE_CHECKING, Any

from msgspec import Struct

from substrate import Ctx
```

Old:

```python
from topologies.session.views.projections import USER_MESSAGES
from topologies.session.views.projections import USER_TURNS
```

New:

```python
from topologies.session.views.projections import USER_MESSAGES
from topologies.session.views.projections import USER_TURNS
from topologies.session.views.projections import HistoryState
```

Below the table of rewritten sources. Old:

```python
    **{control: (PromptSource.CONTROL,) for control in Control},
}
```

New:

```python
    **{control: (PromptSource.CONTROL,) for control in Control},
}

type PlannedTurn = tuple[int, int, list[tuple[int, int]]]
type NumberedFragment = tuple[int, dict[str, Any]]


class HistoryTicket(Struct, frozen=True):
    from_seq: int
    live_from_seq: int
    to_seq: int
    dropped: tuple[int, int] | None
    cleared_through: int | None
    tokens_before: int
    tokens_after: int
    scale: float
    changed: bool


class StepRequest(Struct, frozen=True, omit_defaults=True):
    step: int
    results: list[dict[str, Any]]
    final: bool
    turn_index: int
    fragments: list[tuple[int, dict[str, Any]]]
    history_ref: HistoryTicket | None
    driver_command: str = ""
```

Its last part, from `def history_scale` to the end of the file. New:

```python
def history_scale(facts: SessionFacts, state: HistoryState) -> float:
    if facts.claude_driver:
        return CLAUDE_FACTOR
    if facts.harness_driver:
        return state.first_call_scale or 1.0
    return measured_scale(state.reported_tokens, state.counted_tokens + facts.tool_list_tokens)


def continues_another_session(facts: SessionFacts, fragments: list[NumberedFragment]) -> bool:
    return bool(facts.imported_turns) and any(
        fragment.get("source") == PromptSource.CONTINUED_SESSION and fragment.get("text")
        for _seq, fragment in fragments
    )


def head_tokens(facts: SessionFacts, fragments: list[NumberedFragment], scale: float) -> int:
    system_text, head_text, reminder, _seqs = head_block(
        facts.config.seed, fragments, facts.system_sources
    )
    counted = sum(count_tokens(text) for text in (system_text, head_text, reminder))
    return int((counted + facts.tool_list_tokens) * scale)


def history_ticket(
    facts: SessionFacts,
    state: HistoryState,
    imported: list[PlannedTurn],
    fragments: list[NumberedFragment],
    to_seq: int,
) -> HistoryTicket:
    scale = history_scale(facts, state)
    turns = imported + [(first, cost, savings) for first, _last, cost, savings in state.turns]
    plan = plan_history(
        turns,
        head_tokens(facts, fragments, scale),
        state.window or facts.config.driver_context_tokens,
        facts.config.driver_headroom_frac,
        state.cleared_through,
        scale,
    )
    kept_from = turns[plan.keep_from][0]
    dropped = (turns[0][0], kept_from - 1) if plan.keep_from > 0 else None
    return HistoryTicket(
        from_seq=kept_from,
        live_from_seq=state.turns[0][0],
        to_seq=to_seq,
        dropped=dropped,
        cleared_through=plan.cleared_through,
        tokens_before=plan.tokens_before,
        tokens_after=plan.tokens_after,
        scale=scale,
        changed=(plan.cleared_through, dropped) != (state.cleared_through, state.dropped),
    )


def prompt_input(
    c: Ctx[Any], facts: SessionFacts
) -> tuple[list[NumberedFragment], HistoryTicket | None]:
    fragments = list(c[FRAGMENT_COHORT])
    state = c[TURN_HISTORY]
    if not state.turns:
        return fragments, None
    if not continues_another_session(facts, fragments):
        return fragments, history_ticket(facts, state, [], fragments, int(c.seq))
    own = [
        (seq, fragment)
        for seq, fragment in fragments
        if fragment.get("source") != PromptSource.CONTINUED_SESSION
    ]
    return own, history_ticket(facts, state, facts.continued_plan, own, int(c.seq))


def first_step_input(c: Ctx[Any], facts: SessionFacts, driver_command: str = "") -> StepRequest:
    fragments, ticket = prompt_input(c, facts)
    return StepRequest(
        step=0,
        results=[],
        final=False,
        turn_index=turn_index_of(c),
        fragments=fragments,
        history_ref=ticket,
        driver_command=driver_command,
    )


def continue_input(c: Ctx[Any], facts: SessionFacts, *, final: bool) -> StepRequest:
    step = step_of(c) + 1
    fragments, ticket = prompt_input(c, facts)
    return StepRequest(
        step=step,
        results=list(c[RESULTS])[-step:],
        final=final,
        turn_index=turn_index_of(c),
        fragments=fragments,
        history_ref=ticket,
    )
```

2. **`topologies/session/producers/model_step.py`**, the whole file below its two license lines. New:

```python
"""The `model` Producer: one model call of a turn, in the order it writes Events.

A step runs a driver command, or reads the history, drains the notices of ended work, composes the
prompt, then answers from a script, a native call, or a text or harness call, and writes the reply.
"""

from __future__ import annotations

from collections.abc import AsyncIterator, Callable
from typing import TYPE_CHECKING, Any

from substrate import read_range
from substrate_language_models.model_call import ModelRequest, ModelUsage, Responder
from substrate_language_models.model_capabilities import ToolCallingResponder
from substrate_language_models.token_count import count_tokens
from substrate_tools.tool_arguments import describe_suite
from topologies.session.prompt_assembly.model_prompt import TURN_EVENT_KINDS
from topologies.session.prompt_assembly.model_prompt import compose_model_prompt
from topologies.session.session_records.run_lineage.run_record import ParentLink
from topologies.session.prompt_assembly.notices import background_notice
from topologies.session.prompt_assembly.notices import run_notice
from topologies.session.model_drivers.response_execution import DriverAnswer
from topologies.session.model_drivers.response_execution import DriverCall
from topologies.session.model_drivers.response_execution import native_call
from topologies.session.session_records.current_record import own_record
from topologies.session.model_drivers.response_execution import streams_events
from topologies.session.model_drivers.response_execution import text_or_harness_call
from topologies.session.model_drivers.response_execution import thinking_frames
from topologies.session.model_drivers.response_execution import usage_of
from topologies.session.events import BackgroundTaskEnded
from topologies.session.events import ModelReply
from topologies.session.events import PromptComposed
from topologies.session.events import ToolCall
from topologies.session.events import TopologyRunEnded
from topologies.session.events import TranscriptCompacted
from topologies.session.session_vocabulary.kinds import COMPACTION_REASON_WINDOW_EXCEEDED
from topologies.session.session_vocabulary.kinds import COMPACTION_ROLLING_WINDOW
from topologies.session.session_vocabulary.kinds import COMPACTION_TOOL_OUTPUT_CLEARED
from topologies.session.session_vocabulary.kinds import PROMPT_STRATEGY_MODEL_INPUT
from topologies.session.session_vocabulary.kinds import StopReason
from topologies.session.session_vocabulary.kinds import ToolMode
from topologies.session.triggers.inputs import HistoryTicket
from topologies.session.triggers.inputs import StepRequest

if TYPE_CHECKING:
    from topologies.session.configuration import SessionConfig

MAX_CONSECUTIVE_FAILS = 3

WRAP_UP_DIRECTIVE = (
    "You cannot call more tools this turn ({reason}). "
    "Answer the user in plain text with what you have. If the tool "
    "failed, explain why in one or two sentences and suggest a "
    "workable next step. Do not emit a tool call — plain text only."
)
JSON_TOOL_CALL_DIRECTIVE = (
    'Reply with EITHER a single JSON object {"name": "<tool>", "arguments": {...}} to '
    "call a tool, OR your final answer as plain text. Output only one of those."
)


class PreparedStep:
    def __init__(
        self,
        *,
        composed: PromptComposed,
        compacted: TranscriptCompacted | None,
        wrap_up_reason: str | None,
    ) -> None:
        self.composed = composed
        self.compacted = compacted
        self.wrap_up_reason = wrap_up_reason


def answer_text_from_results(results: list[dict[str, Any]]) -> str:
    if not results:
        return "no result"
    last = results[-1]
    if not last.get("ok", True):
        return f"stopped: {last.get('error', 'tool failed')}"
    return str(last.get("output", ""))


def tool_mode_of(config: SessionConfig) -> ToolMode:
    if not config.tools:
        return ToolMode.NONE
    if isinstance(config.driver, ToolCallingResponder):
        return ToolMode.NATIVE
    if config.mcp and streams_events(config.driver):
        return ToolMode.MCP
    return ToolMode.TEXT


async def driver_command_step(
    driver: Responder, request: StepRequest
) -> AsyncIterator[PromptComposed | ModelReply]:
    text = request.driver_command
    yield PromptComposed(
        text=text,
        fragment_seqs=(),
        total_tokens=count_tokens(text),
        strategy=PROMPT_STRATEGY_MODEL_INPUT,
        system="",
    )
    reply = await driver.respond(ModelRequest(prompt=text))
    yield ModelReply(
        text=reply.text,
        stop_reason=StopReason.END_TURN,
        usage=usage_of(reply.usage),
        turn_index=request.turn_index,
        step=0,
    )


def turn_events(from_seq: int, to_seq: int) -> list[dict[str, Any]]:
    return [
        env
        for env in read_range(own_record(), from_seq, to_seq, resolve_blobs=True)
        if env.get("kind") in TURN_EVENT_KINDS
    ]


def history_read(
    ticket: HistoryTicket | None, imported_turns: list[list[dict[str, Any]]]
) -> list[dict[str, Any]]:
    if ticket is None:
        return []
    if ticket.from_seq >= 0:
        return turn_events(ticket.from_seq, ticket.to_seq)
    imported = [env for turn in imported_turns for env in turn if env["seq"] >= ticket.from_seq]
    return imported + turn_events(ticket.live_from_seq, ticket.to_seq)


async def drain_notices(
    config: SessionConfig, notices: list[str]
) -> AsyncIterator[BackgroundTaskEnded | TopologyRunEnded]:
    if not config.session_id:
        return
    for n in config.tasks.drain_ended(config.session_id) if config.tasks is not None else ():
        ended = BackgroundTaskEnded(
            task_id=str(n["task_id"]),
            command=str(n["command"]),
            status=str(n["status"]),
            exit=n["exit"],
            stopped_because=n["stopped_because"],
            runtime_s=float(n["runtime_s"]),
            stdout_tail=str(n["stdout_tail"]),
            stderr_tail=str(n["stderr_tail"]),
        )
        yield ended
        notices.append(background_notice(ended))
    for run_ended in (
        config.runs.drain_ended(ParentLink(config.session_id)) if config.runs is not None else ()
    ):
        yield run_ended
        notices.append(run_notice(run_ended))


def wrap_up_reason_of(request: StepRequest) -> str | None:
    if request.final:
        return "budget reached"
    trailing_fails = 0
    for result in reversed(request.results):
        if result.get("ok", True):
            break
        trailing_fails += 1
    if trailing_fails >= MAX_CONSECUTIVE_FAILS:
        return f"tool failed {trailing_fails} times in a row"
    return None


def compaction_line(ticket: HistoryTicket | None) -> TranscriptCompacted | None:
    if ticket is None or not ticket.changed:
        return None
    return TranscriptCompacted(
        strategy=COMPACTION_ROLLING_WINDOW if ticket.dropped else COMPACTION_TOOL_OUTPUT_CLEARED,
        dropped_seq_range=ticket.dropped,
        cleared_through_seq=ticket.cleared_through,
        kept_seq_start=ticket.from_seq,
        reason=COMPACTION_REASON_WINDOW_EXCEEDED,
        tokens_before=ticket.tokens_before,
        tokens_after=ticket.tokens_after,
        token_scale=ticket.scale,
    )


def step_prompt(
    prompt_text: str,
    results: list[dict[str, Any]],
    wrap_up_reason: str | None,
    config: SessionConfig,
) -> str:
    if wrap_up_reason is not None:
        last_error = str(results[-1].get("error", "")) if results else ""
        return (
            f"{prompt_text}\n\n"
            + WRAP_UP_DIRECTIVE.format(reason=wrap_up_reason)
            + (f"\n\nLast error was: {last_error}" if last_error else "")
        )
    if config.script is None and tool_mode_of(config) == ToolMode.TEXT:
        return (
            f"{prompt_text}\n\nTools you MAY use:\n{describe_suite(config.tools)}\n"
            + JSON_TOOL_CALL_DIRECTIVE
        )
    return prompt_text


def prepared_step(
    config: SessionConfig,
    request: StepRequest,
    history: list[dict[str, Any]],
    notices: list[str],
    system_sources: frozenset[str] | None,
) -> PreparedStep:
    ticket = request.history_ref
    system_text, prompt_text, fragment_seqs = compose_model_prompt(
        history=history,
        seed=config.seed,
        fragments=request.fragments,
        notices=notices,
        system_sources=system_sources,
        cleared_through=None if ticket is None else ticket.cleared_through,
    )
    wrap_up_reason = wrap_up_reason_of(request)
    prompt = step_prompt(prompt_text, request.results, wrap_up_reason, config)
    return PreparedStep(
        composed=PromptComposed(
            text=prompt,
            fragment_seqs=fragment_seqs,
            total_tokens=count_tokens(system_text) + count_tokens(prompt),
            strategy=PROMPT_STRATEGY_MODEL_INPUT,
            system=system_text,
        ),
        compacted=compaction_line(ticket),
        wrap_up_reason=wrap_up_reason,
    )


async def scripted_step(
    script: list[tuple[str, list[Any]]], request: StepRequest
) -> AsyncIterator[ModelReply | ToolCall]:
    scripted = usage_of(
        ModelUsage(model="script", prompt_tokens=0, completion_tokens=0, wall_ms=0, estimated=True)
    )
    if request.step < len(script):
        tool, arguments = script[request.step]
        yield ModelReply(
            text="",
            stop_reason=StopReason.TOOL_USE,
            usage=scripted,
            turn_index=request.turn_index,
            step=request.step,
        )
        yield ToolCall(
            call_id=f"c{request.step}", tool=tool, args=list(arguments), step=request.step
        )
    else:
        yield ModelReply(
            text=answer_text_from_results(request.results),
            stop_reason=StopReason.END_TURN,
            usage=scripted,
            turn_index=request.turn_index,
            step=request.step,
        )


async def reply_events(
    answer: DriverAnswer, wrap_up_reason: str | None, request: StepRequest
) -> AsyncIterator[Any]:
    for frame in thinking_frames(answer.thinking_text, request.turn_index, request.step):
        yield frame
    usage = usage_of(answer.usage, answer.reported_window, answer.first_call)
    if answer.kind == "tool":
        name, call_arguments = answer.chosen
        yield ModelReply(
            text=answer.beside_call.strip(),
            stop_reason=StopReason.TOOL_USE,
            usage=usage,
            turn_index=request.turn_index,
            step=request.step,
        )
        yield ToolCall(
            call_id=f"c{request.step}", tool=name, args=list(call_arguments), step=request.step
        )
        return
    yield ModelReply(
        text=str(answer.chosen),
        stop_reason=StopReason.WRAP_UP if wrap_up_reason is not None else StopReason.END_TURN,
        usage=usage,
        turn_index=request.turn_index,
        step=request.step,
    )


async def answer_step(
    config: SessionConfig, request: StepRequest, prepared: PreparedStep
) -> AsyncIterator[Any]:
    if config.script is not None and prepared.wrap_up_reason is None:
        async for event in scripted_step(config.script, request):
            yield event
        return
    tool_mode = tool_mode_of(config)
    call = DriverCall(
        config,
        prepared.composed.text,
        prepared.composed.system,
        request.turn_index,
        request.step,
        request.results,
        prepared.wrap_up_reason,
        tool_mode,
    )
    answer = DriverAnswer()
    calls_natively = prepared.wrap_up_reason is None and tool_mode == ToolMode.NATIVE
    respond = native_call if calls_natively else text_or_harness_call
    async for frame in respond(call, answer):
        yield frame
    async for reply in reply_events(answer, prepared.wrap_up_reason, request):
        yield reply


def model_factory(
    config: SessionConfig,
    *,
    system_sources: frozenset[str] | None,
    imported_turns: list[list[dict[str, Any]]],
) -> Callable[[], Any]:
    async def _model(request: StepRequest) -> AsyncIterator[Any]:
        if request.driver_command:
            async for spoken in driver_command_step(config.driver, request):
                yield spoken
            return
        history = history_read(request.history_ref, imported_turns)
        notices: list[str] = []
        async for ended in drain_notices(config, notices):
            yield ended
        prepared = prepared_step(config, request, history, notices, system_sources)
        if prepared.compacted is not None:
            yield prepared.compacted
        yield prepared.composed
        async for event in answer_step(config, request, prepared):
            yield event

    return lambda: _model
```

3. **`WORKING_AGREEMENT.md`**, the row of the Triggers' inputs. Old:

```
`pending_changes`, `change_input`, `prompt_input` with its history ticket, `first_step_input`, `continue_input` | `topologies/session/triggers/inputs.py` |
```

New:

```
`pending_changes`, `change_input`, `StepRequest`, what a Trigger gives the model step, with its `HistoryTicket`, and what builds one: `prompt_input`, `first_step_input`, `continue_input` | `topologies/session/triggers/inputs.py` |
```

The row of the Producer. Old:

```
| The `model` Producer: `model_factory`, `step_request`, `prepare_step`, `answer_step`,
```

New:

```
| The `model` Producer: `model_factory`, `prepared_step`, `answer_step`,
```

### Content assertions

- `sh -c '! grep -nE "hasattr|@dataclass|inp\b" topologies/session/producers/model_step.py'`
- `sh -c '! grep -nE "\"history_ref\"|\*\*extra" topologies/session/triggers/inputs.py'`
- `git diff --exit-code -- tests/orchestration/fixtures harness/fixtures`

### Command exit codes

- `uv run --project . ruff check topologies/session/producers topologies/session/triggers` returns 0
- `uv run --project . ruff format --check topologies/session/producers topologies/session/triggers` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select ANN401,FBT001,SLF001,D100,D400 topologies/session/producers/model_step.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check topologies/session/producers/model_step.py topologies/session/triggers/inputs.py` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/check_complexity.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python scripts/check_file_size.py` returns 0
- `uv run --project . python -m pytest tests/orchestration/session tests/orchestration/prompts tests/orchestration/drivers tests/orchestration/mcp_channel tests/orchestration/language tests/orchestration/background_work tests/orchestration/session_runs tests/orchestration/applications/test_golden_master.py tests/orchestration/test_modules_import_alone.py tests/test_driver_slash_pass_through_123.py -k "not real_model" -q -p no:cacheprovider` returns 0

## observation contract

No record changes. `test_golden_master.py` and the five pinned frame streams run the session again and compare every event, the recorded input of each model step among them. `test_history_by_reference.py` and `test_compaction_clearing.py` read `resolved_input["history_ref"]` from a record by its keys. `test_driver_slash_pass_through_123.py` sends a driver's own command.

## rules

- 12: substrate records a Struct as it records a dict, and hands the body a copy of the same type (`producer/start.py`, `_decoded_copy`).
- 14: `prompt_input` did four jobs in 57 lines; each has a function. No boolean stands by its place.
- 15: a `PreparedStep` is whole when it is built. It was built empty and filled by the generator.
- 16: the fields of a step have one type, which both sides read.

## done criteria

The module breaks none of the codes named, and a misspelled field of a step's input fails mypy.

## notes

A probe gave one Producer a dict and then a Struct of the same fields, with a default left out. `resolved_input` and `input_sha256` were equal in the two records.

`StepRequest` stands with the Triggers that build it. `model_step.py` may import it there, as `registrations.py` imports `SessionFacts`; the other way round the faces of `producers/` and `triggers/` would load each other.

A step's input always comes from a Trigger of the running topology. Nothing starts a Producer again from an input read off an older record, so the reads that allowed for a missing key go.

`tool_mode_of` was asked once and kept; it is now asked where it is needed. It reads the configuration, which is frozen.

The type of `c[TURN_HISTORY]` is `Any` until card 463.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two files, one concept.
