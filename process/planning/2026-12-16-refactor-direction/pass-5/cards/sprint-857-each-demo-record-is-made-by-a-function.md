---
id: 857
status: pending
phase: 5
pass_kind: functional
---

# Sprint 857 — each demo record is made by a function

*Committed in substrate-ui.*

## scope

`gen_demo_records.py` writes its eleven records in named steps, where one function wrote them all. A topology runs itself, and the file no longer names `Runtime`. The `delegate` tool of the demo, which failed at each call, works.

## prerequisites

- 413, 419, 852 (leave the file as this card finds it)

## context_files

- `../standards/python-form.md`, rules 8 and 11 to 21
- `../sdd-kit-3/AGENTS.md`
- `scripts/generate/gen_demo_records.py`
- `scripts/generate/demo_topologies.py`, which gives two of the topologies
- `tests/conftest.py`, which awaits `main`
- `tests/test_server.py`, the tests that read `demo_*`

## signal contract

### Emits

- none; no tag of the trace changes

### Consumes

- the files under `context_files`

### Invariants

- The eleven records keep their names, their events and their outcome, but for the two tool results of `demo_delegate`, which were errors and are now answers.
- `main(runs)`, which `tests/conftest.py` awaits, stays, and so do the command, its one argument and every line it prints.
- `RunStarted.baseline` of `demo_solo_chat` stays: `tests/test_server.py` reads it there, as the Structure page does for a record made before this pass.
- `demo_topologies.py` does not change here. Card 865 rewrites it.

## artifact contract

### Files created

- none

### Files modified

- `scripts/generate/gen_demo_records.py`
- `scripts/checks/complexity_baseline.json` and `baselines/names.json`, the entry of the file in each

### Edits

1. What the old script writes, kept for the last assertion. Both runs use one folder, because a record holds its path:

```
demo="$TMPDIR/demo"; rm -rf "$demo" "$demo.before"
uv run --project . python scripts/generate/gen_demo_records.py "$demo" > "$TMPDIR/demo.before.out"
mv "$demo" "$demo.before"
```

2. **`scripts/generate/gen_demo_records.py`**, the whole file. New:

```python
#!/usr/bin/env python3
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Write the `demo_*` run records: real runs whose ends a clean record never shows.

  demo_failed     a View raises, and the run fails
  demo_paused     the run waits for an event from outside
  demo_broken     a Producer fails inside a run that finalises, so its verdict reads NOT CLEAN
  demo_diff_a, b  two runs that part at their third number
  demo_solo_chat  one Producer, one answer
  demo_resumable  a run that an approval would resume
  demo_torn       demo_solo_chat without its end
  demo_delegate   a tool loop that hands work to two child runs, which have records of their own

They go to the folder named on the command line. No folder is the default, because a record of the
same name there is deleted first, and the user's own runs folder is the server's live store. The
tests write them into a state root of their own (tests/conftest.py). To look at them in the app,
point it at a scratch home:

    SUBSTRATE_HOME=/tmp/demo-home uv run python scripts/generate/gen_demo_records.py
    /tmp/demo-home/runs
"""

from __future__ import annotations

import asyncio
import shutil
import sys
from collections.abc import AsyncIterator, Mapping, Sequence
from pathlib import Path
from typing import Any

from msgspec import Struct
from substrate import (
    Event,
    Initial,
    Predicate,
    Producer,
    RunResult,
    Topology,
    View,
    ViewName,
    pause_await_input,
    quiescence,
    threshold_count,
)
from substrate_tools.background_tasks import TaskTable
from substrate_tools.suite import file_and_shell_suite
from substrate_tools.tool import Tool, ToolContext

from demo_topologies import resumable_topology, scripted_calls_topology

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from topologies.session.session_vocabulary.kinds import SUBSTRATE_LAUNCH_VARS  # noqa: E402


class Ping(Struct, frozen=True):
    n: int


class Num(Struct, frozen=True):
    n: int


class Message(Struct, frozen=True):
    text: str


async def pinger(_input: None) -> AsyncIterator[Ping]:
    yield Ping(n=1)


async def boomer(_input: None) -> AsyncIterator[Ping]:
    raise RuntimeError("ResponderUnavailable: connection refused")
    yield Ping(n=1)


async def assistant(given: Mapping[str, str]) -> AsyncIterator[Message]:
    prompt = given["prompt"][:40]
    yield Message(text=f"Three bullets on: {prompt} — (1) cause (2) impact (3) fix.")


def _explode(_state: None, _event: Event) -> None:
    raise RuntimeError("view aggregation failed")


def failing_view_topology() -> Topology:
    ping = Producer(pinger, (Ping,))
    boom = View(ViewName("boom"), lambda: None, lambda state: state, on=Ping, fold=_explode)
    return Topology(
        producers=(ping,),
        views=(boom,),
        initial=(Initial(ping, None),),
        termination=quiescence(),
    )


def paused_topology() -> Topology:
    ping = Producer(pinger, (Ping,))
    always: Predicate[Any] = Predicate(lambda _context: True)
    return Topology(
        producers=(ping,),
        initial=(Initial(ping, None),),
        termination=pause_await_input(when=always, resume_condition="HumanApproval"),
    )


def failing_producer_topology() -> Topology:
    boom = Producer(boomer, (Ping,))
    return Topology(producers=(boom,), initial=(Initial(boom, None),), termination=quiescence())


def numbers_topology(numbers: Sequence[int]) -> Topology:

    async def emitter(_input: None) -> AsyncIterator[Num]:
        for number in numbers:
            yield Num(n=number)

    emit = Producer(emitter, (Num,))
    return Topology(
        producers=(emit,),
        initial=(Initial(emit, None),),
        termination=threshold_count("Num", len(numbers)),
    )


def solo_chat_topology() -> Topology:
    answer = Producer(assistant, (Message,))
    return Topology(
        producers=(answer,),
        initial=(Initial(answer, {"prompt": "Summarize the Q3 incident report"}),),
        baseline={"dataset": "q3_incidents", "seed": 42},
        termination=threshold_count("Message", 1),
    )


def _clear(record: Path) -> None:
    if record.exists():
        shutil.rmtree(record)
    record.parent.mkdir(parents=True, exist_ok=True)


async def write_record(topology: Topology, record: Path, *, persistent: bool = False) -> RunResult:
    _clear(record)
    result = await topology.run(record, persistent=persistent)
    for lock in record.rglob(".lock"):
        lock.unlink()
    return result


async def write_single_runs(runs: Path) -> None:
    single_runs = [
        ("demo_failed", failing_view_topology(), False),
        ("demo_paused", paused_topology(), True),
        ("demo_broken", failing_producer_topology(), False),
        ("demo_diff_a", numbers_topology([1, 2, 3]), False),
        ("demo_diff_b", numbers_topology([1, 2, 9]), False),
        ("demo_solo_chat", solo_chat_topology(), False),
        ("demo_resumable", resumable_topology(), True),
    ]
    for name, topology, persistent in single_runs:
        result = await write_record(topology, runs / f"{name}.record", persistent=persistent)
        print(f"  {name:14} -> status={result.status}")


def write_torn_copy(whole: Path, torn: Path) -> None:
    _clear(torn)
    shutil.copytree(whole, torn)
    segment = next(torn.glob("events-*.jsonl"))
    frames = [line for line in segment.read_text().splitlines() if line.strip()]
    while frames and "RunFinalised" in frames[-1]:
        frames.pop()
    segment.write_text("\n".join(frames) + "\n")
    print(f"  demo_torn      -> truncated to {len(frames)} frames (no terminal)")


async def write_children(runs: Path) -> list[Path]:
    suite = file_and_shell_suite(
        runs,
        owner="demo",
        tasks=TaskTable(runs / "bash"),
        environment_exclusions=SUBSTRATE_LAUNCH_VARS,
    )
    listing = {"list_dir": suite["list_dir"]}
    children = [runs / "demo_delegate_child.record", runs / "demo_delegate_child2.record"]
    for child in children:
        await write_record(scripted_calls_topology([("list_dir", {"path": "."})], listing), child)
    return children


def delegate_tool(children: Sequence[Path]) -> Tool:
    waiting = list(children)

    def delegate(_arguments: object, _context: ToolContext | None) -> dict[str, Any]:
        child = waiting.pop(0) if len(waiting) > 1 else waiting[0]
        return {"answer": "20", "child_root": str(child.resolve()), "steps": 2}

    return Tool(
        "delegate",
        "delegate(task) -> {answer, child_root, steps}: hand a subtask to a child agent (SIDE EFFECT)",
        False,
        delegate,
        {"type": "object", "properties": {"task": {"type": "string"}}, "required": ["task"]},
    )


async def write_delegation(runs: Path) -> None:
    children = await write_children(runs)
    topology = scripted_calls_topology(
        [("delegate", {"task": "compute (2+3)*4"}), ("delegate", {"task": "compute (4+1)*4"})],
        {"delegate": delegate_tool(children)},
    )
    await write_record(topology, runs / "demo_delegate.record")
    print(
        "  demo_delegate  -> parent splits across TWO children (two navigable delegated-child branches)"
    )


async def main(runs: Path) -> None:
    await write_single_runs(runs)
    write_torn_copy(runs / "demo_solo_chat.record", runs / "demo_torn.record")
    await write_delegation(runs)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: gen_demo_records.py <runs-dir>")
    asyncio.run(main(Path(sys.argv[1])))
```

3. The baselines. `main` is under the limit, and of the four abbreviated names `Num` is left, which is a kind in two records:

```
uv run --project . ruff format scripts/generate/gen_demo_records.py
uv run --project . python scripts/checks/check_complexity.py --prune
perl -pi -e 's{("substrate-ui/scripts/generate/gen_demo_records\.py": )4}{${1}1}' scripts/checks/baselines/names.json
```

### Content assertions

- `sh -c '! grep -nE "Runtime\(|review #|§|F341" scripts/generate/gen_demo_records.py'`
- The records are the ones the old script wrote, in the shell that ran step 1. The torn one has no end, so its events are compared by number. `RunStarted` names the function that made a body, so it is left out. In `demo_delegate` both calls now succeed and name two children that are there:

```
uv run --project . python scripts/generate/gen_demo_records.py "$demo" | diff "$TMPDIR/demo.before.out" -
uv run --project . python - "$demo.before" "$demo" <<'PY'
import sys
from pathlib import Path

from substrate import all_divergences, read_record

before, after = map(Path, sys.argv[1:])
names = sorted(path.name for path in before.glob("*.record"))
assert names == sorted(path.name for path in after.glob("*.record")) and len(names) == 11, names
for name in names:
    old, new = list(read_record(before / name)), list(read_record(after / name))
    if name == "demo_torn.record":
        assert len(old) == len(new), name
    elif name == "demo_delegate.record":
        results = [event["payload"] for event in new if event["kind"] == "ToolResult"]
        assert [result["ok"] for result in results] == [True, True], results
        children = [after / f"demo_delegate_{child}.record" for child in ("child", "child2")]
        for result, child in zip(results, children, strict=True):
            assert str(child.resolve()) in str(result["output"]) and child.is_dir(), result
    else:
        different = [one for one in all_divergences(new, old) if one.kind_a != "substrate.RunStarted"]
        assert old and different == [], (name, different)
PY
```

### Command exit codes

- `uv run --project . ruff check scripts/generate` returns 0
- `uv run --project . ruff format --check scripts/generate` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D104,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,RUF006,ASYNC210,ASYNC230,ASYNC251,PT011 scripts/generate/gen_demo_records.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check scripts/generate/gen_demo_records.py` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/checks/check_complexity.py` returns 0
- `uv run --project . python scripts/checks/check_dead_code.py` returns 0
- `uv run --project . python scripts/checks/check_names.py` returns 0
- `uv run --project . python -m pytest tests/test_server.py tests/test_server_records_bundles.py tests/test_server_composition_111.py -q -p no:cacheprovider` returns 0

## observation contract

`tests/conftest.py` writes the records at the start of a test run, and `tests/test_server.py` reads them over the wire: the failed, the paused and the broken one, the two that differ, the solo chat and the torn one.

## rules

- 12: existing parts used: `Topology.run`, `Predicate`, `file_and_shell_suite`.
- 14: the old `main` wrote seven records, tore one, ran two children and their parent, and made a tool.
- 16: the input and output of each body have a type.

## done criteria

Each record has a function that makes it, every other record is what it was, and `demo_delegate` leads to its two children.

## notes

A tool is called with its arguments and the context of the call. The demo's `delegate` took the arguments alone, so `demo_delegate` held two results that read `TypeError: ... takes 1 positional argument but 2 were given`, and no child, though the script said it had two. It takes both now.

No committed record changes: the eleven are made for each test run, and git holds none of them. Of those made, `demo_delegate` differs as said above, and the `RunStarted` of `demo_diff_a` and `demo_diff_b` names `numbers_topology`, the function that holds their body.

`baseline=` stays on one topology. `Topology.baseline` goes in pass 6, which has to give the test of the route a record of its own.

The line after the `raise` in `boomer` makes it a generator. It keeps its entry in the dead-code baseline.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One file and its baselines, one concept.
