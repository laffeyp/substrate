---
id: 466
status: pending
phase: 5
pass_kind: finish
---

# Sprint 466 — each action of the `run` tool is a function

*Committed in substrate-ui.*

## scope

`stop`, `events` and `replay` are three functions in `build_and_review_runs/run_tool.py`, found by name in a table. They stood in one chain of `if`.

## prerequisites

- 408 (changes the imports of `run_tool.py`)
- 465 (leaves the `RunTable` the actions ask)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `topologies/session/build_and_review_runs/run_tool.py`, as card 408 leaves it
- `topologies/session/build_and_review_runs/run_table.py`, as card 465 leaves it
- `tests/orchestration/session_runs/test_run_build_review_arguments.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The schema, the description, every answer and every refusal of the tool stay, word for word.
- `RUN_ACTIONS`, `RunArgs`, `make_run_tool` and `started_next` keep their names. The fields of `RunArgs` stay `Any`: the tool passes its arguments through, and a test holds that.

## artifact contract

### Files created

- none

### Files modified

- `topologies/session/build_and_review_runs/run_tool.py`

### Edits

**`topologies/session/build_and_review_runs/run_tool.py`**, its imports. Old:

```python
from __future__ import annotations

from typing import Any

from msgspec import Struct
```

New:

```python
from __future__ import annotations

from collections.abc import Callable
from typing import Any

from msgspec import Struct
```

The actions and the schema. Old:

```python
RUN_ACTIONS = ("stop", "events", "replay")
_RUN_TOOL_SCHEMA: dict[str, Any] = {
```

New:

```python

class RunArgs(Struct, frozen=True):
    run_id: Any = ""
    action: Any = ""
    from_seq: Any = 0
    limit: Any = 50


def _stop(table: RunTable, parent: ParentLink, asked: RunArgs) -> dict[str, Any]:
    run_id = str(asked.run_id)
    table.stop(parent, run_id)
    return {"run_id": run_id, "action": "stop", "ok": True}


def _events(table: RunTable, parent: ParentLink, asked: RunArgs) -> dict[str, Any]:
    run_id, limit = str(asked.run_id), int(asked.limit)
    rows = table.events(parent, run_id, int(asked.from_seq), limit)
    if len(rows) != limit:
        return {"events": rows}
    following = int(rows[-1]["seq"]) + 1
    return {
        "events": rows,
        "next": f"more follow: run(run_id={run_id!r}, action='events', from_seq={following})",
    }


def _replay(table: RunTable, parent: ParentLink, asked: RunArgs) -> dict[str, Any]:
    return table.replay(parent, str(asked.run_id))


_ACTIONS: dict[str, Callable[[RunTable, ParentLink, RunArgs], dict[str, Any]]] = {
    "stop": _stop,
    "events": _events,
    "replay": _replay,
}
RUN_ACTIONS = tuple(_ACTIONS)
_RUN_TOOL_SCHEMA: dict[str, Any] = {
```

Below the schema the class goes, for it stands above:

```python
class RunArgs(Struct, frozen=True):
    run_id: Any = ""
    action: Any = ""
    from_seq: Any = 0
    limit: Any = 50


```

The body of the tool. Old:

```python
def make_run_tool(parent: ParentLink, runs: RunTable | None = None) -> Tool:
    table = runs if runs is not None else RunTable()

    def _run(args: RunArgs, ctx: ToolContext | None = None) -> dict[str, Any]:
        run_id, action = str(args.run_id), str(args.action)
        if action not in RUN_ACTIONS:
            raise ValueError(f"run: action must be one of {list(RUN_ACTIONS)}; got {action!r}")
        try:
            if action == "events":
                limit = int(args.limit)
                rows = table.events(parent, run_id, int(args.from_seq), limit)
                out: dict[str, Any] = {"events": rows}
                if len(rows) == limit:
                    out["next"] = (
                        f"more follow: run(run_id={run_id!r}, action='events', "
                        f"from_seq={int(rows[-1]['seq']) + 1})"
                    )
                return out
            if action == "replay":
                return table.replay(parent, run_id)
            table.stop(parent, run_id)
        except KeyError as exc:
            ids = [r["run_id"] for r in table.listing(parent)]
            held = f"this session's runs: {', '.join(ids)}" if ids else "this session has no runs"
            raise ValueError(f"run: no run {run_id!r}; {held}") from exc
        return {"run_id": run_id, "action": action, "ok": True}
```

New:

```python
def _runs_held(table: RunTable, parent: ParentLink) -> str:
    ids = [row["run_id"] for row in table.listing(parent)]
    return f"this session's runs: {', '.join(ids)}" if ids else "this session has no runs"


def make_run_tool(parent: ParentLink, runs: RunTable | None = None) -> Tool:
    table = runs if runs is not None else RunTable()

    def _run(args: RunArgs, ctx: ToolContext | None = None) -> dict[str, Any]:
        act = _ACTIONS.get(str(args.action))
        if act is None:
            raise ValueError(
                f"run: action must be one of {list(RUN_ACTIONS)}; got {str(args.action)!r}"
            )
        try:
            return act(table, parent, args)
        except KeyError as exc:
            raise ValueError(
                f"run: no run {str(args.run_id)!r}; {_runs_held(table, parent)}"
            ) from exc
```

### Content assertions

- `sh -c '! grep -n "if action ==" topologies/session/build_and_review_runs/run_tool.py'`
- `uv run --project . python -c 'from topologies.session.build_and_review_runs.run_tool import RUN_ACTIONS; assert RUN_ACTIONS == ("stop", "events", "replay")'`

### Command exit codes

- `uv run --project . ruff check topologies/session/build_and_review_runs` returns 0
- `uv run --project . ruff format --check topologies/session/build_and_review_runs` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select ANN401,FBT001,SLF001,D100,D400 topologies/session/build_and_review_runs/run_tool.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check topologies/session/build_and_review_runs/run_tool.py` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python -m pytest tests/orchestration/session_runs tests/orchestration/test_modules_import_alone.py -q -p no:cacheprovider` returns 0

## observation contract

`test_run_build_review_arguments.py` gives the tool each case of its committed table, the refused ones among them, and compares the answer, the words of the refusal and the calls that reach the run table. `test_callers_hold.py` uses the tool on a real run.

## rules

- 13: interchangeable actions chosen by name are a table of functions.
- 14: each action is one function; the tool finds it and says which run is missing.
- 16: the names of the actions come from the table, so the schema offers what the tool can do.

## done criteria

A new action is one function and one line of the table.

## notes

`_events` reads `limit` before `from_seq`, as the tool did, so of two bad numbers the same one is named.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One file, one concept.
