---
id: 248
status: pending
phase: 3
pass_kind: docs
---

# Sprint 248 — the tool-loop pages sketch in the new forms

## scope

The two sketches in `docs/tool-loop/tool-loop-futures.md` declare their parts with `kind_count`, `kind_buffer`, `Trigger`, `Predicate` and `input_producer`, in place of string names, projection classes and a `Subscription`. `docs/tool-loop/tool-loop-tool-suite.md` no longer names `embedded_substrate`.

## prerequisites

- 078, 158 (make the new forms public and mark the old ones)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `docs/tool-loop/tool-loop-futures.md`
- `docs/tool-loop/tool-loop-tool-suite.md`
- `docs/api.md`, "Predicate", "kind_count", "input_producer", "pause_await_input"
- `src/substrate/topologies/tool_loop/topology.py`
- `src/substrate/topologies/tool_loop/events.py`

## signal contract

### Emits

- none — documentation

### Consumes

- the files under `context_files`

### Invariants

- Both directions stay sketches, and each says what it said.

## artifact contract

### Files created

- none

### Files modified

- `docs/tool-loop/tool-loop-futures.md`
- `docs/tool-loop/tool-loop-tool-suite.md`

### Edits

**`docs/tool-loop/tool-loop-futures.md`**, lines 35–47. Old:

````
```python
b.view("pending", api.KindCount("ToolCall"))     # calls issued this turn
b.view("done", api.KindCount("ToolResult"))      # results in this turn
b.trigger(
    "continue",
    subscription=api.Subscription(kinds=frozenset({"ToolResult"})),
    # fire the model once, when the last result of the turn lands
    predicate=lambda ctx: ctx.views["done"].value() == ctx.views["pending"].value(),
    starts="model",
    input_builder=lambda ctx: {"results": list(ctx.views["results"].value()), ...},
    policy=api.Once(),   # one continuation per completed batch
)
```
````

New:

````
```python
from substrate import Predicate, Trigger, kind_buffer, kind_count
from substrate.topologies.tool_loop.events import ToolCall, ToolResult

calls = kind_count(ToolCall)          # calls issued so far
answered = kind_count(ToolResult)     # results in so far
results = kind_buffer(ToolResult)


def batch_is_in(c) -> bool:
    return c[answered] == c[calls]    # true when the last result of the turn lands


continue_loop = Trigger(
    on=ToolResult,
    start=model,
    when=Predicate(batch_is_in),
    input=lambda c: {"step": c.event.step + 1, "results": c[results], "final": False},
)
```
````

**`docs/tool-loop/tool-loop-futures.md`**, lines 64–79 before the edit above. Old:

````
Flag a tool as gated. When a `ToolCall` to a gated tool lands with no matching `Approval` yet,
the run pauses; an external `ApprovalGranted` event (supplied from outside the run,
`producer=null`) resumes it and the tool runs.

```python
b.termination(
    api.any_of(
        api.pause_await_input(
            lambda ctx: _has_gated_call_without_approval(ctx),
            resume_condition="ApprovalGranted",
        ),
        api.threshold_count("FinalAnswer", 1),
        api.quiescence_with_watchdog(seconds=60),
    )
)
```
````

New:

````
Flag a tool as gated. When a `ToolCall` to a gated tool lands with no matching `Approval` yet,
the run pauses; an `ApprovalGranted` event from outside the run, which an input Producer brings
in, resumes it and the tool runs.

```python
from substrate import any_of, input_producer, pause_await_input, quiescence, threshold_count

approvals = input_producer(ApprovalGranted)    # among the Topology's producers
termination = any_of(
    pause_await_input(has_gated_call_without_approval, resume_condition="ApprovalGranted"),
    threshold_count("FinalAnswer", 1),
    quiescence(),
)
# later: await topology.resume(record_root, Initial(approvals, ApprovalGranted(call_id=...)))
```
````

**`docs/tool-loop/tool-loop-tool-suite.md`**, lines 85–87. Old:

```
`FULL_SUITE` and runs it with full autonomy. The substrate-native `delegate` /
`run_topology` tool — a tool whose execution is an `embedded_substrate`, the
"substrate as a tool" doc — is a future addition.
```

New:

```
`FULL_SUITE` and runs it with full autonomy. The substrate-native `delegate` /
`run_topology` tool — a tool whose execution is a run of another topology, the
"substrate as a tool" doc — is a future addition.
```

### Content assertions

- `sh -c '! grep -nE "api\.|b\.(view|trigger|termination)|KindCount|Subscription|input_builder|watchdog|embedded_substrate" docs/tool-loop/tool-loop-futures.md docs/tool-loop/tool-loop-tool-suite.md'`
- `uv run --locked --extra dev --python 3.12 python -c 'import ast, pathlib, re, substrate; page = pathlib.Path("docs/tool-loop/tool-loop-futures.md").read_text(); imports = [n for block in re.findall(r"(?ms)^[^\n]{3}python$(.*?)^[^\n]{3}$", page) for n in ast.walk(ast.parse(block)) if isinstance(n, ast.ImportFrom) and n.module == "substrate"]; raise SystemExit(len(imports) != 2 or not all(hasattr(substrate, a.name) for n in imports for a in n.names))'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 pytest tests/test_guides_import.py` returns 0

## observation contract

None; the card changes no code. The second assertion reads both sketches as Python and finds every name they take from `substrate`.

## rules

- 17: the pages use the words of the code.

## done criteria

No page under `docs/tool-loop/` shows a deprecated form.

## notes

The old sketches were written for a builder of string names, `b`, and a module `api` that the library no longer has.

**The sketch of §1 has no `Once`.** `Once` fires on the first satisfaction of a run only (`docs/api.md`), so it would join one turn and no other. The two counts are equal only at the last result of a turn, so `PerEvent`, the default, gives one continuation for each batch.

`quiescence_with_watchdog` is gone; a time limit is a `Budget` on a Producer.

`docs/tool-loop/tool-loop-agent.md` is changed by card 235.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
