# Topology and runtime

Substrate is an abstract computational orchestrator. A topology describes computations and the
conditions that connect them. One runtime executes that description through an ordered append
cycle. Producers can call models, perform ordinary computation, run tools, or implement a
simulation. Neither a model nor a user interface is required.

## The software model

| Piece | Responsibility | Implementation home under `src/substrate/` |
|---|---|---|
| Event | Immutable record of one payload, with its sequence and producer identity | `event/event.py`; the lifecycle events in `event/lifecycle.py`, their kinds in `event/kinds.py` |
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
| Record | Durable event storage, reading, replay and projections | `record/` |

These are ordinary Python modules around a declarative data model, asynchronous computations,
a single writer, and an event-sourced execution history. The topology is the domain-specific
composition of those pieces. Small helper modules live under the concept they implement:
producer embedding and failure handling under `producer/`, joins under `topology/`, standard
views under `view/`, and record projections under `record/projections/`. Three modules at the top
are shared by several concepts: `exceptions.py`, `encoding.py` and `utils.py`.

## A graph executes one append at a time

The graph is the authored structure. Execution is a sequence of discrete transitions. A
producer does not call the next graph node directly; it submits an output to the Bus.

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
6. Newly started producers can emit further payloads. The cycle continues until the declared
   policy pauses or finalises the run, or execution fails.

```mermaid
flowchart LR
    P[Producer output] --> Q[Admission inbox]
    Q --> A[Serial append to record]
    A --> V[Update Views]
    V --> R[Stage Routes]
    R --> T[Evaluate Triggers]
    T --> S[Schedule producers]
    S --> P
    T --> C[Queued control events]
    C --> A
    S --> E[Consult termination]
```

The tape analogy describes the ordered history: each append records what happened, and later
steps inspect that history through Views. The Bus is the active mechanism that advances this
history; the durable run record preserves it. This is not a claim that Substrate implements a
literal Turing-machine tape or that external computations become deterministic. Replay has
its own explicit fidelity levels and records the decisions needed to check them.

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

## What surrounds the core

`models/` and `tools/` provide adapters. `topologies/` contains reusable compositions such as
tool-loop and code-review machinery. `examples/` contains the small example factories and their
packaged manifests, templates and records. `cli/` exposes run/replay/inspection commands.
`research/` remains research work outside the installed core. Tests and documentation are
separate consumers of these APIs.

The examples retain their existing behavior in this organization. Developing richer
conversation, game-of-life, game-theoretic or mathematical demonstrations is subsequent work.
The independently installed library already includes the preserved examples and resources;
it has no dependency on Substrate UI or its language-analysis feature.

See [the public API](../api.md), [source-path migration](public-api-migration.md), and
[adding a topology](../adding-a-topology.md).
