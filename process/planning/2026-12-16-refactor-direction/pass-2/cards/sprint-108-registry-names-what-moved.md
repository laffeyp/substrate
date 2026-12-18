---
id: 108
status: pending
phase: 2
pass_kind: docs
---

# Sprint 108 — the canonical home registry names what moved

## scope

In `process/WORKING_AGREEMENT.md`, the rows of the canonical home registry that name something this pass moved, renamed or deleted say where it is now.

## prerequisites

- 034, 037 and the other cards of `events`
- 064 (of `readers`; deletes `ContextBody`)
- 104, 106 (end this group's changes to the library)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-2/FORM.md`
- `process/WORKING_AGREEMENT.md`, lines 53–160
- `src/substrate/event/lifecycle.py`
- `src/substrate/runtime/payload_resolution.py`
- `src/substrate/runtime/run_finalisation.py`

## signal contract

### Emits

- none

### Consumes

- the files under `context_files`

### Invariants

- No row outside the fifteen below changes.

## artifact contract

### Files created

- none

### Files modified

- `process/WORKING_AGREEMENT.md`

### Edits

Each edit replaces one row of the table, named by its line at `0e1cd2a3`. Line 131 is deleted.

Line 59. Old:

```
| `Event`, `BlobRef`, `ProducerRef`, `Subscription` | `substrate/event/event.py` | Frozen msgspec Structs; the on-disk envelope (tech §3.4). Sole declaration. With `build_envelope`. Hides the one on-disk envelope shape; writes no state (B2, 2026-12-11). |
```

New:

```
| `Event`, `BlobRef`, `ProducerRef`, `Subscription` | `substrate/event/event.py` | Frozen msgspec Structs; `Event` is the one form of an event inside the library, and its six fields are those of a frame (tech §3.4). A frame becomes an Event by `msgspec.convert(frame, Event)`. Writes no state. |
```

Line 60. Old:

```
| The twelve lifecycle Structs (`RunStarted`, `TriggerFired`, `InputBuildFailed`, `ProducerStarted`, `ProducerEmittedInvalidEvent`, `ProducerCompleted`, `ProducerFailed`, `ProducerCancelled`, `InjectionApplied`, `PredicateQuarantined`, `TerminationMatched`, `RunFinalised`) + `LIFECYCLE_STRUCT_BY_KIND` | `substrate/runtime/lifecycle_events.py` | Frozen msgspec Structs, one per kind in `event/kinds.py`'s `LIFECYCLE_KINDS`, each naming its reserved wire kind; added beside the dict-literal emit path (card 366, refactor stage 3). Byte-identical to today's dict through `encoding.py`. Emit sites and readers move here at stages 4 and 10. |
```

New:

```
| The twelve lifecycle Structs (`RunStarted`, `TriggerFired`, `InputBuildFailed`, `ProducerStarted`, `ProducerEmittedInvalidEvent`, `ProducerCompleted`, `ProducerFailed`, `ProducerCancelled`, `InjectionApplied`, `PredicateQuarantined`, `TerminationMatched`, `RunFinalised`), their union `LifecycleEvent`, and `LIFECYCLE_STRUCT_BY_KIND` | `substrate/event/lifecycle.py` | Frozen msgspec Structs, one per kind in `event/kinds.py`'s `LIFECYCLE_KINDS`, each naming its reserved wire kind. Code that records a lifecycle event builds its Struct. `substrate/runtime/lifecycle_events.py` re-exports them for importers outside the library. |
```

Line 61. Old:

```
| Typed topology declaration (`Body`/`ContextBody`, `Producer[In,Out]`,
```

New:

```
| Typed topology declaration (`Body`, `Producer[In,Out]`,
```

Line 62. Old:

```
| `Initial`, `Fragment`, `Topology` and its lowering to a `Registration` (`to_registration`, the producer-kind registration) | `substrate/topology/definition.py` | Hides how a frozen declaration lowers to the run structure and which malformed declarations it refuses at build time. Writes no state (a fresh View and firing policy are minted per run; B12, sprint 104). |
```

New:

```
| `Initial`, `Fragment`, `Topology`, its lowering to a `Registration` (`to_registration`) and its description (`describe`) | `substrate/topology/definition.py` | Hides how a frozen declaration lowers to the run structure, which malformed declarations it refuses at build time, and what a `TopologyManifest` says of its parts (schemas without descriptions, fingerprints, export maps). Writes no state (a fresh View and firing policy are minted per run; B12, sprint 104). |
```

Line 63. Old:

```
 the kernel names the one method it calls as the `Registrable` Protocol because it sits below `declaration`.
```

New:

```
 `Registrable` names the two methods the Runtime calls on a Topology, `to_registration` and `describe`.
```

Line 64. Old:

```
 writes the phase, run id and kernel-error text, and the Bus's restored counts. `RunResult` is in `run_result.py`, the manifest in `run_manifest.py`, the at-rest append in `external_event.py`,
```

New:

```
 builds `RunStarted` from the Topology's description, the baseline and its own settings; writes the phase and run id, and the Bus's restored counts. `RunResult` is in `run_result.py`, the at-rest append in `external_event.py`,
```

Line 65. Old:

```
 and through its Runtime reference the phase and kernel-error text that stay on the Runtime because the Bus reads them. The frames' payloads are built in `run_finalisation.py` (B11, sprint 118). |
```

New:

```
 and through its Runtime reference the phase, which stays on the Runtime because the Bus reads it. The events are built in `run_finalisation.py` (B11, sprint 118). |
```

Line 66. Old:

```
| A run's terminal frames (`matched_payload`, `finalisation_payloads`, `kernel_error_terminal`, `stuck_quiescent_terminal`) | `substrate/runtime/run_finalisation.py` | What `TerminationMatched` and `RunFinalised` carry, and the kernel-error and stuck-quiescent failures; writes no state (sprint 100). |
```

New:

```
| A run's terminal events (`build_termination_matched`, `build_finalisation`, `build_kernel_error_finalised`, `build_stuck_quiescent_finalised`) | `substrate/runtime/run_finalisation.py` | What `TerminationMatched` and `RunFinalised` carry, and the kernel-error and stuck-quiescent failures; writes no state (sprint 100). |
```

Line 75. Old:

```
| `TopologyManifest` (the `RunStarted.topology` descriptor) with `ProducerKindManifest`, `Fingerprint`, `TriggerManifest`, `RouteManifest` | `substrate/runtime/lifecycle_events.py` | One schema for writer and reader (sprint 461; moved in B2). |
```

New:

```
| `TopologyManifest` (the `RunStarted.topology` descriptor) with `ProducerKindManifest`, `Fingerprint`, `TriggerManifest`, `RouteManifest` | `substrate/event/lifecycle.py` | One schema for writer and reader; `Topology.describe` builds it. |
```

Line 82. Old:

```
| `Join` (the named fan-in: `on`, `view`, `key`, `count`; `.ready`/`.group` for the raw `TriggerContext`, `.ready_in`/`.group_in` for the typed `Ctx`) | `substrate/topology/join.py` | Stage 9 composition, card 449. A View plus a predicate over the public interfaces; no kernel primitive. Replaces the inline `len(_round_verdicts(...)) >= n` arithmetic; `best_of_n` (both trigger APIs) converted first, the other fan-in sites follow in later cards. |
```

New:

```
| `Join` (the named fan-in: `on`, `view`, `key`, `count`; `ready` and `group`, both over a `Ctx`) | `substrate/topology/join.py` | A View plus a Predicate over the public interfaces; no kernel primitive. |
```

Line 115. Old:

```
 `substrate/encoding.py`; `substrate/runtime/lifecycle_events.py` (`INITIAL_TRIGGER_ID`).
```

New:

```
 `substrate/encoding.py`; `substrate/event/lifecycle.py` (`INITIAL_TRIGGER_ID`).
```

Line 116. Old:

```
| The kind vocabulary (`VOCAB_VERSION`, the twelve kinds, `LIFECYCLE_KINDS`, `RESERVED_PREFIX`, `is_reserved`, `FAILURE_KINDS`, `InvalidReason`, `RunStatus`, `RunPhase`, `RunFailureReason`) | `substrate/event/kinds.py` (the first five); `FAILURE_KINDS` in `substrate/cli/utils.py`; `InvalidReason` in `substrate/encoding.py`; `RunStatus` and `RunPhase` in `substrate/runtime/run_result.py`; `RunFailureReason` in `substrate/runtime/lifecycle_events.py` | Writes no state (B1). |
```

New:

```
| The kind vocabulary (`VOCAB_VERSION`, the twelve kinds, `LIFECYCLE_KINDS`, `RESERVED_PREFIX`, `is_reserved`, `lifecycle_schema`, `FAILURE_KINDS`, `InvalidReason`, `RunFailureReason`, `EncodingFailure`, `RunStatus`, `RunPhase`) | `substrate/event/kinds.py` (the first six); `FAILURE_KINDS` in `substrate/cli/utils.py`; `InvalidReason` and `RunFailureReason` in `substrate/event/lifecycle.py`; `EncodingFailure` in `substrate/encoding.py`; `RunStatus` and `RunPhase` in `substrate/runtime/run_result.py` | Writes no state (B1). |
```

Line 126. Old:

```
| The Protocols the runtime drives: `ProducerShape`, `ViewShape`, `EmbeddedShape`, `ProducerFactory`, `TriggerContext` | `substrate/producer/definition.py` (the three Producer types); `ViewShape` in `substrate/view/definition.py`; `TriggerContext` in `substrate/trigger/context.py` | Write no state (B4, B15). |
```

New:

```
| The Protocols the runtime drives: `ProducerShape`, `ViewShape`, `EmbeddedShape`, `ProducerFactory` | `substrate/producer/definition.py` (the three Producer types); `ViewShape` in `substrate/view/definition.py` | Write no state (B4, B15). |
```

Line 130. Old:

```
| `Emission`, `Lifecycle`, `resolve_pending`, `offload_payload` | `substrate/runtime/payload_resolution.py` | How a message off the inbox becomes a frame's kind, schema, producer and payloads:
```

New:

```
| `Emission`, `ExternalEmission`, `ResolvedEvent`, `resolve_pending`, `resolve_lifecycle`, `offload_payload` | `substrate/runtime/payload_resolution.py` | How a message off the inbox (a Producer's emission, an outside event or a lifecycle Struct) becomes an event's kind, schema, producer and payloads:
```

Line 131, deleted with its line end:

```
| `run_manifest` | `substrate/runtime/run_manifest.py` | What `RunStarted` records about a registration (schemas without descriptions, fingerprints, export maps, config, `previous_run_id` on a run that follows another); writes no state (B11, B9). |
```

### Content assertions

- `sh -c '! sed -n "/^## Canonical home registry$/,/^## Canonical home registry — daily driver$/p" process/WORKING_AGREEMENT.md | grep -nE "build_envelope|ContextBody|run_manifest|TriggerContext|.Lifecycle.,|ready_in|matched_payload|kernel_error_terminal|kernel-error text"'`
- `sh -c 'test "$(grep -c "substrate/event/lifecycle.py" process/WORKING_AGREEMENT.md)" = 4'`
- `sh -c 'test "$(grep -c "lifecycle_events" process/WORKING_AGREEMENT.md)" = 1'`

### Command exit codes

- `test -f src/substrate/event/lifecycle.py` returns 0
- `test ! -e src/substrate/runtime/run_manifest.py` returns 0

## observation contract

None; the card changes a document.

## rules

- 16: the registry is the one place that names the home of each type, so it changes with the code.

## done criteria

No row of the registry names a path or a name this pass took away.

## notes

Fifteen rows change: fourteen are edited and one is deleted. Where the old text is part of a row, only that part is quoted; it is on one line and occurs once in the file.

The row of the typed declaration, line 61, loses `ContextBody` and nothing else, though its second half is out of date. Rows of code this pass did not move are left alone. `lifecycle_events` stays in one row, as the path that re-exports.

Historical sections of the file, the authorization log above all, keep the old names.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
