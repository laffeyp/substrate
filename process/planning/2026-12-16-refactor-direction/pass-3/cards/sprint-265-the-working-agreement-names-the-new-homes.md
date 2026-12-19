---
id: 265
status: pending
phase: 3
pass_kind: docs
---

# Sprint 265 — the working agreement names the homes pass 3 leaves

## scope

Every row and paragraph of `process/WORKING_AGREEMENT.md` that names a module, a class or an error this pass moves, renames or removes gives the name and the place it has after card 246. Each new private module of the parts has a row, so the registry says which file owns what.

## prerequisites

- 002, 006, 009, 080 (the record and the kinds)
- 061–079 (the modules of the parts)
- 122–134, 137, 142–146, 149, 150, 154, 161 (the modules of the run)
- 201, 205 (rename the errors of the models and the tools)
- 223, 225 (the best-of-N loop)
- 244–246 (remove the `Registration`)
- 264 (marks `Subscription` deprecated)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`, hard rule 7
- `process/WORKING_AGREEMENT.md`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No row but those below changes, and no paragraph outside the registries and the bridge mappings but the one on boundary B1.
- `process/BLACKBOARD.md` does not change.

## artifact contract

### Files created

- `process/archive/WORKING_AGREEMENT-2026-12-18-before-pass-3-homes.md`

### Files modified

- `process/WORKING_AGREEMENT.md`

### Edits

First, the file's own rule: "A large change to a record or reference file puts the prior version in `process/archive/` under a dated name."

```sh
cp process/WORKING_AGREEMENT.md process/archive/WORKING_AGREEMENT-2026-12-18-before-pass-3-homes.md
```

Then every edit below, in `process/WORKING_AGREEMENT.md`. Line numbers are those of the file at `09bec2f0`, which no earlier card of the pass changes. Where an old block is a part of a line, the rest of the line stays.

**Line 59, the end of the line.** Old:

```
A frame becomes an Event by `msgspec.convert(frame, Event)`. Writes no state. |
```

New:

```
A frame becomes an Event by `msgspec.convert(frame, Event)`. `Subscription` is deprecated; only the old form of a View uses it. Writes no state. |
```

**Lines 61–70, ten whole rows.** Old:

```
| Typed topology declaration (`Body`, `Producer[In,Out]`, `View[T]`, `Predicate[E]`, `Ctx[E]`, `Trigger[E,In]`, `Route[E,S]`, `Slot[S]`, `Initial`, `Fragment`, `Topology`, the identifier `NewType`s) | `substrate/{producer,view,predicate,trigger,topology}/definition.py`; `Ctx` in `substrate/trigger/context.py`; `Route` and `Slot` in `substrate/route/route.py` | The frozen typed declaration pieces, added beside the builder (card 365, refactor stage 3). `Topology.__call__` translates the declaration onto today's `TopologyBuilder`, so `Runtime.run(topology)` is unchanged; the declaration holds no run state. Not exported from `api.py` until each type is finished (stage 5+). |
| `Initial`, `Fragment`, `Topology`, its lowering to a `Registration` (`to_registration`) and its description (`describe`) | `substrate/topology/definition.py` | Hides how a frozen declaration lowers to the run structure, which malformed declarations it refuses at build time, and what a `TopologyManifest` says of its parts (schemas without descriptions, fingerprints, export maps). Writes no state (a fresh View and firing policy are minted per run; B12, sprint 104). |
| `Registration` with `ProducerKindReg`, `TriggerReg`, `RouteReg`, `InitialReg`; `Budget`, `Cap`; `RegistrationError`; `Registrable` | `substrate/topology/registration.py`; `RegistrationError` in `substrate/exceptions.py` | Hides the shape of the run structure the runtime drives (`Registration.external_kinds`: the wire names of the kinds the topology declares `external`, which `substrate validate` admits as Trigger and Route subscriptions; sprint 121); `Registrable` names the two methods the Runtime calls on a Topology, `to_registration` and `describe`. Writes no state (B12, sprint 104; the name registry went in B18). |
| `Runtime`, the run's lifecycle and the writer loop | `substrate/runtime/execution.py` | Single writer: lock, record writer, sidecars, the Bus and supervisor, `run`, `resume`, `inject_event`, `cancel_producer`; builds `RunStarted` from the Topology's description, the baseline and its own settings; writes the phase and run id, and the Bus's restored counts. `RunResult` is in `run_result.py`, the at-rest append in `external_event.py`, how the run ends in `run_terminator.py` (sprint 118). |
| How a run ends: `RunTerminator` (`consult`, `fail_stuck_quiescent`, `record_kernel_error`) | `substrate/runtime/run_terminator.py` | Hides the decision of how the run ends: the TerminationPolicy consultation, the stuck-quiescent guard, the kernel-error terminal frame; writes the finalisation payload (`final_payload`, read into `RunResult`), and through its Runtime reference the phase, which stays on the Runtime because the Bus reads it. The events are built in `run_finalisation.py` (B11, sprint 118). |
| A run's terminal events (`build_termination_matched`, `build_finalisation`, `build_kernel_error_finalised`, `build_stuck_quiescent_finalised`) | `substrate/runtime/run_finalisation.py` | What `TerminationMatched` and `RunFinalised` carry, and the kernel-error and stuck-quiescent failures; writes no state (sprint 100). |
| A run's opening (`opening_frames`, `restore_run`, `fold_views`) | `substrate/runtime/run_start.py` | The frames a fresh run opens with, and what a resumed run restores from the record's latest run (kind counts, started/ended totals, run id, name, whether it finalised, so a resume after `RunFinalised` opens the next run with counts at zero); writes no state of its own (sprint 100, B9). |
| The Bus (`Bus`): admission, submission, the six-step cycle, the control queue, the one append path | `substrate/bus/bus.py` | Single writer; bounded inbox (credit semaphore). Dispatch is `subscription_index.py`, trigger evaluation `trigger_firing.py`, input canonicalisation `producer_input.py` (B5), payload resolution `payload_resolution.py` (sprint 119). |
| Firing policies (`Once`, `PerEvent`, `PerKey`, `WhileTrue`), cooldowns (`Logical`, `WallClock`) | `substrate/trigger/definition.py` | Tech §10. |
| Standard Views (`BufferView`, `KindBuffer`, `KindCount`, `PerKindLatest`, started/completed counts) and `kind_buffer` | `substrate/view/standard.py` | F-VIEW-2. Each View writes its own fold (B4). |
```

New:

```
| The parts a Topology is declared from (`Body`, `Producer[In,Out]`, `Budget`, `Cap`; `View[T]`; `Predicate[C]`, `completed`; `Trigger[E,In]`, `Ctx[E]`; `Route[E,S]`, `Slot[S]`; the identifier `NewType`s) | `substrate/producer/producer.py`; `substrate/view/view.py`; `substrate/predicate/predicate.py`; `substrate/trigger/trigger.py`, with `Ctx` in `substrate/trigger/context.py`; `substrate/route/route.py` | What each part is and what it listens to (`on`). One declaration serves many runs: a run takes its own View from `View.for_new_run` and its own body from `Producer.body_for_run`. The `definition.py` beside the first four is their old path, kept until pass 6. |
| `Topology` (`bus`, `validate`, `bodies_for_run`, `manifest`, `run`, `resume`, `includes`, `namespaced`), `Initial`, and the deprecated `Fragment` | `substrate/topology/topology.py` | Hides which arrangements are malformed and where each is refused, what a `TopologyManifest` says of the parts (schemas without descriptions, fingerprints, export maps), and how Topologies are composed. A Trigger or Route may listen to what a Producer or the run itself emits. Writes no state. `topology/definition.py` is the old path; `topology/builder.py` holds the deprecated `TopologyBuilder`. |
| `Runtime` and `RunOptions`, the machinery under `Topology.run` | `substrate/topology/runtime.py` | The lock, the record writer, the sidecars, the writer loop and the close of one run; `start_producer`, `cancel_producer` and `live_instances` for code that reaches a live run; builds `RunStarted` from the Topology's manifest, the baseline and its own settings. `substrate/runtime/execution.py` is the old path. |
| How a run ends: `Terminator` (`consult`, `fail_stuck_quiescent`, `finalisation_payload`) | `substrate/termination/terminator.py` | Hides how a Decision of the TerminationPolicy is carried out on the open Bus, what `TerminationMatched` and `RunFinalised` carry, and the stuck-quiescent failure; writes the finalisation payload. |
| How a run opens: `initial_start`, `restore_run`, `RestoredRun` | `substrate/topology/run_start.py` | The start of an initial Producer, and what a resumed run restores from the record's latest run (kind counts, run id, name, whether it finalised, so a resume after `RunFinalised` opens the next run with counts at zero); writes no state. |
| `Bus`, the part a Topology holds | `substrate/bus/bus.py` | Which Producers write to it and which Views, Triggers and Routes it gives each event to; `open` gives the `OpenBus` of one run. Writes no state. |
| `OpenBus`, the Bus during one run: admission, submission, the append cycle, the control queue, the one append path | `substrate/bus/open_bus.py` | Single writer; bounded inbox (credit semaphore). Writes the sequence counter, the phase, the last event, the staged messages and the counts, and reads no Runtime. |
| `RunStatus`, `RunPhase` | `substrate/bus/phase.py` | The phase a run is in and the status its record shows; writes no state. |
| Firing policies (`Once`, `PerEvent`, `PerKey`, `WhileTrue`), cooldowns (`Logical`, `WallClock`) | `substrate/trigger/trigger.py` | Tech §10. |
| Standard Views (`kind_buffer`, `kind_count`, `kind_latest`, `producer_buffer`, `started_completed_counts`, with `InstanceCounts`), and the deprecated projections (`BufferView`, `KindBuffer`, `KindCount`, `PerKindLatest`, `StartedCompletedCounts`) | `substrate/view/standard.py` | F-VIEW-2. Each function returns a `View` with its own fold. |
```

**Line 75, the end of the line.** Old:

```
One schema for writer and reader; `Topology.describe` builds it. |
```

New:

```
One schema for writer and reader; `Topology.manifest` builds it. |
```

**Line 78, a part of the line.** Old:

```
The written `__all__` (84 names, the package's only public surface) and `__version__`;
```

New:

```
The written `__all__` (the package's only public surface) and `__version__`;
```

**Line 83, the beginning of the line.** Old:

```
| Shared best-of-N + correction LOOP BUILDER: `best_of_n_fragment(...)` |
```

New:

```
| Shared best-of-N + correction LOOP BUILDER: `best_of_n_topology(...)`, a Topology with no initial Producer, for another to include (`best_of_n_fragment` is its deprecated alias) |
```

**Line 85, a part of the line.** Old:

```
Best-of-N code generation composed from `best_of_n_fragment`, validated by a real gate;
```

New:

```
Best-of-N code generation that includes `best_of_n_topology`, validated by a real gate;
```

**Line 111, a part of the line.** Old:

```
`tests/producer/`, `tests/event/`, `tests/route/`, `tests/topology/` (with `typed_topology_negatives.py`),
```

New:

```
`tests/producer/`, `tests/event/`, `tests/view/`, `tests/predicate/`, `tests/trigger/`, `tests/route/`, `tests/termination/`, `tests/bus/`, `tests/topology/` (with `typed_topology_negatives.py`),
```

**Line 115, a part of the line.** Old:

```
(the first three, in that order); `substrate/runtime/payload_resolution.py`; `substrate/runtime/execution.py` (`BUDGET_US`, `HYSTERESIS_K`);
```

New:

```
(the first three, in that order, with `BLOB_THRESHOLD_BYTES` in the first); `substrate/topology/runtime.py` (`BUDGET_US`, `HYSTERESIS_K`);
```

**Line 116, a part of the line.** Old:

```
`is_reserved`, `lifecycle_schema`, `FAILURE_KINDS`, `InvalidReason`, `RunFailureReason`, `EncodingFailure`, `RunStatus`, `RunPhase`) | `substrate/event/kinds.py` (the first six);
```

New:

```
`is_reserved`, `lifecycle_schema`, `recorded_kind`, `recorded_kinds`, `sources_in`, `FAILURE_KINDS`, `InvalidReason`, `RunFailureReason`, `EncodingFailure`) | `substrate/event/kinds.py` (the first nine);
```

**Line 116, the end of the line.** Old:

```
`EncodingFailure` in `substrate/encoding.py`; `RunStatus` and `RunPhase` in `substrate/runtime/run_result.py` | Writes no state (B1). |
```

New:

```
`EncodingFailure` in `substrate/encoding.py` | `recorded_kind` is the one rule for the kind an event type is recorded under, and `sources_in` the one for what a part's `on` names. Writes no state (B1). |
```

**Line 117, the whole row.** Old:

```
| The naming rule (`kebab`, `_wire_kind`, `ViewName`, `TriggerId`, `RouteId`, `ProducerKind`) | `substrate/utils.py` (`kebab`); `_wire_kind` in `substrate/topology/definition.py`; each id type in its part's module: `view/definition.py`, `trigger/definition.py`, `route/route.py`, `producer/definition.py` | Writes no state (B1). |
```

New:

```
| The naming rule (`kebab`, `ViewName`, `TriggerId`, `RouteId`, `ProducerKind`) | `substrate/utils.py` (`kebab`); each id type in its part's module: `view/view.py`, `trigger/trigger.py`, `route/route.py`, `producer/producer.py` | Writes no state (B1). |
```

**Line 119, a part of the line.** Old:

```
Hides the fsync policy, `F_FULLFSYNC`, the roll threshold; writes the segment files,
```

New:

```
Hides the fsync policy, `F_FULLFSYNC`, the roll threshold and which value goes to the blob store (`offload`); writes the segment files,
```

**Lines 125–132, eight whole rows.** Old:

```
| Composition: `Embedded` (satisfies `EmbeddedShape` in `producer/definition.py`), `EmbeddedSubstrate`, `EmbeddedInput`, `embedded_substrate`, `EmbeddedRunFailed` | `substrate/producer/embedded.py`; `EmbeddedRunFailed` in `substrate/producer/exceptions.py` | An inner run inside a Producer, exported onto the outer Bus; writes the inner record through its Runtime (tech §20, B4). |
| The Protocols the runtime drives: `ProducerShape`, `ViewShape`, `EmbeddedShape`, `ProducerFactory` | `substrate/producer/definition.py` (the three Producer types); `ViewShape` in `substrate/view/definition.py` | Write no state (B4, B15). |
| `SubscriptionIndex` | `substrate/runtime/subscription_index.py` | How an event finds its subscribers (by kind and producer, in registration order); writes its own buckets, built once (B5). |
| `Firing` | `substrate/runtime/trigger_firing.py` | When a Trigger fires (quarantine, cooldown, admission) and what a raising or slow Predicate costs; writes the six firing fields, and the Bus's queues only through the callables it is given (B5). |
| `producer_input` | `substrate/runtime/producer_input.py` | How a resolved input is made canonical once (inline or blob, hash, isolated copy); writes no state (B5). |
| `Emission`, `ExternalEmission`, `ResolvedEvent`, `resolve_pending`, `resolve_lifecycle`, `offload_payload` | `substrate/runtime/payload_resolution.py` | How a message off the inbox (a Producer's emission, an outside event or a lifecycle Struct) becomes an event's kind, schema, producer and payloads: Producer emissions validated against their registered kinds and schemas (an invalid one becomes `ProducerEmittedInvalidEvent`), and oversized payloads written to the blob store with a `BlobRef` on disk and the full data in memory; writes no state but the blob store (sprint 119). |
| `RunResult`, `current_record_root`, `CURRENT_RUNTIME` | `substrate/runtime/run_result.py` | The shape `run()` and `resume()` return, and the ambient read of the current run; the Runtime sets the context variable (B11). |
| `ExternalEvent`, `append_at_rest`, `RecordNotAtRestError` | `substrate/runtime/external_event.py`; `RecordNotAtRestError` in `substrate/runtime/exceptions.py` | What an event from outside the topology must be (`ExternalEvent`: not a reserved kind, canonical; built by `resume`, `inject_event` and `append_at_rest`), and how it is appended to a record at rest under its lock: after a pause the event and the pause restated, after a `RunFinalised` the next run's `RunStarted`, the event and a pause; writes those frames (B11, B10, B9). |
```

New:

```
| `input_producer`, through which an event from outside a run reaches its Bus | `substrate/producer/input_producer.py` | A Producer that yields the event it is started with, by `Runtime.start_producer` during a run or `Topology.resume` after a pause; writes no state. |
| A Topology run inside a Producer: `topology_producer`, `TopologyProducer`, `Export` | `substrate/producer/topology_producer.py`; `EmbeddedRunFailedError` in `substrate/producer/exceptions.py` | How an inner run is followed and which of its events cross to the outer Bus; the inner record is written by the inner run. |
| The deprecated embedding: `Embedded`, `EmbeddedSubstrate`, `EmbeddedInput`, `embedded_substrate` | `substrate/producer/embedded.py`; `InnerRootRequiredError` in `substrate/producer/exceptions.py` | The form `topology_producer` replaces; pass 6 removes it (tech §20). |
| `ViewShape`, the projection that the old form of a View makes | `substrate/view/view.py` | Writes no state; pass 6 removes it. |
| `Dispatch` | `substrate/bus/dispatch.py` | How an event finds the Views, Triggers and Routes that listen to it (by kind, and a View also by Producer, in declared order); writes its own tables, built once. |
| `Firing`, one Trigger during one run | `substrate/trigger/firing.py` | When the Trigger fires (quarantine, cooldown, admission) and what a raising or slow Predicate costs; answers an event with a `ProducerStart`, a recorded failure or nothing, and writes only its own state. |
| `ProducerStart`, `prepare_start` | `substrate/producer/start.py` | How the start of one Producer instance is recorded and its input made canonical once (inline or blob, hash, isolated copy); writes no state but the blob store. |
| `ProducerSupervisor` | `substrate/producer/supervisor.py`; `EventCapExceededError` in `substrate/producer/exceptions.py` | Owns the task of every Producer instance of a run: its start, its Budget, its cancellation and its end; writes its table of tasks. |
| `Emission`, `ExternalEmission`, `ResolvedEvent`, `resolve`, `resolve_lifecycle`, `resolve_external` | `substrate/bus/resolution.py` | How a message off the inbox (a Producer's emission, an outside event or a lifecycle Struct) becomes an event's kind, schema, producer and payloads: an emission is checked against the `emits` of its Producer, and an invalid one becomes `ProducerEmittedInvalidEvent`. Writes no state; `RecordWriter.offload` writes the blobs. |
| `RunResult`, `current_record_root`, `CURRENT_RUNTIME` | `substrate/topology/run_result.py` | The shape `run()` and `resume()` return, and the ambient read of the current run; the Runtime sets the context variable. `substrate/runtime/run_result.py` is the old path. |
| The deprecated outside events: `ExternalEvent`, `append_at_rest`, `RecordNotAtRestError` | `substrate/runtime/external_event.py`; `RecordNotAtRestError` in `substrate/runtime/exceptions.py` | The form `input_producer` replaces. What an event without a Producer must be (`ExternalEvent`: not a reserved kind, canonical; built by `Runtime.resume`, `inject_event` and `append_at_rest`), and how it is appended to a record at rest under its lock: after a pause the event and the pause restated, after a `RunFinalised` the next run's `RunStarted`, the event and a pause; writes those frames. |
```

**Line 140, the beginning of the line.** Old:

```
| What a tool is to the loop (`Tool`, `ToolContext`, `ToolCancelled`) and
```

New:

```
| What a tool is to the loop (`Tool`, `ToolContext`, `ToolCancelledError`) and
```

**Line 140, a part of the line.** Old:

```
`substrate/tools/tool.py`; `ToolCancelled` in `substrate/tools/exceptions.py`;
```

New:

```
`substrate/tools/tool.py`; `ToolCancelledError` in `substrate/tools/exceptions.py`;
```

**Line 153, a part of the line.** Old:

```
`VisionCapable`, `IntrospectionUnavailable`, `ContextLengthUnknown` |
```

New:

```
`VisionCapable`, `IntrospectionUnavailableError`, `ContextLengthUnknownError` |
```

**Line 156, a part of the line.** Old:

```
`RateLimitedResponder`, `ProviderRateLimited` | `substrate/models/rate_limit.py`; `ProviderRateLimited` in
```

New:

```
`RateLimitedResponder`, `ProviderRateLimitedError` | `substrate/models/rate_limit.py`; `ProviderRateLimitedError` in
```

**Line 162, a part of the line.** Old:

```
so `INJECTED_EVENT_KINDS` declares it for readers of the registration;
```

New:

```
so `INJECTED_EVENT_KINDS` declares it for readers of the Topology;
```

**Line 201, a part of the line.** Old:

```
topology's own `producer_kind(schemas=[...])` calls; reserved namespace enforced in `substrate/topology/definition.py` |
```

New:

```
the `emits` of the topology's own Producers; reserved namespace enforced in `substrate/topology/topology.py` |
```

**Line 206, a part of the line.** Old:

```
typed `ContextLengthUnknown` and `IntrospectionUnavailable` errors)
```

New:

```
typed `ContextLengthUnknownError` and `IntrospectionUnavailableError` errors)
```

**Line 241, a part of the line.** Old:

```
A tag with no matching key raises `ContextLengthUnknown` (typed),
```

New:

```
A tag with no matching key raises `ContextLengthUnknownError` (typed),
```

**Line 244, a part of the line.** Old:

```
connection refused (daemon down) → typed `IntrospectionUnavailable` (fallback to config table); 404 (unknown tag) → typed `ContextLengthUnknown`; malformed body → typed `IntrospectionUnavailable`.
```

New:

```
connection refused (daemon down) → typed `IntrospectionUnavailableError` (fallback to config table); 404 (unknown tag) → typed `ContextLengthUnknownError`; malformed body → typed `IntrospectionUnavailableError`.
```

**Line 261, a part of the line.** Old:

```
surfaces as a typed exception (`ProviderRateLimited`) the runner catches
```

New:

```
surfaces as a typed exception (`ProviderRateLimitedError`) the runner catches
```

### Content assertions

- `sh -c 'git show HEAD:process/WORKING_AGREEMENT.md | cmp - process/archive/WORKING_AGREEMENT-2026-12-18-before-pass-3-homes.md'`, run before the commit
- `sh -c '! grep -nE "ProviderRateLimited\`|IntrospectionUnavailable\`|ContextLengthUnknown\`|ToolCancelled\`|EmbeddedRunFailed\`" process/WORKING_AGREEMENT.md'`
- `sh -c '! grep -nE "to_registration|KindReg|TriggerReg|Registrable|EmbeddedShape|ProducerShape|SubscriptionIndex|RunTerminator|_wire_kind|resolve_pending|runtime/(payload_resolution|subscription_index|trigger_firing|producer_input|run_start|run_terminator|run_finalisation)" process/WORKING_AGREEMENT.md'`
- `sh -c 'for module in bus/bus bus/dispatch bus/open_bus bus/phase bus/resolution event/kinds producer/embedded producer/exceptions producer/input_producer producer/producer producer/start producer/supervisor producer/topology_producer predicate/predicate route/route termination/terminator topology/run_result topology/run_start topology/runtime topology/topology trigger/context trigger/firing trigger/trigger view/standard view/view; do grep -qF "substrate/$module.py" process/WORKING_AGREEMENT.md && test -f "src/substrate/$module.py" || exit 1; done'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 11: each row says what its module hides.
- 16: the count of public names goes, because `substrate.__all__` gives it.
- 17: a module is named by the path that defines it, and an old path is called one.

## done criteria

A reader of the registry finds every type of the parts and of a run in the file that defines it.

## notes

This is hard rule 7 of the kit, the canonical home registry. The rows come from the lists "for the cards that close the pass" in the four earlier decks. Five more were found by searching the file for every name the pass removes or renames: line 83 and line 85 (the loop's name), line 111 (the new test folders), line 162 (the registration's readers) and line 261 (the rate limiter's error).

The row of the `Registration` goes without one in its place. `Budget` and `Cap` are in the row of the parts; `RegistrationError` is in `substrate/exceptions.py`, which line 115 names.

Line 412 speaks of the authorized removal of "Registration, Fragment and redundant core representations". It records a ruling and stays, as do line 270, on the `Budget`, and the dated entries of the hand-author log.

Line 190 names the kernel `Runtime`, which still writes a session's record.

The file holds no test and no tool reads it, so the third assertion checks that each module a new row names is on disk.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file and the archived copy of it, one concept.
