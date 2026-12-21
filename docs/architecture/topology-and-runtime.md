# Topology and runtime

Substrate is an abstract computational orchestrator. A topology describes computations and the
conditions that connect them. One runtime executes that description through an ordered append
cycle. Producers can call models, perform ordinary computation, run tools, or implement a
simulation. Neither a model nor a user interface is required.

## The software model

| Piece | Responsibility | Implementation home under `src/substrate/` |
|---|---|---|
| Event | Immutable record of one payload, with its sequence and producer identity | `event/event.py`; the lifecycle events in `event/lifecycle.py`, their kinds in `event/kinds.py` |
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

## What surrounds the core

Five packages stand beside the core in `src/` and are installed with it. `substrate_language_models`
calls models, and `substrate_tools` holds the tools a model may call and the runner that calls them.
`substrate_testing` holds helpers for tests and the conformance suite, `substrate_command_line` the
command `substrate`, and `substrate_assays` the format of an assay's results. They import the core,
and the core imports none of them. `research/` is research work and is not installed.

[`example_topologies/`](../../example_topologies/README.md), at the top of the repository, holds topologies that run
from the command line, each a named class in a folder of its own. They import the library, the
library imports none of them, and the package installs them beside it. Three of them call no model:
the Game of Life, a word count and k-means. The library has no dependency on Substrate UI or its
language-analysis feature.

See [the public API](../api.md), [source-path migration](public-api-migration.md), and
[adding a topology](../adding-a-topology.md).
