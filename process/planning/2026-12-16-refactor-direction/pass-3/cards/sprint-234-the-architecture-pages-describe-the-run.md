---
id: 234
status: pending
phase: 3
pass_kind: docs
---

# Sprint 234 — the architecture pages describe the run as it now is

## scope

`docs/architecture/topology-and-runtime.md` names the modules, the steps and the ways to declare a Topology that this pass leaves. `docs/architecture/public-api-migration.md` gives the new home of the Predicate and shows no deprecated name in its example.

## prerequisites

- 134 (says when a resumed run asks its policy)
- 138, 148, 154 (the Topology holds its Bus, runs itself and includes others)
- 142 to 146, 161 (leave `runtime/` with the deprecated forms and old paths)
- 158 (marks the builder deprecated)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `docs/architecture/topology-and-runtime.md`
- `docs/architecture/public-api-migration.md`
- `src/substrate/bus/open_bus.py`
- `src/substrate/topology/runtime.py`
- `src/substrate/termination/terminator.py`

## signal contract

### Emits

- none — documentation

### Consumes

- the files under `context_files`

### Invariants

- The diagram of the append cycle stays; the cycle did not change.

## artifact contract

### Files created

- none

### Files modified

- `docs/architecture/topology-and-runtime.md`
- `docs/architecture/public-api-migration.md`

### Edits

**`docs/architecture/topology-and-runtime.md`**, lines 13–23. Old:

```
| Producer | Typed input and output declaration around a computation | `producer/definition.py` |
| Bus | Admission, serial append, projections, routes and trigger evaluation | `bus/bus.py` |
| View | A projection of preceding events | `view/definition.py`; standard projections in `view/standard.py` |
| Context | The event and declared inputs a trigger can inspect | `trigger/context.py` |
| Predicate | The typed condition a trigger evaluates | `predicate/definition.py` |
| Trigger | Event subscription, condition, input construction and firing policy | `trigger/definition.py` |
| Route | Stage a value derived from an event for later producer input | `route/route.py` |
| Termination | Pause or finish according to declared conditions | `termination/policy.py`, `termination/recipes.py` |
| Topology | Validate and compose the complete declaration | `topology/definition.py`, `topology/registration.py`, `topology/join.py` |
| Builder | Incrementally construct that same declaration | `topology/builder.py` |
| Runtime | Start, resume, supervise and finish a run | `runtime/execution.py` and its adjacent execution mechanisms |
```

New:

```
| Producer | Typed input and output declaration around a computation | `producer/producer.py`; its running instances in `producer/supervisor.py` |
| Bus | Admission, serial append, projections, routes and trigger evaluation | `bus/bus.py`; the Bus of one run in `bus/open_bus.py` |
| View | A projection of preceding events | `view/view.py`; standard projections in `view/standard.py` |
| Context | The event and declared inputs a trigger can inspect | `trigger/context.py` |
| Predicate | The typed condition a trigger evaluates | `predicate/predicate.py` |
| Trigger | The events listened to, condition, input construction and firing policy | `trigger/trigger.py`; its firing in `trigger/firing.py` |
| Route | Stage a value derived from an event for later producer input | `route/route.py` |
| Termination | Pause or finish according to declared conditions | `termination/policy.py`, `termination/recipes.py`; carried out by `termination/terminator.py` |
| Topology | Validate, compose and run the complete declaration | `topology/topology.py`, `topology/join.py` |
| Runtime | The machinery under `Topology.run`: open, drive, resume and close one run | `topology/runtime.py` |
```

**`docs/architecture/topology-and-runtime.md`**, lines 38–50. Old:

```
1. `Runtime.run(topology)` validates/lowers the declaration and creates the run's live Bus,
   views, producer supervisor and termination machinery. `Runtime.resume(...)` uses the same
   execution machinery with the recorded state and a resume event.
2. A running producer yields a typed payload. `Bus.submit_emission` admits it to the inbox
   using the existing credit limit. Producers may run concurrently; record appends are serial.
3. `Bus.run_writer_loop` consumes pending work. `process_event` resolves its payload and
   calls `append_event`; `write_event` assigns the next sequence and writes the record.
4. The Bus tracks lifecycle changes and updates subscribed Views. `stage_routes` computes
   staged inputs. `evaluate_triggers` evaluates the registered conditions against this state.
5. Trigger decisions schedule producer firings. Control events use `enqueue_control_event`
   and pass through the same event-processing cycle. The writer drains those controls, flushes
   scheduled work, then consults termination for the processed work. It also checks termination
   when the run becomes quiescent.
```

New:

```
1. `Topology.run(record_root)` validates the declaration, opens its Bus for the run and creates
   the producer supervisor and the Terminator. `Topology.resume(record_root, initial)` uses the
   same machinery with the recorded state, and goes on by starting a Producer.
2. A running producer yields a typed payload. `OpenBus.submit` admits it to the inbox
   using the existing credit limit. Producers may run concurrently; record appends are serial.
3. The Runtime's writer loop takes the pending messages. `OpenBus.process` resolves each to an
   event, assigns the next sequence, writes the record and counts the kind.
4. The Bus updates each View that listens to the event, then has each Route stage its value, then
   gives the event to each Trigger, whose Predicate is asked against this state.
5. A Trigger's answer is the start of a Producer, which passes through the same cycle as a
   recorded event. The writer loop starts the Producers whose starts are recorded, then consults
   the Terminator about the event. It also consults it when the run becomes quiescent. A resumed
   run first consults it when the Producer it was resumed with has emitted an event or ended.
```

**`docs/architecture/topology-and-runtime.md`**, lines 74–108. Old:

````
## Two ways to author one topology

Construct `Topology(...)` directly, or use `TopologyBuilder` and call `build()`. Both return
the same type and enter the same Runtime. The builder is an authoring convenience, not a second
execution engine. It preserves registration order and the supplied producer/view objects;
`build()` copies its collected containers and invokes the ordinary Topology validation.

```python
import asyncio
from collections.abc import AsyncIterator
import msgspec
from tempfile import TemporaryDirectory

from substrate import Initial, Producer, Runtime, Topology, TopologyBuilder, all_completed

class Number(msgspec.Struct, frozen=True):
    value: int

async def increment(value: int) -> AsyncIterator[Number]:
    yield Number(value + 1)

producer = Producer(increment, (Number,), deterministic=True)
initial = Initial(producer, 1)
policy = all_completed()
direct = Topology(producers=(producer,), initial=(initial,), termination=policy)

builder = TopologyBuilder()
builder.add_producer(producer)
builder.add_initial(initial)
builder.set_termination(policy)
composed = builder.build()

with TemporaryDirectory() as record_root:
    asyncio.run(Runtime(record_root).run(composed))
```
````

New:

````
## A topology is a named class

A class that extends `Topology` takes typed parameters and gives its parts to the constructor.
Every part is an instance of a class the library has; only the Topology is extended. A
`Topology(...)` called with its parts is the same thing without a name of its own.

```python
import asyncio
from collections.abc import AsyncIterator
import msgspec
from tempfile import TemporaryDirectory

from substrate import Initial, Producer, Topology, all_completed

class Number(msgspec.Struct, frozen=True):
    value: int

async def increment(value: int) -> AsyncIterator[Number]:
    yield Number(value + 1)

class Increment(Topology):
    def __init__(self, start: int) -> None:
        producer = Producer(increment, (Number,), deterministic=True)
        super().__init__(
            producers=(producer,),
            initial=(Initial(producer, start),),
            termination=all_completed(),
        )

with TemporaryDirectory() as record_root:
    asyncio.run(Increment(1).run(record_root))
```

`Topology(includes=(a, b), ...)` takes the parts of other topologies beside its own, and
`topology_producer(topology, ...)` runs one inside a Producer, with a record of its own.
````

**`docs/architecture/public-api-migration.md`**, line 12. Old:

```python
from substrate import Bus, Ctx, Initial, Predicate, Producer, Runtime, Topology, TopologyBuilder
```

New:

```python
from substrate import Bus, Ctx, Initial, Predicate, Producer, Runtime, Topology
```

**`docs/architecture/public-api-migration.md`**, line 28. Old:

```
| Typed predicate alias inside the trigger module | `predicate/definition.py` |
```

New:

```
| Typed predicate alias inside the trigger module | `Predicate`, a class, in `predicate/predicate.py` |
```

**`docs/architecture/public-api-migration.md`**, line 32. Old:

```
| Runtime execution/supervision | `runtime/` |
```

New:

```
| Runtime execution/supervision | `topology/runtime.py`, with each part's own share in its package; `runtime/` holds deprecated paths |
```

### Content assertions

- `sh -c '! grep -nE "TopologyBuilder|registration\.py|/definition\.py|Runtime\.run|submit_emission|run_writer_loop" docs/architecture/topology-and-runtime.md docs/architecture/public-api-migration.md'`
- `uv run --locked --extra dev --python 3.12 python -c 'import pathlib, re; page = pathlib.Path("docs/architecture/topology-and-runtime.md").read_text(); exec(re.search(r"(?ms)^[^\n]{3}python$(.*?)^[^\n]{3}$", page)[1], {"__name__": "guide"})'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 pytest tests/test_guides_import.py tests/test_public_api.py` returns 0

## observation contract

None; the card changes no code. The second assertion runs the page's example.

## rules

- 11: the page names each part's module, and the machinery stands under the part that uses it.
- 17: the steps use the names of the methods.

## done criteria

The pages name only modules, methods and forms the code has and keeps.

## notes

The class form is the settlement under comment 31 in the plan: "A topology is a named class", and "`TopologyBuilder` is removed". `docs/api.md` marks the builder deprecated (card 158).

The table's row for the builder goes with the section that taught it.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
