# The form of pass 2: one representation of each thing

*2026-12-18. This file states how the code stands when pass 2 ends. It carries out pass 2 of `../PLAN-2026-12-16-refactor-direction-r4.md` by the rules of `standards/python-form.md`. Facts are taken from branch `pass2` at `67ae74b2`, the code pass 1 left. Where it differs from `../FORM-substrate.md`, which states the end of pass 1, this file governs. Card writers carry it out and do not choose between designs. Rule numbers are those of the standard.*

## What does not change

- The bytes of a run record: the same frames, kinds, schemas, payload keys and values.
- What live code receives. In a running topology, `Event.payload` is a dict of plain values, for a lifecycle event too. `view/standard.py`, `completed`, the example `pipeline.py` and the Views of substrate-ui read it as a dict.
- What the public readers return. `read_record`, `read_range`, `read_first_envelope`, `read_last_envelope`, `Record.events_raw`, `RunSpan.frames` and `LiveRecord` return frames as dicts, as written; technical spec §16 keeps that reader, and substrate-ui uses it. `Record.events` returns Events whose lifecycle payloads are Structs.
- Every name in `substrate.__all__`. A piece stays because it belongs in the design; a test that uses it is no reason.
-  `substrate.runtime.lifecycle_events` as an import path, which `substrate-ui/substrate_boundary.py:51` uses. Pass 5 moves that import and pass 6 removes the path.
- What pass 3 takes: the Bus's use of the Runtime's private fields, `Registration`, `Subscription`, `Firing`, the three copies of the inline-or-blob choice, the tuple `bus.scheduled` holds, and the View (`View`, `ViewShape`, `make`, `decode`).

## Files

- New: `src/substrate/event/lifecycle.py`.
- Reduced to a re-export of `event/lifecycle.py`: `src/substrate/runtime/lifecycle_events.py`.
- Deleted: `src/substrate/runtime/run_manifest.py`.

The structure test reads the tree in `../FORM-substrate.md`, and the commit hook runs it. The card that creates or deletes a module therefore changes that one line of the tree in the same commit. That line does not count toward the card's two files.

## 1. The Event (comment 6)

`Event` in `event/event.py` is the one form of an event inside the library. Its fields, their order and its constructor stay. `Event.from_envelope` and `build_envelope` go, the second from the face of `event/` too, and the NOTE on the envelope goes with them. Tests that call them, or that give `frame` a dict, change to the form that remains; in substrate-ui these are `test_turn_state_advance.py` and `test_session_turn_numbering.py` in `tests/orchestration/session/`, and `test_boot_scan_restart.py` and `test_lazy_turn_index.py` in `tests/orchestration/registry/`.

- **Encoding.** `record/framing.py` has `frame(event: Event) -> bytes`. It passes the Event to `to_canonical_builtins`, which already takes a Struct; this is the pipeline technical spec §4.1 states. Its two guards stay (no `crc` field, no field that sorts before `crc`). Their tests reach them with a subclass of `Event` that adds such a field.
- **Writing.** `RecordWriter.append(event: Event)` reads `event.seq`.
- **Decoding.** A frame read from disk becomes an Event by `msgspec.convert(frame, Event)`, in `Record.events`, `decisions_between` and `fold_views`. `Record.events` sets the typed payload with `msgspec.structs.replace`. `fold_views` converts each frame once, not once for each View.
- **The producer.** `ProducerRef` is the one form of a Producer's identity inside the library. `Emission.producer`, `Bus.submit_emission` and `ProducerSupervisor` hold a `ProducerRef`, not a dict. `Runtime.cancel_producer` still returns a dict; that is public.

## 2. The lifecycle events (comment 12)

`event/lifecycle.py` holds what `runtime/lifecycle_events.py` holds today: the twelve Structs, `TopologyManifest` with `Fingerprint`, `ProducerKindManifest`, `TriggerManifest` and `RouteManifest`, `INITIAL_TRIGGER_ID`, `RunFailureReason` and `LIFECYCLE_STRUCT_BY_KIND`. The NOTE at the top of the old file goes. Two names join them:

- `InvalidReason`, from `encoding.py`. It is the type of `ProducerEmittedInvalidEvent.reason`. In `runtime/` it would close a cycle: `event/` would import `runtime/`, whose face imports `event/`.
- `LifecycleEvent`, the union of the twelve Structs, written as `FiringPolicy` and `FsyncPolicy` are. `isinstance` accepts it.

`event/__init__.py` exports the names code outside `event/` uses. `runtime/__init__.py` no longer names them. Code in `src`, `tests`, `research` and `scripts` imports them from `event/lifecycle.py`.

`event/kinds.py` gains `lifecycle_schema(kind: str) -> str`, which returns `f"{kind}@{LIFECYCLE_SCHEMA_VERSION}"`. Every place that writes this string out calls it.

**Emitting.** Code that records a lifecycle event builds its Struct. No dict literal of a lifecycle payload remains in `src/substrate/bus` or `src/substrate/runtime`.

- The class `Lifecycle` goes. A lifecycle Struct is itself the message on the control queue and the inbox. Its kind is its `wire_kind`.
- An application event from outside the run, the other thing `Lifecycle` carried, becomes `ExternalEmission` in `runtime/payload_resolution.py`: a frozen dataclass with `kind: str` and `canonical: SafeCanonical`. It is not an `Emission`: the writer loop gives back an admission credit for each `Emission`, and an outside event took none. Because it carries its canonical form, `resolve_pending` does not compute that form again.
- `resolve_pending(registration, record, pending: Emission | ExternalEmission | LifecycleEvent)` returns `ResolvedEvent`, a frozen dataclass in the same file with `kind`, `schema`, `producer: ProducerRef | None`, `recorded_payload` and `live_payload`. The two payloads differ only when the payload went to the blob store, which can happen to an application event and to the `ProducerEmittedInvalidEvent` this function builds. A lifecycle payload is `msgspec.to_builtins` of its Struct.
- The Bus has one method that writes a frame: it takes the seq, builds the Event, appends it to the record and returns it. `append_event` uses it and then counts the event and notes it as the last. `_view_failure` goes through `append_event`, clears the control queue and sets the phase. `RunTerminator` uses the writing method for the two frames it writes outside the append cycle, which are not counted today and stay uncounted. `append_envelope` goes.
- `Firing` and the Routes hand the Struct to the Bus. `append_control` takes a `LifecycleEvent`, and `enqueue_control_event` takes one argument.
- `OpeningFrame` holds `event: LifecycleEvent` and `scheduled`. `opening_frames` takes the `RunStarted` it yields first.
- `run_finalisation.py` returns Structs. `matched_payload` returns a `TerminationMatched`, with `resume_condition` set for a pause even when it is `None`, since the record holds the key today. `Finalisation` holds a `RunFinalised`. `FailureTerminal` goes: its error is the `error` of the `RunFinalised` it carried. Functions are renamed for what they now return.
- `ProducerSupervisor.cancel_reasons` holds the `ProducerCancelled` to be recorded, by instance. A cancel with no stated reason records `ProducerCancelled(producer=ref)`.
- `producer_input` returns `ProducerInput`, a frozen dataclass in its file with `resolved_input`, `input_blob`, `sha256` and `copy`. The one of the first two that does not apply is `UNSET`. `run_start.py` and `trigger_firing.py` build `TriggerFired` from it.
- `append_at_rest` builds Events. The next run's opening is the recorded `RunStarted`, decoded and changed with `msgspec.structs.replace`. A pause that is restated keeps its recorded payload and schema.

`RunStarted.config` and `ProducerFailed.budget_exceeded` stay plain values: readers of the typed Event take them as dicts today.

## 3. The canonical encoding's own reason

`encoding.py` defines `EncodingFailure(StrEnum)`, the type of `SafeCanonical.reason`: `NOT_ENCODABLE = "unknown_kind"` and `NOT_CANONICAL = "non_canonical_value"`. The values are the strings the records and error messages hold today. `payload_resolution.py` makes an `InvalidReason` from the value. `encoding.py` no longer names `InvalidReason`.

## 4. One context (the plan's row "Trigger context")

`Ctx[E]` in `trigger/context.py` is the one context. `TriggerContext` goes, from the face of `trigger/` too.

- Its constructor is `Ctx(event: Event, on: type[E], views: Mapping[str, ViewShape], staged: Mapping[str, Any])`. Outside the library two tests build a context, `tests/topology/test_joins.py` and substrate-ui's `tests/orchestration/session/test_scripted_session_declaration.py`; both change to this constructor. What a caller reads stays: `c.event`, `c.seq`, `c.producer`, `c[view]`, `c[slot]`.
- `TriggerReg` gains `on: type`, the event type its context decodes to. Its `predicate` and `input_builder` are the Trigger's own `when` and `input`. `_lower` in `topology/definition.py` goes.
- The Bus gives `Firing.evaluate` the event, the Views and the staged messages. `Firing` builds one `Ctx` for each Trigger it evaluates, and uses it for the Predicate and for the input. The time a Predicate is measured by still starts just before the Predicate is called.
- `Join.group` and `Join.ready` take a `Ctx` and hold the logic. `group_in` and `ready_in` did the same for the typed context and go. Their callers move to `group` and `ready`: `examples/code_evolution.py`, `examples/research_sweep.py`, `topologies/best_of_n/topology.py`, `topologies/code_review/topology.py`. `docs/api.md` describes the two that remain.

## 5. The Topology's description

`Topology.describe(registration: Registration) -> TopologyManifest` builds the description. It reads the Topology's own parts. From the registration it takes the bodies already built: a Producer with `state=` is recorded under the name of the body its factory returned, and the factory runs once per run. The `Registrable` Protocol gains `describe`.

The Runtime builds `RunStarted` in one method, from `describe`, the baseline and its own settings, for a fresh run and for a resumed one. `run_manifest.py` is deleted. The description is built when the run opens, not in `to_registration`, so `substrate validate` does the work it does today.

## 6. The reserved prefix (rule 16)

`"substrate."` as a prefix is written in `event/kinds.py` and nowhere else in `src/substrate`. Code that asks whether a kind is reserved calls `is_reserved`. Code that cuts the prefix off, or names it in a message, reads `RESERVED_PREFIX`. The lines at `67ae74b2`: `cli/run.py:39`, `cli/utils.py:95`, `cli/validate.py:42,48`, `record/projections/divergence.py:165,190`, `graph.py:161`, `narration.py:177,179,223`, `provenance.py:66`, `summary.py:32`, `runtime/external_event.py:55`, `topology/definition.py:212`.

## 7. `Any` in signatures (rule 16, `ANN401`)

`ANN401` finds 78 places in the library: the modules of the parts, `record/`, `runtime/`, `encoding.py`. Each takes the first of these that is true of it:

1. The type is known: name it.
2. The function gives back what it was given, or its result depends on an argument's type: a type parameter (`def f[T](x: T) -> T`).
3. A Protocol or a wrapper that a caller's own typed function must fit: make it generic in that type.
4. The function takes or returns any value at all, such as an application's payload: `object`, and the code narrows it with `isinstance` or `msgspec.convert` before use.

Grounds: the Python documentation, `typing`: "Use `object` to indicate that a value could be any type in a typesafe manner. Use `Any` to indicate that a value is dynamically typed." Ruff's `ANN401`: "use `Any` as an 'escape hatch' only when it is really needed." The `context` group closes two findings that files of the other groups hold, once the calls that block them are gone: `resolve_blob_payload` in `record/record_reader.py` returns `object` (and `docs/api.md` says so), and `ViewShape.value` in `view/definition.py` returns `object`. `ViewShape` is not made generic; pass 3 replaces it. `ContextBody` in `producer/definition.py` has no user in either repository and is deleted, from the face of `producer/` too (rule 11).

No `noqa`, no `cast` to `Any`, and no alias of `Any` answers the finding. `Any` inside `dict[str, Any]` for a frame as written, and in the field `Event.payload`, is not a finding and stays.

## Gate

1. In `src/substrate`, `git grep` finds none of `from_envelope`, `build_envelope`, `append_envelope`, `TriggerContext`, `run_manifest`, `class Lifecycle`, `group_in`, `ready_in`.
2. The string `"substrate."` is written in `event/kinds.py` only (`git grep -F '"substrate."'`). A whole kind, such as `"substrate.RunStarted"` in `testing_support/time_budget.py`, and the help text `"substrate.*` in `cli/inspect.py` are not the prefix and stay.
3. No dict literal of a lifecycle payload is in `bus/` or `runtime/`.
4. `ANN401` is on in `pyproject.toml`, and finds nothing in the library. The nine packages that leave in pass 5 (`cli`, `conformance`, `evaluation`, `examples`, `installation`, `models`, `testing_support`, `tools`, `topologies`), `tests/`, `scripts/`, `research/` and `conftest.py` are ignored by tree.
5. The checks of the process, G1, each exit 0. `scripts/diff_regenerated_records.py` reports 12 of 12.
6. The tests of substrate-ui pass on the new substrate. Its own code does not change; the tests named in §1 and §4 do.
