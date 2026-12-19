# The files of pass 3, and who cards them

Pass 3 starts from `d5360b3b` on branch `pass3-run2`; substrate-ui from `34f3a730`. The pass is complete when every file below is carded and built, or shown by its writer to need no change.

| Group | Files | Cards | Deck | Starts |
| --- | --- | --- | --- | --- |
| record: `event/`, `record/`, the four modules at the top | 27 | 001–060 | `DECK-record.md` | at once |
| parts: `producer/`, `view/`, `predicate/`, `trigger/`, `route/`, `termination/` | 18 | 061–120 | `DECK-parts.md` | after record |
| run: `bus/`, `topology/`, `runtime/` | 22 | 121–200 | `DECK-run.md` | after parts |
| callers: files outside the library that name what the pass changes | 58 | 201–260 | `DECK-callers.md` | after run |
| closing: the rows the four decks leave unwritten (S5) | 3 | 261–300 | `DECK-closing.md` | after callers |
| speed: what the append path works out again for every event | 7 | 301–330 | `DECK-speed.md` | after closing |
| subscription: `Subscription` and `ViewShape` go | 23 | 331–380 | `DECK-subscription.md` | after closing, beside speed |

The groups start in order, because each quotes files as the one before leaves them (S3). A test that covers a group's files goes with that group.

The library's files are `git ls-files` over the packages the plan's pass 3 names. The files of callers are `git grep -lP` over both repositories for the names the plan removes or renames; each writer searches again (A2).

## record

```
src/substrate/__init__.py
src/substrate/encoding.py
src/substrate/event/__init__.py
src/substrate/event/event.py
src/substrate/event/kinds.py
src/substrate/event/lifecycle.py
src/substrate/exceptions.py
src/substrate/record/__init__.py
src/substrate/record/blobstore.py
src/substrate/record/exceptions.py
src/substrate/record/framing.py
src/substrate/record/inputs.py
src/substrate/record/live.py
src/substrate/record/locking.py
src/substrate/record/projections/__init__.py
src/substrate/record/projections/divergence.py
src/substrate/record/projections/graph.py
src/substrate/record/projections/narration.py
src/substrate/record/projections/provenance.py
src/substrate/record/projections/summary.py
src/substrate/record/read_model.py
src/substrate/record/record_reader.py
src/substrate/record/record_writer.py
src/substrate/record/replay.py
src/substrate/record/sidecar.py
src/substrate/record/utils.py
src/substrate/utils.py
```

## parts

```
src/substrate/predicate/__init__.py
src/substrate/predicate/definition.py
src/substrate/producer/__init__.py
src/substrate/producer/definition.py
src/substrate/producer/embedded.py
src/substrate/producer/exceptions.py
src/substrate/producer/failure.py
src/substrate/route/__init__.py
src/substrate/route/route.py
src/substrate/termination/__init__.py
src/substrate/termination/policy.py
src/substrate/termination/recipes.py
src/substrate/trigger/__init__.py
src/substrate/trigger/context.py
src/substrate/trigger/definition.py
src/substrate/view/__init__.py
src/substrate/view/definition.py
src/substrate/view/standard.py
```

## run

```
src/substrate/bus/__init__.py
src/substrate/bus/bus.py
src/substrate/bus/exceptions.py
src/substrate/runtime/__init__.py
src/substrate/runtime/exceptions.py
src/substrate/runtime/execution.py
src/substrate/runtime/external_event.py
src/substrate/runtime/lifecycle_events.py
src/substrate/runtime/payload_resolution.py
src/substrate/runtime/producer_input.py
src/substrate/runtime/producer_supervisor.py
src/substrate/runtime/run_finalisation.py
src/substrate/runtime/run_result.py
src/substrate/runtime/run_start.py
src/substrate/runtime/run_terminator.py
src/substrate/runtime/subscription_index.py
src/substrate/runtime/trigger_firing.py
src/substrate/topology/__init__.py
src/substrate/topology/builder.py
src/substrate/topology/definition.py
src/substrate/topology/join.py
src/substrate/topology/registration.py
```

## callers

```
docs/api.md
research/swebench/confirmatory.py
research/tests/swebench/test_assay_swebench_matrix.py
research/tests/swebench/test_container_solve_and_grade_arm.py
research/tests/swebench/test_log_projection_oracle_producer_failed.py
research/tests/swebench/test_solve_and_grade_arm_and_suite.py
research/tests/swebench/test_solve_and_grade_topology.py
src/substrate/cli/inspect.py
src/substrate/cli/validate.py
src/substrate/conformance/performance.py
src/substrate/conformance/record_checks.py
src/substrate/models/__init__.py
src/substrate/models/exceptions.py
src/substrate/models/model_capabilities.py
src/substrate/models/ollama/connection.py
src/substrate/models/ollama/introspection.py
src/substrate/models/rate_limit.py
src/substrate/tools/__init__.py
src/substrate/tools/exceptions.py
src/substrate/tools/file_tools.py
src/substrate/tools/tool.py
src/substrate/topologies/tool_loop/tool_runner.py
tests/cli/test_command_line.py
tests/models/ollama/test_ollama_connection.py
tests/models/ollama/test_ollama_context_tokens.py
tests/models/test_rate_limit.py
tests/producer/test_composition.py
tests/producer/test_producer_runs_from_declaration.py
tests/record/test_inspect.py
tests/record/test_record_read_model.py
tests/record/test_unsupported_frame_version.py
tests/runtime/test_budget.py
tests/runtime/test_budget_wall_seconds.py
tests/runtime/test_lifecycle_structs.py
tests/runtime/test_robustness_failures.py
tests/runtime/test_runtime_liveness.py
tests/runtime/test_subscription_index.py
tests/test_exceptions.py
tests/tools/test_walking_tools_bounded.py
tests/topologies/tool_loop/test_tool_context.py
tests/topology/test_builder_equivalence.py
tests/topology/test_declaration_state_shared.py
tests/topology/test_describe.py
tests/topology/test_to_registration.py
tests/topology/test_typed_topology.py
../substrate-ui/daemon/runs/routes_records.py
../substrate-ui/harness/fixtures/code/tools.py
../substrate-ui/scripts/gen_kinds.py
../substrate-ui/substrate_boundary.py
../substrate-ui/tests/orchestration/drivers/test_context_tokens_cache.py
../substrate-ui/tests/orchestration/prompts/test_seed_alone_exceeds.py
../substrate-ui/tests/orchestration/session/test_kind_names.py
../substrate-ui/tests/orchestration/session/test_scripted_session_declaration.py
../substrate-ui/tests/orchestration/session/test_session_producers.py
../substrate-ui/tests/orchestration/session/test_session_topology_order.py
../substrate-ui/tests/orchestration/session/test_session_topology_refuses_all_completed.py
../substrate-ui/tests/orchestration/session/test_trigger_names.py
../substrate-ui/topologies/session/model_drivers/context_window.py
```

## closing

```
process/WORKING_AGREEMENT.md
src/substrate/event/event.py
src/substrate/topology/topology.py
```

The rows: in `WORKING_AGREEMENT.md`, every row the decks list "for the cards that close the pass"; in `event/event.py`, comment 7 on `Subscription` (`DECK-record.md`, "Cross-package"); in `topology/topology.py`, as the earlier cards leave it, a Trigger or a Route on a lifecycle event (`DECK-callers.md`, gap 1).

## speed

Pass 3 appends about 12% fewer events a second than pass 2 on one and the same probe: pass 2's `conformance/performance.py` gives 59,400 on pass 2's library and 51,900 on this one. Nothing may be slower than pass 2. Technical spec §6.5: the index is "Built once at registration freeze, immutable for the run", and a lookup is "two dict gets plus iteration over actual matches". A profile of both libraries shows what is done again for each event:

| Place | Done for each event | Pass 2 |
| --- | --- | --- |
| `bus/dispatch.py`, `parts_reached_by` | a set is filled and sorted, three times an event | the stored list, when one bucket matches |
| `bus/resolution.py`, `_declared_version` | a dict of the Producer's event types is built | built once, when the run opened |
| `trigger/firing.py`, `answer` | `event_types`, the Predicate and the namespace are read from the Trigger through properties, and two methods are called, for each Trigger | read from the registered Trigger, in one method |
| `termination/terminator.py`, `consult`, with `started` and `ended` of `bus/open_bus.py` | the ended Producers are summed again | a counter |
| `topology/runtime.py`, `_write_until_done` | `_flush_scheduled` and `_is_emission_or_end_of` for each message | the flush alone |

```
src/substrate/bus/dispatch.py
src/substrate/bus/resolution.py
src/substrate/bus/open_bus.py
src/substrate/trigger/firing.py
src/substrate/termination/terminator.py
src/substrate/topology/runtime.py
tests/topology/test_runtime.py
```

`tests/topology/test_runtime.py` gains the test of the plan's pass 5 line on interrupts: in a live run, an event from a Producer that stays running makes the TerminationPolicy cancel another, and nothing calls the `Runtime`.

## subscription

The plan's pass 3: `Subscription`: "Removed; what a View, Trigger or Route listens to is its own `on`". `ViewShape`: "Removed; the parts are the types". Both still stand. Their users, in both repositories, move: a View in the new form has its `on`, and the projection an old-form View makes, which stays until pass 6, says what it listens to with the two names a View already answers, `kinds` and `producers`. The plan keeps the paths substrate-ui imports until pass 5; substrate-ui moves off this one here.

```
src/substrate/event/event.py
src/substrate/event/__init__.py
src/substrate/__init__.py
src/substrate/view/view.py
src/substrate/view/standard.py
src/substrate/view/definition.py
src/substrate/view/__init__.py
src/substrate/record/projections/provenance.py
src/substrate/trigger/context.py
src/substrate/examples/spec_references/pipeline.py
docs/api.md
process/WORKING_AGREEMENT.md
tests/event/test_event_types.py
tests/runtime/test_robustness_failures.py
tests/runtime/test_runtime_liveness.py
tests/topology/test_validate.py
tests/view/test_view.py
tests/view/test_standard.py
../substrate-ui/substrate_boundary.py
../substrate-ui/gen_demo_records.py
../substrate-ui/topologies/session/views/projections.py
../substrate-ui/vulture_whitelist.py
../substrate-ui/tests/orchestration/ (test_one_shot_runs_report.py, test_defect_turn_state_view.py)
```
