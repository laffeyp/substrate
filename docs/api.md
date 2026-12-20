# The public API

Every name in `substrate.__all__`, and no other. Import them from the package root:

```python
from substrate import Runtime, Topology, Producer, Trigger, Event
```

This page lists the package-root API. Model adapters, tools and the example topologies have
packages of their own, `substrate_language_models`, `substrate_tools` and `example_topologies`; the
[topology guide](adding-a-topology.md) and [tool-loop guide](tool-loop/tool-loop-agent.md)
show their supported imports. A name with a leading underscore is not a consumer API. See
[source-path migration](architecture/public-api-migration.md).

Import the replay operation with `from substrate import replay`. Its implementation module is
`substrate.record.replay`; a module object is not a substitute for the callable.

The sections follow the README's nouns: the nine ideas a topology is built from, then the run, the standard Views, termination, composition, replay, and the run record, the types the names above take and return, and the errors substrate raises.

## The nine nouns

### `Topology`

```python
Topology(producers=(), views=(), triggers=(), routes=(), initial=(), termination=None,
         baseline={}, external=(), includes=())
```

A frozen arrangement of the parts: which Producers run, the Views, Triggers and Routes that connect them, the initial Producers and the TerminationPolicy. Its `bus` is the `Bus` that joins them. A topology of one's own is a class that extends `Topology` and gives its parts to `super().__init__`.

`await topology.run(record_root, name=None, persistent=False, **options)` runs it into a fresh record at `record_root` and returns a `RunResult`. One Topology can be run many times. `await topology.resume(record_root, initial)` goes on with a run that a `pause_await_input` policy paused, by starting the Producer of `initial`, such as one that `input_producer` makes; the policy is first asked when that Producer has emitted an event or ended. A run to be resumed is started with `persistent=True`. The options of both are those of `Runtime`: `fsync`, `admission`, `budget_us`, `hysteresis_k`, `writer_stats` and `diagnostics`.

`includes` takes other Topologies and adds their Producers, Views, Triggers, Routes and external types to this one; their initial Producers, policy and baseline are left out. `namespaced(member)` returns a copy to include, with the enum member's value before the name of every Producer, View, Trigger, Route and Slot and with the same three left out, so that two copies can be included in one.

The constructor refuses two Producers that derive one kind, and two Triggers or Routes that derive one id. A Topology with an initial Producer is refused also for a Trigger that starts an undeclared Producer, and for a Trigger or Route on an event no Producer emits. The run itself emits the lifecycle events, such as `ProducerFailed`, so a Trigger or Route may be on one of those in any Topology. One without an initial Producer is a part for another to include; `validate()`, which every run calls, refuses it with a `RegistrationError`.

`bodies_for_run()` gives the body of each Producer by its kind, and `manifest(bodies)` the `TopologyManifest` that a run records in `RunStarted`. A test reads the parts themselves: `topology.producers`, `topology.triggers` and the rest, and fires a Trigger with its own `when` and `input`.

Deprecated: `external`, for which `input_producer` declares a Producer; `as_fragment()`, for which `includes` takes the Topology itself.

### `TopologyBuilder`

Deprecated: extend `Topology`, or call it with its parts. Collects the parts one at a time; `build()` creates the `Topology`.

### `Producer`

```python
Producer(body, emits, key=None, deterministic=False, name=None, namespace=None,
         state=None, budget=None, author_version=None, schema_version=1)
```

A computation declared from its typed body: an async generator function that takes the input and yields payload Structs. The runtime sees the input and the output, nothing between. The kind on the wire derives from the body function's name (a leading underscore dropped, `key` appended for N copies) unless `name` pins it to a closed enum. `emits` lists the Struct types the body may yield; `deterministic=True` declares that the same input yields the same output, which `replay` level `3a` requires.

### `Event`

```python
Event(seq, kind, schema, producer, t, payload)
```

One typed, immutable record of the Bus, persisted as one frame. `seq` is its place in the total order, `kind` the name of its payload Struct, `producer` the `ProducerRef` of the Producer that emitted it (`None` for a runtime-emitted event, and for an external event appended through a door above), `t` the wall-clock time. Kinds that start with `substrate.` are the runtime's own lifecycle events (`RunStarted`, `ProducerStarted`, `ProducerCompleted`, `TriggerFired`, `RunFinalised` and the rest); a Producer may not emit one.

### `Bus`

```python
Bus(producers, views=(), triggers=(), routes=())
```

The part that joins the Producers, which write to it, to the Views, Triggers and Routes, which it gives each event. A Topology makes its own and holds it as `topology.bus`. Each run opens it: the open Bus is the ordered, single-writer log of Events for that run, with its admission, its sequence counter, its staged messages and its append cycle. Application code reads the log through a View, a `Record` or `attach`, and does not construct a Bus.

### `View`

```python
View(name, make, decode, namespace=None, on=(), fold=None, deterministic=True)
```

A deterministic fold of events into one typed value. `on` says what the View listens to: event Struct types, Producers, or a tuple of either. `make()` gives the empty state, `fold(state, event)` the next state, and `decode(state)` the typed value. `update(event)` folds one event, `value()` gives the value, and `for_new_run()` gives the same View with nothing folded, which is how each run starts. A Predicate reads a View with `ctx[view]`. The functions under "Views" below make the common ones.

Deprecated: a View without `on` and `fold`, whose `make` returns a separate object, a projection, with `kinds`, `producers`, `update` and `value`. `kinds` holds the event kinds the projection listens to and `producers` the Producer kinds or instances.

### `Predicate`

```python
Predicate(rule)
```

A rule over a context that answers yes or no. `rule` is a function of that context: for a Trigger's `when` a `Ctx` (the event that fired the Trigger as `ctx.event`, its `seq` and `producer`, and View values through `ctx[view]`), for a TerminationPolicy the term context. Predicates combine with `&` (and), `|` (or) and `~` (not). A Predicate takes its name from its rule, and the name goes into the id of the Trigger that uses it; a `lambda` and a combination have none. `completed` returns one.

Deprecated: a bare function as a Trigger's `when`.

### `Trigger`

```python
Trigger(on, start, input, when=always, policy=None, cooldown=None, name=None, namespace=None)
```

When an event of kind `on` is appended and `when` holds, start the Producer `start` with the input that `input(ctx)` builds. `on` may be several kinds. The firing policy (`Once`, `PerEvent`, `PerKey`, `WhileTrue`) decides how often one Trigger may fire; each run gets a fresh policy, so the declaration holds no run state. The Trigger's wire id derives as `<what-it-starts>-on-<event>` unless `name` pins it.

### `Route`

```python
Route(on, into, transform, name=None, namespace=None)
```

On an event of kind `on`, stage `transform(payload)` into the Slot `into`, where a later Trigger's input can read it as `ctx[slot]`. A Route subscribes to the Bus as a View does, but extracts a value for a future Producer instead of projecting a summary.

### `TerminationPolicy`

```python
TerminationPolicy(name, fn, resume_condition=None, finalisation=None, *, members=(), resumable=True)
```

A named callback that decides how a run ends. Each cycle `fn(term_context)` returns a `Decision`; the name is recorded in `substrate.TerminationMatched`. `finalisation`, when set, produces the run's final payload at finalise time, surfaced on `RunResult.finalisation_payload`. The recipes below build the common policies, and `any_of` and `all_of` compose them.

## The run

### `Runtime`

```python
Runtime(record_root, *, persistent=False, fsync=Interval(100), admission=1024,
        budget_us=100, hysteresis_k=3, writer_stats=False, diagnostics=False)
```

The machinery under `Topology.run`: it executes one topology and writes one run record at `record_root`. A Runtime is single-use. Code makes one itself to reach a run while it goes on. `start_producer(initial)` starts a declared Producer from outside the run, such as one that `input_producer` makes, and returns its instance, which stands on its events in the record; an input that cannot be recorded raises `RegistrationError`. `cancel_producer(instance)` cancels one live Producer, `live_instances()` lists them, `is_running()` reports liveness and `loop` is the event loop the run drives. From another thread, call the first two through `loop.call_soon_threadsafe`.

Deprecated: `await runtime.run(topology, name=None)` as the way to run a topology; use `Topology.run`. `await runtime.resume(topology, resume_event=...)`; use `Topology.resume`. `inject_event(event)`; use `start_producer`.

### `ExternalEvent`

```python
ExternalEvent(event, entry)
```

Deprecated: use `input_producer`. An application event arriving from outside the topology, and the one check it must pass. `entry` names the door it used: `"resume"` (`Runtime.resume`), `"inject"` (`Runtime.inject_event`) or `"at_rest"` (appending to a record whose run is paused and has no live writer). All three refuse an event whose kind is in the reserved `substrate.` namespace and a payload outside the canonical type whitelist, each by raising `RegistrationError`. The frame on disk is the same whichever door was used: `producer` null, schema `<kind>@<lifecycle version>`.

### `append_input`

```python
append_input(record_root, initial) -> int
```

Append an event from outside to a record whose run is paused or finalised and that has no live writer, and return the `seq` of the event. `initial` is an `Initial` of an `input_producer`: `append_input(record_root, Initial(messages, Message(...)))`. The record gets what a live run would write for it: the `TriggerFired` and `ProducerStarted` of that Producer, its event and its `ProducerCompleted`. After a pause the pause is stated again; after a `RunFinalised` the next run's `RunStarted` comes first, and a pause last. It takes the record's lock first, so it never overlaps a Runtime. Raises `RecordNotAtRestError` when there is no record, or its last event is neither a pause nor `RunFinalised`, and `RegistrationError` for an input that cannot be recorded. `Topology.resume` goes on with the run.

### `append_at_rest`

```python
append_at_rest(record_root, event) -> int
```

Deprecated: use `append_input`. Append an application event to a record whose run is paused or finalised and that has no live writer, and return the `seq` of the event's frame. The event passes the `ExternalEvent` check (`entry="at_rest"`). It takes the record's lock first, so it never overlaps a Runtime. After a pause it writes the event and restates the pause. After a `RunFinalised` it writes the next run's `RunStarted`, the event and a pause. Raises `RecordNotAtRestError` when there is no record, the record has no frames, or its last frame is neither a pause nor `RunFinalised`.

### `RunResult`

```python
RunResult(run_id, record_root, status, final_event, elapsed_seconds, finalisation_payload)
```

What `Topology.run` and `Topology.resume` return: the run's id, where its record lives, its `status`, the last `Event`, the elapsed seconds and the policy's finalisation payload. `status` is `RunStatus.FINALISED`, `PAUSED` or `FAILED`; `final_event` is the last Event on the Bus, or `None`.

### `current_record_root`

```python
current_record_root() -> Path | None
```

The record root of the run the calling code is executing under, read from a context variable that `Runtime` sets for the duration of its run. `None` when no run is executing in the calling context.

### `RunStatus`

```python
RunStatus.INCOMPLETE | RunStatus.PAUSED | RunStatus.FINALISED | RunStatus.FAILED
```

A run's state as a string enum: `str(RunStatus.FINALISED)` is `"finalised"`, so a status read from JSON compares equal to the member. `RunResult.status` and the daemon's status answers use it.

### `Decision`

```python
Decision.CONTINUE | Decision.FINALISE_RUN | Decision.CANCEL_OTHERS | Decision.PAUSE_AWAIT_INPUT
```

The verdict a TerminationPolicy returns each cycle. `CONTINUE` does nothing. `FINALISE_RUN` ends the run. `CANCEL_OTHERS` cancels every live Producer except the one that emitted the event just appended, and the run goes on. `PAUSE_AWAIT_INPUT` halts the run in a state `Topology.resume` can continue.

## Views

### `kind_buffer`

```python
kind_buffer(of, name=None) -> View[tuple[E, ...]]
```

Every event of the Struct type `of`, in order, decoded to a tuple of that Struct. It holds all of them for the run's lifetime and decodes them at each read, so a Predicate that reads it on each event costs time proportional to the history per event. Use `kind_count` or `kind_latest` for a high-volume kind. The View's name derives from the type (`kind-buffer-candidate`) unless `name` pins it, as for each View below.

### `kind_count`

```python
kind_count(of, name=None) -> View[int]
```

The number of events of the Struct type `of`.

### `kind_latest`

```python
kind_latest(of, name=None) -> View[E | None]
```

The latest event of the Struct type `of`, or `None` before the first.

### `producer_buffer`

```python
producer_buffer(producer, name=None) -> View[tuple[Out, ...]]
```

Every event the Producer `producer` emitted, in order, each decoded to its own Struct. The same memory and reading cost as `kind_buffer`.

### `started_completed_counts`

```python
started_completed_counts(name=None) -> View[InstanceCounts]
```

Per Producer kind, how many instances have started and how many have ended. It is the basis of progress-gating Predicates: a cohort has finished when `ended` meets `started`.

### `InstanceCounts`

```python
InstanceCounts(started, ended)
```

The value of `started_completed_counts`: two `Counter`s by Producer kind. An instance has ended when it completed, failed or was cancelled.

### `BufferView`

Deprecated: use `producer_buffer`. The projection class of the old `View` form that holds the payloads one Producer kind emitted.

### `KindBuffer`

Deprecated: use `kind_buffer`. The projection class of the old `View` form that holds the payloads of one kind.

### `KindCount`

Deprecated: use `kind_count`. The projection class of the old `View` form that counts the events of one kind.

### `PerKindLatest`

Deprecated: use `kind_latest`. The projection class of the old `View` form that holds the latest payload of one kind.

### `StartedCompletedCounts`

Deprecated: use `started_completed_counts`. The projection class of the old `View` form whose value is the mapping `{"started": {kind: n}, "ended": {kind: n}}`.

### `Join`

```python
Join(on, view, count, key=<whole view>)
```

A named fan-in: a group is ready when `count` events of type `on` have arrived in `view`. `key` groups the payloads; left out, the whole View is one group. Both methods take the `Ctx` a Trigger's callbacks receive: `.ready(c)` answers whether the group of the event that fired has reached `count`, and `.group(c)` gives that group's events in the View's order. A Join is a View plus a Predicate over public interfaces and adds no kernel primitive.

## Predicates and termination

### `completed`

```python
completed(producer) -> Predicate[TermContext]
```

A Predicate over the `TermContext` that is true when a Producer completes. It compares the `producer.kind` of a `substrate.ProducerCompleted` event with the kind derived for `producer`, so the author types no kind string.

### `all_completed`

```python
all_completed() -> TerminationPolicy
```

Finalise at quiescence once every started Producer has ended. Not resumable: it cannot decide correctly across a pause. A pausable topology finalises on a process-local terminal such as `quiescence` instead.

### `all_of`

```python
all_of(*policies) -> TerminationPolicy
```

Finalise only when every composed policy agrees to finalise.

### `any_of`

```python
any_of(*policies) -> TerminationPolicy
```

Act on the first composed policy that returns a decision other than `CONTINUE`: finalise, cancel the others or pause.

### `cancel_all_others`

```python
cancel_all_others(when) -> TerminationPolicy
```

When `when(term_context)` holds, cancel every running Producer but the one that emitted the event just appended. The cancelled Producers emit `substrate.ProducerCancelled` and the run continues. Compose it with a finishing policy: `any_of(cancel_all_others(adjudicated), all_completed())`.

### `finalise_on`

```python
finalise_on(kind) -> TerminationPolicy
```

Finalise when the event just appended is of `kind`.

### `pause_await_input`

```python
pause_await_input(when, resume_condition) -> TerminationPolicy
```

When `when(term_context)` holds, pause the run and record `resume_condition`, a description of what the resuming event must be. `Topology.resume` continues it.

### `quiescence`

```python
quiescence() -> TerminationPolicy
```

Finalise when no Producer is running and no Trigger can fire. It sets no deadline; a time limit on one Producer is `Budget(wall_seconds=Cap(...))` on that Producer.

### `threshold_count`

```python
threshold_count(kind, n) -> TerminationPolicy
```

Finalise once `n` events of `kind` have been appended.

## Composition

### `input_producer`

```python
input_producer(*emits, name=None) -> Producer
```

A Producer through which events from outside a run reach its Bus. It yields the event it is started with: `runtime.start_producer(Initial(messages, Message(...)))` during a run, `topology.resume(record_root, Initial(messages, Message(...)))` after a pause, or `append_input(record_root, Initial(messages, Message(...)))` while no run goes on. `emits` lists the Struct types that may come from outside, and an event of another type is recorded as invalid, like that of any Producer. Its kind derives from them (`input-message`) unless `name` pins it.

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

Deprecated: use `topology_producer`. A Producer whose body runs an inner Runtime at its own record root and exports only the mapped inner kinds onto the outer Bus. `Embedded.of` builds one from an inner topology. Inner `substrate.*` kinds never cross unless an export rule maps them, and unmapped application kinds never cross. The outer record keeps one `ProducerFailed` carrying the inner run id if the inner run does not finalise normally (`EmbeddedRunFailedError`), and the inner record stays complete at its own root.

### `EmbeddedInput`

```python
EmbeddedInput(inner_root)
```

Deprecated: use `topology_producer`, whose `record_root` reads the place from any input. The typed input an Embedded Producer is fired with: the path of the inner record root. The outer `TriggerFired` records it, so the inner run is always citable from the outer record. Omitting it raises `InnerRootRequiredError`.

### `embedded_substrate`

```python
embedded_substrate(topology, *, exports=None, default_export=None, inner_poll_ms=5)
    -> Callable[[input], AsyncIterator[event]]
```

Deprecated: use `topology_producer`. The `start` callable `Embedded` wraps: it runs `topology` as an inner substrate and yields the translated outer events. `exports` maps an inner event Struct to an outer Struct type, or to an `(outer_type, transform)` pair. An outer Producer may not emit a `substrate.*` kind, so the inner `RunFinalised` crosses only through `default_export`, an author-named carrier Struct.

## Failure and home

### `on_failure`

```python
on_failure(body, *, emit) -> body
```

Wrap a Producer body so an exception it raises becomes one event, `emit(input, exc)`. Events the body yielded before raising pass through in order, the `emit` event follows them, and the wrapped body ends normally. It catches `Exception`, never `BaseException`, so cancellation passes through. Without it, an exception from a body becomes a `substrate.ProducerFailed` event.

### `describe_error`

```python
describe_error(exc) -> str
```

An exception as one line: `ExceptionType: message`, and for an exception with a `__cause__`, `; caused by` and the cause's line, to two levels. The text a `ProducerFailed.error` carries.

### `substrate_home`

```python
substrate_home() -> Path
```

The root of substrate's per-user state: `$SUBSTRATE_HOME` when set, else `~/.substrate`.

## Replay

### `replay`

```python
replay(record, level="1") -> ReplayResult
```

Replay a record at one honesty tier. Level `"1"` reconstructs state and counts frames. Level `"2"` also re-verifies the input hash of every `TriggerFired`. Level `"3a"` also checks the preconditions for native re-execution (every kind deterministic, replay ceiling `3a`) and reports the gate result without re-running. Level `"3b"` is not built and raises `NotImplementedError`. The whole record is read into memory; stream a very large one with `read_record` or `attach`. `record` is a `Record`, a path, or an iterable of envelope dicts. `docs/replay.md` states what each level does and does not prove.

### `assert_replayable`

```python
assert_replayable(record, level) -> ReplayResult
```

Run `replay` and raise `ReplayError` if the level is not honestly supported: a Level-2 hash mismatch or a failed Level-3(a) precondition. Returns the `ReplayResult` on success.

## The run record

### `Record`

```python
Record.open(path) -> Record
Record.of(source) -> Record
```

The typed read handle on a run record, opened once. `open` reads and verifies every recoverable frame and raises `RecordGapError` or `CRCMismatchError` for a lost or corrupt sealed segment. `of` accepts a `Record` (returned as given), a path (opened), or envelope dicts in hand. `events_raw()` yields every frame as written; `events(resolve_blobs=True)` yields typed `Event`s; `topology()` returns the topology manifest recorded at `RunStarted`; `explain(instance)` returns the `Explanation` of a Producer instance. Every record View below takes a `Record`, a path or an envelope iterable.

### `read_record`

```python
read_record(root, *, resolve_blobs=False) -> Iterator[dict]
```

Every recoverable envelope of the record at `root`, in seq order, as stored. With `resolve_blobs=True`, a blob stub payload is replaced by the payload it stands for. Readers that consume payload contents pass `True`; integrity readers keep the default and see the record as written. It streams, so it suits a record too large to materialise.

### `has_torn_tail`

```python
has_torn_tail(root) -> bool
```

True when the hot segment of the record at `root` is non-empty and does not end in a newline, which is what a writer killed mid-frame leaves. `False` for a record with no hot segment and for a clean one. It reads the file and changes nothing.

### `read_first_envelope`

```python
read_first_envelope(root) -> dict | None
```

The first envelope of the record at `root`, read from its first segment without reading the rest. `None` when the record has no segment, the first line is torn or fails its crc, or the frame's `seq` is not 0.

### `read_last_envelope`

```python
read_last_envelope(root) -> dict | None
```

The last complete, crc-valid envelope of the record at `root`, found from the newest segment backwards without reading the rest. `None` when the record holds no complete line or the last one fails its crc.

### `read_range`

```python
read_range(root, from_seq, to_seq, *, resolve_blobs=False) -> Iterator[dict]
```

The envelopes of the record at `root` with `from_seq <= seq <= to_seq`, in seq order. Sealed segments that lie wholly outside the range are skipped by their manifest bounds. A torn sealed segment raises `RecordGapError`, a corrupt one `CRCMismatchError`, and a hole in the sequence `RecordGapError`. With `resolve_blobs=True`, a blob stub payload is replaced by the payload it stands for.

### `resolve_blob_payload`

```python
resolve_blob_payload(payload, root) -> object
```

A payload as stored, made whole: a blob stub (`{"$blob": ..., "bytes": ...}`) is replaced by the JSON it stands for, read from the blob store under `root`; any other payload is returned as given. A stub whose blob is missing or fails its content hash raises from the blob store.

### `run_name`

```python
run_name(record_root) -> str | None
```

The name a run was started under, read from the `RunStarted` payload of the first frame at `record_root`. `None` when the record is unreadable, empty, does not open with `RunStarted`, or the run had no name.

### `terminal_output`

```python
terminal_output(record_root) -> object
```

The payload of the last application event of the record at `record_root`, skipping events in the reserved `substrate.` namespace. `None` when the record is unreadable or holds no application event.

### `attach`

```python
attach(root, *, poll_ms=100, resolve_blobs=False) -> LiveRecord
```

Open a read-only follower on a record that may still be growing. The follower takes no lock and never writes. `read_new()` returns the frames appended since the last call. `follow(until=None)` is a blocking generator that polls for growth and never stops on a frame kind by itself; the end of following is the caller's decision, through `until`, which stops after the first frame it accepts. `runs_seen` counts the `RunFinalised` frames read and `last_kind` is the kind of the last frame.

### `narrate`

```python
narrate(record, *, lifecycle=False) -> Iterator[NarrationLine]
```

Narrate a record beat by beat, in seq order. The lifecycle bracketing (`ProducerStarted`, `ProducerCompleted`, `InjectionApplied`) is left out unless `lifecycle=True`.

### `narration_summary`

```python
narration_summary(record) -> NarrationSummary
```

A digest of a record: whether it finalised, how many Producers ran, how many failed and which application events it produced. A finalised run with a nonzero failure count is a finalised but broken run, and the count makes that visible.

### `topology_graph`

```python
topology_graph(record) -> TopologyGraph
```

The static structure from the `RunStarted` manifest: Producer kinds as nodes, with what each emits and whether the run starts it at open, and Triggers and Routes as edges. Raises `RecordIncompleteError` when the record has no `RunStarted`.

### `run_graph`

```python
run_graph(record) -> RunGraph
```

The dynamic structure: every Producer instance with its spawn link, lifecycle span, status and emitted events, in spawn order, built from `TriggerFired` and the `ProducerStarted`, `ProducerCompleted`, `ProducerFailed` and `ProducerCancelled` events.

### `explain_producer`

```python
explain_producer(record, producer) -> Explanation
```

The typed cause of a Producer instance's existence: the `TriggerFired` that scheduled it, or the run open for an initial Producer, with its resolved-input hash. Raises `ProducerNotFoundError` when the instance has no firing on the record.

### `trace_ancestry`

```python
trace_ancestry(record, producer) -> tuple[Explanation, ...]
```

The spawn chain from `producer` up to the root, root last: index 0 is the Producer itself, each later entry its parent, ending at an initial Producer. A missing link raises `ProducerNotFoundError`.

### `view_at`

```python
view_at(record, seq, view) -> object
```

A View's value as observed at sequence `seq`: every matching event up to and including `seq` is folded into a fresh copy of the given View (Level-1 replay, truncated), and its `value()` returned. A projection of the old form is folded into as it is. Raises `SequenceOutOfRangeError` for a `seq` outside the record.

### `decisions_between`

```python
decisions_between(record, a, b) -> tuple[Event, ...]
```

Every runtime decision, meaning every `substrate.*` frame, with `a <= seq <= b`, in seq order. A Level-2 read with no re-execution. Raises `SequenceOutOfRangeError` when `a > b`.

### `first_divergence`

```python
first_divergence(rec_a, rec_b) -> Divergence | None
```

The first index at which two records' comparison sequences differ, or `None` when they are equivalent. The sequence is `(kind, canonical payload hash)` per frame in seq order, so `t`, run ids and per-run instance ids, which are supplementary metadata, never enter the comparison.

### `all_divergences`

```python
all_divergences(rec_a, rec_b, name_map=None) -> list[FrameDiff]
```

Every frame difference between two records of one topology, in seq order. `name_map` is an old-to-new name map applied to record A's topology names before comparison, for records that straddle a rename; `load_name_map(path)` reads one from a file.

### `RUN_FINALISED`

```python
RUN_FINALISED = "substrate.RunFinalised"
```

The `kind` of the frame that ends a run. A run writes exactly one, as its last frame, so a reader that follows a record and wants one run's end compares each envelope's `kind` with this name. A record that was resumed holds one per run, so seeing it does not mean no further run will start.

### `LIFECYCLE_KINDS`

The ordered tuple of reserved lifecycle kind strings emitted by the runtime. Import it from
`substrate`; it is the same vocabulary tuple used internally, not a separate definition.

### `RUN_STARTED`, `PRODUCER_STARTED`, `PRODUCER_COMPLETED`, `PRODUCER_FAILED`, `PRODUCER_CANCELLED`, `TRIGGER_FIRED`, `TERMINATION_MATCHED`

```python
RUN_STARTED = "substrate.RunStarted"
PRODUCER_STARTED = "substrate.ProducerStarted"
PRODUCER_COMPLETED = "substrate.ProducerCompleted"
PRODUCER_FAILED = "substrate.ProducerFailed"
PRODUCER_CANCELLED = "substrate.ProducerCancelled"
TRIGGER_FIRED = "substrate.TriggerFired"
TERMINATION_MATCHED = "substrate.TerminationMatched"
```

The `kind` of each lifecycle frame the runtime writes, beside `RUN_FINALISED`. A reader compares an envelope's `kind` with one of these names. `RunStarted`, `ProducerCompleted`, `ProducerFailed` and `ProducerCancelled` below are the payload structs of four of them; the other three carry payloads substrate does not export.

### `RunStarted`

```python
RunStarted(run_id, topology, baseline, config, name=UNSET, previous_run_id=UNSET)
```

The payload of the first frame of a run: its id, the recorded topology manifest, the baseline and config, the name it was started under and, for a run that follows another on the same record, `previous_run_id`.

### `ProducerCompleted`

```python
ProducerCompleted(producer)
```

The payload that says one Producer instance ended normally; `producer` is its `ProducerRef`.

### `ProducerFailed`

```python
ProducerFailed(producer, error, inner_run_id=UNSET, budget_exceeded=UNSET)
```

The payload that says one Producer instance raised: `error` holds the exception as `describe_error` writes it, `inner_run_id` the failed inner run of an Embedded Producer, and `budget_exceeded` the cap that was breached when a budget ended it.

### `ProducerCancelled`

```python
ProducerCancelled(producer, cause=UNSET, caller=UNSET)
```

The payload that says one Producer instance was cancelled, with the `cause` and the `caller` that asked when they are known.

## Supporting types

### `Initial`

A Producer and the input it starts with, listed in `Topology(initial=...)`; defined in `substrate.topology`.

### `Slot`

A typed Route target that a Trigger's `input` mapping reads as `ctx[slot]`; defined in `substrate.route`.

### `Ctx`

What a Trigger's `when` and `input` callbacks receive: the firing event, its `seq` and `producer`, and View and Slot values by index; defined in `substrate.trigger`.

### `Budget`

The resource caps of one Producer (`Producer(budget=...)`), each axis a `Cap` or `None`; defined in `substrate.producer`.

### `Cap`

One ceiling in a `Budget`: a `limit` and the `reason` recorded when it is breached; defined in `substrate.producer`.

### `Once`

The Trigger firing policy that fires on the first satisfaction only; defined in `substrate.trigger`.

### `PerEvent`

The Trigger firing policy that fires on every satisfying event; defined in `substrate.trigger`.

### `PerKey`

The Trigger firing policy that fires once per distinct key a function extracts from the event; defined in `substrate.trigger`.

### `WhileTrue`

The Trigger firing policy that fires continuously while the predicate holds, throttled by a cooldown; defined in `substrate.trigger`.

### `LiveRecord`

The read-only follower `attach` returns; defined in `substrate.record.live`.

### `ReplayResult`

The outcome `replay` and `assert_replayable` return: the level run, frame counts, any hash mismatches and the Level-3(a) gate result; defined in `substrate.record.replay`.

### `NarrationLine`

One beat `narrate` yields, with its `seq`, raw `kind` and rendered `text`; defined in `substrate.record.projections.narration`.

### `NarrationSummary`

The digest `narration_summary` returns; defined in `substrate.record.projections.narration`.

### `RunGraph`

The dynamic graph `run_graph` returns: each Producer instance with its status and the edges that caused it; defined in `substrate.record.projections.graph`.

### `Explanation`

The typed cause `explain_producer` returns: the TriggerFired that scheduled an instance and the events that drove it; defined in `substrate.record.read_model`.

### `TopologyGraph`

The static structure `topology_graph` returns: Producer nodes, Trigger and Route edges, View names; defined in `substrate.record.projections.graph`.

### `BlobRef`

The reference a blob stub on disk stands for: `sha256` (`"sha256:<hex>"`) and `bytes`; the value `BlobStore.put` returns and `BlobStore.get` takes. Defined in `substrate.event`.

### `BlobStore`

```python
BlobStore(root)
```

The content-addressed store of a record's blobs: payloads whose canonical encoding is over `BLOB_THRESHOLD_BYTES`, and images the tools read, under `<root>/blobs/sha256/`. `put(data) -> BlobRef` writes the bytes durably before returning and skips a write whose hash is already stored; `get(ref) -> bytes` reads them back and raises `CRCMismatchError` when the bytes no longer hash to the reference. Defined in `substrate.record.blobstore`.

### `BLOB_THRESHOLD_BYTES`

```python
BLOB_THRESHOLD_BYTES = 64 * 1024
```

The size above which a payload's canonical encoding is written to the blob store and a stub is framed in its place.

### `ViewName`

A `NewType` over `str` for the derived name of a View (`kind-buffer-candidate`). Defined in `substrate.view`.

### `Fragment`

```python
Fragment(producers=(), views=(), triggers=(), routes=())
```

Deprecated: use a `Topology` without an initial Producer, and `Topology(includes=...)`. An arrangement without initial Producers or a termination policy, for composing into a `Topology`. `namespaced(member)` returns it with every Producer, View, Trigger and Route given the enum member's value as its namespace. `Topology.as_fragment()` returns one. Defined in `substrate.topology`.

## Errors

Every error on this page derives from `SubstrateError`. `InnerRootRequiredError` is also a `ValueError`, and `RecordNotAtRestError` is also a `RuntimeError`.

### `SubstrateError`

The base of the errors below that derive from it.

### `BusLockedError`

A persistent record root is already locked by another runtime. Carries the advisory lock contents: pid, hostname, start time.

### `CRCMismatchError`

A frame's recomputed crc32 does not match the stored one: a torn write.

### `SegmentDamagedError`

A `CRCMismatchError` for a line that fails its checksum with a good line after it in a segment: damage, not a torn tail. Carries `segment`, `line` (zero-based, or `None` when the read began mid-file), `expected_seq`, and `frames` and `cut`, the frames before the damage and the byte offset where they end. The file is not changed. Raised by `read_record`, `Runtime.run` and `Runtime.resume` on an existing record, and `append_input` and `append_at_rest` for the open segment.

### `EmbeddedRunFailed`

A deprecated alias of `EmbeddedRunFailedError`.

### `EmbeddedRunFailedError`

An embedded substrate's inner run did not finalise normally. Carries `inner_run_id` and `inner_root`. The outer runtime records one `ProducerFailed` for it.

### `FrameTooLargeError`

A framed event exceeds the frame limit. A payload that large belongs in the blob store.

### `FsyncError`

`fsync` failed and the medium cannot be trusted. The writer does not write `RunFinalised` on it; recovery reports the truncated tail.

### `InnerRootRequired`

A deprecated alias of `InnerRootRequiredError`.

### `InnerRootRequiredError`

An embedded substrate's resolved input did not carry `inner_root`. Raised inside the Embedded Producer, so it surfaces as a recorded outer failure.

### `InputTypeError`

A resolved Producer input contains a type outside the accepted set: raw bytes, handles, datetimes, arbitrary objects, mutable Structs or non-string mapping keys.

### `ProducerNotFound`

A deprecated alias of `ProducerNotFoundError`.

### `ProducerNotFoundError`

A provenance query named a Producer instance that is not in the record.

### `RecordGapError`

The reader found a hole in the seq sequence: a sealed segment was deleted, truncated or corrupted. A gap proves data loss, so the reader reports it and does not fold it away.

### `RecordIncompleteError`

A record has no terminal `RunFinalised`, for example because it was torn at some seq.

### `RecordNotAtRestError`

`append_input` found no record, or one whose last event is neither a pause nor `RunFinalised`: a run is live there, or its writer died mid-run.

### `ReentrantAppendError`

A submit was reached synchronously from inside the append cycle, from a View, Predicate, input builder or transform. A programming error.

### `RegistrationError`

A topology is malformed, raised at build time before any run; also raised by `Runtime.start_producer` and `append_input` for an input that cannot be recorded, and for an external event whose kind is reserved or whose payload is not canonical.

### `ReplayError`

A replay precondition failed, or the requested level is unsupported for the record.

### `SequenceOutOfRange`

A deprecated alias of `SequenceOutOfRangeError`.

### `SequenceOutOfRangeError`

A `view_at` or `decisions_between` query named a sequence number outside the record.

### `TornFrameError`

A frame line is unparseable, is missing its crc or has no canonical encoding: the cut point of recovery.

### `UnsupportedFrameVersion`

A deprecated alias of `UnsupportedFrameVersionError`.

### `UnsupportedFrameVersionError`

A frame's schema version is newer than this reader supports. Names the kind, the version the frame carries and the version supported. The reader refuses and does not reinterpret.

### `UnsupportedPlatformError`

A correctness primitive is unavailable on this platform, for example persistent records on Windows. Raised at configuration time.
