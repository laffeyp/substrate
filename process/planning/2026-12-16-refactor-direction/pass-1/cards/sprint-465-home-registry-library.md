# Sprint 465 — the home registry names the library's modules

---
id: 465
status: pending
phase: 1
pass_kind: docs
---

## scope

In `process/WORKING_AGREEMENT.md`, "Canonical home registry", every row for a module of the library (`producer/` to `runtime/`, and the three shared modules) takes the home it has in the final tree. The prior version goes to `process/archive/` first. The checkable property: the file names no path under `substrate/kernel/` or `substrate/record_views/`, and every new home exists.

## prerequisites

- 460 (the final tree)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/WORKING_AGREEMENT.md`, "Canonical home registry" and "Documents"
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Errors" and "Placement of the rest of `_support/`"

## signal contract

### Emits

- none — documentation

### Consumes

- the context files

### Invariants

- only home cells change, and the words of a note that give a module's old place
- sprint numbers and history in the notes stay: they are the registry's record

## artifact contract

### Files created

- `process/archive/WORKING_AGREEMENT-2026-12-18-before-pass-1-homes.md`

### Files modified

- `process/WORKING_AGREEMENT.md`

### Edits

**1.** The file's own rule: "A large change to a record or reference file puts the prior version in `process/archive/` under a dated name."

```sh
cp process/WORKING_AGREEMENT.md process/archive/WORKING_AGREEMENT-2026-12-18-before-pass-1-homes.md
```

Steps 2 to 4 edit `process/WORKING_AGREEMENT.md`. Line numbers are the file before this card; no step changes a line number.

**2.** Replace every occurrence of each old path. "Times" is how often it occurs.

| Old | New | Lines | Times |
| --- | --- | --- | --- |
| `substrate/kernel/envelope.py` | `substrate/event/event.py` | 59 | 1 |
| `substrate/kernel/lifecycle.py` | `substrate/runtime/lifecycle_events.py` | 60, 75 | 2 |
| `substrate/kernel/topology.py` | `substrate/topology/definition.py` | 62 | 1 |
| `substrate/kernel/runtime.py` | `substrate/runtime/execution.py` | 64 | 1 |
| `substrate/kernel/run_terminator.py` | `substrate/runtime/run_terminator.py` | 65 | 1 |
| `substrate/kernel/run_finalisation.py` | `substrate/runtime/run_finalisation.py` | 66 | 1 |
| `substrate/kernel/run_start.py` | `substrate/runtime/run_start.py` | 67 | 1 |
| `substrate/kernel/bus.py` | `substrate/bus/bus.py` | 68 | 1 |
| `substrate/kernel/trigger.py` | `substrate/trigger/definition.py` | 69 | 1 |
| `substrate/views.py` | `substrate/view/standard.py` | 70 | 1 |
| `substrate/termination.py` | `substrate/termination/recipes.py` | 71 | 1 |
| `substrate/kernel/encoding.py` | `substrate/encoding.py` | 72, 233 | 2 |
| `substrate/kernel/log/read_model.py` | `substrate/record/read_model.py` | 74 | 1 |
| `substrate/replay.py` | `substrate/record/replay.py` | 76 | 1 |
| `substrate/joins.py` | `substrate/topology/join.py` | 82 | 1 |
| `substrate/failure.py` | `substrate/producer/failure.py` | 88 | 1 |
| `substrate/kernel/log/live.py` | `substrate/record/live.py` | 89 | 1 |
| `substrate/kernel/log/record_writer.py` | `substrate/record/record_writer.py` | 119 | 1 |
| `substrate/kernel/log/record_reader.py` | `substrate/record/record_reader.py` | 120 | 1 |
| `substrate/record_views/graph.py` | `substrate/record/projections/graph.py` | 121 | 1 |
| `substrate/record_views/provenance.py` | `substrate/record/projections/provenance.py` | 122 | 1 |
| `substrate/record_views/divergence.py` | `substrate/record/projections/divergence.py` | 123 | 1 |
| `substrate/record_views/narration.py` | `substrate/record/projections/narration.py` | 124 | 1 |
| `substrate/record_views/summary.py` | `substrate/record/projections/summary.py` | 153 | 1 |
| `substrate/kernel/subscription_index.py` | `substrate/runtime/subscription_index.py` | 127 | 1 |
| `substrate/kernel/firing.py` | `substrate/runtime/trigger_firing.py` | 128 | 1 |
| `substrate/kernel/producer_input.py` | `substrate/runtime/producer_input.py` | 129 | 1 |
| `substrate/kernel/payload_resolution.py` | `substrate/runtime/payload_resolution.py` | 130 | 1 |
| `substrate/kernel/run_manifest.py` | `substrate/runtime/run_manifest.py` | 131 | 1 |
| `substrate/kernel/run_result.py` | `substrate/runtime/run_result.py` | 132 | 1 |

**3.** The text below occurs once each.

Line 57, old:

```text
| Type / module | Canonical home (planned) | Notes |
```

New:

```text
| Type / module | Canonical home | Notes |
```

Line 60, old:

```text
one per `constants.LIFECYCLE_KINDS`
```

New:

```text
one per kind in `event/kinds.py`'s `LIFECYCLE_KINDS`
```

Line 61, old:

```text
| `substrate/kernel/{producer,view,route,topology,trigger}.py` |
```

New:

```text
| `substrate/{producer,view,predicate,trigger,topology}/definition.py`; `Ctx` in `substrate/trigger/context.py`; `Route` and `Slot` in `substrate/route/route.py` |
```

Line 63, old:

```text
| `substrate/kernel/registration.py` |
```

New:

```text
| `substrate/topology/registration.py`; `RegistrationError` in `substrate/exceptions.py` |
```

Line 68, old:

```text
trigger evaluation `firing.py`
```

New:

```text
trigger evaluation `trigger_firing.py`
```

Line 71, old:

```text
`quiescence` and the policy types are in `kernel/termination.py` (B4).
```

New:

```text
`quiescence` and the policy types are in `termination/policy.py` (B4).
```

Line 73, old:

```text
| `substrate/kernel/log/` (`record_writer.py`, `record_reader.py`, `framing.py`, `blobstore.py`, `sealing.py`, `locking.py`, `sidecar.py`) |
```

New:

```text
| `substrate/record/` (`record_writer.py`, `record_reader.py`, `framing.py`, `blobstore.py`, `locking.py`, `sidecar.py`, `inputs.py`, and `utils.py` with `read_all` and `fsync_dir`) |
```

Line 80, old:

```text
`kernel/kinds.VOCAB_VERSION`
```

New:

```text
`VOCAB_VERSION` in `substrate/event/kinds.py`
```

Line 88, old:

```text
The kernel's error types and `describe_error` stay in `kernel/errors.py`.
```

New:

```text
`describe_error` is in `substrate/utils.py`.
```

Line 125, old:

```text
(satisfies `kernel.protocols.EmbeddedShape`)
```

New:

```text
(satisfies `EmbeddedShape` in `producer/definition.py`)
```

Line 125, old:

```text
| `substrate/composition.py` |
```

New:

```text
| `substrate/producer/embedded.py`; `EmbeddedRunFailed` in `substrate/producer/exceptions.py` |
```

Line 126, old:

```text
| `substrate/kernel/protocols.py` |
```

New:

```text
| `substrate/producer/definition.py` (the three Producer types); `ViewShape` in `substrate/view/definition.py`; `TriggerContext` in `substrate/trigger/context.py` |
```

Line 133, old:

```text
| `substrate/kernel/external_event.py` |
```

New:

```text
| `substrate/runtime/external_event.py`; `RecordNotAtRestError` in `substrate/runtime/exceptions.py` |
```

**4.** Lines 115–117, old:

```text
| The limits (segment, frame, blob, admission, fsync, budget, hysteresis, poll, sidecar flush, writer stats), the JSON-safe integer range, `INITIAL_TRIGGER_ID` | `substrate/kernel/constants.py` | Writes no state (B1). |
| The kind vocabulary (`VOCAB_VERSION`, `RESERVED_PREFIX`, the twelve kinds, `LIFECYCLE_KINDS`, `FAILURE_KINDS`, `InvalidReason`, `RunStatus`, `RunFailureReason`, `RunPhase`) | `substrate/kernel/kinds.py` | Writes no state (B1). |
| The naming rule (the id NewTypes, kebab case, `_wire_kind`) | `substrate/kernel/names.py` | Writes no state (B1). |
```

New:

```text
| The limits, each in the module it configures (`SEGMENT_MAX_BYTES`, `FRAME_MAX_BYTES`, `POLL_INTERVAL_MS`, `BLOB_THRESHOLD_BYTES`, `BUDGET_US`, `HYSTERESIS_K`, the JSON-safe integer range, `INITIAL_TRIGGER_ID`), and the library's errors | `substrate/record/{record_writer,framing,live}.py` (the first three, in that order); `substrate/runtime/payload_resolution.py`; `substrate/runtime/execution.py` (`BUDGET_US`, `HYSTERESIS_K`); `substrate/encoding.py`; `substrate/runtime/lifecycle_events.py` (`INITIAL_TRIGGER_ID`). Errors used by more than one area in `substrate/exceptions.py`, one area's own in that area's `exceptions.py` | Writes no state (B1). |
| The kind vocabulary (`VOCAB_VERSION`, the twelve kinds, `LIFECYCLE_KINDS`, `RESERVED_PREFIX`, `is_reserved`, `FAILURE_KINDS`, `InvalidReason`, `RunStatus`, `RunPhase`, `RunFailureReason`) | `substrate/event/kinds.py` (the first five); `FAILURE_KINDS` in `substrate/cli/utils.py`; `InvalidReason` in `substrate/encoding.py`; `RunStatus` and `RunPhase` in `substrate/runtime/run_result.py`; `RunFailureReason` in `substrate/runtime/lifecycle_events.py` | Writes no state (B1). |
| The naming rule (`kebab`, `_wire_kind`, `ViewName`, `TriggerId`, `RouteId`, `ProducerKind`) | `substrate/utils.py` (`kebab`); `_wire_kind` in `substrate/topology/definition.py`; each id type in its part's module: `view/definition.py`, `trigger/definition.py`, `route/route.py`, `producer/definition.py` | Writes no state (B1). |
```

### Content assertions

Each returns 0.

- `test -f process/archive/WORKING_AGREEMENT-2026-12-18-before-pass-1-homes.md`
- `sh -c '! grep -nE "substrate/(kernel|record_views)/|\`kernel[./]" process/WORKING_AGREEMENT.md'`
- `sh -c 'for p in event/event event/kinds bus/bus route/route view/definition view/standard predicate/definition trigger/context trigger/definition termination/policy termination/recipes topology/definition topology/join topology/registration producer/definition producer/embedded producer/exceptions producer/failure record/live record/read_model record/record_reader record/record_writer record/replay record/utils record/projections/divergence record/projections/graph record/projections/narration record/projections/provenance record/projections/summary runtime/exceptions runtime/execution runtime/external_event runtime/lifecycle_events runtime/payload_resolution runtime/producer_input runtime/run_finalisation runtime/run_manifest runtime/run_result runtime/run_start runtime/run_terminator runtime/subscription_index runtime/trigger_firing encoding exceptions utils; do test -f src/substrate/$p.py || exit 1; done'`

### Command exit codes

- `git diff --check` returns 0

## observation contract

Not required: `pass_kind: docs`.

## done criteria

Each library row names the module that holds its types, and the prior version is in the archive.

## notes

The rows named paths that were gone before pass 1. Cards 466 and 467 change the other rows. `substrate/encoding.py` also occurs at line 233, in the rfc8785 notes, where it states the same home.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
