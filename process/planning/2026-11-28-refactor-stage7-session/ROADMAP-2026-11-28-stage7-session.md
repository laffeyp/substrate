# Stage 7 (session) — roadmap

2026-11-28. Stage 7 of `SEQUENCE-2026-11-09-substrate-refactor.md`. The forms come from the design paper `RESEARCH-2026-11-09-substrate-design-and-boundary-r4.md` — its "Long parameter lists", "Session state machine", "Contents of topologies/" and "Turn reconstruction". The order and the done-when come from the SEQUENCE's stage 7. The planning method is `RESEARCH-2026-11-09-refactor-breakdown-workflow.md`: this roadmap is step 1; requirements taken from the code, a breakdown, then sprint cards follow it.

## Why this epic

The session is the largest topology and the one in daily use. Stage 5 made `session_topology` a frozen `Topology`; stage 6 settled the model interface to one `respond(request)`. The session's internals still carry the shapes the design names as faults.

`session_topology` takes 32 parameters and its body is 2,029 lines. The turn is a state machine with no state type: a phase exists only as a conjunction spread across the predicates of 17 Triggers, and a reader reconstructs the machine by holding all of them in mind. `session_registry.py` is 1,885 lines that mix four jobs — a persistent name index under `fcntl.flock`, a per-session manifest catalog, turn dispatch on a worker thread, and a boot scan. What a turn is gets decided three times, in `turn_replies`, `slice_kind_matches` and `turn_pairings`, each folding over dictionaries.

Stage 7 gives these the typed shape the rest of the refactor has: configuration as one object, the turn machine as a reducer View over the log, the registry as named services, and the turn as one definition.

## What it delivers

- A frozen `SessionConfig` passed whole, replacing `session_topology`'s 32 parameters.
- `TurnState` (a frozen Struct: `phase`, `turn_index`, `step`), a pure `advance(state, event) -> TurnState` behind a View, and a closed `Phase` enum. The Trigger predicates read the phase (`phase_is(Phase.READY_FOR_MODEL)`) in place of reconstructing it.
- `session_registry.py` split, in place, into a manifest store, a name index, and a turn dispatcher — the design's `session/service.py`.
- `SessionRecord.turns()` as the one definition of a turn, with `turn_replies`, `slice_kind_matches` and `turn_pairings` moved onto it.

## Preconditions

Verified from the record and code on 2026-11-28:

- Stage 5 closed at f7e390f2: `session_topology` returns `-> Topology` (card 389, enum-pinned Producer kinds, Trigger ids and View names). The session has converted.
- Stage 6 closed at the card-420 fold: one `Responder.respond(request) -> ModelResponse`, no getattr probe of a responder in either repository. The model interface is settled.
- `tool_loop` converted in stage 5 group 7. The tools have converted.

Two conditions bind the epic rather than block it:

- Stage 7 is a milestone: its integration check runs the packaged app's harnesses, build-table commands 8–16, which need the `uv` and packaged-app path on the grading machine. The stage-6 gate entry already flagged this as an Architect call.
- The SEQUENCE names substrate-ui's halt after Phase 1 of the code editor as the quiet window for stage 7, because no substrate-ui work adds to the session then. Stage 7 can run earlier — an additive session change merges into a short branch — but the quiet window costs the least merge risk.

## What lies outside it

- The driver, workspace and prompt sub-configs. The design groups `SessionConfig` into clusters only after the whole-object move; that split is a later epic by Extract Class.
- `Record`, the typed read model, arrives at stage 10. At stage 7 `SessionRecord.turns()` reads today's record functions; stage 10 rebases it onto `Record`. The requirements research settles the exact seam.
- The module path move. `session_registry.py` becomes `session/service.py` at stage 12. Stage 7 splits the class in place, keeping the file path and the name `SessionRegistry` the substrate-ui boundary imports; the internal class becomes `SessionService`, which the boundary re-exports under the old name.

## Technical decisions, from the design

- `SessionConfig` is one frozen, hashable Struct — preregistration needs the hash. Introduce Parameter Object, then Preserve Whole Object as each layer stops unpacking it. Not `**kwargs` forwarding, which would shorten the signatures and lose every check.
- The turn machine is a reducer View, not a state-machine library and not State-pattern classes. Both hold state off the log; the design keeps all state on the log, and a View is its projection. `advance` is a pure function, tested as a table without running a topology.
- The registry splits in place by Move Field and Extract Class. `session_topology`'s signature and the exported name `SessionRegistry` stay, because substrate-ui's `substrate_boundary.py` imports them; the internal class becomes `SessionService`.
- `SessionRecord.turns()` is Combine Functions into Class; the three current readers move onto it by Substitute Algorithm.

## Order of work

Readers before writers; a real check last. The waves follow the SEQUENCE's stage-7 order, each a chain of cards at two files and one concept, split by the design's named technique phases.

1. **SessionConfig.** Introduce Parameter Object: a frozen Struct with the 32 fields. Then Preserve Whole Object, layer by layer, as `start_build` and the daemon call site stop relaying parameters.
2. **The turn as a View.** Extract Function names each predicate conjunction; Extract Function builds `advance`; a View calls it beside the existing Triggers; a Characterization test over session records shows the View and the predicates agree; Substitute Algorithm then moves each Trigger onto the phase.
3. **The registry split.** Move Field and Extract Class carve the manifest store, the name index and the turn dispatcher out of `session_registry.py`, in place.
4. **The turn definition.** Combine Functions into Class on `SessionRecord`; the three readers move to `.turns()`.
5. **Integration.** One card runs the epic's observation contract in full: the comparator over every session record the epic regenerates, the parked-session fixture, `ci_local.sh 3.14` with realmodel, the conformance suite, substrate-ui's build-table, and — as a milestone — the packaged app's harnesses, build-table 8–16.

## substrate-ui, paired

`substrate_boundary.py` keeps `session_topology`'s signature and exports the composed service under the old name `SessionRegistry`, so `server.py`, `scripts/gen_kinds.py`, the shakeout fixture and the 20 lines that construct `SessionRegistry` stay unchanged. Two private reads change: `test_server_session_queue_cap.py` and `test_session_registry_first_turn_uses_run.py`. Each substrate card that changes a name substrate-ui imports has its substrate-ui card, tested in the worktree pair and merged together.

## Vocabulary and spec

- A vocabulary card comes first if any session name on the record changes. Card 389 already enum-pinned the session's Producer kinds, Trigger ids and View names to their committed strings, and ~70 tests read those constants, so the turn-as-View reshape must leave every recorded name where it is; any name that must change goes through a typed proposal in `process/signals/proposals.json` and a version bump.
- A spec-amendment card lands where stage 7 changes behaviour a spec describes, written as a new round with the prior round preserved.

## Risks

- A `runtime_checkable` Protocol member added, or a resolution narrowed to `isinstance` of one, de-recognizes a structurally-conforming test double. Grade every such card on the full non-realmodel suite, not the golden master — the recorded stage-6 drift.
- The session is in daily use and large. A card that moves a recorded name breaks the ~70 readers of the pinned constants. The comparator with a committed old-to-new name map and the parked-session fixture guard it; a card regenerates a record only after the comparison is clean.
- `SessionRecord(Record)` depends on a type stage 10 introduces. The requirements research decides whether `turns()` reads today's record functions now and rebases at stage 10, or waits.
- The packaged-app harness axis needs `uv` and the app path on the grading machine.

## The requirements research this roadmap commits to

Taken from the code at the epic's start, it produces: the inventory — every file, call site and test stage 7 changes, each with its target form; the technique phases split into the waves above; the vocabulary delta, if any; the observation contract — the comparator and its name map, the Characterization tests that reach the turn machine, the parked-session fixture, `ci_local.sh`, the conformance checks, and substrate-ui's build-table; the substrate-ui side line by line; the canonical-home registry rows the epic adds, moves or retires; and each new type's production consumer in the same card or a card filed before the primitive's card closes.
