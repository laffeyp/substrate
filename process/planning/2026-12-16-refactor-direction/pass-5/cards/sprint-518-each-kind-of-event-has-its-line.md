---
id: 518
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 518 — each kind of event has its line

*Committed in substrate-ui.*

## scope

In `prompt_assembly/model_prompt.py` the line each kind of event makes in the history is found in a table, and the head of a prompt is a `PromptHead` whose parts have names. In `history_window.py` `plan_history` asks a `HistorySizes` what the turns cost, then clears outputs, then drops turns, each in a function. The text of every prompt and every number of a plan stay.

## prerequisites

- 460, 461, 463 (call the functions of the two modules)
- 508, 510 (change what the modules import)
- 514 (leaves both modules as this card finds them)
- 507 (changes `scripts/baselines/names.json`)
- 517 (changes `scripts/complexity_baseline.json`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `topologies/session/prompt_assembly/model_prompt.py`, `history_window.py`, as card 514 leaves them
- `topologies/session/prompt_assembly/notices.py`, `ended_task_line`, `ended_run_line`
- `topologies/session/triggers/inputs.py`, `topologies/session/producers/model_step.py`, as card 460 leaves them, and `topologies/session/views/projections.py`, as card 463 leaves it: the callers
- `tests/orchestration/prompts/test_compaction_clearing.py`, `test_prompt_window.py`, `test_system_channel.py`, `test_transcript_final_once.py`, `test_turn_counted_once.py`
- `tests/orchestration/session/test_harness_tool_calls.py`, `test_record_shapes_both_read.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The text of every prompt is the same, byte for byte, and so is every size, every plan and every list of fragment seqs.
- Every name another module or a test imports from the two modules stays, with its parameters in their order. `head_block` still unpacks into four values and `plan_history` still takes its turns as tuples.

## artifact contract

### Files created

- none

### Files modified

- `topologies/session/prompt_assembly/model_prompt.py`
- `topologies/session/prompt_assembly/history_window.py`
- `scripts/complexity_baseline.json`, one entry goes
- `scripts/baselines/names.json`, two lines go
- `WORKING_AGREEMENT.md`, two rows

### Edits

1. **`topologies/session/prompt_assembly/model_prompt.py`**, its imports. Old:

```python
from collections.abc import Iterable, Mapping
from typing import Any
```

New:

```python
from collections.abc import Callable, Iterable, Mapping
from typing import Any, NamedTuple
```

From `def group_by_turn` to the end of the file. New:

```python
class PromptHead(NamedTuple):
    system_text: str
    text: str
    reminder: str
    fragment_seqs: tuple[int, ...]


class TurnRender:
    __slots__ = ("harness_tools", "last_reply")

    def __init__(self) -> None:
        self.harness_tools: dict[str, str] = {}
        self.last_reply: str | None = None


def group_by_turn(events: list[dict[str, Any]]) -> list[list[dict[str, Any]]]:
    turns: list[list[dict[str, Any]]] = []
    for event in events:
        kind = event.get("kind", "")
        if kind == KIND_USER_MESSAGE:
            turns.append([event])
        elif turns and kind in TURN_EVENT_KINDS:
            turns[-1].append(event)
    return turns


_LEVEL_OF: dict[str, str] = {bundle: str(level) for level, bundle in LEVEL_BUNDLES.items()}


def _level_of(bundle: str) -> str | None:
    return _LEVEL_OF.get(LEGACY_BUNDLE_NAMES.get(bundle, bundle))


def session_changed_line(field: str, old: str, new: str) -> str:
    if field == "per_turn":
        return "Environment update: the reminder line beside each message changed."
    old_level, new_level = _level_of(old), _level_of(new)
    if field == "bundle" and old_level and new_level:
        return f"Environment update: guidance changed from {old_level} to {new_level}."
    return f"Environment update: {field} changed from {old or '(none)'} to {new or '(none)'}."


def result_lines(kind: str, payload: Mapping[str, Any], tool: str, seq: int) -> tuple[str, str]:
    ok = payload.get("ok", True)
    if kind == KIND_HARNESS_TOOL_RESULT:
        marker = "HARNESS RESULT"
        output = payload.get("output", "")
    else:
        marker = "RESULT"
        output = payload.get("output") if ok else payload.get("error", "")
    whole = f"{marker if ok else marker + '(fail)'}: {output}"
    placeholder = f"{marker} [cleared: {tool}, seq {seq}, {len(str(output))} chars]"
    return whole, placeholder


def tool_of_result(kind: str, payload: Mapping[str, Any], harness_tools: dict[str, str]) -> str:
    if kind == KIND_TOOL_RESULT:
        return str(payload.get("tool", "?"))
    return harness_tools.get(str(payload.get("call_id", "")), "?")


def keep_harness_tool(payload: Mapping[str, Any], harness_tools: dict[str, str]) -> None:
    harness_tools[str(payload.get("call_id", ""))] = str(payload.get("tool", "?"))


def attachment_lines(attachments: Iterable[object] | None) -> list[str]:
    lines: list[str] = []
    for attachment in attachments or ():
        if not isinstance(attachment, Mapping):
            continue
        lines.append(f"[attached {attachment.get('kind', '?')} {attachment.get('label', '')}]")
        text = str(attachment.get("text") or "")
        if text:
            lines += [text, "[end attached]"]
    return lines


def _message_lines(payload: Mapping[str, Any], _state: TurnRender) -> list[str]:
    text = str(payload.get("assembled_prompt") or payload.get("text", ""))
    return [f"USER: {text}", *attachment_lines(payload.get("attachments"))]


def _change_lines(payload: Mapping[str, Any], _state: TurnRender) -> list[str]:
    field, old, new = (str(payload.get(name, "")) for name in ("field", "old", "new"))
    return [session_changed_line(field, old, new)]


def _reply_lines(payload: Mapping[str, Any], state: TurnRender) -> list[str]:
    if payload.get("stop_reason") == StopReason.TOOL_USE:
        return []
    state.last_reply = str(payload.get("text", ""))
    return [f"MODEL: {state.last_reply}"] if state.last_reply else []


def _call_lines(payload: Mapping[str, Any], _state: TurnRender) -> list[str]:
    return [f"TOOL {payload.get('tool', '?')}: args={payload.get('args', [])}"]


def _harness_call_lines(payload: Mapping[str, Any], state: TurnRender) -> list[str]:
    keep_harness_tool(payload, state.harness_tools)
    return [f"HARNESS TOOL {payload.get('tool', '?')}: args={payload.get('args', {})}"]


def _final_answer_lines(payload: Mapping[str, Any], state: TurnRender) -> list[str]:
    text = str(payload.get("text", ""))
    return [f"FINAL: {text}"] if text != state.last_reply else []


_LINES_OF: dict[str, Callable[[Mapping[str, Any], TurnRender], list[str]]] = {
    KIND_USER_MESSAGE: _message_lines,
    KIND_SESSION_CHANGED: _change_lines,
    KIND_MODEL_REPLY: _reply_lines,
    KIND_TOOL_CALL: _call_lines,
    KIND_HARNESS_TOOL_CALL: _harness_call_lines,
    KIND_BACKGROUND_TASK_ENDED: lambda payload, _state: [ended_task_line(payload)],
    KIND_TOPOLOGY_RUN_ENDED: lambda payload, _state: [ended_run_line(payload)],
    KIND_FINAL_ANSWER: _final_answer_lines,
}


def _result_line(
    event: Mapping[str, Any],
    payload: Mapping[str, Any],
    harness_tools: dict[str, str],
    cleared_through: int | None,
) -> str:
    kind, seq = event["kind"], int(event.get("seq", 0))
    tool = tool_of_result(kind, payload, harness_tools)
    whole, placeholder = result_lines(kind, payload, tool, seq)
    is_cleared = cleared_through is not None and seq <= cleared_through
    return placeholder if is_cleared else whole


def event_lines(
    event: Mapping[str, Any],
    state: TurnRender,
    after_user: list[str] | None = None,
    cleared_through: int | None = None,
) -> list[str]:
    payload = event.get("payload") or {}
    kind = event.get("kind", "")
    if not isinstance(payload, Mapping):
        return []
    if kind in (KIND_TOOL_RESULT, KIND_HARNESS_TOOL_RESULT):
        return [_result_line(event, payload, state.harness_tools, cleared_through)]
    if kind not in _LINES_OF:
        return []
    lines = _LINES_OF[kind](payload, state)
    return [*lines, *(after_user or [])] if kind == KIND_USER_MESSAGE else lines


def _turn_index_of(turn: list[dict[str, Any]]) -> int:
    payload = turn[0].get("payload") or {}
    return int(payload.get("turn_index", 0)) if isinstance(payload, Mapping) else 0


def transcript_header(first_turn: list[dict[str, Any]], last_turn: list[dict[str, Any]]) -> str:
    return f"[transcript: turns {_turn_index_of(first_turn)}..{_turn_index_of(last_turn)}]"


def render_turns(
    kept_turns: list[list[dict[str, Any]]],
    after_current_user: list[str] | None = None,
    cleared_through: int | None = None,
) -> list[str]:
    if not kept_turns:
        return []
    lines = [transcript_header(kept_turns[0], kept_turns[-1])]
    state = TurnRender()
    for number, turn in enumerate(kept_turns, start=1):
        state.last_reply = None
        beside = after_current_user if number == len(kept_turns) else None
        for event in turn:
            lines.extend(event_lines(event, state, beside, cleared_through))
    return lines


def is_driver_turn(turn: list[dict[str, Any]]) -> bool:
    payload = (turn[0].get("payload") or {}) if turn else {}
    return isinstance(payload, Mapping) and payload.get("slash_source") == DRIVER_SLASH_SOURCE


def _texts_by_precedence(fragments: list[tuple[int, dict[str, Any]]]) -> list[str]:
    ordered = sorted(
        fragments, key=lambda numbered: (int(numbered[1].get("precedence", 0)), numbered[0])
    )
    return [str(fragment["text"]) for _seq, fragment in ordered]


def head_block(
    seed: str,
    fragments: list[tuple[int, dict[str, Any]]],
    system_sources: frozenset[str] | None = None,
) -> PromptHead:
    on_system = SYSTEM_SOURCES if system_sources is None else system_sources
    system: list[tuple[int, dict[str, Any]]] = []
    body: list[tuple[int, dict[str, Any]]] = []
    reminders: list[tuple[int, dict[str, Any]]] = []
    for seq, fragment in fragments:
        source = parse_prompt_source(str(fragment.get("source", "")))
        if not str(fragment.get("text", "")) or source == PromptSource.USER_MESSAGE:
            continue
        if source == PromptSource.PER_TURN:
            reminders.append((seq, fragment))
        elif source in on_system:
            system.append((seq, fragment))
        else:
            body.append((seq, fragment))
    newest = [max(reminders, key=lambda numbered: numbered[0])] if reminders else []
    return PromptHead(
        system_text="\n\n".join(_texts_by_precedence(system)),
        text="\n\n".join([*([seed.rstrip()] if seed else []), *_texts_by_precedence(body)]),
        reminder=str(newest[0][1]["text"]) if newest else "",
        fragment_seqs=tuple(sorted(seq for seq, _fragment in system + body + newest)),
    )


def compose_model_prompt(
    *,
    history: list[dict[str, Any]],
    seed: str,
    fragments: list[tuple[int, dict[str, Any]]],
    notices: list[str] | None = None,
    after_message: list[str] | None = None,
    system_sources: frozenset[str] | None = None,
    cleared_through: int | None = None,
) -> tuple[str, str, tuple[int, ...]]:
    head = head_block(seed, fragments, system_sources)
    beside = ([head.reminder] if head.reminder else []) + list(after_message or [])
    turns = [turn for turn in group_by_turn(history) if not is_driver_turn(turn)]
    blocks = [head.text] if head.text else []
    if turns:
        blocks.append("\n".join(render_turns(turns, beside, cleared_through)))
    else:
        blocks += beside
    blocks += notices or []
    return head.system_text, "\n\n".join(blocks), head.fragment_seqs
```

2. **`topologies/session/prompt_assembly/history_window.py`**, its imports. Old:

```python
from topologies.session.prompt_assembly.model_prompt import is_driver_turn
from topologies.session.prompt_assembly.model_prompt import result_lines
from topologies.session.prompt_assembly.model_prompt import transcript_header
```

New:

```python
from topologies.session.prompt_assembly.model_prompt import is_driver_turn
from topologies.session.prompt_assembly.model_prompt import keep_harness_tool
from topologies.session.prompt_assembly.model_prompt import result_lines
from topologies.session.prompt_assembly.model_prompt import tool_of_result
from topologies.session.prompt_assembly.model_prompt import transcript_header
```

From `def event_saving` to the end of the file. New:

```python
def event_saving(event: Mapping[str, Any], tools: dict[str, str]) -> tuple[int, int] | None:
    kind = event.get("kind", "")
    payload = event.get("payload") or {}
    if not isinstance(payload, Mapping):
        return None
    if kind == KIND_HARNESS_TOOL_CALL:
        keep_harness_tool(payload, tools)
        return None
    if kind not in (KIND_TOOL_RESULT, KIND_HARNESS_TOOL_RESULT):
        return None
    seq = int(event.get("seq", 0))
    whole, placeholder = result_lines(kind, payload, tool_of_result(kind, payload, tools), seq)
    return seq, max(count_tokens(whole) - count_tokens(placeholder), 0)


def output_savings(turn: list[dict[str, Any]]) -> list[tuple[int, int]]:
    tools: dict[str, str] = {}
    return [saving for saving in (event_saving(event, tools) for event in turn) if saving]


def event_cost(event: Mapping[str, Any], state: TurnRender) -> int:
    lines = event_lines(event, state)
    return count_tokens("\n" + "\n".join(lines)) if lines else 0


def turn_header_cost(turn: list[dict[str, Any]]) -> int:
    return count_tokens(transcript_header(turn, turn))


def turn_cost(turn: list[dict[str, Any]]) -> int:
    if not turn or is_driver_turn(turn):
        return 0
    state = TurnRender()
    return turn_header_cost(turn) + sum(event_cost(event, state) for event in turn)


def _room_for_history(
    head_tokens: int, driver_context_tokens: int, driver_headroom_frac: float
) -> int:
    return int(driver_context_tokens * driver_headroom_frac) - head_tokens


def plan_window(
    costs: list[int], head_tokens: int, driver_context_tokens: int, driver_headroom_frac: float
) -> int:
    budget = _room_for_history(head_tokens, driver_context_tokens, driver_headroom_frac)
    used = 0
    keep_from = len(costs)
    for index in range(len(costs) - 1, -1, -1):
        if keep_from < len(costs) and used + costs[index] > budget:
            break
        used += costs[index]
        keep_from = index
    return keep_from


class HistoryPlan(NamedTuple):
    keep_from: int
    cleared_through: int | None
    tokens_before: int
    tokens_after: int


class HistorySizes:
    def __init__(self, turns: list[tuple[int, int, list[tuple[int, int]]]], scale: float) -> None:
        self._costs = [cost for _first_seq, cost, _savings in turns]
        self._savings = [savings for _first_seq, _cost, savings in turns]
        self._scale = scale

    def turn_costs(self, cleared_through: int | None) -> list[int]:
        if cleared_through is None:
            return self._costs
        return [
            cost - sum(saved for seq, saved in savings if seq <= cleared_through)
            for cost, savings in zip(self._costs, self._savings, strict=True)
        ]

    def scaled_turn_costs(self, cleared_through: int | None) -> list[int]:
        return [int(cost * self._scale) for cost in self.turn_costs(cleared_through)]

    def total(self, cleared_through: int | None, keep_from: int = 0) -> int:
        return int(sum(self.turn_costs(cleared_through)[keep_from:]) * self._scale)

    def clearable_outputs(self, keep_whole: int) -> list[int]:
        if not self._savings:
            return []
        *earlier, current = [[seq for seq, _saved in savings] for savings in self._savings]
        oldest_of_current = sorted(current)[: max(len(current) - keep_whole, 0)]
        return sorted([*(seq for turn in earlier for seq in turn), *oldest_of_current])


def _cleared_to_fit(
    sizes: HistorySizes, budget: int, cleared_already: int | None, keep_whole: int
) -> int | None:
    cleared = cleared_already
    for kept_outputs in range(max(keep_whole, 1), 0, -1):
        if sizes.total(cleared) <= budget:
            break
        for seq in sizes.clearable_outputs(kept_outputs):
            if cleared is not None and seq <= cleared:
                continue
            cleared = seq
            if sizes.total(cleared) <= budget // 2:
                break
    return cleared


def plan_history(
    turns: list[tuple[int, int, list[tuple[int, int]]]],
    head_tokens: int,
    driver_context_tokens: int,
    driver_headroom_frac: float,
    cleared_already: int | None,
    scale: float = 1.0,
    keep_whole: int = KEEP_WHOLE_TOOL_OUTPUTS,
) -> HistoryPlan:
    sizes = HistorySizes(turns, scale)
    budget = _room_for_history(head_tokens, driver_context_tokens, driver_headroom_frac)
    cleared = _cleared_to_fit(sizes, budget, cleared_already, keep_whole)
    keep_from = 0
    if sizes.total(cleared) > budget:
        keep_from = plan_window(
            sizes.scaled_turn_costs(cleared),
            head_tokens,
            driver_context_tokens,
            driver_headroom_frac,
        )
    return HistoryPlan(
        keep_from=keep_from,
        cleared_through=cleared,
        tokens_before=head_tokens + sizes.total(None),
        tokens_after=head_tokens + sizes.total(cleared, keep_from),
    )


def measured_scale(reported_prompt_tokens: int, estimated_tokens: int) -> float:
    if reported_prompt_tokens <= 0 or estimated_tokens <= 0:
        return 1.0
    return min(max(reported_prompt_tokens / estimated_tokens, _SCALE_MIN), _SCALE_MAX)
```

3. **`scripts/complexity_baseline.json`**, the entry goes:

```json
    {
      "path": "topologies/session/prompt_assembly/model_prompt.py",
      "function": "event_lines",
      "complexity": 12
    },
```

4. **`scripts/baselines/names.json`**. The two lines go:

```json
  "substrate-ui/topologies/session/prompt_assembly/history_window.py": 3,
  "substrate-ui/topologies/session/prompt_assembly/model_prompt.py": 3,
```

5. **`WORKING_AGREEMENT.md`**, the row of a prompt, its first cell. Old:

```
| One model call's prompt: `compose_model_prompt`, `head_block`, `group_by_turn`, `render_turns`, `event_lines`, `result_lines`, `session_changed_line`, `attachment_lines`, `is_driver_turn`, `TurnRender`, `TURN_EVENT_KINDS` |
```

New:

```
| One model call's prompt: `compose_model_prompt`, `head_block` and the `PromptHead` it gives, `group_by_turn`, `render_turns`, `event_lines`, `result_lines`, `keep_harness_tool` and `tool_of_result`, `session_changed_line`, `attachment_lines`, `is_driver_turn`, `TurnRender`, `TURN_EVENT_KINDS` |
```

The row of the window, the start of its first cell. Old:

```
| The history window: `plan_history` (clearing old tool output before dropping turns), `plan_window`, `HistoryPlan`,
```

New:

```
| The history window: `plan_history` (clearing old tool output before dropping turns), `plan_window`, `HistoryPlan`, `HistorySizes` (what the turns cost once outputs are cleared),
```

### Content assertions

- `sh -c '! grep -nE "prompt_assembly/(model_prompt|history_window)" scripts/complexity_baseline.json scripts/baselines/names.json'`
- `git diff --exit-code -- tests/orchestration/fixtures harness/fixtures`
- The old code and the new give the same bytes over the six committed records of a session, the five pinned frame streams, and a conversation typed below that holds each kind of event the records lack. This runs before the commit, from the root of substrate-ui:

```
before=$(mktemp -d)
git archive HEAD topologies | tar -x -C "$before"
cat > "$before/prompts.py" <<'PY'
import json
import sys
from pathlib import Path

from substrate import read_record
from topologies.session.prompt_assembly import history_window, model_prompt
from topologies.session.session_vocabulary.prompt_sources import (
    CACHE_LAYOUT_SOURCES,
    SYSTEM_SOURCES,
)

code, root = Path(sys.argv[1]).resolve(), Path(sys.argv[2])
for module in (model_prompt, history_window):
    assert Path(module.__file__).resolve().is_relative_to(code), module.__file__

ORCHESTRATION = root / "tests/orchestration/fixtures"
GOLDEN = root / "harness/fixtures/golden_master/records"
RECORDS = [
    GOLDEN / "scripted-session/record",
    GOLDEN / "shape-new/record",
    GOLDEN / "shape-old/record",
    ORCHESTRATION / "parked_session.record",
    ORCHESTRATION / "records/session/ci_mode.record",
    ORCHESTRATION / "records/daily/ci_mode.record",
]
FRAMES = sorted((ORCHESTRATION / "characterization").glob("*.frames.json"))
assert len(FRAMES) == 5

ENDED_TASK = {
    "task_id": "b1", "command": "make", "status": "exited", "exit": 0, "stopped_because": None,
    "runtime_s": 1.5, "stdout_tail": "built", "stderr_tail": "",
}
REPORT = {"outcome": "done", "reply": "did it", "files": ["b"], "branch": "build/r", "commits": []}
ENDED_RUN = {
    "run_id": "r1", "topology": "build", "outcome": "done", "report_seq": 9, "report": REPORT,
}
TYPED = [
    ("ModelReply", {"text": "before any turn"}),
    ("UserMessage", {"text": "one", "turn_index": 0, "attachments": [
        {"kind": "lines", "label": "a.ts 1", "text": "x\ny"}, {"kind": "image", "label": "l"}, 7,
    ]}),
    ("SessionChanged", {"field": "per_turn", "old": "a", "new": "b"}),
    ("SessionChanged", {"field": "bundle", "old": "session", "new": "standard-small"}),
    ("SessionChanged", {"field": "bundle", "old": "mine", "new": "standard"}),
    ("SessionChanged", {"field": "driver", "old": "", "new": "codex"}),
    ("HarnessToolCall", {"call_id": "h1", "tool": "Bash", "args": {"command": "ls"}}),
    ("HarnessToolResult", {"call_id": "h1", "ok": True, "output": "word " * 400}),
    ("HarnessToolResult", {"call_id": "h2", "ok": False, "output": "no such call " * 90}),
    ("ToolCall", {"call_id": "c0", "tool": "read", "args": [1]}),
    ("ToolResult", {"call_id": "c0", "tool": "read", "ok": True, "output": "line " * 700}),
    ("ToolResult", {"call_id": "c1", "ok": False, "error": "it failed", "output": "unseen"}),
    ("ModelReply", {"text": "beside a call", "stop_reason": "tool_use"}),
    ("ModelReply", {"text": "", "stop_reason": "end_turn"}),
    ("ModelReply", {"text": "answer", "stop_reason": "end_turn"}),
    ("FinalAnswer", {"text": "answer"}),
    ("FinalAnswer", {"text": "another"}),
    ("Returned", {"turn_index": 0, "reason": "replied"}),
    ("UserMessage", {"text": "/model", "turn_index": 1, "slash_source": "driver"}),
    ("ModelReply", {"text": "spoken by the driver"}),
    ("UserMessage", {"text": "two", "assembled_prompt": "two, assembled", "turn_index": 2}),
    ("BackgroundTaskEnded", ENDED_TASK),
    ("BackgroundTaskEnded", {"task_id": "b2"}),
    ("TopologyRunEnded", ENDED_RUN),
    ("TopologyRunEnded", {"run_id": "r2"}),
    ("PromptComposed", {"text": "no line"}),
    ("ToolCall", None),
    ("ToolResult", ["not a mapping"]),
    *[("ToolResult", {"tool": "read", "output": f"{n} " * 300}) for n in range(6)],
    ("UserMessage", None),
]
FRAGMENTS = [
    (1, {"source": "bundle_personality", "text": "style", "precedence": 3}),
    (2, {"source": "role", "text": "role", "precedence": 0}),
    (3, {"source": "per_turn", "text": "old reminder"}),
    (4, {"source": "tools_suite", "text": "", "precedence": 20}),
    (5, {"source": "user_message", "text": "said already"}),
    (6, {"source": "not a source", "text": "unknown", "precedence": 5}),
    (9, {"source": "per_turn", "text": "reminder"}),
    (7, {"source": "interrupt", "text": "stop", "precedence": 95}),
    (8, {"source": "bundle_methodology", "text": "method", "precedence": 5}),
]


def told(events, fragments):
    turns = model_prompt.group_by_turn(events)
    seqs = [event.get("seq", 0) for event in events]
    cuts = (None, seqs[len(seqs) // 2], seqs[-1])
    for sources in (None, frozenset(SYSTEM_SOURCES | CACHE_LAYOUT_SOURCES)):
        for seed in ("", "SEED \n"):
            yield model_prompt.head_block(seed, fragments, sources)
            for cut in cuts:
                for history in (events, []):
                    yield model_prompt.compose_model_prompt(
                        history=history, seed=seed, fragments=fragments, notices=["a notice"],
                        after_message=["beside"], system_sources=sources, cleared_through=cut,
                    )
    for cut in cuts:
        yield model_prompt.render_turns(turns, ["beside"], cut)
    yield model_prompt.render_turns([])
    yield [history_window.turn_cost(turn) for turn in turns]
    yield [history_window.output_savings(turn) for turn in turns]
    planned = [
        (turn[0].get("seq", 0), history_window.turn_cost(turn), history_window.output_savings(turn))
        for turn in turns
    ]
    for window in (0, 300, 1_000, 3_000, 6_000, 12_000, 200_000):
        for cut in cuts:
            for scale in (1.0, 1.5, 2.27):
                for keep in (0, 1, 3):
                    for some in (planned, []):
                        yield history_window.plan_history(some, 120, window, 0.6, cut, scale, keep)


conversations = [list(read_record(record, resolve_blobs=True)) for record in RECORDS]
conversations += [json.loads(frames.read_text()) for frames in FRAMES]
conversations.append(
    [{"seq": 10 + n, "kind": kind, "payload": payload} for n, (kind, payload) in enumerate(TYPED)]
)
for events in conversations:
    own = [(e["seq"], e["payload"]) for e in events if e["kind"] == "PromptFragment"]
    for fragments in (own, FRAGMENTS):
        for answer in told(events, fragments):
            print(json.dumps(answer))
PY
PYTHONPATH="$before" uv run --project . python "$before/prompts.py" "$before" "$PWD" > "$before/old.txt"
PYTHONPATH="$PWD" uv run --project . python -P "$before/prompts.py" "$PWD" "$PWD" > "$before/new.txt"
test "$(wc -l < "$before/old.txt")" -gt 1000 && cmp "$before/old.txt" "$before/new.txt"
```

### Command exit codes

- `uv run --project . ruff check topologies/session/prompt_assembly` returns 0
- `uv run --project . ruff format --check topologies/session/prompt_assembly` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select N999,D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,ANN401,N801,N802,N806,E722,BLE001,S110,B904 topologies/session/prompt_assembly/model_prompt.py topologies/session/prompt_assembly/history_window.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check topologies/session/prompt_assembly/model_prompt.py topologies/session/prompt_assembly/history_window.py` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/check_complexity.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python -m pytest tests/orchestration/prompts tests/orchestration/bundles tests/orchestration/session tests/orchestration/drivers/test_context_window.py tests/orchestration/applications/test_golden_master.py tests/orchestration/test_modules_import_alone.py -k "not real_model" -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior. The comparison above reads the prompts of the old code and the new. `test_session_views.py` pins the sizes `TURN_HISTORY` keeps after every event of two records, and `test_compaction_clearing.py` the plans.

## rules

- 12: `event_saving` and `event_lines` each kept the tool of a harness's call by its id, and each found it again for the result, in the same words. `keep_harness_tool` and `tool_of_result` are the two halves, written once.
- 13: the line of a kind is found in a table. A result is not in it, because it alone asks whether it was cleared.
- 14: `plan_history` did three jobs: what the turns cost, what is cleared, what is dropped.
- 15: `HistorySizes` joins the costs, the savings and the scale with the sums made of them.
- 16: the head of a prompt has four named parts.

## done criteria

A new kind of event in the history is one function and one line of the table, and neither module has an entry in a baseline.

## notes

The turns of `plan_history` and the savings of `output_savings` stay tuples. Cards 460 and 463 pass them, and the state of `TURN_HISTORY` holds them, whose values `test_session_views.py` pins.

`event_lines` still gives the lines of an event and keeps on its `TurnRender` what a later event of the turn needs, the last reply and the tools of the harness. Card 463 hands `event_cost` one `TurnRender` for a whole turn and counts on that.

`max` gives the first of two reminders with one seq, as the old loop did.

`python -P` keeps the folder of the script, where the old code lies, off the path of the second run. The script checks which code it has loaded.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two modules of one subject, the prompt and what of it fits; one concept.
