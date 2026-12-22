# The files of pass 6

Pass 6 starts 2026-12-21 on branch `pass6` from substrate `36196eba` and substrate-ui `f188eacc`. The pass is complete when every file below is carded and built, or shown by its writer to need no change (G0).

The list is `git ls-files` over the plan's scope: the deprecated modules, every tracked file that still names them, the current specs the plan names, `docs/api.md`, `pyproject.toml`, and the two form files. `process/` other than the forms, `history/`, `_deprecated/`, and dated amendments are history and are not on this list.

**Count: 95 files.** 87 in substrate, 8 in substrate-ui.

The three substrate-ui production files, and the five tests that call `runtime.run(` on a Runtime they hold, are on the list so G0 can record them. T0 keeps that method; a writer shows they need no change unless a card around them does.

Groups own disjoint files and start together (S3). Execution order is `BUILD-ORDER.md`. Overflow and cross-group retargets take numbers from 251 (S4).

| Stage | Group | Files | Writers | Cards | Starts | What it does |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | src | 30 | 1 | 001–040 | at once | the 14 old-form modules go; leftover names leave the 16 modules that stay |
| 1 | tests-runtime | 22 | 1 | 041–080 | at once | tests of `Runtime` and of the old path `substrate.runtime` |
| 1 | tests-other | 27 | 1 | 081–130 | at once | other tests that still name an old form |
| 1 | docs-specs-technical | 2 | 1 | 131–160 | at once | technical draft6 and kernel v17 |
| 1 | docs-specs-product | 2 | 1 | 161–190 | at once | product draft8 and design draft2 |
| 1 | docs-api-forms | 4 | 1 | 191–220 | at once | `docs/api.md`, the two forms, `pyproject.toml` |
| 1 | substrate-ui | 8 | 1 | 221–250 | at once | held `Runtime.run`; T0 keeps the method |

## Old-form modules (14)

```
src/substrate/predicate/definition.py
src/substrate/producer/definition.py
src/substrate/producer/embedded.py
src/substrate/producer/failure.py
src/substrate/runtime/__init__.py
src/substrate/runtime/exceptions.py
src/substrate/runtime/execution.py
src/substrate/runtime/external_event.py
src/substrate/runtime/lifecycle_events.py
src/substrate/runtime/run_result.py
src/substrate/topology/builder.py
src/substrate/topology/definition.py
src/substrate/trigger/definition.py
src/substrate/view/definition.py
```

## Modules that stay and still name those forms (16)

```
src/substrate/__init__.py
src/substrate/exceptions.py
src/substrate/event/lifecycle.py
src/substrate/producer/__init__.py
src/substrate/producer/exceptions.py
src/substrate/record/__init__.py
src/substrate/record/exceptions.py
src/substrate/topology/__init__.py
src/substrate/topology/runtime.py
src/substrate/topology/topology.py
src/substrate_language_models/__init__.py
src/substrate_language_models/exceptions.py
src/substrate_language_models/model_capabilities.py
src/substrate_language_models/rate_limit.py
src/substrate_tools/__init__.py
src/substrate_tools/exceptions.py
```

## Tests of `Runtime` and of the old path `substrate.runtime` (22)

```
tests/runtime/robustness_topologies.py
tests/runtime/test_append_at_rest.py
tests/runtime/test_budget.py
tests/runtime/test_budget_wall_seconds.py
tests/runtime/test_cancel_before_start.py
tests/runtime/test_cancel_others.py
tests/runtime/test_cancel_producer.py
tests/runtime/test_errors_name_the_value.py
tests/runtime/test_external_event.py
tests/runtime/test_failure_frames.py
tests/runtime/test_hold_resumed_run_start.py
tests/runtime/test_inject_event.py
tests/runtime/test_input_isolation.py
tests/runtime/test_liveness.py
tests/runtime/test_producer_timeout_error.py
tests/runtime/test_resume.py
tests/runtime/test_robustness_failures.py
tests/runtime/test_robustness_ingestion.py
tests/runtime/test_robustness_storage_and_cooldown.py
tests/runtime/test_run_finalised_is_terminal.py
tests/runtime/test_runtime.py
tests/runtime/test_runtime_liveness.py
```

## Other tests that still name an old form (27)

```
tests/event/test_lifecycle_structs.py
tests/producer/test_composition.py
tests/producer/test_exceptions.py
tests/producer/test_producer_runs_from_declaration.py
tests/record/projections/test_summary.py
tests/record/test_attach.py
tests/record/test_blob_claim_check.py
tests/record/test_damage_inside_a_record.py
tests/record/test_inspect.py
tests/record/test_read_first_envelope.py
tests/record/test_read_last_envelope.py
tests/record/test_record_comparator.py
tests/record/test_record_integrity.py
tests/record/test_record_read_model.py
tests/record/test_record_runs.py
tests/record/test_replay.py
tests/record/test_runs_on_a_record.py
tests/record/test_sidecar.py
tests/record/test_topology_manifest.py
tests/record/test_unsupported_frame_version.py
tests/substrate_language_models/test_exceptions.py
tests/substrate_language_models/test_metering.py
tests/substrate_tools/test_exceptions.py
tests/test_exceptions.py
tests/topology/test_builder_equivalence.py
tests/topology/test_composition.py
tests/topology/test_typed_topology.py
```

## Specs, API, settings, forms (8)

```
docs/api.md
docs/specs/design_spec/draft2.md
docs/specs/kernel_spec/v17.md
docs/specs/product_spec/draft8.md
docs/specs/technical_spec/draft6.md
process/planning/2026-12-16-refactor-direction/FORM-substrate.md
process/planning/2026-12-16-refactor-direction/FORM-substrate-ui.md
pyproject.toml
```

## substrate-ui (8)

Held `Runtime.run`. T0 keeps the method.

```
backend/applications/one_shot_runs.py
topologies/session/build_and_review_runs/run_table.py
topologies/session/turn_execution/dispatcher.py
tests/topologies/session/prompt_assembly/test_prompt_fragment_interrupt.py
tests/topologies/session/session_inputs/test_interrupt_pending.py
tests/topologies/session/test_interrupt_end_to_end.py
tests/topologies/session/test_reply_and_return.py
tests/topologies/session/test_session_topology_failure_modes.py
```

## src

The 14 files under "Old-form modules" and the 16 under "Modules that stay and still name those forms". Deck `DECK-src.md`, cards 001–040.

## tests-runtime

The 22 files under "Tests of `Runtime` and of the old path `substrate.runtime`". Deck `DECK-tests-runtime.md`, cards 041–080.

## tests-other

The 27 files under "Other tests that still name an old form". Deck `DECK-tests-other.md`, cards 081–130.

## docs-specs-technical

```
docs/specs/technical_spec/draft6.md
docs/specs/kernel_spec/v17.md
```

Deck `DECK-docs-specs-technical.md`, cards 131–160.

## docs-specs-product

```
docs/specs/product_spec/draft8.md
docs/specs/design_spec/draft2.md
```

Deck `DECK-docs-specs-product.md`, cards 161–190.

## docs-api-forms

```
docs/api.md
process/planning/2026-12-16-refactor-direction/FORM-substrate.md
process/planning/2026-12-16-refactor-direction/FORM-substrate-ui.md
pyproject.toml
```

Deck `DECK-docs-api-forms.md`, cards 191–220.

## substrate-ui

The 8 files under "substrate-ui". Deck `DECK-substrate-ui.md`, cards 221–250.
