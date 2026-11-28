# Stage 7 (session) — requirements

2026-11-28. Step 2 of the method in `RESEARCH-2026-11-09-refactor-breakdown-workflow.md`, following `ROADMAP-2026-11-28-stage7-session.md`. For a refactor the requirements are the research, taken from the code at the epic's start. The counts and line numbers below are from the working tree on 2026-11-28, read by targeted inventory of the session surface — the signature, the View block, the registry's method list, the Trigger and predicate sites, and every caller and reader. Each sprint card reads in full the bodies it changes; this document sizes the cards.

## 1. Inventory

### SessionConfig

- `session_topology` at `src/substrate/topologies/session/__init__.py:1155` takes 32 keyword-only parameters (`driver` … `continued_session`), ending `-> Topology` at :1189. Target: one frozen, hashable `SessionConfig` Struct with those 32 fields; `session_topology(config: SessionConfig)`.
- Callers that relay the parameters:
  - `start_build` at `runs/build.py:72`, calling `session_topology(...)` at `:96`.
  - `runs/review.py:117`.
  - `ci_session_topology` at `session/ci.py:69`, calling `session_topology(...)` at `:95` (it composes over it).
  - `bundled.py:145` (`ci_session_topology()`).
  - `_session_started_factory` at `session/__init__.py:433`, which forwards parameters into the `SessionStarted` Struct.
- 82 test files reference `session_topology(` or `SessionRegistry(`; the kwargs-restating subset is the test-side consolidation target for the `SessionConfig` builder.
- Four parameters are placeholders on the daemon's call-site contract, named in `session_topology`'s own comment; `SessionConfig` keeps them so the boundary signature holds.

### TurnState, advance, Phase

- The session has 20 `Trigger(` declarations in `session/__init__.py`, with 19 enum-pinned Trigger ids on `_Vocab` (`:1072`–`:1090`).
- The phase lives in predicate conjunctions built from the Ctx-helpers `_step_of` (`:1273`), `_turn_index` (`:1283`), `_pending_changes` (`:1301`), `_turn_message` (`:1312`), `_producer_kind_from_ref` (`:1318`), `_answers_reply` (`:1406`), `_turn_open` (`:1411`) and `_final_reply` (`:1416`), plus the message helper `_skill_of` (`:1288`). The two `model-on-tool-result` Triggers share `start=model` and are told apart by step count in inline lambdas: `_answers_reply(c) and _step_of(c) + 1 < turn_max_steps` for `T_MODEL_ON_TOOL_RESULT` (`:1725`) against `>= turn_max_steps` for `T_MODEL_WRAP_UP_ON_TOOL_RESULT` (`:1736`). The names `more_steps_allowed`/`step_limit_reached` in the design paper's 2026-11-09 prose do not exist in the code; these lambdas are what `advance` folds.
- `class TurnState`, `def advance`, `class Phase` and `phase_is` do not exist in `session/`. Target: a frozen `TurnState` (`phase`, `turn_index`, `step`), a pure `advance(state, event) -> TurnState`, a closed `Phase` enum, and an eighth session View that runs `advance`, beside the seven typed View handles already at `:1107`–`:1131`.

### The registry split

- `session_registry.py` is 1,885 lines. `class SessionRegistry` (`:303`) has 33 methods (25 public, 8 private); the file also holds `TurnHandle` (`:262`), `_FlockedIndex` (`:1639`), `scan_record_status` (`:1857`), `manifest_from_dict` (`:1864`), `SessionManifest` (`:102`), the `SessionStatus`/`WorkspaceShape` enums, and six exception types. The 39 methods fall into three jobs, which are the three target services:
  - **Name index:** `boot_scan` (`:405`), `create` (`:476`), `set_name` (`:566`), `by_name` (`:813`), `get` (`:816`), `list_all` (`:819`), `list_children` (`:823`), `descendants` (`:830`), `has_session_dir` (`:1208`), `delete` (`:1244`), and `_FlockedIndex` (the persistent `by-name.json` under `fcntl.flock`).
  - **Manifest store:** `set_tools` (`:595`), `set_per_turn` (`:611`), `set_driver_params` (`:623`), `set_bundle` (`:732`), `set_controls` (`:770`), `set_driver` (`:787`), `update_status` (`:1220`), `append_event` (`:1142`), with `SessionManifest`, `manifest_from_dict` and `scan_record_status`.
  - **Turn dispatcher:** `turn_sync` (`:849`), `try_enqueue_turn` (`:1015`), `dequeue_turn` (`:1029`), `turn_queue_cap` (`:1037`), `next_turn_index` (`:1040`), `advance_turn_index` (`:1053`), `interrupt` (`:1057`), `TurnHandle`, and the `worker` threads (`:1535`, `:1599`).
- Target: split in place into manifest store, name index and turn dispatcher (the design's `session/service.py`), keeping the file path and the exported name until stage 12.

### SessionRecord.turns()

- Three readers decide what a turn is: `turn_replies` at `session/vocabulary.py:213`, `slice_kind_matches` at `session/context_slice.py:23`, `turn_pairings` at `session/language_lines.py:167`. Target: `SessionRecord.turns()` as the one definition, with the three readers moved onto it.

## 2. Technique phases, as waves

The design names the technique for each piece; each phase is a wave of cards at two files and one concept.

- **SessionConfig.** Introduce Parameter Object (the Struct with 32 fields, `session_topology` taking it), then Preserve Whole Object one caller at a time: `start_build`, `runs/review.py`, `ci_session_topology`, `_session_started_factory`. Cluster splits (driver, workspace, prompt) are deferred past this epic.
- **The turn as a View.** Extract Function names each predicate conjunction; Extract Function builds `advance`; a View calls it beside the existing Triggers; a Characterization test over session records shows the View and the predicates agree; Substitute Algorithm moves each of the 20 Triggers onto `phase_is`.
- **The registry split.** Move Field and Extract Class carve the three services out of `SessionRegistry`, in place.
- **The turn definition.** Combine Functions into Class on `SessionRecord`; Substitute Algorithm at the three reader call sites.

## 3. Vocabulary delta

Card 389 enum-pinned the session's Producer kinds, Trigger ids and View names to their committed strings, and ~70 tests read those constants. The turn-as-View reshape must leave every pinned name where it is. The new pieces:

- `Phase` is an in-code enum read by predicates; it names nothing on the record, so no proposal.
- The `advance` reducer View is a registered topology View, so its name joins the other seven in the manifest's `views` list (`runtime.py:626` writes `"views": sorted(reg.views)`; the seven names `results`…`turn_history` are at `:1092`–`:1098`). It is therefore a `NEW_TAG_PROPOSED`-class addition to the session vocabulary, ratified as a typed proposal in `process/signals/proposals.json` with a version bump, and every committed session record regenerates with the one added View name — a stated record change that lands by itself, as the design treats the initial-Producers manifest field. The vocabulary card lands before the card that registers the View, and the comparator runs with the added name as the only session-record difference.

## 4. Observation contract

- The comparator with its committed old-to-new name map over every session record the epic regenerates. No session name moves, so the map is identity for stage 7; a record changes only if the new View is added to the manifest, and then only by that field.
- Characterization tests: `advance` as a table of (state, event) → state, and a test that the reducer View and the current predicates agree over committed session records.
- The parked-session fixture, through `tests/test_parked_session_resumes_under_converted_session.py`.
- `scripts/ci_local.sh 3.14` with realmodel; `substrate conformance --no-perf` (15 checks); substrate-ui build-table 1–7.
- At the epic's integration card, the milestone axis: the packaged app's harnesses, build-table 8–16, which need the `uv` and app path on the grading machine.

## 5. substrate-ui side, paired

- `substrate_boundary.py` exports `SessionManifest` (`:34`), `SessionRegistry` (`:35`), `SessionStatus` (`:36`) and `session_topology` (`:71`). It keeps `session_topology`'s signature by building `SessionConfig` from today's keyword arguments inside the boundary, and exports the composed service under the name `SessionRegistry`, so `server.py`, `scripts/gen_kinds.py`, the shakeout fixture and the lines that construct `SessionRegistry` stay unchanged.
- Two private reads change: `tests/test_server_session_queue_cap.py` and `tests/test_session_registry_first_turn_uses_run.py`.
- Each substrate card that changes a name substrate-ui imports has its substrate-ui card, tested in the worktree pair and merged together.

## 6. Canonical homes

Rows added to `WORKING_AGREEMENT.md` as the pieces land, with the module-path moves themselves deferred to stage 12:

- `SessionConfig` — `session/` (its file chosen when the card is written).
- `TurnState`, `Phase`, `advance` — `session/`.
- Manifest store, name index, turn dispatcher — `session_registry.py`, in place, until stage 12 moves them to `session/service.py`.
- `SessionRecord` — `session/`.

## 7. Consumers

- `SessionConfig`'s production consumer is `session_topology`, in the first card.
- The `advance` View's consumer is the Triggers reading `phase_is`, in the same wave.
- The three registry services' consumer is the daemon turn path reached through `server.py` and the boundary's `SessionRegistry`.
- `SessionRecord.turns()`'s consumers are the three current reader call sites, moved in the same wave.

## Open question for the breakdown

Whether `SessionRecord.turns()` at stage 7 reads today's record functions and is rebased onto `Record` at stage 10, or waits for `Record`. The SEQUENCE places `SessionRecord.turns()` in stage 7 and `Record` in stage 10, so the default is: build `turns()` on today's reader surface now, rebase at stage 10. The breakdown's first `SessionRecord` card confirms this against the code it touches.
