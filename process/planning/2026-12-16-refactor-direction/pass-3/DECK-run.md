# Deck: run, cards 121–161

The group is `bus/`, `topology/` and `runtime/`: 22 files. The cards are written against `ebbfd3eb`, with every file that cards 001–081 change quoted as those cards leave it. All 22 files were read in full, and so was every file outside the group that a card changes, except `view/view.py`, `producer/producer.py`, `predicate/predicate.py` and `trigger/trigger.py`, which exist only as the text of cards 064, 061–069, 067 and 073. Cards 162–200 are unused.

## Concerns

From pass 3 of the plan, the parts that fall in these files:

- `Firing` goes into the Trigger, the subscription index into the Bus as its dispatch, and the resolution of a message into the Bus's append.
- The Bus owns the run's phase and last event, and no module reads the Runtime's private fields.
- `Registration` and its parts go; the Bus and the run read the Topology's parts.
- `TermContext` and the end of a run go into TerminationPolicy, `Join` into the Topology, and the rest of `runtime/` under `Topology.run()`.
- The Topology holds the Bus, runs itself, and is composed of Topologies.
- An input Producer takes the place of the outside events, and a Topology inside a Producer that of the embedding.
- `SLF001` and `FBT001` find nothing in the library and are on for it; the contract on declaring parts gains the Topology.
- Every old public form is marked deprecated.

## Searches

Run from the root of the worktree at `ebbfd3eb`. `rf` stands for `uv run --locked --extra dev --python 3.12 ruff check`.

### S1. Private members and flags

`rf --isolated --target-version py312 --select N818,SLF001,FBT001 --output-format concise src/substrate/{bus,topology,runtime}`: 30 findings, all `SLF001`. `bus/bus.py` 12 (lines 112, 118, 132, 140–144, 156, 191, 192, 215), `runtime/run_terminator.py` 12 (lines 32, 34, 47, 51, 52, 55, 57, 62, 64, 67 and 72 twice), `runtime/run_result.py:54`, and `topology/definition.py` 5, which card 068 mends. The same command over `src/substrate` finds 42 more, in `cli/`, `examples/`, `models/` and `testing_support/`.

### S2. The Registration

`git grep -nP 'topology\.registration' -- src tests research`: 16 lines. In the core: `bus.py:46`, `embedded.py:25`, `producer/definition.py:16`, `execution.py:24`, `payload_resolution.py:20`, `producer_supervisor.py:26`, `run_start.py:29`, `trigger_firing.py:29`. Beside them `src/substrate/__init__.py:67` and five files of `tests/runtime/`.

`git grep -ln to_registration -- src tests research scripts docs`: `topology/definition.py`, `topology/registration.py`, `execution.py`, `cli/validate.py`, 11 files of `tests/`, 4 of `research/tests/swebench/`, and `docs/api.md`. In substrate-ui, `grep -rn to_registration --include='*.py'`: `scripts/gen_kinds.py` and 7 files of `tests/orchestration/`.

### S3. The modules of `runtime/`

`git grep -nP 'payload_resolution|run_finalisation|run_terminator|producer_supervisor|subscription_index|trigger_firing|runtime\.run_start' -- . ':!process' ':!docs/specs' ':!src/substrate/runtime'`: `src/substrate/__init__.py:12`, `bus.py:30,38,39`, four tests in `tests/record/` (cards 012–014), and in `tests/runtime/` `robustness_topologies.py:11`, `test_append_at_rest.py:14`, `test_budget_wall_seconds.py:19`, `test_robustness_ingestion.py:7`, `test_robustness_storage_and_cooldown.py:7`, `test_subscription_index.py:7`.

`git grep -nP 'RunStatus|RunPhase|run_result' -- src/substrate`: outside the group, `src/substrate/__init__.py:69`, `conformance/run_checks.py:33`, `producer/embedded.py:24`, `record/projections/graph.py:27` and `topologies/tool_loop/tool_runner.py:28`.

substrate-ui imports three modules of this group: `substrate.runtime.lifecycle_events`, `substrate.topology.definition` and, through the root, the rest.

### S4. `SubscriptionIndex`, `Subscription` and the shapes

`bus.py:88,89,92`, `topology/definition.py:14,148,223`, `registration.py:13,46,58`, `run_start.py:110–115`, `trigger_firing.py:46,77`.

### S5. Outside events, the embedding, the Fragment

`git grep -nP 'as_fragment|\bFragment\b|ExternalEvent|inject_event|append_at_rest|external=|EmbeddedSubstrate|Embedded\.of|resume\(|CURRENT_RUNTIME' -- src research scripts tests`: the forms are defined in `topology/definition.py`, `runtime/external_event.py`, `runtime/execution.py` and `producer/embedded.py`. Their users are in the group `callers` and in later passes; the list is under "Cross-package".

### S6. `.admit(` and `.namespaced(`

`admit` is called only at `trigger_firing.py:125`. `namespaced` is called only by `tests/topology/test_typed_topology.py:267`.

### Found by reading

- The start of a Producer, with its `TriggerFired`, is built twice: `run_start.py:61–81` and `trigger_firing.py:139–163`. Card 124.
- `started_total` and `ended_total` are kept beside the counts of the same events, and restored beside them. Card 128.
- `_last_event` and `_final_event` are always the same event. Card 128.
- `consult(None, quiescent=True)` and `consult(event, quiescent=False)` are the only two calls, so the flag says what the event says. Card 130.
- `Fragment.namespaced` renames a View but not the closures that read it, so such a Trigger raises `KeyError`, and it leaves `trigger.start` unrenamed. Cards 151, 152, 154.
- A last event that cannot be written (`run_terminator.py:65,76`) and a sidecar that cannot be flushed (`execution.py:172`) are dropped without a word. Cards 128 and 134 log them.
- `producer_supervisor.py` takes its `Budget` and `Cap` from the Registration's module. Card 129.

## Cards

| Card | Slug | Kind | Files | Prerequisites |
| --- | --- | --- | --- | --- |
| 121 | a-view-gives-what-it-listens-to | add | `view/view.py`, `tests/view/test_view.py` | 064 |
| 122 | the-bus-dispatches-an-event-to-its-parts | add | `bus/dispatch.py` (new), `tests/bus/test_dispatch.py` (new), the form's tree | 121 |
| 123 | a-firing-policy-remembers-one-trigger | finish | `trigger/trigger.py`, `runtime/trigger_firing.py` | 073 |
| 124 | the-start-of-a-producer-instance | add | `producer/start.py` (new), `tests/producer/test_start.py` (new), the form's tree | 006, 008, 061 |
| 125 | firing-is-the-triggers | fold | `trigger/firing.py` (new), `tests/trigger/test_firing.py` (new), the form's tree | 073, 075, 123, 124 |
| 126 | the-bus-has-the-runs-phase | add | `bus/phase.py` (new), the form's tree | 122 |
| 127 | the-bus-resolves-what-it-is-given | fold | `bus/resolution.py` (new), `tests/bus/test_resolution.py` (new), the form's tree | 006, 007, 061, 126 |
| 128 | the-open-bus-owns-a-runs-state | add | `bus/open_bus.py` (new), `tests/bus/test_open_bus.py` (new), the form's tree | 121, 122, 124–127 |
| 129 | the-producer-supervisor-reads-producers | fold | `producer/supervisor.py` (new), `producer/exceptions.py`, the form's tree | 062, 069, 124, 128 |
| 130 | the-terminator-carries-out-the-policy | fold | `termination/terminator.py` (new), `tests/termination/test_terminator.py` (new), the form's tree | 128 |
| 131 | the-topology-has-its-module | move | `topology/topology.py` (new), `topology/definition.py`, the form's tree | 010, 068 |
| 132 | the-topology-gives-a-run-what-it-needs | add | `topology/topology.py`, `tests/topology/test_validate.py` (new) | 121, 123, 131 |
| 133 | how-a-run-opens | add | `topology/run_start.py` (new), `tests/topology/test_run_start.py` (new), the form's tree | 003, 124, 131 |
| 134 | the-runtime-drives-the-parts | add | `topology/runtime.py` (new), `tests/topology/test_runtime.py` (new), the form's tree | 125, 128–130, 132, 133, 160 |
| 135 | two-importers-leave-the-old-run | retarget | `producer/embedded.py`, `tests/runtime/test_budget_wall_seconds.py` | 010, 063, 069, 129, 131 |
| 136 | the-old-run-goes | finish | `runtime/execution.py` | 134, 135, 159, 160 |
| 137 | a-declared-bus-is-opened-for-each-run | finish | `bus/bus.py`, `tests/bus/test_bus.py` (new) | 125, 128, 136, 161 |
| 138 | the-topology-holds-the-bus | fold | `topology/topology.py`, `topology/runtime.py` | 132, 134, 137 |
| 139 | outside-events-use-the-bus-resolution | finish | `runtime/external_event.py`, `runtime/__init__.py` | 008, 127, 136, 137 |
| 140 | robustness-topologies-and-at-rest-threshold-import | retarget | `tests/runtime/robustness_topologies.py`, `tests/runtime/test_append_at_rest.py` | 006 |
| 141 | ingestion-and-storage-threshold-import | retarget | `tests/runtime/test_robustness_ingestion.py`, `tests/runtime/test_robustness_storage_and_cooldown.py` | 012–015, 140 |
| 142 | the-old-start-and-end-of-a-run-go | remove | `runtime/run_start.py`, `runtime/run_finalisation.py`, the form's tree | 136, 161 |
| 143 | the-old-firing-goes | remove | `runtime/trigger_firing.py`, `runtime/producer_input.py`, the form's tree | 137, 139, 142 |
| 144 | the-subscription-index-goes | remove | `runtime/subscription_index.py`, `tests/runtime/test_subscription_index.py`, the form's tree | 122, 137, 139, 143 |
| 145 | the-old-payload-resolution-goes | remove | `runtime/payload_resolution.py`, `runtime/exceptions.py`, the form's tree | 129, 136, 137, 139, 141, 161 |
| 146 | the-result-of-a-run-has-its-module | move | `topology/run_result.py` (new), `runtime/run_result.py`, the form's tree | 126, 134, 136, 137, 139, 160 |
| 147 | the-run-and-the-graph-read-the-new-paths | retarget | `topology/runtime.py`, `record/projections/graph.py` | 134, 138, 146 |
| 148 | the-topology-runs-itself | add | `topology/topology.py`, `tests/topology/test_run.py` (new) | 134, 138, 147 |
| 149 | an-outside-event-comes-from-a-producer | add | `producer/input_producer.py` (new), `tests/producer/test_input_producer.py` (new), the form's tree | 061, 129, 134, 148 |
| 150 | a-topology-runs-inside-a-producer | add | `producer/topology_producer.py` (new), `tests/producer/test_topology_producer.py` (new), the form's tree | 062, 063, 126, 148, 149 |
| 151 | a-context-reads-its-own-namespace | add | `trigger/context.py`, `tests/trigger/test_context.py` (new) | 064, 068, 128 |
| 152 | a-namespaced-trigger-is-named-once | finish | `trigger/trigger.py`, `trigger/firing.py` | 123, 125, 151 |
| 153 | a-topology-may-be-a-part-of-another | add | `topology/topology.py`, `tests/topology/test_typed_topology.py` | 074, 132, 138 |
| 154 | topologies-are-composed-of-topologies | add | `topology/topology.py`, `tests/topology/test_composition.py` (new) | 121, 148, 151–153 |
| 155 | the-builder-and-the-join-read-the-new-paths | finish | `topology/builder.py`, `topology/join.py` | 061, 064, 073, 131 |
| 156 | the-registration-is-read-by-no-run | finish | `topology/registration.py`, `topology/__init__.py` | 069, 135, 136, 146, 148 |
| 157 | the-tool-checks-know-the-run | finish | `pyproject.toml` | 079, 137, 146, 150, 154, 161 |
| 158 | the-public-api-names-the-run | finish | `src/substrate/__init__.py`, `docs/api.md` | 078, 148–150, 154, 156 |
| 159 | the-old-bus-and-terminator-state-what-they-read | finish | `bus/bus.py`, `runtime/run_terminator.py` | none |
| 160 | the-current-run-is-typed-by-what-is-read-of-it | finish | `runtime/run_result.py` | none |
| 161 | the-old-terminator-and-supervisor-go | remove | `runtime/run_terminator.py`, `runtime/producer_supervisor.py`, the form's tree | 135, 136 |

**Build order, which is not the order of the numbers:** 121–133, 159, 160, 134, 135, 136, 161, 137–158.

The new run is written and tested beside the old in 121 to 134. Cards 159 and 160 free the old modules from the class `Runtime`, so that card 136 can switch every run by changing one file. Cards 161, 137 and 142 to 145 remove what is left of the old. Files changed by more than one card of this deck, each in a chain that keeps the code working: `topology/topology.py` (131, 132, 138, 148, 153, 154), `topology/runtime.py` (134, 138, 147), `trigger/trigger.py` (123, 152), `trigger/firing.py` (125, 152), `bus/bus.py` (159, 137), `runtime/run_result.py` (160, 146), `runtime/run_terminator.py` (159, 161), `runtime/trigger_firing.py` (123, 143). `FORM-substrate.md` changes in the same commit as each module, because the hook's structure test compares the two.

No card changes a committed run record. Card 136 runs `scripts/diff_regenerated_records.py`, because it is the card after which every run goes through the new code.

## Every instance and its card

| Instance | Card |
| --- | --- |
| S1 `bus.py` | 128; the file in 137 |
| S1 `run_terminator.py` | 130; removed in 161 |
| S1 `run_result.py:54` | 146 |
| S1 the two codes | 157 |
| S2 the readers in `bus/` and `runtime/` | 127–130, 132–134; gone in 136, 137, 142, 143, 145, 161 |
| S2 `embedded.py:25` | 135 |
| S2 `Registrable` | 135, 136; removed in 156 |
| S2 `to_registration()`, `describe(registration)` and the module | deprecated in 156, 158; removed by the group `callers`, below |
| S3 `lifecycle_events.py` | needs none: the old path that substrate-ui imports |
| S3 `payload_resolution.py` | 127; removed in 145 |
| S3 `producer_input.py` | 124; removed in 143 |
| S3 `producer_supervisor.py` | 129; removed in 161 |
| S3 `run_finalisation.py`, `run_terminator.py` | 130; removed in 142, 161 |
| S3 `run_start.py` | 133; removed in 142 |
| S3 `execution.py` | 134; the old path in 136 |
| S3 `run_result.py` | 126, 146; its readers 147, 158 |
| S3 the imports in `tests/runtime/` | 135, 140, 141, 144 |
| S4 the index | 122; removed in 144 |
| S4 `Subscription` in the Bus and the run | 121, 122, 133, 137 |
| S4 `Firing` | 125; the old one removed in 143 |
| S5 the Bus in the Topology | 137, 138 |
| S5 `Topology.run()` | 148 |
| S5 outside events | 134, 149 |
| S5 the embedding | 150 |
| S5 the Fragment | 151–154 |
| S6 `admit` | 123 |
| The old forms marked deprecated | 139, 155, 156, 158 |

## Every file of the group

| File | Cards |
| --- | --- |
| `bus/__init__.py` | needs none; it names `Bus` and the error, as before |
| `bus/bus.py` | 159, 137 |
| `bus/exceptions.py` | needs none |
| `runtime/__init__.py` | 139 |
| `runtime/exceptions.py` | 145 |
| `runtime/execution.py` | 136 |
| `runtime/external_event.py` | 139 |
| `runtime/lifecycle_events.py` | needs none |
| `runtime/payload_resolution.py` | 145 |
| `runtime/producer_input.py` | 143 |
| `runtime/producer_supervisor.py` | 161 |
| `runtime/run_finalisation.py` | 142 |
| `runtime/run_result.py` | 160, 146 |
| `runtime/run_start.py` | 142 |
| `runtime/run_terminator.py` | 159, 161 |
| `runtime/subscription_index.py` | 144 |
| `runtime/trigger_firing.py` | 123, 143 |
| `topology/__init__.py` | 156 |
| `topology/builder.py` | 155 |
| `topology/definition.py` | 131 |
| `topology/join.py` | 155 |
| `topology/registration.py` | 156 |

After the deck `runtime/` holds six files: the face, the deprecated outside events with their error, and the old paths `execution.py`, `run_result.py` and `lifecycle_events.py`.

## Not done here

- **The Registration is not removed.** The plan removes it in pass 3. Its readers outside the core are the 25 files under "For `callers`" below, and all of them are in that group's list. No run reads it after card 136. The last card of `callers` removes `topology/registration.py`, `to_registration`, `describe`, the helpers `_producer_kind_reg`, `_trigger_reg`, `_fixed_factory` and `_lower_transform` in `topology/topology.py`, and the names in the three faces and `docs/api.md`.
- **A live run has no handle but the `Runtime`.** `Topology.run()` returns when the run is over. To cancel a Producer, list the live ones or start one from outside, code makes the `Runtime` and starts it with `Runtime.run`, as substrate-ui's `session_inputs/interrupt.py`, `session_inputs/append.py` and `turn_execution/threads.py` do. Pass 6 removes "`Runtime.run` as a public entry", and the plan names no form that such code moves to. It is needed before pass 5 moves the session.
- **The bodies of the old forms** are not rewritten: `runtime/external_event.py`, `producer/embedded.py`, `topology/builder.py`, `topology/registration.py`. Pass 6 removes them.

## Breaks of rules 11 to 20 that no card mends

| Place | What is there | Rule |
| --- | --- | --- |
| `topology/topology.py`, `from dataclasses import dataclass as _dc` and its like | imports renamed with an underscore; moved as they are, and the new lines follow them | 17 |
| `topology/topology.py`, `_refuse_unconnected`, and the two checks for one id | the same check for Triggers and for Routes, written twice | 12 |
| `record/sidecar.py`, read by `trigger/firing.py` and `topology/runtime.py` | `None` stands for "no diagnostics", so each use asks first | 13 |

The plan names none of these places.

## Cross-package

Files outside the group that a card changes. The group that owns each quotes it as the card leaves it:

| File | Card | Group |
| --- | --- | --- |
| `view/view.py`, `tests/view/test_view.py` | 121 | parts |
| `trigger/trigger.py` | 123, 152 | parts |
| `trigger/context.py` | 151 | parts |
| `producer/exceptions.py` | 129 | parts |
| `producer/embedded.py` | 135 | parts |
| `record/projections/graph.py` | 147 | record |
| `src/substrate/__init__.py` | 158 | record |
| `docs/api.md` | 158 | callers |
| `tests/runtime/test_budget_wall_seconds.py`, `tests/topology/test_typed_topology.py` | 135, 153 | callers; carded here for the lines that name what these cards change |
| `tests/runtime/test_subscription_index.py` | 144, removed | callers |
| `tests/runtime/robustness_topologies.py`, `test_append_at_rest.py`, `test_robustness_ingestion.py`, `test_robustness_storage_and_cooldown.py` | 140, 141 | in no list |
| `pyproject.toml` | 157 | in no list |

`testing_support/runtime_faults.py` replaces `Runtime._flush_scheduled` and `Runtime._resume_bootstrap`. Both keep their names, so it does not change.

For `callers`:

- **`to_registration()`**: `cli/validate.py`; `tests/cli/test_command_line.py`, `tests/producer/test_composition.py`, `tests/runtime/test_budget.py`, `test_budget_wall_seconds.py`, `test_robustness_failures.py`, `test_runtime_liveness.py`, `tests/topology/test_builder_equivalence.py`, `test_declaration_state_shared.py`, `test_describe.py`, `test_to_registration.py`, `test_typed_topology.py`; `research/tests/swebench/test_assay_swebench_matrix.py`, `test_container_solve_and_grade_arm.py`, `test_solve_and_grade_arm_and_suite.py`, `test_solve_and_grade_topology.py`; `docs/api.md`; and in substrate-ui `scripts/gen_kinds.py` with `test_seed_alone_exceeds.py`, `test_session_producers.py`, `test_session_topology_order.py`, `test_kind_names.py`, `test_session_topology_refuses_all_completed.py`, `test_trigger_names.py` and `test_scripted_session_declaration.py`.

| Read today | Read instead |
| --- | --- |
| `reg.producer_kinds`, its keys | `{producer.kind for producer in topology.producers}` |
| `reg.producer_kinds[kind].factory()` | `topology.bodies_for_run()[kind]` |
| `reg.producer_kinds[kind].budget`, `.export_map`, `.schemas` | the Producer's `budget`, `export_map`, `emits` |
| `reg.triggers`, `.starts`, `.predicate`, `.input_builder`, `.on` | `topology.triggers`, `.start.kind`, `.when`, `.input`, `.event_types` |
| `reg.routes`, `.slot` | `topology.routes`, `.into.wire_name` |
| `reg.termination`, `reg.has_wall_clock_cooldown` | `topology.termination_policy`, `topology.has_wall_clock_cooldown` |
| `topology.to_registration()` for its refusals | `topology.validate()` and `topology.bodies_for_run()` |
| `topology.describe(reg)` | `topology.manifest(topology.bodies_for_run())` |

- **`Budget` and `Cap` from `topology.registration`**: `test_budget.py:9,122`, `test_cancel_producer.py:17`, `test_producer_timeout_error.py:16`, `test_runtime_liveness.py:20`. `test_cancel_producer.py` and `test_producer_timeout_error.py` are in no list of `CHUNKS.md`.
- **The old paths** `topology.definition` (86 files under `src`, `tests`, `research` and `scripts` at `ebbfd3eb`, this group's own among them), `runtime.execution` and `runtime.run_result` work until pass 6.
- **The Fragment**: `topologies/best_of_n/topology.py`, `examples/conversation/engine.py`, `examples/natural_conversation.py`, `examples/fanout_review.py`, `research/swebench/solve_and_grade.py` and their tests. Pass 4 moves the examples.
- **The guides** that show `Runtime(root).run(topology)`: `docs/adding-a-topology.md`, `docs/tutorial.md`, `docs/architecture/topology-and-runtime.md`, `docs/tool-loop/tool-loop-agent.md`. None is in `CHUNKS.md`.

For the cards that close the pass, `process/WORKING_AGREEMENT.md`: rows 62–68 (the Topology, the Registration, the Runtime, the end and the opening of a run, the Bus), 115 (`BUDGET_US` and `HYSTERESIS_K` are in `topology/runtime.py`), 127–131 (the index, `Firing`, `producer_input`, the resolution, the result) and 201.

## Settlements

- **Two classes for the Bus.** `Bus` is the part a Topology holds, and `OpenBus` is that Bus during one run. Grounds: the plan, "`topology.bus`" beside "`Topology.run()`, which creates each run's log, sequence counter and staged messages"; rule 15, for one Topology is run many times (`test_declaration_runs_twice`). The View answers the same need with `for_new_run()`; a Bus cannot, because an open Bus has a record and a declared one has none.
- **Names of private modules** (B5): `bus/dispatch.py`, `open_bus.py`, `phase.py`, `resolution.py`; `trigger/firing.py`; `producer/start.py`, `supervisor.py`; `termination/terminator.py`; `topology/runtime.py`, `run_start.py`, `run_result.py`. The part each is in is the plan's: "Into Trigger", "Into the Bus", "(Producer)", "(TerminationPolicy)", "(the run) … under `Topology.run()`".
- **`RunStatus` and `RunPhase` are in the Bus.** Ground: the plan, "The Bus owns the run's phase". In `topology/` they would make `bus/` import the part that holds it.
- **`Runtime` stays the name of the machinery** and moves to `topology/runtime.py`. Grounds: comment 5, "The runtime contains the mechanisms for making it run"; pass 6 removes `Runtime.run` as a public entry, not the class.
- **`record_root` is asked for by `Topology.run()`.** Direction 21 writes `SessionTopology(config).run()`, and no default place for a record exists in substrate or its specs.
- **The options of a run** are passed on as a typed set, `RunOptions`, so their defaults stay in one place. Ground: rule 16; the Python library documentation, `typing.Unpack`.
- **`Topology.resume(record_root, initial)`**. The plan's row replaces "the external event of `Runtime.resume`" by an input Producer, so what a paused run is given is a Producer and its input, which is an `Initial`.
- **An input Producer is an ordinary `Producer`**, made by a function. Grounds: comment 11, "a standard producer kind"; direction 21, every part is an instance of a class substrate ships.
- **`append_at_rest` has no function of its own in the new form.** To resume with an input Producer whose event fires nothing leaves the event and the pause in the record, which is what it did. This holds for a policy that pauses on counts alone, because a resumed run first asks its policy when the resuming Producer has emitted or ended (card 134); card 149 tests it. It speaks of a paused run. After a `RunFinalised`, `append_at_rest` wrote a pause whatever the policy, and a resumed run ends as its policy decides.
- **`topology_producer` raises `EmbeddedRunFailedError`**, which exists and which the supervisor reads. So that error, unlike the rest of the embedding, must stay in pass 6.
- **A Topology without an initial Producer may be declared**, because a Fragment has none. `validate()` refuses to run it. Ground: comment 4; card 153 says which test's check moves.
- **A resumed run waits for the event it was resumed with.** It does not ask its policy before that event is recorded. Ground: `Runtime.resume(resume_event=...)`, which records the event first; a policy that pauses on counts, such as `paused_when`, would otherwise pause again and lose it.
- **What is namespaced has no policy, no initial Producers and no baseline.** Ground: technical spec §16, where `namespaced` is the Fragment's, "no termination, no initials"; a policy such as `completed(judge)` holds the Producer under its old name and would never match.
- **A run's staged messages have a key for every Slot a Route fills**, so a context can tell an empty Slot of its own namespace from one the run does not declare. Ground: rule 11; cards 128 and 151.
- **Event kinds have no namespace.** Ground: technical spec §16, "prefix kinds/View names", read with `Fragment.namespaced`, which renames Producers, Views, Triggers and Routes.
- **`Join` stays in `topology/join.py`, and `TermContext` in `termination/policy.py`.** Each is already in the part the plan names.
- **Three Protocols stand for a few cards.** The old Bus, the old terminator and `CURRENT_RUNTIME` were typed by the class `Runtime`, and the commit hook runs `mypy` on the whole library, so that class could not be replaced by itself. Cards 159 and 160 type each by the members it reads. The Protocols go with what they type, in cards 161, 137 and 146, and no card touches more than two files.
- **Tests.** `test_subscription_index.py` goes with the path it names, and card 144 gives the place of each of its cases; `tests/bus/test_dispatch.py` has the same seven parts and ten events. One check of `test_constructor_refuses_malformed_declarations` moves to a test of its own. No other test is removed or changed but for imports.

## Checks made

- A script read every card from 001 on, those of this deck in their build order, and compared each old block with the text of its file, held in memory, as the cards before it leave it. Each old block of this deck occurs once. The script wrote nothing into the tree and no card.
- After each card of this deck, every Python file it changes was given, from memory, to `ruff format` and `ruff check` with the repository's settings. No finding is left; ten were mended in the cards.
- `mypy --strict` passes on two small files typed for the purpose: the `InitVar`, the `Unpack` of options, the generic `Dispatch`, the body of an input Producer, the subclass of `Producer`, and a phase that changes behind a method. The first was also run: an including Topology has the parts of those it includes, `dataclasses.replace` does not take them twice, and a class that extends a Topology has its Bus.
- `mypy --strict` passes on two more, which assign the real `Runtime` to the Protocols of card 159 and set it as the current run under that of card 160.
- `lint-imports` with a small configuration typed for the purpose keeps a contract whose `ignore_imports` names `pathlib`.

The cards as a whole have not been checked by `mypy`, no test of theirs has been run, and no card was applied to any tree.
