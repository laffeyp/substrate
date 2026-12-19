---
id: 158
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 158 — the public API names the new forms of the run and marks the old ones

## scope

`substrate/__init__.py` exports `input_producer`, `topology_producer` and `Export`, and takes the run's names from the modules that define them. `docs/api.md` describes `Topology.run`, `resume`, `bus`, `includes` and `namespaced`, the Bus as a part, and the two Producers, and marks each form they replace deprecated.

## prerequisites

- 078 (changes both files)
- 148, 149, 150, 154 (write the new forms)
- 156 (deprecates the Registration)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/PLAN-2026-12-16-refactor-direction-r4.md`, pass 3, the table of public forms, and pass 6
- `src/substrate/__init__.py`
- `docs/api.md`
- `tests/test_public_api.py`
- `src/substrate/topology/topology.py`
- `src/substrate/topology/runtime.py`
- `src/substrate/bus/bus.py`
- `src/substrate/producer/input_producer.py`
- `src/substrate/producer/topology_producer.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `substrate.__all__` loses no name.
- `tests/test_public_api.py` holds: the headings of `docs/api.md` and `substrate.__all__` name the same API.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/__init__.py`
- `docs/api.md`

### Edits

Line numbers are those of the two files at `ebbfd3eb`, before cards 015 and 078, which change none of the old blocks below.

**`src/substrate/__init__.py`**, line 7. Old:

```python
from .producer.failure import on_failure
```

New:

```python
from .producer.failure import on_failure
from .producer.input_producer import input_producer
from .producer.topology_producer import Export, topology_producer
```

**`src/substrate/__init__.py`**, lines 69–73. Old:

```python
from .runtime.run_result import RunResult, RunStatus, current_record_root
from .runtime.execution import Runtime
from .termination.policy import Decision, TerminationPolicy, quiescence
from .topology.builder import TopologyBuilder
from .topology.definition import Fragment, Initial, Topology
```

New:

```python
from .bus.phase import RunStatus
from .termination.policy import Decision, TerminationPolicy, quiescence
from .topology.builder import TopologyBuilder
from .topology.run_result import RunResult, current_record_root
from .topology.runtime import Runtime
from .topology.topology import Fragment, Initial, Topology
```

**`src/substrate/__init__.py`**, lines 164–167, in `__all__`. Old:

```python
    "Embedded",
    "EmbeddedInput",
    "embedded_substrate",
    "on_failure",
```

New:

```python
    "Export",
    "input_producer",
    "topology_producer",
    "Embedded",
    "EmbeddedInput",
    "embedded_substrate",
    "on_failure",
```

**`docs/api.md`**, lines 24–41, the sections of the Topology, the builder and the Registration. Old:

````
```python
Topology(producers, views=(), triggers=(), routes=(), initial=(), termination=None,
         baseline={}, external=())
```

A frozen declaration of which Producers run and what connects them: Views, Triggers, Routes, the initial Producers and the TerminationPolicy. The constructor refuses a malformed arrangement before any run: two Producers that derive one kind, a Trigger that starts an undeclared Producer, a Trigger or Route on an event no Producer emits (declare events that arrive from outside in `external`), or no initial Producer. `Runtime.run` takes a Topology. `to_registration()` lowers it to the structure the runtime drives, `describe(registration)` gives the `TopologyManifest` that the run records in `RunStarted`, and `as_fragment()` returns the arrangement without its initials and termination, for composing.

### `TopologyBuilder`

Collect typed topology declarations incrementally. Call `build()` to create and validate a `Topology`.

### `Registration`

```python
Topology.to_registration() -> Registration
```

What `Topology.to_registration()` returns and the runtime reads: `producer_kinds` and `views` by name, `triggers`, `routes` and `initials` in registration order, `termination`, `baseline`, `external_kinds` and whether any Trigger has a wall-clock cooldown. A test calls `to_registration()` to read which Producers and Triggers a topology registers, and to fire one Trigger's predicate and input directly.
````

New:

````
```python
Topology(producers=(), views=(), triggers=(), routes=(), initial=(), termination=None,
         baseline={}, external=(), includes=())
```

A frozen arrangement of the parts: which Producers run, the Views, Triggers and Routes that connect them, the initial Producers and the TerminationPolicy. Its `bus` is the `Bus` that joins them. A topology of one's own is a class that extends `Topology` and gives its parts to `super().__init__`.

`await topology.run(record_root, name=None, persistent=False, **options)` runs it into a fresh record at `record_root` and returns a `RunResult`. One Topology can be run many times. `await topology.resume(record_root, initial)` goes on with a run that a `pause_await_input` policy paused, by starting the Producer of `initial`, such as one that `input_producer` makes; the policy is first asked when that Producer has emitted an event or ended. A run to be resumed is started with `persistent=True`. The options of both are those of `Runtime`: `fsync`, `admission`, `budget_us`, `hysteresis_k`, `writer_stats` and `diagnostics`.

`includes` takes other Topologies and adds their Producers, Views, Triggers, Routes and external types to this one; their initial Producers, policy and baseline are left out. `namespaced(member)` returns a copy to include, with the enum member's value before the name of every Producer, View, Trigger, Route and Slot and with the same three left out, so that two copies can be included in one.

The constructor refuses two Producers that derive one kind, and two Triggers or Routes that derive one id. A Topology with an initial Producer is refused also for a Trigger that starts an undeclared Producer, and for a Trigger or Route on an event no Producer emits. One without an initial Producer is a part for another to include; `validate()`, which every run calls, refuses it with a `RegistrationError`.

Deprecated: `external`, for which `input_producer` declares a Producer; `as_fragment()`, for which `includes` takes the Topology itself; `to_registration()` and `describe(registration)`, for which a Topology's own parts and `manifest(bodies_for_run())` serve.

### `TopologyBuilder`

Deprecated: extend `Topology`, or call it with its parts. Collects the parts one at a time; `build()` creates the `Topology`.

### `Registration`

```python
Topology.to_registration() -> Registration
```

Deprecated: read the parts of the Topology. A second form of a Topology that no run reads: `producer_kinds` and `views` by name, `triggers`, `routes` and `initials` in order, `termination`, `baseline`, `external_kinds` and whether any Trigger has a wall-clock cooldown.
````

**`docs/api.md`**, lines 62–66, the section of the Bus. Old:

````
```python
Bus(reg, record, runtime, *, budget_us, hysteresis_k, admission_bound, poll_s, diagnostics=None)
```

The ordered, single-writer log of Events for one run: admission, the sequence counter, the append cycle and the write to the run record. Only Producers write to it, through admission. A `Runtime` makes one Bus per run; application code reads the log through a View, a `Record` or `attach`, and does not construct a Bus.
````

New:

````
```python
Bus(producers, views=(), triggers=(), routes=())
```

The part that joins the Producers, which write to it, to the Views, Triggers and Routes, which it gives each event. A Topology makes its own and holds it as `topology.bus`. Each run opens it: the open Bus is the ordered, single-writer log of Events for that run, with its admission, its sequence counter, its staged messages and its append cycle. Application code reads the log through a View, a `Record` or `attach`, and does not construct a Bus.
````

**`docs/api.md`**, line 117, the paragraph of `Runtime`. Old:

```
Executes one topology and writes one run record at `record_root`. A Runtime is single-use. `await runtime.run(topology, name=None)` runs the topology to a fresh record and returns a `RunResult`. `await runtime.resume(topology, resume_event=...)` continues a run that a `pause_await_input` policy paused; it requires `persistent=True` and an event that passes the same check as `ExternalEvent`. On a live run, `inject_event(event)` appends an application event from outside any Producer, `cancel_producer(instance)` cancels one live Producer, `live_instances()` lists them, `is_running()` reports liveness and `loop` is the event loop the run drives.
```

New:

```
The machinery under `Topology.run`: it executes one topology and writes one run record at `record_root`. A Runtime is single-use. Code makes one itself to reach a run while it goes on. `start_producer(initial)` starts a declared Producer from outside the run, such as one that `input_producer` makes; `cancel_producer(instance)` cancels one live Producer, `live_instances()` lists them, `is_running()` reports liveness and `loop` is the event loop the run drives. From another thread, call the first two through `loop.call_soon_threadsafe`.

Deprecated: `await runtime.run(topology, name=None)` as the way to run a topology; use `Topology.run`. `await runtime.resume(topology, resume_event=...)`; use `Topology.resume`. `inject_event(event)`; use `start_producer`.
```

**`docs/api.md`**, line 125, the beginning of the paragraph of `ExternalEvent`. Old:

```
An application event arriving from outside the topology, and the one check it must pass.
```

New:

```
Deprecated: use `input_producer`. An application event arriving from outside the topology, and the one check it must pass.
```

**`docs/api.md`**, line 133, the beginning of the paragraph of `append_at_rest`. Old:

```
Append an application event to a record whose run is paused or finalised and that has no live writer, and return the `seq` of the event's frame.
```

New:

```
Deprecated: use `Topology.resume` with an `input_producer`. Append an application event to a record whose run is paused or finalised and that has no live writer, and return the `seq` of the event's frame.
```

**`docs/api.md`**, line 141, the beginning of the paragraph of `RunResult`. Old:

```
What `Runtime.run` and `Runtime.resume` return:
```

New:

```
What `Topology.run` and `Topology.resume` return:
```

**`docs/api.md`**, line 165, the end of the paragraph of `Decision`. Old:

```
`PAUSE_AWAIT_INPUT` halts the run in a state `Runtime.resume` can continue.
```

New:

```
`PAUSE_AWAIT_INPUT` halts the run in a state `Topology.resume` can continue.
```

**`docs/api.md`**, line 281, the end of the paragraph of `pause_await_input`. Old:

```
a description of what the resuming event must be. `Runtime.resume` continues it.
```

New:

```
a description of what the resuming event must be. `Topology.resume` continues it.
```

**`docs/api.md`**, lines 299–307, the beginning of "Composition", up to the paragraph of `Embedded`. Old:

````
## Composition

### `Embedded`

```python
Embedded.of(topology, emits, *, exports=None, default_export=None, inner_poll_ms=5, key=None, ...)
```

A Producer whose body runs an inner Runtime
````

New:

````
## Composition

### `input_producer`

```python
input_producer(*emits, name=None) -> Producer
```

A Producer through which events from outside a run reach its Bus. It yields the event it is started with: `runtime.start_producer(Initial(messages, Message(...)))` during a run, or `topology.resume(record_root, Initial(messages, Message(...)))` after a pause. `emits` lists the Struct types that may come from outside, and an event of another type is recorded as invalid, like that of any Producer. Its kind derives from them (`input-message`) unless `name` pins it.

### `topology_producer`

```python
topology_producer(topology, exports, *, record_root, key=None, name=None, deterministic=False)
    -> Producer
```

A Producer whose body runs `topology` into a record of its own and yields the events that cross to the outer Bus. `exports` is a tuple of `Export`s; an inner event that none of them names does not cross. `record_root` is a function from the Producer's input to the place of the inner record, so the outer `TriggerFired`, which records that input, always says where the inner run is. If the inner run fails, the outer record keeps one `ProducerFailed` carrying the inner run id (`EmbeddedRunFailedError`), and the inner record stays complete at its own root.

### `Export`

```python
Export(inner, outer, translate)
```

One kind of event that crosses from an inner run: the Struct type `inner` on the inner Bus, the Struct type `outer` on the outer one, and the function `translate` from an event of the first to one of the second. `inner` may be a lifecycle event, such as `substrate.event.lifecycle.RunFinalised`.

### `Embedded`

```python
Embedded.of(topology, emits, *, exports=None, default_export=None, inner_poll_ms=5, key=None, ...)
```

Deprecated: use `topology_producer`. A Producer whose body runs an inner Runtime
````

**`docs/api.md`**, line 315, the beginning of the paragraph of `EmbeddedInput`. Old:

```
The typed input an Embedded Producer is fired with: the path of the inner record root.
```

New:

```
Deprecated: use `topology_producer`, whose `record_root` reads the place from any input. The typed input an Embedded Producer is fired with: the path of the inner record root.
```

**`docs/api.md`**, line 324, the beginning of the paragraph of `embedded_substrate`. Old:

```
The `start` callable `Embedded` wraps:
```

New:

```
Deprecated: use `topology_producer`. The `start` callable `Embedded` wraps:
```

**`docs/api.md`**, line 596, the end of the line on `Initial`. Old:

```
listed in `Topology(initial=...)`; defined in `substrate.topology.definition`.
```

New:

```
listed in `Topology(initial=...)`; defined in `substrate.topology`.
```

**`docs/api.md`**, line 684, the beginning of the paragraph of `Subscription`. Old:

```
The event kinds and the Producer kinds or instances a View or Route listens to.
```

New:

```
Deprecated: what a View, a Trigger or a Route listens to is its own `on`. The event kinds and the Producer kinds or instances a View or Route listens to.
```

**`docs/api.md`**, line 696, the paragraph of `Fragment`. Old:

```
An arrangement without initial Producers or a termination policy, for composing into a `Topology`. `namespaced(member)` returns it with every Producer, View, Trigger and Route given the enum member's value as its namespace. `Topology.as_fragment()` returns one. Defined in `substrate.topology.definition`.
```

New:

```
Deprecated: use a `Topology` without an initial Producer, and `Topology(includes=...)`. An arrangement without initial Producers or a termination policy, for composing into a `Topology`. `namespaced(member)` returns it with every Producer, View, Trigger and Route given the enum member's value as its namespace. `Topology.as_fragment()` returns one. Defined in `substrate.topology`.
```

**`docs/api.md`**, line 752, the beginning of the paragraph of `RecordNotAtRestError`. Old:

```
Appending to a record at rest found no record, or one whose last frame is not a pause.
```

New:

```
Deprecated with `append_at_rest`. Appending to a record at rest found no record, or one whose last frame is not a pause.
```

### Content assertions

- `uv run --locked --extra dev --python 3.12 python -c "import substrate; raise SystemExit(not {'Export', 'input_producer', 'topology_producer'} <= set(substrate.__all__))"`
- `sh -c '! grep -nE "from \.(runtime\.(run_result|execution)|topology\.definition)" src/substrate/__init__.py'`
- `sh -c 'for name in TopologyBuilder Registration ExternalEvent append_at_rest Embedded EmbeddedInput embedded_substrate Subscription Fragment RecordNotAtRestError; do awk -v heading="### \`$name\`" "\$0 == heading {found = 1; next} /^#/ {found = 0} found && /^Deprecated/ {ok = 1} END {exit !ok}" docs/api.md || exit 1; done'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_public_api.py tests/test_guides_import.py tests/test_exceptions.py tests/topology tests/producer tests/test_structure.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 5: the package states its public names, from the modules that define them.
- 8, 17: the page says what each form is, in the words of the code.

## done criteria

Every public form the plan adds in the run is documented, and every form it replaces is marked deprecated.

## notes

The two files change in one card because `tests/test_public_api.py` compares them. "Deprecated: use" is the wording of card 078.

The errors `EmbeddedRunFailed` and `InnerRootRequired` are marked by card 078. `EmbeddedRunFailedError` stays in use. `InnerRootRequiredError` is raised only by the deprecated embedding.

`docs/adding-a-topology.md`, `docs/tutorial.md` and the other guides still show `Runtime(root).run(topology)`, which works; the group `callers` has `docs/api.md` alone of the guides in its list, so `DECK-run.md` names them.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
