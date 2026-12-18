# The files of pass 2, and who cards them

Pass 2 starts from `67ae74b2` on branch `pass2`. It is complete when every row of `FORM.md` holds and every file below is carded and built, or shown by its writer to need no change.

| Group | Cards | Files in `src/substrate` | What it does | Starts |
| --- | --- | --- | --- | --- |
| events | 001–050 | 22 | form §1, §2, §3; §6 and §7 in its files | at once |
| readers | 051–090 | 19 | §6 and §7 in files the other groups do not touch | at once |
| context | 091–120 | 10, three of them after `events` | form §4, §5; §6 and §7 in its files; then the closing cards | after `events` is written |

Build order: `events`, then `context`. `readers` is built beside them in its own worktree and merged before the closing cards. The closing cards come last.

## events

```
src/substrate/__init__.py
src/substrate/bus/bus.py
src/substrate/encoding.py
src/substrate/event/__init__.py
src/substrate/event/event.py
src/substrate/event/kinds.py
src/substrate/event/lifecycle.py            new
src/substrate/record/framing.py
src/substrate/record/projections/graph.py
src/substrate/record/projections/narration.py
src/substrate/record/projections/provenance.py
src/substrate/record/read_model.py
src/substrate/record/record_writer.py
src/substrate/runtime/__init__.py
src/substrate/runtime/execution.py
src/substrate/runtime/external_event.py
src/substrate/runtime/lifecycle_events.py   reduced to a re-export
src/substrate/runtime/payload_resolution.py
src/substrate/runtime/producer_input.py
src/substrate/runtime/producer_supervisor.py
src/substrate/runtime/run_finalisation.py
src/substrate/runtime/run_start.py
src/substrate/runtime/run_terminator.py
src/substrate/runtime/trigger_firing.py
```

That is 22 files that change, one new file and one reduced to a re-export. Two files outside the library change their imports: `src/substrate/conformance/run_checks.py`, `src/substrate/examples/spec_references/pipeline.py`. `src/substrate/runtime/run_manifest.py` changes its import here and is deleted by `context`.

Tests: `tests/event/test_vocabulary_parity.py`; `tests/record/projections/test_narrate.py`, `test_graph.py`; `tests/record/test_attach.py`, `test_damage_inside_a_record.py`, `test_framing.py`, `test_read_last_envelope.py`, `test_read_range.py`, `test_record_integrity.py`, `test_record_read_model.py`, `test_record_writer.py`, `test_topology_manifest.py`, `test_unsupported_frame_version.py`; `tests/runtime/test_cancel_producer.py`, `test_lifecycle_structs.py`, `test_robustness_ingestion.py`, `test_runtime_liveness.py`.

## readers

```
src/substrate/cli/run.py
src/substrate/cli/utils.py
src/substrate/cli/validate.py
src/substrate/predicate/definition.py
src/substrate/producer/definition.py
src/substrate/producer/embedded.py
src/substrate/producer/failure.py
src/substrate/record/blobstore.py
src/substrate/record/inputs.py
src/substrate/record/live.py
src/substrate/record/projections/divergence.py
src/substrate/record/projections/summary.py
src/substrate/record/record_reader.py
src/substrate/record/replay.py
src/substrate/record/sidecar.py
src/substrate/route/route.py
src/substrate/termination/policy.py
src/substrate/view/definition.py
src/substrate/view/standard.py
```

`src/substrate/producer/__init__.py` loses `ContextBody`. In `cli/` only §6 applies; `ANN401` comes on there in pass 4.

## context

```
src/substrate/bus/bus.py                    after events
src/substrate/runtime/execution.py          after events
src/substrate/runtime/run_manifest.py       deleted
src/substrate/runtime/trigger_firing.py     after events
src/substrate/topology/__init__.py
src/substrate/topology/definition.py
src/substrate/topology/join.py
src/substrate/topology/registration.py
src/substrate/trigger/__init__.py
src/substrate/trigger/context.py
```

Tests: `tests/topology/test_joins.py`, `tests/topology/test_typed_topology.py`. Callers of `Join.group_in` and `ready_in`: `src/substrate/examples/code_evolution.py`, `examples/research_sweep.py`, `topologies/best_of_n/topology.py`, `topologies/code_review/topology.py`. Document: `docs/api.md`, the entries for `Join` and `resolve_blob_payload`.

Two one-line changes in files of `readers`, after the merge: `record/record_reader.py` and `view/definition.py`, as form §7 says. `src/substrate/testing_support/runtime_faults.py` replaces a method of the Runtime that form §5 changes, and changes before it. Card 059 of `readers` changes line 36 of `topology/registration.py`; `context` leaves that line alone.

The closing cards: `ANN401` in `pyproject.toml` as gate 4 of the form says; the rows of `process/WORKING_AGREEMENT.md`'s canonical home registry that name what moved.

## Files of the library that no search names

`bus/__init__.py`, `bus/exceptions.py`, `exceptions.py`, `utils.py`, `predicate/__init__.py`, `producer/exceptions.py`, `record/__init__.py`, `record/exceptions.py`, `record/locking.py`, `record/projections/__init__.py`, `record/utils.py`, `route/__init__.py`, `runtime/exceptions.py`, `runtime/run_result.py`, `runtime/subscription_index.py`, `termination/__init__.py`, `termination/recipes.py`, `topology/builder.py`, `trigger/definition.py`, `view/__init__.py`, `__main__.py`. The coverage reviewer confirms each.
