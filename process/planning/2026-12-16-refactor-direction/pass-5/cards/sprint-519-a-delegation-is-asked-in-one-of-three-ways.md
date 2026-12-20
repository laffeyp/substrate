---
id: 519
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 519 — a delegation is asked in one of three ways

*Committed in substrate-ui.*

## scope

In `child_session_delegation/delegate_tool.py` `make_delegate` builds a `Delegation` and the `Tool` that runs it. The three ways a task is handed on, to a new child, to several at once and to a standing session, are a method each. A `ChildBudget` keeps the count of the children started and refuses a call past a cap. The schema has a function. Every refusal, answer, cap, timeout and cancel stays.

## prerequisites

- 515 (leaves the module as this card finds it)
- 516 (the face, which imports `make_delegate` and `prefix_context_slice`)
- 518 (changes `scripts/complexity_baseline.json` and `scripts/baselines/names.json`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `topologies/session/child_session_delegation/delegate_tool.py`, `child_session.py`, as card 515 leaves them
- `topologies/session/turn_execution/dispatcher.py`, `turn_sync`, as card 447 leaves it
- `topologies/session/session_records/run_lineage/parent_links.py`
- `topologies/session/session_tools/assembly.py`, the one call
- `tests/orchestration/delegation/`, all but the live test
- `tests/orchestration/support/registry_build.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The order of the checks: `baseline`, the timeout, the depth, the standing session, the caller, the children, the caps, the slice of the record. A standing session needs no registered caller and takes nothing from a cap.
- The hook that interrupts a session is registered before its turn begins.
- The caps are counted before any child starts, and a child that fails stays counted.
- What each child of several is asked is read in that child's own thread, so a bad field of one fails the call after the others have run, as today.
- `make_delegate`, `DelegateArgs`, `prefix_context_slice`, `CONTEXT_SLICE_CAP_BYTES` and `SESSION_ENDED_MID_DELEGATE` keep their names and their parameters. The module calls `session_child` by the name it imports, with the arguments it has today.
- The description and the schema of the tool are the same, byte for byte.

## artifact contract

### Files created

- `tests/orchestration/delegation/test_delegate_failures.py`

### Files modified

- `topologies/session/child_session_delegation/delegate_tool.py`
- `scripts/complexity_baseline.json`, one entry goes
- `scripts/baselines/names.json`, one number
- `WORKING_AGREEMENT.md`, one row

### Edits

1. **`topologies/session/child_session_delegation/delegate_tool.py`**, its imports. Old:

```python
from collections.abc import Mapping
```

New:

```python
from collections.abc import Callable, Mapping
```

From `def _record_root_text` to the end of the file. New:

```python
class ChildBudget:
    def __init__(
        self,
        catalog: SessionCatalog,
        parent_session_id: str,
        *,
        max_depth: int,
        max_children: int,
        max_total_children: int,
    ) -> None:
        self._catalog = catalog
        self._parent_session_id = parent_session_id
        self._max_depth = max_depth
        self._max_children = max_children
        self._max_total_children = max_total_children
        self._started = 0

    def refuse_past_the_depth(self) -> None:
        sessions = self._catalog.list_all()
        if len(parent_links.ancestors(sessions, self._parent_session_id)) >= self._max_depth:
            raise ValueError(
                f"delegate: max delegation depth ({self._max_depth}) reached — solve it directly"
            )

    def take(self, children: int) -> None:
        if self._started + children > self._max_children:
            raise ValueError(
                f"delegate: {children} more children would exceed "
                f"max_children={self._max_children} (already started {self._started})"
            )
        in_tree = parent_links.tree_size(self._catalog.list_all(), self._parent_session_id)
        if in_tree + children > self._max_total_children:
            raise ValueError(
                f"delegate: tree budget exhausted (max_total_children={self._max_total_children}; "
                f"{in_tree} sessions in this tree)"
            )
        self._started += children


class StandingTurn:
    def __init__(self, task: str) -> None:
        self._task = task
        self.tail_seq = -1

    def message(self, _manifest: SessionManifest, record_path: Path) -> UserMessage:
        turns = 0
        tail_seq = -1
        for event in read_record(record_path) if record_path.exists() else ():
            tail_seq = max(tail_seq, int(event.get("seq", -1)))
            turns += event.get("kind") == UserMessage.__name__
        self.tail_seq = tail_seq
        return UserMessage(
            text=self._task,
            turn_index=turns,
            assembled_prompt="",
            slash_source=DELEGATE_SLASH_SOURCE,
        )


def _children_by_name(sent: object) -> dict[str, Mapping[str, Any]]:
    if not isinstance(sent, (list, tuple)) or not sent:
        raise ValueError("delegate: children must be a non-empty list of session specs")
    children: dict[str, Mapping[str, Any]] = {}
    for index, child in enumerate(sent):
        if not isinstance(child, Mapping):
            raise ValueError(f"delegate: children[{index}] must be a dict of session spec fields")
        name = str(child.get("name") or f"c{index}")
        if name in children:
            raise ValueError(
                f"delegate: children carry duplicate name {name!r}; names must be unique"
            )
        children[name] = child
    return children


def _record_root_text(child: ChildOutcome) -> str:
    return str(child.run_record.record_root) if child.run_record is not None else ""


def _answers_of_several(outcomes: dict[str, ChildOutcome]) -> dict[str, Any]:
    answers = {name: child.answer for name, child in outcomes.items() if child.error is None}
    failed = {
        name: {"error": child.error, "failure_class": classify_failure(child.error)}
        for name, child in outcomes.items()
        if child.error is not None
    }
    return {
        "ok": bool(answers),
        "answers": answers,
        "session_ids": {name: child.session_id for name, child in outcomes.items()},
        "child_roots": {name: _record_root_text(child) for name, child in outcomes.items()},
        "via": f"fanout:{len(outcomes)}",
        **({"failed": failed} if failed else {}),
    }


class Delegation:
    def __init__(
        self,
        *,
        catalog: SessionCatalog,
        names: NameIndex,
        dispatcher: TurnDispatcher,
        interrupter: Interrupter,
        parent_session_id: str,
        parent_record_root: Path | None,
        budget: ChildBudget,
        timeout_seconds: float | None,
    ) -> None:
        self._catalog = catalog
        self._names = names
        self._dispatcher = dispatcher
        self._interrupter = interrupter
        self._parent_session_id = parent_session_id
        self._parent_record_root = parent_record_root
        self._budget = budget
        self._timeout_seconds = timeout_seconds

    def run(self, asked: DelegateArgs, tool_context: ToolContext | None = None) -> dict[str, Any]:
        if asked.baseline is not msgspec.UNSET:
            raise ValueError(
                "delegate: `baseline` is not taken; a child session records its own environment"
            )
        timeout = self._timeout_seconds
        if asked.timeout_seconds is not None:
            timeout = float(asked.timeout_seconds)
        self._budget.refuse_past_the_depth()
        register_cancel = register_nothing if tool_context is None else tool_context.on_cancel
        if asked.child_session_name is not None:
            return self._ask_a_standing_session(asked, timeout, register_cancel)
        parent = self._parent()
        if asked.children is not None:
            return self._ask_several(parent, asked.children, timeout, register_cancel)
        return self._ask_one(parent, asked, timeout, register_cancel)

    def _parent(self) -> SessionManifest:
        parent = self._catalog.get(self._parent_session_id)
        if parent is None:
            raise ValueError(
                f"delegate: the calling session {self._parent_session_id!r} is not registered"
            )
        return parent

    def _child(
        self,
        parent: SessionManifest,
        child: Mapping[str, Any],
        timeout: float | None,
        register_cancel: Callable[[Callable[[], None]], None],
    ) -> ChildOutcome:
        tools = child.get("tools")
        return session_child(
            self._catalog,
            self._dispatcher,
            self._interrupter,
            parent,
            task=str(child.get("task", "")),
            driver=str(child.get("driver") or parent.driver),
            workspace=str(child.get("workspace") or parent.workspace),
            workspace_shape=str(child.get("workspace_shape") or "flat"),
            bundle=str(child["bundle"]) if child.get("bundle") else parent.bundle,
            tools=tuple(str(tool) for tool in tools) if tools else parent.tools,
            name=str(child["session_name"]) if child.get("session_name") else None,
            timeout_seconds=timeout,
            register_cancel=register_cancel,
        )

    def _ask_one(
        self,
        parent: SessionManifest,
        asked: DelegateArgs,
        timeout: float | None,
        register_cancel: Callable[[Callable[[], None]], None],
    ) -> dict[str, Any]:
        self._budget.take(1)
        task = str(asked.task)
        if isinstance(asked.context, dict) and self._parent_record_root is not None:
            task = prefix_context_slice(Path(self._parent_record_root), task, asked.context)
        child = self._child(parent, {"task": task, "driver": asked.model}, timeout, register_cancel)
        if child.error is not None:
            raise ValueError(f"delegate: the child session {child.session_id}: {child.error}")
        answer: dict[str, Any] = {
            "answer": child.answer,
            "session_id": child.session_id,
            "child_root": _record_root_text(child),
        }
        if asked.model:
            answer["via"] = f"different_driver:{asked.model}"
        elif asked.context is not None:
            answer["via"] = "context_slice"
        return answer

    def _ask_several(
        self,
        parent: SessionManifest,
        sent: object,
        timeout: float | None,
        register_cancel: Callable[[Callable[[], None]], None],
    ) -> dict[str, Any]:
        children = _children_by_name(sent)
        self._budget.take(len(children))

        def ask(child: Mapping[str, Any]) -> ChildOutcome:
            return self._child(parent, child, timeout, register_cancel)

        with ThreadPoolExecutor(max_workers=len(children)) as pool:
            outcomes = dict(zip(children, pool.map(ask, children.values()), strict=True))
        return _answers_of_several(outcomes)

    def _ask_a_standing_session(
        self,
        asked: DelegateArgs,
        timeout: float | None,
        register_cancel: Callable[[Callable[[], None]], None],
    ) -> dict[str, Any]:
        name = str(asked.child_session_name)
        session_id = self._names.by_name(name)
        if session_id is None:
            raise ValueError(f"delegate: unknown session name: {name!r}")
        turn = StandingTurn(str(asked.task))
        register_cancel(interrupt_hook(self._interrupter, session_id))
        try:
            _manifest, record_root = self._dispatcher.turn_sync(
                session_id, timeout_seconds=timeout, resume_event_builder=turn.message
            )
        except SessionEndedMidTurnError as error:
            raise ValueError(
                f"delegate: {SESSION_ENDED_MID_DELEGATE} ({name!r}): {error}"
            ) from error
        replies = turn_replies(read_record(Path(record_root), resolve_blobs=True))
        answer = next((text for seq, text in replies if seq > turn.tail_seq), None)
        if answer is None:
            raise ValueError(
                f"delegate: standing session {name!r} produced no FinalAnswer for this turn "
                f"(tail seq at turn start: {turn.tail_seq})"
            )
        return {
            "answer": answer,
            "session_id": session_id,
            "child_root": str(record_root),
            "via": f"standing_session:{name}",
        }


def _described(kind: str, description: str) -> dict[str, Any]:
    return {"type": kind, "description": description}


def _child_schema() -> dict[str, Any]:
    return {
        "type": "object",
        "properties": {
            "task": _described("string", "the child's task"),
            "driver": _described("string", "optional model for this child; default: yours"),
            "workspace": _described("string", "optional workspace path; default: yours"),
            "workspace_shape": _described("string", "flat | worktree; default flat"),
            "bundle": _described("string", "optional guidance bundle; default: yours"),
            "tools": {
                "type": "array",
                "items": {"type": "string"},
                "description": "optional tools allow-list; default: yours",
            },
            "name": _described(
                "string",
                "optional stable name for this child; defaults to c0, c1, ... by index",
            ),
        },
        "required": ["task"],
    }


def _delegate_schema() -> dict[str, Any]:
    return {
        "type": "object",
        "properties": {
            "task": _described("string", "the self-contained subtask for the child"),
            "model": _described("string", "optional model for the child; default: yours"),
            "child_session_name": _described(
                "string",
                "optional standing-session name — routes the task to an existing named "
                "session instead of a new child",
            ),
            "context": {
                **_described(
                    "object",
                    "optional slice of your record to hand the child before its task; "
                    "shape: {parent_seq_range: [int, int], kinds: [str, ...]}",
                ),
                "properties": {
                    "parent_seq_range": {"type": "array", "items": {"type": "integer"}},
                    "kinds": {"type": "array", "items": {"type": "string"}},
                },
            },
            "timeout_seconds": _described(
                "number", "optional per-call wall-clock cap (seconds); default none"
            ),
            "children": {
                **_described(
                    "array",
                    "optional fan-out: each entry runs as its own session at once; the result "
                    "holds the answers by name, and the failures apart. When set, the "
                    "single-child fields above are ignored.",
                ),
                "items": _child_schema(),
            },
        },
        "required": ["task"],
        "x-args-passthrough": True,
    }


def make_delegate(
    *,
    catalog: SessionCatalog,
    names: NameIndex,
    dispatcher: TurnDispatcher,
    interrupter: Interrupter,
    parent_session_id: str,
    parent_record_root: Path | None = None,
    max_depth: int = 5,
    max_children: int = 16,
    max_total_children: int = 64,
    timeout_seconds: float | None = None,
) -> Tool:
    delegation = Delegation(
        catalog=catalog,
        names=names,
        dispatcher=dispatcher,
        interrupter=interrupter,
        parent_session_id=parent_session_id,
        parent_record_root=parent_record_root,
        budget=ChildBudget(
            catalog,
            parent_session_id,
            max_depth=max_depth,
            max_children=max_children,
            max_total_children=max_total_children,
        ),
        timeout_seconds=timeout_seconds,
    )
    return Tool(
        TOOL_NAME_DELEGATE,
        "delegate(task, [model], [child_session_name], [context], [timeout_seconds], [children]) -> "
        "{answer, session_id, child_root}: hand a self-contained subtask to a child session on "
        "your model; it works in its own pane and its answer folds back. model picks another "
        "model; child_session_name routes to a standing session; context hands the child a slice "
        "of your record; children fans out to several sessions at once. Delegate work you want "
        "answered or talked through; for a change you want on its own branch, use build",
        False,
        delegation.run,
        _delegate_schema(),
        args_type=DelegateArgs,
    )


__all__ = [
    "CONTEXT_SLICE_CAP_BYTES",
    "SESSION_ENDED_MID_DELEGATE",
    "DelegateArgs",
    "make_delegate",
    "prefix_context_slice",
]
```

2. **`tests/orchestration/delegation/test_delegate_failures.py`**. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""What `delegate` tells its caller when a turn runs out of time, gives no answer or finds its
session gone, whose time limit holds, and what stops a call before any child starts."""

from __future__ import annotations

import asyncio
import threading
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

import pytest

from substrate import read_record
from substrate_language_models.model_call import ModelRequest, ModelResponse, ModelUsage
from substrate_testing.tool_arguments import cancel_ctx, run_decoded
from support.registry_build import build_registry, delegate_owners, run_turn
from topologies.session.child_session_delegation.delegate_tool import make_delegate
from topologies.session.events import UserMessage
from topologies.session.session_management.session_catalog.manifest import SessionManifest
from topologies.session.session_management.sessions import Sessions
from topologies.session.turn_execution.exceptions import SessionEndedMidTurnError


class _Model:
    def __init__(self, on_asked: Callable[[], None] = lambda: None) -> None:
        self._on_asked = on_asked

    async def respond(self, request: ModelRequest) -> ModelResponse:
        self._on_asked()
        task = request.prompt.rpartition("USER: ")[2]
        if task.startswith("wait"):
            await asyncio.Event().wait()
        if task.startswith("fail"):
            raise RuntimeError("the model is gone")
        return ModelResponse(text="done", usage=ModelUsage("scripted", 1, 1, 0))


def _open(
    sessions: Sessions, tmp_path: Path, session_id: str, name: str | None = None
) -> SessionManifest:
    return sessions.catalog.create(
        session_id=session_id,
        name=name,
        driver="scripted",
        workspace=str(tmp_path / "workspace"),
        workspace_shape="flat",
        bundle=None,
        seed="",
        make_repository=False,
    )


def _delegate(sessions: Sessions, asked: dict[str, Any], **settings: float) -> dict[str, Any]:
    tool = make_delegate(**delegate_owners(sessions), parent_session_id="s_parent", **settings)
    told: dict[str, Any] = run_decoded(tool, [asked])
    return told


def test_a_caller_that_is_not_registered_is_refused(tmp_path: Path) -> None:
    sessions = build_registry(tmp_path, _Model())

    with pytest.raises(ValueError, match="the calling session 's_parent' is not registered"):
        _delegate(sessions, {"task": "answer"})


@pytest.mark.parametrize(
    ("of_the_call", "of_the_tool"),
    [({"timeout_seconds": 0.5}, {}), ({}, {"timeout_seconds": 0.5})],
)
def test_a_child_past_its_time_is_the_tools_failure(
    tmp_path: Path, of_the_call: dict[str, float], of_the_tool: dict[str, float]
) -> None:
    sessions = build_registry(tmp_path, _Model())
    _open(sessions, tmp_path, "s_parent")

    with pytest.raises(
        ValueError, match=r"^delegate: the child session s_\w+: turn_failed: .* exceeded 0\.5s"
    ):
        _delegate(sessions, {"task": "wait", **of_the_call}, **of_the_tool)


def test_the_calls_own_time_limit_comes_before_the_tools(tmp_path: Path) -> None:
    sessions = build_registry(tmp_path, _Model())
    _open(sessions, tmp_path, "s_parent")

    with pytest.raises(ValueError, match=r"exceeded 0\.5s"):
        _delegate(sessions, {"task": "wait", "timeout_seconds": 0.5}, timeout_seconds=20.0)


def test_one_child_of_several_that_fails_is_told_apart(tmp_path: Path) -> None:
    sessions = build_registry(tmp_path, _Model())
    _open(sessions, tmp_path, "s_parent")

    told = _delegate(
        sessions, {"children": [{"task": "answer"}, {"task": "fail", "name": "second"}]}
    )

    assert told["ok"] is True
    assert told["answers"] == {"c0": "done"}
    assert told["failed"] == {"second": {"error": "no_final_answer", "failure_class": "no_answer"}}
    assert list(told["session_ids"]) == list(told["child_roots"]) == ["c0", "second"]
    assert told["via"] == "fanout:2"


def test_several_children_past_the_cap_start_none(tmp_path: Path) -> None:
    sessions = build_registry(tmp_path, _Model())
    parent = _open(sessions, tmp_path, "s_parent")

    with pytest.raises(
        ValueError,
        match=r"^delegate: 2 more children would exceed max_children=1 \(already started 0\)$",
    ):
        _delegate(sessions, {"children": [{"task": "one"}, {"task": "two"}]}, max_children=1)

    assert [manifest.session_id for manifest in sessions.catalog.list_all()] == [parent.session_id]


def test_a_standing_session_that_goes_while_its_turn_waits_is_named_in_the_refusal(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    sessions = build_registry(tmp_path, _Model())
    _open(sessions, tmp_path, "s_reviewer", "reviewer")
    was_found = threading.Event()
    get = sessions.catalog.get

    def get_and_tell(session_id: str) -> SessionManifest | None:
        manifest = get(session_id)
        was_found.set()
        return manifest

    monkeypatch.setattr(sessions.catalog, "get", get_and_tell)
    with ThreadPoolExecutor() as pool:
        with sessions.turn_queue.lock_for("s_reviewer"):
            told = pool.submit(
                _delegate, sessions, {"task": "answer", "child_session_name": "reviewer"}
            )
            assert was_found.wait(10)
            sessions.catalog.remove("s_reviewer")
        refusal = told.exception(timeout=10)

    assert isinstance(refusal, ValueError)
    assert str(refusal) == (
        "delegate: session_ended_mid_delegate ('reviewer'): "
        "session 's_reviewer' vanished before the turn started"
    )
    assert isinstance(refusal.__cause__, SessionEndedMidTurnError)


def test_a_standing_session_whose_model_fails_gives_no_answer(tmp_path: Path) -> None:
    hooks: list[Callable[[], None]] = []
    hooks_when_asked: list[int] = []
    model = _Model(lambda: hooks_when_asked.append(len(hooks)))
    sessions = build_registry(tmp_path, model)
    reviewer = _open(sessions, tmp_path, "s_reviewer", "reviewer")
    run_turn(sessions, "s_reviewer", "answer")
    last_seq = max(event["seq"] for event in read_record(reviewer.record_root))
    tool = make_delegate(**delegate_owners(sessions), parent_session_id="s_parent")

    with pytest.raises(
        ValueError,
        match=r"^delegate: standing session 'reviewer' produced no FinalAnswer for this turn "
        rf"\(tail seq at turn start: {last_seq}\)$",
    ):
        run_decoded(tool, [{"task": "fail", "child_session_name": "reviewer"}], cancel_ctx(hooks))

    assert hooks_when_asked == [0, 1]
    messages = [
        (event["payload"]["text"], event["payload"]["turn_index"])
        for event in read_record(reviewer.record_root)
        if event["kind"] == UserMessage.__name__
    ]
    assert messages == [("answer", 0), ("fail", 1)]
```

3. **`scripts/complexity_baseline.json`**, the entry goes:

```json
    {
      "path": "topologies/session/child_session_delegation/delegate_tool.py",
      "function": "make_delegate",
      "complexity": 31
    },
```

4. **`scripts/baselines/names.json`**. The one abbreviation left is in `DelegateArgs`, which two tests import. Old:

```json
  "substrate-ui/topologies/session/child_session_delegation/delegate_tool.py": 5,
```

New:

```json
  "substrate-ui/topologies/session/child_session_delegation/delegate_tool.py": 1,
```

5. **`WORKING_AGREEMENT.md`**, the row of the tool, the end of its last cell. Old:

```
reads the tree through `topologies/session/session_records/run_lineage/parent_links.py`; writes the per-tool spawn count. |
```

New:

```
reads the tree through `topologies/session/session_records/run_lineage/parent_links.py`. `Delegation` asks one child, several, or a standing session; `ChildBudget` keeps the caps and writes the count of the children one tool started. |
```

### Content assertions

- The new test passes on the module as card 518 left it. This runs after edit 2 and before edit 1: `uv run --project . python -m pytest tests/orchestration/delegation/test_delegate_failures.py -q -p no:cacheprovider` returns 0
- `sh -c '! grep -nE "spawned|_fanout|_to_standing" topologies/session/child_session_delegation/delegate_tool.py'`
- `sh -c '! grep -n "delegate_tool" scripts/complexity_baseline.json'`
- The model is told of the tool in the same bytes. This runs before the commit:

```
before=$(mktemp -d)
git archive HEAD topologies | tar -x -C "$before"
cat > "$before/told.py" <<'PY'
import json
import sys
from pathlib import Path

from topologies.session.child_session_delegation import delegate_tool

assert Path(delegate_tool.__file__).resolve().is_relative_to(Path(sys.argv[1]).resolve())
tool = delegate_tool.make_delegate(
    catalog=None, names=None, dispatcher=None, interrupter=None, parent_session_id="s"
)
print(json.dumps([tool.name, tool.describe, tool.deterministic, tool.schema]))
PY
PYTHONPATH="$before" uv run --project . python "$before/told.py" "$before" > "$before/old.txt"
PYTHONPATH="$PWD" uv run --project . python -P "$before/told.py" "$PWD" > "$before/new.txt"
test -s "$before/old.txt" && cmp "$before/old.txt" "$before/new.txt"
```

### Command exit codes

- `uv run --project . ruff check topologies/session/child_session_delegation tests/orchestration/delegation` returns 0
- `uv run --project . ruff format --check topologies/session/child_session_delegation tests/orchestration/delegation` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select N999,D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,ANN401,N801,N802,N806,E722,BLE001,S110,B904 topologies/session/child_session_delegation/delegate_tool.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check topologies/session/child_session_delegation/delegate_tool.py tests/orchestration/delegation/test_delegate_failures.py` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/check_complexity.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python scripts/check_file_size.py` returns 0
- `uv run --project . python -m pytest tests/orchestration/delegation tests/orchestration/session_runs/test_tools_say_what_comes_next.py tests/orchestration/tools tests/orchestration/test_modules_import_alone.py -k "not real_model" -q -p no:cacheprovider` returns 0

## observation contract

Each branch that moves has the test that pins it:

| Branch | Test |
| --- | --- |
| `baseline`; a timeout that is no number; children that are no list, hold no dict, or share a name | `test_wrong_shape_inputs_pinned` |
| the depth; the cap of one tool; the cap of a tree | `test_depth_counts_the_callers_ancestors`, `test_the_caps_refuse_the_extra_child` |
| several children past a cap start none | new |
| a caller that is not registered | new |
| one child: its model, workspace, guidance, tools, `via` | `test_delegate_child_session.py`, `test_wrong_shape_inputs_pinned` |
| the slice of the caller's record | `test_context_from_the_callers_record_reaches_the_child`, `test_delegate_context_slice.py` |
| a child that runs out of time or fails | new |
| whose time limit holds | new |
| several children, their models and answers | `test_fan_out_children_run_on_the_callers_model` |
| one of several fails | new |
| an unknown standing session | `test_unknown_session_name_raises_typed_failure` |
| a standing session: its turn, its number, its answer; two callers at once | `test_delegate_via_standing_session.py`, `test_delegate_to_named_session.py` |
| a standing session that goes before its turn | new |
| a standing session with no new answer | new |
| a cancel of one child, of several, of a standing session | the three tests of `test_delegate_child_session.py` that name it |
| the hook stands before the turn begins | new, for a standing session; `session_child` does it for a child and does not change |

## rules

- 12: one child is asked as each of several is, by `_child`. A call that names no workspace, shape, guidance or tools takes the caller's in both.
- 14: `make_delegate` was 290 lines with six functions in it. It builds the parts.
- 15: the count of the children stands with the caps it is held to, where it was a dict of one number; `StandingTurn` keeps the seq its message was written after.
- 19: the error of a session that went is the cause of the refusal, as today.
- 20: the pool is closed by its `with`, which waits for every child.
- 21: the new tests run sessions of the app through `build_registry` and replace the model alone. One of them also watches `catalog.get`, as `test_dispatcher.py` does, to know that the turn waits.

## done criteria

`make_delegate` decides nothing, and neither module of the folder has an entry in the complexity baseline.

## notes

`dict(zip(children, pool.map(...)))` raises the first error in the order of the children, and after all have ended, as `dict(pool.map(...))` did.

`_delegate_schema` is a function so that each tool has a schema of its own, as today.

`prefix_context_slice` stays, and card 576 gives the slice it unpacks names for its parts.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One module and its test, one concept.
