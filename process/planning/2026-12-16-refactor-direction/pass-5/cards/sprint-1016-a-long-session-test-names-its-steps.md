---
id: 1016
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 1016 — a long session test names its steps

*Committed in substrate-ui.*

## scope

Four tests of the session, of 74 to 192 lines, each read as one long body. Each is made of named steps now, and reads as setup, action and result. Every assertion stays.

## prerequisites

- 453, 467 (the names the tests use)
- 941–957 (the places of the files)
- 961, 962, 965, 968, 969, 971 (change the files)
- 1012, 1013, 1014

## context_files

- `../standards/python-form.md`, rules 14 and 21
- `../sdd-kit-3/AGENTS.md`
- `tests/topologies/session/test_session_topology_failure_modes.py`
- `tests/topologies/session/build_and_review_runs/test_review.py`
- `tests/topologies/session/child_session_delegation/test_delegate_standing_real_model.py`
- `tests/topologies/session/prompt_assembly/test_session_compaction_real_model.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- pytest collects the same tests, by name and by case.
- Each assertion checks what it checked, on the same values and in the same order.
- The two live tests send their models the same words, with the same limits.

## artifact contract

### Files created

- none

### Files modified

- the four files under `context_files`

### Edits

1. **`test_session_topology_failure_modes.py`**. Above `test_return_on_interrupt_then_resume`, new:

```python
async def _cancel_the_model_once_it_runs(runtime: Runtime) -> None:
    deadline = asyncio.get_running_loop().time() + 5.0
    while asyncio.get_running_loop().time() < deadline:
        for instance, kind in list(runtime.live_instances().items()):
            if kind != "model":
                continue
            if runtime.cancel_producer(instance, cause="external", caller="test:interrupt"):
                return
        await asyncio.sleep(0.01)
    raise AssertionError("model producer never started within 5s — cannot interrupt")


async def _run_interrupted(root: Path, topology: Topology) -> RunResult:
    runtime = Runtime(root, persistent=True)
    interrupter = asyncio.create_task(_cancel_the_model_once_it_runs(runtime))
    try:
        return await runtime.run(topology)
    finally:
        interrupter.cancel()
        with suppress(asyncio.CancelledError, AssertionError):
            await interrupter


def _assert_the_model_was_cancelled(envelopes: list[dict[str, Any]]) -> None:
    cancels = frames_of_kind(envelopes, "substrate.ProducerCancelled")
    assert cancels, "expected substrate.ProducerCancelled after interrupt"
    of_the_model = [
        cancel["payload"]
        for cancel in cancels
        if (cancel["payload"].get("producer") or {}).get("kind") == "model"
    ]
    assert of_the_model, "expected a model ProducerCancelled"
    causes = [(payload.get("cause"), payload.get("caller")) for payload in of_the_model]
    assert ("external", "test:interrupt") in causes, causes
```

The test, whole. New:

```python
@pytest.mark.asyncio
async def test_return_on_interrupt_then_resume(tmp_path: Path) -> None:
    root = tmp_path / "return-on-interrupt"
    slow_topology = _build(
        driver=_SlowResponder(delay=30.0),
        first_user_text="take your time",
        session_id="s_interrupt",
        workspace=str(tmp_path / "ws"),
    )
    ok_topology = _build(
        driver=_FastResponder(),
        first_user_text="opener (unused on resume)",
        session_id="s_interrupt",
        workspace=str(tmp_path / "ws"),
    )
    message = UserMessage(
        text="continue please",
        turn_index=1,
        assembled_prompt="continue please",
        slash_source="test",
    )

    interrupted = await _run_interrupted(root, slow_topology)

    assert interrupted.status == "paused", f"turn 1 expected paused, got {interrupted.status}"
    envelopes = read_frames(root)
    _assert_the_model_was_cancelled(envelopes)
    reasons = _return_reasons(envelopes)
    assert "interrupted" in reasons, f"expected Returned{{interrupted}}, got {reasons}"

    resumed = await Runtime(root, persistent=True).resume_with(
        ok_topology, Initial(SESSION_INPUT, message)
    )

    assert resumed.status == "paused", f"turn 2 expected paused, got {resumed.status}"
    envelopes = read_frames(root)
    assert len(frames_of_kind(envelopes, "UserMessage")) == 2
    reasons = _return_reasons(envelopes)
    assert "interrupted" in reasons and "replied" in reasons
```

With its imports, new: `from contextlib import suppress`, and `RunResult` in the line that imports from `substrate`. `read_frames` and `frames_of_kind` are the names card 965 gives `_read` and `_by_kind`.

2. **`test_review.py`**. Above `test_a_caller_starts_two_reviews_and_reads_both`, new:

```python
CALLING_SESSION = ParentLink("s_caller")


def _review_tool(tmp_path: Path, repo: Path, table: RunTable, *, waits: bool) -> Tool:
    def start(target: str, styles: list[str], focus: str, ctx: ToolContext | None) -> list[str]:
        runs = CallerRuns(
            table,
            CALLING_SESSION,
            worktrees=tmp_path / "wt",
            records=tmp_path / "records",
            tool_context=ctx,
        )
        started = start_review(
            runs,
            run_id="r_c",
            repo=repo,
            target=target,
            styles=styles,
            focus=focus,
            driver=RunDriver("deterministic", 8192, lambda _wt: DeterministicResponder(seed=0)),
        )
        for run_id in started if waits else ():
            wait_until_ended(table, CALLING_SESSION, run_id)
        return started

    return make_review_tool(start)


def _caller_turn(
    root: Path, repo: Path, table: RunTable, tool: Tool, text: str, turn: int
) -> None:
    review = ("review", [{"target": "feature", "styles": ["defects", "design"]}])
    topology = SessionTopology(
        config=session_config(
            driver=DeterministicResponder(seed=0),
            driver_context_tokens=8192,
            tools={"review": tool},
            session_id=CALLING_SESSION.session_id,
            workspace_path=str(repo),
            script=[review] if turn == 0 else [],
            runs=table,
        )
    )
    message = UserMessage(text=text, turn_index=turn, assembled_prompt="", slash_source="chat")
    runtime = Runtime(root, persistent=True)
    asyncio.run(runtime.resume_with(topology, Initial(SESSION_INPUT, message)))
```

The test, whole. New:

```python
@pytest.mark.parametrize("ended_before_the_turn_returns", [False, True])
def test_a_caller_starts_two_reviews_and_reads_both(
    tmp_path: Path, *, ended_before_the_turn_returns: bool
) -> None:
    repo = _repo_with_branch(tmp_path)
    table = RunTable()
    tool = _review_tool(tmp_path, repo, table, waits=ended_before_the_turn_returns)
    root = tmp_path / "caller"

    _caller_turn(root, repo, table, tool, "review it", 0)
    for run_id in ("r_c-defects", "r_c-design"):
        wait_until_ended(table, CALLING_SESSION, run_id)
    _caller_turn(root, repo, table, tool, "and?", 1)

    events = record_events(root)
    starts = {e["payload"]["run_id"] for e in events if e["kind"] == "TopologyRunStarted"}
    ends = {e["payload"]["run_id"]: e["payload"] for e in events if e["kind"] == "TopologyRunEnded"}
    assert starts == set(ends) == {"r_c-defects", "r_c-design"}
    told = [e["payload"]["text"] for e in events if e["kind"] == "PromptComposed"][-1]
    for run_id, payload in ends.items():
        reply = payload["report"]["reply"].strip()
        assert payload["outcome"] == "done" and reply
        assert f"[run {run_id} (review) ended done: {reply}" in told
```

With its imports, new, each line it has already left out:

```python
from substrate_tools.tool import Tool, ToolContext
from support.session_turns import record_events
```

3. **`test_session_compaction_real_model.py`**. `OBSERVED` goes, and the driver keeps its own calls. The class `_Observed` and the function `_topology`, whole. New:

```python
class _Observed(OllamaResponder):
    def __init__(self) -> None:
        super().__init__(_MODEL, num_ctx=_WINDOW, max_tokens=800, temperature=0)
        self.observed: list[dict[str, Any]] = []

    async def astream_chat(
        self,
        prompt: str,
        tools: list[dict[str, object]] | None = None,
        system: str = "",
        images: tuple[str, ...] = (),
    ) -> AsyncIterator[dict[str, object]]:
        _headers, payload = self.chat_request(prompt, tools, system, images=images)
        async for chunk in super().astream_chat(prompt, tools, system, images=images):
            if chunk.get("done"):
                self.observed.append(
                    {
                        "num_ctx": payload["options"]["num_ctx"],  # type: ignore[index]
                        "prompt_chars": len(prompt),
                        "prompt_eval_count": chunk.get("prompt_eval_count"),
                        "eval_count": chunk.get("eval_count"),
                    }
                )
            yield chunk


def _topology(driver: _Observed, first: UserMessage | None, workspace: Path) -> Topology:
    return SessionTopology(
        config=session_config(
            driver=driver,
            driver_name=_MODEL,
            driver_context_tokens=_WINDOW,
            seed=_SEED,
            tools={},
            session_id="s_live_compaction",
            workspace_path=str(workspace),
            first_turn_user_message=first,
        )
    )
```

Below `_MAX_TURNS`, new:

```python
_TURNS_AFTER_A_CUT = 3
_SEED = "You are a helpful assistant."
```

The test, whole, with its steps above it. New:

```python
def _message(turn: int) -> UserMessage:
    return UserMessage(
        text=_turn_text(turn), turn_index=turn, assembled_prompt="", slash_source="test"
    )


async def _talk_past_the_first_cut(root: Path, workspace: Path, driver: _Observed) -> None:
    result = await Runtime(root, persistent=True).run(_topology(driver, _message(0), workspace))
    assert result.status == "paused", result.status
    turns_after_the_cut = 0
    for turn in range(1, _MAX_TURNS):
        result = await Runtime(root, persistent=True).resume_with(
            _topology(driver, None, workspace), Initial(SESSION_INPUT, _message(turn))
        )
        assert result.status == "paused", f"turn {turn + 1}: {result.status}"
        turns_after_the_cut += bool(frames_of_kind(read_frames(root), "TranscriptCompacted"))
        if turns_after_the_cut >= _TURNS_AFTER_A_CUT:
            return


def _assert_each_cut_drops_the_oldest_turns(cuts: list[dict[str, Any]]) -> None:
    assert cuts, f"no TranscriptCompacted in {_MAX_TURNS} turns at a {_WINDOW}-token window"
    for cut in cuts:
        payload = cut["payload"]
        first, last = payload["dropped_seq_range"]
        assert first <= last < payload["kept_seq_start"], payload
        assert payload["tokens_after"] < payload["tokens_before"], payload


def _assert_every_later_turn_is_answered(events: list[dict[str, Any]], cut_seq: int) -> None:
    replies = [
        reply["payload"]["text"]
        for reply in frames_of_kind(events, "ModelReply")
        if reply["seq"] > cut_seq
    ]
    assert replies and all(text.strip() for text in replies), replies
    failures = [
        failure
        for failure in frames_of_kind(events, "substrate.ProducerFailed")
        if (failure["payload"].get("producer") or {}).get("kind") == "model"
    ]
    assert not failures, failures


def _assert_every_prompt_fits(events: list[dict[str, Any]], calls: list[dict[str, Any]]) -> None:
    sizes = [e["payload"]["total_tokens"] for e in frames_of_kind(events, "PromptComposed")]
    assert sizes and max(sizes) <= _WINDOW, sizes
    assert calls, "no Ollama call was observed"
    assert all(call["num_ctx"] == _WINDOW for call in calls), calls
    assert all(int(call["prompt_eval_count"] or 0) < _WINDOW for call in calls), calls


def _print_the_counts(calls: list[dict[str, Any]]) -> None:
    first_call = calls[0]
    estimate = first_call["prompt_chars"] // 4
    print(
        f"first call: our estimate {estimate} tokens, Ollama read {first_call['prompt_eval_count']}"
    )
    print(
        "per call (Ollama prompt tokens, reply tokens):",
        [(call["prompt_eval_count"], call["eval_count"]) for call in calls],
    )


def _assert_each_prompt_is_its_tickets(events: list[dict[str, Any]]) -> None:
    fires = [
        fire["payload"]
        for fire in frames_of_kind(events, "substrate.TriggerFired")
        if fire["payload"].get("factory") == "model"
    ]
    prompts = [e["payload"]["text"] for e in frames_of_kind(events, "PromptComposed")]
    assert max(len(json.dumps(fire.get("resolved_input"))) for fire in fires) < 400
    for fire, prompt in zip(fires, prompts, strict=True):
        ticket = fire["resolved_input"]["history_ref"]
        kept = [
            event
            for event in events
            if ticket["from_seq"] <= event["seq"] <= ticket["to_seq"]
            and event["kind"] in TURN_EVENT_KINDS
        ]
        _system, base, _ = compose_model_prompt(history=kept, seed=_SEED, fragments=[])
        assert prompt == base, (prompt[-200:], base[-200:])


@pytest.mark.timeout(900)
async def test_live_compaction_fires_and_model_still_answers(tmp_path: Path) -> None:
    require_models(_MODEL)
    root, workspace, driver = tmp_path / "record", tmp_path / "ws", _Observed()
    workspace.mkdir()

    await _talk_past_the_first_cut(root, workspace, driver)

    events = record_events(root)
    cuts = frames_of_kind(events, "TranscriptCompacted")
    _assert_each_cut_drops_the_oldest_turns(cuts)
    _assert_every_later_turn_is_answered(events, cuts[0]["seq"])
    _assert_every_prompt_fits(events, driver.observed)
    _print_the_counts(driver.observed)
    _assert_each_prompt_is_its_tickets(events)
```

With its imports, new, each line it has already left out:

```python
import json
from collections.abc import AsyncIterator

from support.record_frames import frames_of_kind, read_frames
from support.session_turns import record_events
```

4. **`test_delegate_standing_real_model.py`**. Below `_REVIEWER_SEED`, new:

```python
_PARENT_SYSTEM = (
    "You have access to the `delegate` tool. When the user asks "
    "you to route work to a named standing session, use delegate "
    "with the child_session_name kwarg set to that name."
)
_FIRST_REQUEST = (
    "Delegate to the standing session called 'reviewer'. "
    "Ask it: 'what is your name?'. Then quote exactly what "
    "the reviewer said."
)
_SECOND_REQUEST = (
    "Delegate to the same 'reviewer' standing session again. "
    "Ask it: 'remind me — what is your name, and what is 2 + 2?' "
    "Quote exactly what it said."
)
```

Above the test, new:

```python
def _message(text: str, turn: int, source: str) -> UserMessage:
    return UserMessage(text=text, turn_index=turn, assembled_prompt=text, slash_source=source)


async def _open_reviewer(registry: Sessions, factory: Callable[..., Topology], ws: str) -> Path:
    manifest = registry.catalog.create(
        session_id="s_reviewer",
        name="reviewer",
        driver=_REVIEWER_DRIVER,
        workspace=ws,
        workspace_shape="flat",
        bundle=None,
        seed=_REVIEWER_SEED,
    )
    record = Path(manifest.record_root)
    question = _message("what is your name?", 0, "chat")
    await Runtime(record, persistent=True).resume_with(
        factory(None), Initial(SESSION_INPUT, question)
    )
    replies = turn_replies(read_record(record))
    assert replies, "reviewer must reply on its first turn"
    assert "REVIEWER-42" in replies[-1][1], (
        f"reviewer's own first-turn answer must carry its identity; got {replies[-1][1]!r}"
    )
    return record


def _parent_topology(registry: Sessions, workspace: Path) -> Topology:
    delegate = make_delegate(**delegate_owners(registry), parent_session_id="s_parent")
    return SessionTopology(
        config=session_config(
            driver=OllamaResponder(
                _PARENT_DRIVER, max_tokens=200, temperature=0, system=_PARENT_SYSTEM
            ),
            driver_name=_PARENT_DRIVER,
            driver_context_tokens=8192,
            tools={"delegate": delegate},
            max_turns=8,
            turn_max_steps=4,
            session_id="s_parent",
            workspace_path=str(workspace),
            first_turn_user_message=_message(_FIRST_REQUEST, 0, "test"),
        )
    )


def _answers_of_the_reviewer(record: Path) -> list[dict[str, Any]]:
    outputs = [
        result["payload"].get("output")
        for result in frames_of_kind(read_frames(record), "ToolResult")
        if result["payload"].get("ok") is True
    ]
    return [
        output
        for output in outputs
        if isinstance(output, dict) and str(output.get("via", "")).startswith("standing_session:")
    ]


def _assert_it_came_from_the_reviewer(output: dict[str, Any], reviewer: Path) -> None:
    assert output["via"] == "standing_session:reviewer", output
    assert Path(output["child_root"]) == reviewer, output
    assert "REVIEWER-42" in output["answer"], (
        f"the delegate's result must carry the reviewer's answer; got {output['answer']!r}"
    )


def _messages_of(record: Path) -> list[dict[str, Any]]:
    return [event["payload"] for event in frames_of_kind(read_frames(record), "UserMessage")]
```

The test, whole. New:

```python
@pytest.mark.asyncio
@pytest.mark.timeout(180)
async def test_live_standing_reviewer_answers_and_parent_quotes(tmp_path: Path) -> None:
    require_models(_REVIEWER_DRIVER, _PARENT_DRIVER)
    (tmp_path / "sessions").mkdir()
    (tmp_path / "parent_workspace").mkdir()
    factory = _reviewer_factory(tmp_path)
    registry = make_registry(base=tmp_path / "sessions", session_topology_factory=factory)
    reviewer = await _open_reviewer(registry, factory, str(tmp_path / "reviewer_workspace"))
    parent, topology = (
        tmp_path / "parent_record",
        _parent_topology(registry, tmp_path / "parent_workspace"),
    )

    result = await Runtime(parent, persistent=True).run(topology)

    assert result.status == "paused", f"parent expected paused, got {result.status}"
    called = [c["payload"].get("tool") for c in frames_of_kind(read_frames(parent), "ToolCall")]
    assert "delegate" in called, f"parent did not call delegate; tools called: {called}"
    first_answers = _answers_of_the_reviewer(parent)
    assert first_answers, "no successful standing_session delegate result"
    _assert_it_came_from_the_reviewer(first_answers[0], reviewer)
    asked = _messages_of(reviewer)
    assert len(asked) >= 2, f"reviewer must have a second UserMessage; got {len(asked)}"
    assert asked[-1]["slash_source"] == "delegate", asked[-1]
    assert "name" in asked[-1]["text"].lower(), asked[-1]
    assert "REVIEWER-42" in last_reply(read_frames(parent))

    second = Initial(SESSION_INPUT, _message(_SECOND_REQUEST, 1, "test"))
    result = await Runtime(parent, persistent=True).resume_with(topology, second)

    assert result.status == "paused", f"parent turn 2 expected paused, got {result.status}"
    second_answers = _answers_of_the_reviewer(parent)[len(first_answers) :]
    assert second_answers, "parent turn 2 must add a standing-session delegate call"
    _assert_it_came_from_the_reviewer(second_answers[0], reviewer)
    assert "4" in second_answers[0]["answer"], second_answers[0]
    asked_by_the_end = _messages_of(reviewer)
    assert len(asked_by_the_end) > len(asked), "the reviewer's record must grow between turns"
    delegated = [m for m in asked_by_the_end if m.get("slash_source") == "delegate"]
    assert len(delegated) >= 2, f"expected 2 delegated messages or more; got {len(delegated)}"
    reply = last_reply(read_frames(parent))
    assert "REVIEWER-42" in reply and "4" in reply, reply
```

With its imports, new, each line it has already left out:

```python
from support.record_frames import frames_of_kind, read_frames
from support.session_turns import last_reply
from topologies.session.session_management.sessions import Sessions
```

5. The imports nothing reads any more, and the format:

```
git diff --name-only -z -- tests | xargs -0 uv run --project . ruff check --select F401 --fix --quiet
git diff --name-only -z -- tests | xargs -0 uv run --project . ruff format
```

### Content assertions

- No function of the four files has more than 50 lines:

```
uv run --project . python -c '
import ast
from pathlib import Path
folder = Path("tests/topologies/session")
names = ("test_session_topology_failure_modes.py", "build_and_review_runs/test_review.py", "child_session_delegation/test_delegate_standing_real_model.py", "prompt_assembly/test_session_compaction_real_model.py")
long = [
    (name, node.name, node.end_lineno - node.lineno + 1)
    for name in names
    for node in ast.walk(ast.parse((folder / name).read_text()))
    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
    and node.end_lineno - node.lineno >= 50
    and node.name not in {"test_return_on_model_error_then_resume", "test_end_on_turn_cap_finalises_with_turn_cap_reason", "test_trailing_fails_counter_resets_between_turns"}
]
assert long == [], long
'
```

- `uv run --project . ruff check --isolated --select F811,F821,F401 tests/topologies/session` returns 0
- `sh -c '! grep -n "OBSERVED" tests/topologies/session/prompt_assembly/test_session_compaction_real_model.py'`

### Command exit codes

- `uv run --project . ruff check tests` returns 0
- `uv run --project . ruff format --check tests` returns 0
- `uv run --project . mypy server.py backend topologies command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check` returns 0
- `uv run --project . python scripts/checks/check_names.py` returns 0
- `uv run --project . python -m pytest tests/topologies/session/test_session_topology_failure_modes.py tests/topologies/session/build_and_review_runs/test_review.py -q -p no:cacheprovider` returns 0
- `uv run --project . python -m pytest tests/topologies/session/child_session_delegation/test_delegate_standing_real_model.py tests/topologies/session/prompt_assembly/test_session_compaction_real_model.py --collect-only -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior of the app. The two tests with a live model are collected here and run at the close of the pass, with the commands of `RUNBOOK.md`.

## rules

- 14: a function calls named steps or does the detailed work, and not both.
- 18: no list at the top of a file gathers what one test observes; the driver that observes it keeps it.
- 21: setup, action, result.

## done criteria

Each of the four tests can be read without its details.

## notes

The two live tests stay one test each. Each is one conversation with a model, and its later assertions read what the earlier turns wrote.

Three tests of `test_session_topology_failure_modes.py` have 54 to 62 lines. They are three calls with their messages written out and the assertions on each, at one level of detail, and stay as they are.

The messages of a failed assertion are shorter in places, where pytest prints the values by itself. `num_predict` and `done_reason` were gathered from each call and read by nothing.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One kind of change, a long test in named steps: one concept.
