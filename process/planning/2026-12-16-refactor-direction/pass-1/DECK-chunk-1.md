# DECK: pass 1, chunk 1 — the parts and the core

*2026-12-16. Checklist items B4 and C. Written against substrate `2f3fb7fc` and substrate-ui `ca6087b5`, from `INVENTORY-chunk-1.md`. Cards are in `cards/`. Every card was typed by the card-writing supervisor; no program wrote, laid out or filled any part of one, and no other agent was started.*

**State of the deck after review (2026-12-16): 153 cards are written (001–153; 142–153 in section "Cards 142–153"), and the docstring gap of `tests/`, `research/` and `scripts/` is listed and not carded.** Four cards were corrected and ten added; section "Review corrections" says what and why.

**State of the deck before review: all 131 cards are written (001–131).** Chunk 1d wrote 082–108, 121, 130 and 131 on 2026-12-16 at substrate `bac064fc`, whose source is that of `2f3fb7fc`; they change 53 importers outside the chunk, `tests/kernel/test_typed_topology.py` a second time (121, after 092), two architecture documents, `docs/api.md` and `process/WORKING_AGREEMENT.md`, each read in full (table "Written by chunk 1d", and "Chunk 1d corrections"). The paragraph that follows is the state as chunk 1c left it.

**State of the deck before chunk 1d: 101 cards are written (001–081, 109–120, 122–129); 30 are not (082–108, 121, 130, 131).** Chunk 1a wrote 001–044. Chunk 1b wrote 045–053, 109–120 and 122–129 on 2026-12-16 at substrate `93d58d4c`, whose source is that of `2f3fb7fc`; they change only files of chunk 1 and `pyproject.toml`, all read in full, and quote each file as cards 001–044 and the earlier 1b cards leave it. Chunk 1c wrote 054–081 on 2026-12-16 at substrate `888e2f70`, whose source is again that of `2f3fb7fc`; they change 56 files outside the chunk, two a card, each read in full, and no earlier card changes any of the 56. The 30 unwritten cards change files outside the chunk (53 importers, three documents, one test); they are listed below, each with its kind and its files, and must be written by a card-writing supervisor that has read each file a card names. Cards 001–044 leave the library working and every gate green on their own. Cards 045–053 do the same on top of them. Cards 109–114 need 046–053; cards 115–129 need the outside importers moved first (054–108) and, from 122 on, card 121.

## Edited under direction 25

2026-12-16. Direction 25: a change is checked by what it touches, and the project-wide gates run once per chunk and once per pass. One edit was made, by hand, to all 131 cards; the deck still has 131 cards (001–131), with unchanged ids, files, steps and prerequisites.

**The edit: each card checks what it changes.** In every card's "Command exit codes", `ruff check .`, `ruff format --check .` and the bare `mypy` became `ruff check`, `ruff format --check` and `mypy` on the card's changed files, run with `uv run --locked --extra dev --python 3.12`. `mypy` runs only on changed files under `src/substrate`, because `[tool.mypy] files = ["src/substrate"]` and a test file run through strict mode fails (`tests/kernel/test_attach.py`: 9 errors, probe on the current tree). A card that changes no Python file (014, 032, 045, 050, 117, 130, 131), or only deletes Python files (115, 116, 118–120, 122–124, 129), runs no `ruff` or `mypy` command. Each card's pytest lines, its searches and its content assertions are kept as they were, and so is the `--collect-only` import check on cards 108, 115, 116, 118–120 and 122–129.

These were removed from every card and now run only at chunk close (checklist G): `substrate conformance --no-perf` (012, 028, 029, 046, 047, 049, 051–053, 064, 065, 110, 114, 116, 118–120, 122–129); `python scripts/diff_regenerated_records.py`, from every card's observation contract (each says instead that no record changes by design); `python scripts/strip_comments.py --check`; `scripts/check_string_loads.sh` (030, 061); and `scripts/check_package_names.py` (049). `lint-imports` stays only on the seven cards that change the import-linter contracts in `pyproject.toml`: 014, 045, 050, 115, 116, 117 and 129. Settled 1 and the C7–C9 and C11 entries below describe the commands as they stood before this edit.

**Fold of the importer retargets: not made.** The planned second edit folded cards 054–108 into the cards that create the new paths, with the importers rewritten by a refactoring tool. Both tools tried fail on this tree's import forms, so 054–108 stay as hand-edit cards. Probes were run on small packages in a scratch folder, not on repository files:
- rope 1.16.0 (`MoveModule` with `Rename`) raised `AttributeError: 'NoneType' object has no attribute 'parent'` in `find_relative_module` on a two-dot relative import, and rewrote nothing.
- libcst 1.9.0 (`rename.RenameCommand`) left relative imports unchanged and turned `import a.b.c as e` into `import a.c`, dropping the alias.

substrate's importers use both forms.

## What the chunk looks like when pass 1 ends

```
src/substrate/
  __init__.py        the public API (117 names, unchanged)
  __main__.py
  py.typed           "partial"
  exceptions.py      new: describe_error and 18 exception classes
  limits.py          new, from _support/limits.py
  names.py           new, from _support/names.py
  encoding.py        new, from _support/encoding.py
  event.py           + the kind vocabulary, from _support/kinds.py
  bus.py
  route.py
  predicate.py       from predicate/
  producer.py        from producer/definition.py, + the Producer shapes, + on_failure
  embedded.py        from producer/embedded.py
  view.py            from view/definition.py and view/standard.py, + ViewShape
  trigger.py         from trigger/context.py and trigger/definition.py, + TriggerContext
  runtime/           13 modules + exceptions.py; __init__.py states ten names
  termination/       policy.py, recipes.py; stays a package (Settled 2)
  topology/          builder.py, definition.py, join.py, registration.py + exceptions.py; stays a package (Settled 2)
```

`_support/`, `predicate/`, `producer/`, `view/` and `trigger/` are gone. After cards 001–044 alone: the five new root modules and the two package exceptions modules exist, every chunk-1 file imports them directly, the six `_support` modules and `producer/failure.py` are re-exports, and the four part packages are still packages.

## The cards, in order

Kinds are the checklist's (B3). "Prerequisites" names cards whose result the card's text or commands depend on.

### Written: 001–044

| Id | Slug | Kind | Files | Prerequisites |
| --- | --- | --- | --- | --- |
| 001 | exceptions-module | move | `exceptions.py` (new), `_support/errors.py` | — |
| 002 | lifecycle-kinds-into-event | fold | `event.py`, `_support/kinds.py` | — |
| 003 | limits-module | move | `limits.py` (new), `_support/limits.py` | — |
| 004 | names-module | move | `names.py` (new), `_support/names.py` | — |
| 005 | encoding-module | move | `encoding.py` (new), `_support/encoding.py` | 002, 003 |
| 006 | non-canonical-value-error | fold | `encoding.py`, `exceptions.py` | 001, 005 |
| 007 | producer-shapes-beside-producer | fold | `producer/definition.py`, `_support/contracts.py` | — |
| 008 | view-shape-beside-view | fold | `view/definition.py`, `_support/contracts.py` | 007 |
| 009 | trigger-context-beside-trigger | fold | `trigger/context.py`, `_support/contracts.py` | 007, 008 |
| 010 | topology-exceptions-module | move | `topology/exceptions.py` (new), `topology/registration.py` | 001 |
| 011 | runtime-exceptions-module | move | `runtime/exceptions.py` (new), `runtime/external_event.py` | — |
| 012 | embedded-exceptions | fold | `producer/embedded.py`, `exceptions.py` | 001, 006 |
| 013 | on-failure-beside-producer | fold | `producer/definition.py`, `producer/failure.py` | 007 |
| 014 | import-contracts-name-new-modules | retarget | `pyproject.toml` | 001, 003, 004, 005, 010 |
| 015 | producer-package-lists-on-failure | fold | `producer/__init__.py` | 013 |
| 016 | retarget-route | retarget | `route.py` | 004 |
| 017 | retarget-predicate-definition | retarget | `predicate/definition.py` | 002 |
| 018 | retarget-producer-modules | retarget | `producer/definition.py`, `producer/embedded.py` | 002, 004, 012 |
| 019 | retarget-view-modules | retarget | `view/definition.py`, `view/standard.py` | 002, 004 |
| 020 | retarget-trigger-definition-and-join | retarget | `trigger/definition.py`, `topology/join.py` | 004, 005, 009 |
| 021 | retarget-topology-registration-and-definition | retarget | `topology/registration.py`, `topology/definition.py` | 001, 002, 004, 007, 008, 009, 010 |
| 022 | retarget-lifecycle-events-and-run-result | retarget | `runtime/lifecycle_events.py`, `runtime/run_result.py` | 002 |
| 023 | retarget-payload-resolution-and-producer-input | retarget | `runtime/payload_resolution.py`, `runtime/producer_input.py` | 001, 002, 003, 005 |
| 024 | retarget-run-finalisation-and-run-manifest | retarget | `runtime/run_finalisation.py`, `runtime/run_manifest.py` | 001, 002, 005 |
| 025 | retarget-run-start-and-trigger-firing | retarget | `runtime/run_start.py`, `runtime/trigger_firing.py` | 001, 002, 003, 008, 009 |
| 026 | retarget-run-terminator-and-producer-supervisor | retarget | `runtime/run_terminator.py`, `runtime/producer_supervisor.py` | 001, 002 |
| 027 | retarget-external-event-and-execution | retarget | `runtime/external_event.py`, `runtime/execution.py` | 001, 002, 003, 005, 010, 011 |
| 028 | retarget-bus | retarget | `bus.py` | 001, 002, 005, 009 |
| 029 | retarget-package-root | retarget | `src/substrate/__init__.py` | 001–004, 010, 011, 012, 015 |
| 030 | runtime-package-states-its-parts | fold | `runtime/__init__.py` | 011 |
| 031 | topology-package-states-its-parts | fold | `topology/__init__.py` | 010 |
| 032 | py-typed-content | fold | `py.typed` | — |
| 033 | describe-bus-and-event | fold (docs) | `bus.py`, `event.py` | 002 |
| 034 | describe-route-and-package-root | fold (docs) | `route.py`, `src/substrate/__init__.py` | — |
| 035 | describe-execution-and-lifecycle-events | fold (docs) | `runtime/execution.py`, `runtime/lifecycle_events.py` | — |
| 036 | describe-payload-resolution-and-producer-supervisor | fold (docs) | `runtime/payload_resolution.py`, `runtime/producer_supervisor.py` | — |
| 037 | describe-run-terminator-and-subscription-index | fold (docs) | `runtime/run_terminator.py`, `runtime/subscription_index.py` | — |
| 038 | describe-trigger-firing-and-termination-policy | fold (docs) | `runtime/trigger_firing.py`, `termination/policy.py` | — |
| 039 | describe-termination-recipes-and-package | fold (docs) | `termination/recipes.py`, `termination/__init__.py` | — |
| 040 | describe-topology-definition-and-join | fold (docs) | `topology/definition.py`, `topology/join.py` | — |
| 041 | describe-registration-and-topology-package | fold (docs) | `topology/registration.py`, `topology/__init__.py` | — |
| 042 | describe-predicate-and-producer-definitions | fold (docs) | `predicate/definition.py`, `producer/definition.py` | 007, 013 |
| 043 | describe-embedded-and-trigger-definition | fold (docs) | `producer/embedded.py`, `trigger/definition.py` | — |
| 044 | describe-view-modules | fold (docs) | `view/definition.py`, `view/standard.py` | 008 |

Paths in the Files column are under `src/substrate/` unless they begin otherwise. Several cards change different lines of one file (for instance 010, 021 and 041 on `topology/registration.py`); each quotes the old text it replaces, so deck order is the order to run them in.

### Written by chunk 1b: 045–053, 109–120, 122–129

| Id | Slug | Kind | Files | Prerequisites |
| --- | --- | --- | --- | --- |
| 045 | view-standard-joins-bottom-layer | retarget | `pyproject.toml` | 014 |
| 046 | view-into-package-init | fold | `view/__init__.py`, `view/definition.py` | 008, 019, 044, 045 |
| 047 | standard-views-into-package-init | fold | `view/__init__.py`, `view/standard.py` | 019, 044, 046 |
| 048 | predicate-into-package-init | fold | `predicate/__init__.py`, `predicate/definition.py` | 017, 042 |
| 049 | embedded-module-at-package-root | move | `embedded.py` (new), `producer/embedded.py` | 012, 018, 043 |
| 050 | import-contracts-name-embedded | retarget | `pyproject.toml` | 014, 045, 049 |
| 051 | producer-into-package-init | fold | `producer/__init__.py`, `producer/definition.py` | 007, 013, 015, 018, 042 |
| 052 | trigger-context-into-package-init | fold | `trigger/__init__.py`, `trigger/context.py` | 009 |
| 053 | trigger-into-package-init | fold | `trigger/__init__.py`, `trigger/definition.py` | 020, 043, 052 |
| 109 | retarget-predicate-and-trigger-packages | retarget | `predicate/__init__.py`, `trigger/__init__.py` | 046, 048, 051, 052, 053 |
| 110 | retarget-embedded-and-bus | retarget | `embedded.py`, `bus.py` | 028, 049, 051, 052 |
| 111 | retarget-topology-registration-and-definition-to-packages | retarget | `topology/registration.py`, `topology/definition.py` | 021, 046, 051, 052, 053 |
| 112 | retarget-topology-builder-and-join | retarget | `topology/builder.py`, `topology/join.py` | 020, 046, 051, 052 |
| 113 | retarget-run-start-and-trigger-firing-to-packages | retarget | `runtime/run_start.py`, `runtime/trigger_firing.py` | 025, 046, 052 |
| 114 | retarget-package-root-to-packages | retarget | `src/substrate/__init__.py` | 029, 046–049, 051, 052 |
| 115 | remove-producer-failure | remove | `producer/failure.py`, `pyproject.toml` | 013, 029, 045, 050, 067, 085 |
| 116 | remove-producer-embedded | remove | `producer/embedded.py`, `pyproject.toml` | 049, 050, 065, 071, 091, 092, 114, 115 |
| 117 | import-contracts-name-part-packages | retarget | `pyproject.toml` | 014, 045, 046–048, 050, 051–053, 115, 116 |
| 118 | remove-support-errors-and-kinds | remove | `_support/errors.py`, `_support/kinds.py` | 001, 002, 005, 010, 012, 017–019, 021–029, 054–108 |
| 119 | remove-support-limits-and-names | remove | `_support/limits.py`, `_support/names.py` | 003, 004, 005, 016, 018–021, 023, 025, 027, 029, 054–108 |
| 120 | remove-support-encoding-and-contracts | remove | `_support/encoding.py`, `_support/contracts.py` | 005, 009, 020, 021, 023–025, 027, 028, 054–108, 118, 119 |
| 122 | remove-predicate-definition-and-trigger-context | remove | `predicate/definition.py`, `trigger/context.py` | 048, 052, 054–108, 109–114, 117, 120, 121 |
| 123 | remove-trigger-definition-and-view-definition | remove | `trigger/definition.py`, `view/definition.py` | 046, 053, 054–108, 109–114, 117, 120, 121 |
| 124 | remove-view-standard-and-producer-definition | remove | `view/standard.py`, `producer/definition.py` | 047, 051, 054–108, 109–114, 115, 117, 120 |
| 125 | predicate-module | move | `predicate/__init__.py` → `predicate.py` | 048, 109, 121, 122 |
| 126 | producer-module | move | `producer/__init__.py` → `producer.py` | 051, 115, 116, 124 |
| 127 | view-module | move | `view/__init__.py` → `view.py` | 046, 047, 123, 124 |
| 128 | trigger-module | move | `trigger/__init__.py` → `trigger.py` | 052, 053, 109, 121, 122, 123 |
| 129 | remove-support-package | remove | `_support/__init__.py`, `pyproject.toml` | 014, 117, 118, 119, 120 |

The rows below, under "Not written", are the rows as chunk 1a planned them. For the cards in this table they are kept as the first plan; where a card differs from its row, "Chunk 1b corrections" says how.

### Written by chunk 1c: 054–081

Kind: retarget, every one. Each changes the two files its row names, and only import lines in them. Paths under `src/substrate/` are given from there; the others begin `tests/` or `scripts/`. Every card also runs after 053 (deck order); "Prerequisites" names the cards that create the modules and names the card's new lines import.

| Id | Slug | Files | Prerequisites |
| --- | --- | --- | --- |
| 054 | retarget-record-blobstore-and-framing | `record/blobstore.py`, `record/framing.py` | 001, 003, 005 |
| 055 | retarget-record-inputs-and-live | `record/inputs.py`, `record/live.py` | 001, 002, 003 |
| 056 | retarget-record-locking-and-read-model | `record/locking.py`, `record/read_model.py` | 001, 002, 003 |
| 057 | retarget-record-reader-and-writer | `record/record_reader.py`, `record/record_writer.py` | 001, 003 |
| 058 | retarget-record-replay-and-divergence | `record/replay.py`, `record/projections/divergence.py` | 001, 002, 005 |
| 059 | retarget-graph-and-narration-projections | `record/projections/graph.py`, `record/projections/narration.py` | 002, 003 |
| 060 | retarget-provenance-and-summary-projections | `record/projections/provenance.py`, `record/projections/summary.py` | 001, 002, 046 |
| 061 | retarget-cli-package-and-common | `cli/__init__.py`, `cli/_common.py` | 001, 002 |
| 062 | retarget-cli-inspect-and-resume | `cli/inspect.py`, `cli/resume.py` | 001, 010 |
| 063 | retarget-cli-run-and-tail | `cli/run.py`, `cli/tail.py` | 001, 002, 010 |
| 064 | retarget-conformance-performance-and-record-checks | `conformance/performance.py`, `conformance/record_checks.py` | 001, 002, 004, 046, 047, 051 |
| 065 | retarget-conformance-run-checks-and-time-budget | `conformance/run_checks.py`, `testing_support/time_budget.py` | 002, 003, 049, 050, 051 |
| 066 | retarget-best-of-n-and-code-review-topologies | `topologies/best_of_n/__init__.py`, `topologies/code_review/__init__.py` | 004, 046, 047, 048, 051, 052 |
| 067 | retarget-coding-flow-and-tool-runner | `topologies/coding_flow/__init__.py`, `topologies/tool_loop/tool_runner.py` | 001, 005, 015, 051 |
| 068 | retarget-tool-loop-topology-and-adversarial-pair | `topologies/tool_loop/topology.py`, `examples/adversarial_pair.py` | 004, 046, 047, 051, 052 |
| 069 | retarget-code-evolution-and-conversation-engine | `examples/code_evolution.py`, `examples/conversation/engine.py` | 004, 010, 046, 047, 051, 052 |
| 070 | retarget-game-of-life-and-pair-coding | `examples/game_of_life.py`, `examples/pair_coding.py` | 004, 046, 047, 051 |
| 071 | retarget-recursive-decomposition-and-codesynth | `examples/recursive_decomposition.py`, `examples/spec_references/codesynth.py` | 004, 046, 047, 049, 051 |
| 072 | retarget-ensemble-and-pipeline-references | `examples/spec_references/ensemble.py`, `examples/spec_references/pipeline.py` | 002, 004, 046, 047, 048, 051 |
| 073 | retarget-walkthrough-and-run-tool-agent | `examples/spec_references/walkthrough.py`, `scripts/run_tool_agent.py` | 002 |
| 074 | retarget-test-support-pause-resume-and-typed-ensemble | `tests/support/pause_resume.py`, `tests/support/typed_ensemble.py` | 047, 048, 051 |
| 075 | retarget-record-test-support-and-robustness-topologies | `tests/record/support.py`, `tests/kernel/robustness_topologies.py` | 003, 004, 046, 047, 048, 051 |
| 076 | retarget-typed-topology-negatives-and-append-at-rest-test | `tests/kernel/typed_topology_negatives.py`, `tests/kernel/test_append_at_rest.py` | 001, 002, 003, 010, 011, 047, 051 |
| 077 | retarget-attach-and-budget-tests | `tests/kernel/test_attach.py`, `tests/kernel/test_budget.py` | 051 |
| 078 | retarget-budget-wall-seconds-and-cancel-before-start-tests | `tests/kernel/test_budget_wall_seconds.py`, `tests/kernel/test_cancel_before_start.py` | 002, 051 |
| 079 | retarget-cancel-others-and-cancel-producer-tests | `tests/kernel/test_cancel_others.py`, `tests/kernel/test_cancel_producer.py` | 002, 051 |
| 080 | retarget-declaration-state-and-error-hierarchy-tests | `tests/kernel/test_declaration_state_shared.py`, `tests/kernel/test_error_hierarchy.py` | 001, 010, 051 |
| 081 | retarget-errors-name-the-value-and-external-event-tests | `tests/kernel/test_errors_name_the_value.py`, `tests/kernel/test_external_event.py` | 001, 002, 010, 051 |

The file-to-card mapping is the one chunk 1a planned: no file moved to another card. The 28 cards are independent of one another; each can run in any order among them once 053 has run.

### Written by chunk 1d: 082–108, 121, 130, 131

Kind: retarget, every one (130 and 131 on documents). 082–108 change import lines, and in 093 and 094 the same text inside strings a test writes out as a module; each changes the files its row names. The file-to-card mapping is chunk 1a's; no file moved to another card. Every card runs after 053; 121 runs after 120 and before 122; 130 and 131 run after 129.

| Id | Slug | Files | Prerequisites |
| --- | --- | --- | --- |
| 082 | retarget-failure-frames-and-inject-event-tests | `tests/kernel/test_failure_frames.py`, `tests/kernel/test_inject_event.py` | 004, 010, 046, 051 |
| 083 | retarget-input-check-and-input-isolation-tests | `tests/kernel/test_input_check.py`, `tests/kernel/test_input_isolation.py` | 001, 004, 046, 047, 051 |
| 084 | retarget-lifecycle-structs-and-liveness-tests | `tests/kernel/test_lifecycle_structs.py`, `tests/kernel/test_liveness.py` | 002, 005, 051 |
| 085 | retarget-locking-and-on-failure-tests | `tests/kernel/test_locking.py`, `tests/kernel/test_on_failure.py` | 001, 013, 015, 051 |
| 086 | retarget-producer-runs-from-declaration-and-timeout-error-tests | `tests/kernel/test_producer_runs_from_declaration.py`, `tests/kernel/test_producer_timeout_error.py` | 002, 007, 051 |
| 087 | retarget-resume-and-robustness-failures-tests | `tests/kernel/test_resume.py`, `tests/kernel/test_robustness_failures.py` | 004, 010, 046, 051 |
| 088 | retarget-robustness-ingestion-and-storage-tests | `tests/kernel/test_robustness_ingestion.py`, `tests/kernel/test_robustness_storage_and_cooldown.py` | 001, 003, 005 |
| 089 | retarget-routes-and-run-finalised-is-terminal-tests | `tests/kernel/test_routes.py`, `tests/kernel/test_run_finalised_is_terminal.py` | 002, 051 |
| 090 | retarget-runtime-and-runtime-liveness-tests | `tests/kernel/test_runtime.py`, `tests/kernel/test_runtime_liveness.py` | 002, 010, 051 |
| 091 | retarget-to-registration-and-vocabulary-parity-tests | `tests/kernel/test_to_registration.py`, `tests/kernel/test_vocabulary_parity.py` | 002, 049, 051 |
| 092 | retarget-typed-topology-imports-and-composition-tests | `tests/kernel/test_typed_topology.py` (imports only), `tests/library/test_composition.py` | 004, 046, 047, 049, 051 |
| 093 | retarget-joins-and-command-line-tests | `tests/library/test_joins.py`, `tests/command_line/test_command_line.py` | 004, 046, 047, 051 |
| 094 | retarget-failure-surfacing-and-main-module-tests | `tests/command_line/test_failure_surfacing.py`, `tests/command_line/test_main_module.py` | 051 |
| 095 | retarget-command-line-responder-errors-and-metering-tests | `tests/agents/models/test_command_line_responder_errors.py`, `tests/agents/models/test_metering.py` | 001, 051 |
| 096 | retarget-tool-output-caps-and-inspect-record-tests | `tests/agents/tool_loop/test_tool_output_caps.py`, `tests/agents/tools/test_inspect_record.py` | 005, 051 |
| 097 | retarget-blob-claim-check-and-damage-inside-a-record-tests | `tests/record/test_blob_claim_check.py`, `tests/record/test_damage_inside_a_record.py` | 001, 003, 004, 046, 047, 051 |
| 098 | retarget-encoding-and-framing-tests | `tests/record/test_encoding.py`, `tests/record/test_framing.py` | 001, 005, 006 |
| 099 | retarget-graph-and-inspect-tests | `tests/record/test_graph.py`, `tests/record/test_inspect.py` | 001, 047, 051 |
| 100 | retarget-read-first-and-read-last-envelope-tests | `tests/record/test_read_first_envelope.py`, `tests/record/test_read_last_envelope.py` | 002, 051 |
| 101 | retarget-read-range-and-record-integrity-tests | `tests/record/test_read_range.py`, `tests/record/test_record_integrity.py` | 001, 002, 003, 051 |
| 102 | retarget-record-read-model-and-record-sources-agree-tests | `tests/record/test_record_read_model.py`, `tests/record/test_record_sources_agree.py` | 001–004, 046, 047, 051 |
| 103 | retarget-record-writer-and-replay-tests | `tests/record/test_record_writer.py`, `tests/record/test_replay.py` | 001, 003, 051 |
| 104 | retarget-runs-on-a-record-and-sidecar-tests | `tests/record/test_runs_on_a_record.py`, `tests/record/test_sidecar.py` | 002, 051 |
| 105 | retarget-topology-manifest-and-unsupported-frame-version-tests | `tests/record/test_topology_manifest.py`, `tests/record/test_unsupported_frame_version.py` | 001, 002, 003 |
| 106 | retarget-assay-control-plane-and-grader-error-tests | `research/tests/assay/test_assay_control_plane.py`, `research/tests/assay/test_assay_grader_error_and_qualifiers.py` | 051 |
| 107 | retarget-assay-realmodel-and-run-suite-with-salvage-tests | `research/tests/assay/test_assay_realmodel.py`, `research/tests/assay/test_run_suite_with_salvage.py` | 051 |
| 108 | retarget-swebench-localize-test | `research/tests/swebench/solver/test_swebench_localize.py` | 051; its last assertion needs 054–107 |
| 121 | typed-topology-import-test-names-the-part-modules | `tests/kernel/test_typed_topology.py` | 048, 052, 053, 092, 109 |
| 130 | architecture-documents-name-the-part-modules | `docs/architecture/topology-and-runtime.md`, `docs/architecture/public-api-migration.md` | 049, 125–129 |
| 131 | api-document-and-registry-name-the-new-homes | `docs/api.md`, `process/WORKING_AGREEMENT.md` | 001–013, 049, 125–130 |

### Written in review: 132–141

Written 2026-12-16 at substrate `0aaa53d0`, whose `src/` is that of `2f3fb7fc`. Each file a card changes was read in full; for a file the deck creates (`trigger.py`, `producer.py`) the card quotes the lines the deck's earlier cards write. Every card runs after 131, in this order.

| Id | Slug | Kind | Files | Prerequisites |
| --- | --- | --- | --- | --- |
| 132 | remove-research-test-leaf-package-markers | remove | `research/tests/assay/__init__.py`, `research/tests/swebench/solver/__init__.py` | — |
| 133 | remove-research-tests-package-markers | remove | `research/tests/swebench/__init__.py`, `research/tests/__init__.py` | 132 |
| 134 | remove-research-and-test-support-package-markers | remove | `research/__init__.py`, `tests/support/__init__.py` | 133 |
| 135 | remove-example-test-leaf-package-markers | remove | `tests/examples/code_evolution/__init__.py`, `tests/examples/conversation/__init__.py` | — |
| 136 | remove-example-tests-package-markers | remove | `tests/examples/spec_references/__init__.py`, `tests/examples/__init__.py` | 135 |
| 137 | coding-problems-package-states-its-parts | fold | `research/assay/coding_problems/__init__.py` | 134 |
| 138 | topology-definition-drops-unused-always-alias | retarget | `topology/definition.py` | 021 |
| 139 | trigger-id-and-always-beside-trigger | fold | `names.py`, `trigger.py` | 004, 128, 138 |
| 140 | producer-kind-beside-producer | fold | `names.py`, `producer.py` | 126, 139 |
| 141 | route-id-beside-route | fold | `names.py`, `route.py` | 016, 034, 140 |

### Cards 142–153, `ViewName` beside View

Written 2026-12-16 at substrate `76feb96b`, whose `src/`, `tests/`, `docs/api.md` and `process/WORKING_AGREEMENT.md` are those of `2f3fb7fc`. Every file a card changes was read in full, as the deck's earlier cards leave it (`view.py` as 046, 047 and 127 write it; each importer as its retarget card of 029–114 leaves it). Every importer card of 054–114 changes import lines one for one, so the line numbers the cards give are those at `2f3fb7fc`. `ViewName` has 20 importers when card 141 has run: `view.py`, `src/substrate/__init__.py` and the 18 below; `src/substrate/examples/research_sweep.py` and substrate-ui (`substrate_boundary.py:49`, one test) take it from `substrate` and do not change. Search: `git grep -nw ViewName -- '*.py'`.

| Id | Slug | Kind | Files | Prerequisites |
| --- | --- | --- | --- | --- |
| 142 | view-module-re-exports-view-name | retarget | `view.py` (`from .names import ViewName as ViewName, kebab`), `src/substrate/__init__.py` | 029, 114, 127, 141 |
| 143 | retarget-view-name-in-conformance-performance-and-tool-loop | retarget | `conformance/performance.py`, `topologies/tool_loop/topology.py` | 064, 068, 142 |
| 144 | retarget-view-name-in-best-of-n-and-code-review | retarget | `topologies/best_of_n/__init__.py`, `topologies/code_review/__init__.py` | 066, 142 |
| 145 | retarget-view-name-in-conversation-engine-and-game-of-life | retarget | `examples/conversation/engine.py`, `examples/game_of_life.py` | 069, 070, 142 |
| 146 | retarget-view-name-in-pair-coding-and-codesynth | retarget | `examples/pair_coding.py`, `examples/spec_references/codesynth.py` | 070, 071, 142 |
| 147 | retarget-view-name-in-pipeline-and-robustness-topologies | retarget | `examples/spec_references/pipeline.py` (`ViewName, kebab` splits in two), `tests/kernel/robustness_topologies.py` | 072, 075, 142 |
| 148 | retarget-view-name-in-failure-frames-and-input-isolation-tests | retarget | `tests/kernel/test_failure_frames.py`, `tests/kernel/test_input_isolation.py` | 082, 083, 142 |
| 149 | retarget-view-name-in-robustness-failures-and-composition-tests | retarget | `tests/kernel/test_robustness_failures.py`, `tests/library/test_composition.py` | 087, 092, 142 |
| 150 | retarget-view-name-in-joins-test-and-record-test-support | retarget | `tests/library/test_joins.py`, `tests/record/support.py` | 075, 093, 142 |
| 151 | retarget-view-name-in-blob-claim-check-and-record-read-model-tests | retarget | `tests/record/test_blob_claim_check.py`, `tests/record/test_record_read_model.py` | 097, 102, 142, 143–150 |
| 152 | view-name-beside-view | fold | `names.py`, `view.py` (defines `ViewName = NewType("ViewName", str)`) | 141, 142, 143–151 |
| 153 | api-document-and-registry-name-the-part-name-homes | retarget (docs) | `docs/api.md` (line 688), `process/WORKING_AGREEMENT.md` (line 117, the naming-rule row) | 131, 139–141, 152 |

Corrections to the planned rows, each made in the card:

1. **151, prerequisites.** The row named 097, 102 and 142. The card asserts that no file but `view.py` imports `ViewName` from `names` (`git grep -nE 'names import (ViewName|.*[ ,]ViewName)' -- src tests research scripts ':!src/substrate/view.py'`), which holds only after 143–150, so it names them too.
2. **152, prerequisites.** The row named 143–151. The card also names 141 (`names.py` is the 20-line file it quotes) and 142 (the alias import it replaces).
3. **153, the registry.** The row planned "a row or rows for the NewTypes now in `trigger.py`, `producer.py`, `route.py` and `view.py`". The card changes the one naming-rule row instead: its first cell names what `names.py` holds after 152 (`InstanceId`, `ContentHash`, `CanonicalValue`, kebab case, `_wire_kind`), and its Notes cell names the module of `TriggerId` and `always`, `ProducerKind`, `RouteId` and `ViewName`. Grounds: the registry has one row per concern, and the four part modules already have rows for their parts (61, 69, 70, 126); card 131's one-line-for-one-line form keeps the file at 413 lines. `docs/api.md` names a module for `ViewName` only (line 688); the other four names are not public.
4. **142, why the alias.** The row gave the alias import without a reason. Probe, recorded here per K3: a scratch package `pk` with `names.py` (`N = NewType("N", str)`), `view.py` (an `__all__` without `N`) and `__init__.py` (`from .view import N`), under `uv run --locked --extra dev --python 3.12 mypy --strict`. With `from .names import N` in `view.py`: `Module "pk.view" does not explicitly export attribute "N"  [attr-defined]`. With `from .names import N as N`: `Success: no issues found in 3 source files`. The probe supplied no card text.

### Not written: 082–108, 121, 130, 131 (the rows as chunk 1a planned them; all are now written, table above)

**045–053 — new homes for the packages that become modules (written by chunk 1b; table above).** Chunk-1 files and `pyproject.toml` only. Each needs cards 001–044 to have run, because each quotes those files as they then stand.

| Id | Kind | Files | What |
| --- | --- | --- | --- |
| 045 | retarget | `pyproject.toml` | `substrate.view.standard` moves from the upper layer and the forbidden list into the bottom layer, so a core module may import the `view` package |
| 046 | fold | `view/__init__.py`, `view/definition.py` | the code of `definition.py`, with NOTE 9, into the package `__init__`; `definition.py` re-exports |
| 047 | fold | `view/__init__.py`, `view/standard.py` | the code of `standard.py` into the package `__init__`; `standard.py` re-exports |
| 048 | fold | `predicate/__init__.py`, `predicate/definition.py` | the code, with NOTE 10, into the package `__init__`; `definition.py` re-exports |
| 049 | move | `embedded.py` (new), `producer/embedded.py` | the embedded-run module, with NOTE 13, to the package root; the old path re-exports |
| 050 | retarget | `pyproject.toml` | `substrate.embedded` named beside `substrate.producer.embedded` |
| 051 | fold | `producer/__init__.py`, `producer/definition.py` | the code, with NOTE 14, into the package `__init__`; `definition.py` re-exports |
| 052 | fold | `trigger/__init__.py`, `trigger/context.py` | `Ctx` and `TriggerContext` into the package `__init__`; `context.py` re-exports |
| 053 | fold | `trigger/__init__.py`, `trigger/definition.py` | the policies, cooldowns and `Trigger` into the package `__init__`; `Predicate` stays lazy (Settled 11); `definition.py` re-exports |

**054–108 — the 109 importers outside the chunk, two files a card (054–081 written by chunk 1c, table above; 082–108 not written).** Kind: retarget. Each card moves every import in its two files that names an old chunk-1 path to the path that holds the thing when pass 1 ends: `substrate._support.errors` → `substrate.exceptions`; `._support.kinds` → `substrate.event`; `._support.limits`, `.names`, `.encoding` → `substrate.limits`, `substrate.names`, `substrate.encoding`; `._support.contracts` and the `.definition`, `.standard`, `.context`, `.failure` modules of the four part packages → `substrate.producer`, `substrate.view`, `substrate.trigger`, `substrate.predicate`; `substrate.producer.embedded` → `substrate.embedded`; `RegistrationError` → `substrate.topology.exceptions`; `RecordNotAtRestError` → `substrate.runtime.exceptions`. Which of these each file holds is in the inventory ("Importers ... outside the chunk", searches S8–S10). The supervisor reads both files in full before writing the card.

| Id | Files |
| --- | --- |
| 054 | `src/substrate/record/blobstore.py`, `src/substrate/record/framing.py` |
| 055 | `src/substrate/record/inputs.py`, `src/substrate/record/live.py` |
| 056 | `src/substrate/record/locking.py`, `src/substrate/record/read_model.py` |
| 057 | `src/substrate/record/record_reader.py`, `src/substrate/record/record_writer.py` |
| 058 | `src/substrate/record/replay.py`, `src/substrate/record/projections/divergence.py` |
| 059 | `src/substrate/record/projections/graph.py`, `src/substrate/record/projections/narration.py` |
| 060 | `src/substrate/record/projections/provenance.py`, `src/substrate/record/projections/summary.py` |
| 061 | `src/substrate/cli/__init__.py`, `src/substrate/cli/_common.py` |
| 062 | `src/substrate/cli/inspect.py`, `src/substrate/cli/resume.py` |
| 063 | `src/substrate/cli/run.py`, `src/substrate/cli/tail.py` |
| 064 | `src/substrate/conformance/performance.py`, `src/substrate/conformance/record_checks.py` |
| 065 | `src/substrate/conformance/run_checks.py`, `src/substrate/testing_support/time_budget.py` |
| 066 | `src/substrate/topologies/best_of_n/__init__.py`, `src/substrate/topologies/code_review/__init__.py` |
| 067 | `src/substrate/topologies/coding_flow/__init__.py`, `src/substrate/topologies/tool_loop/tool_runner.py` |
| 068 | `src/substrate/topologies/tool_loop/topology.py`, `src/substrate/examples/adversarial_pair.py` |
| 069 | `src/substrate/examples/code_evolution.py`, `src/substrate/examples/conversation/engine.py` |
| 070 | `src/substrate/examples/game_of_life.py`, `src/substrate/examples/pair_coding.py` |
| 071 | `src/substrate/examples/recursive_decomposition.py`, `src/substrate/examples/spec_references/codesynth.py` |
| 072 | `src/substrate/examples/spec_references/ensemble.py`, `src/substrate/examples/spec_references/pipeline.py` |
| 073 | `src/substrate/examples/spec_references/walkthrough.py`, `scripts/run_tool_agent.py` |
| 074 | `tests/support/pause_resume.py`, `tests/support/typed_ensemble.py` |
| 075 | `tests/record/support.py`, `tests/kernel/robustness_topologies.py` |
| 076 | `tests/kernel/typed_topology_negatives.py`, `tests/kernel/test_append_at_rest.py` |
| 077 | `tests/kernel/test_attach.py`, `tests/kernel/test_budget.py` |
| 078 | `tests/kernel/test_budget_wall_seconds.py`, `tests/kernel/test_cancel_before_start.py` |
| 079 | `tests/kernel/test_cancel_others.py`, `tests/kernel/test_cancel_producer.py` |
| 080 | `tests/kernel/test_declaration_state_shared.py`, `tests/kernel/test_error_hierarchy.py` |
| 081 | `tests/kernel/test_errors_name_the_value.py`, `tests/kernel/test_external_event.py` |
| 082 | `tests/kernel/test_failure_frames.py`, `tests/kernel/test_inject_event.py` |
| 083 | `tests/kernel/test_input_check.py`, `tests/kernel/test_input_isolation.py` |
| 084 | `tests/kernel/test_lifecycle_structs.py`, `tests/kernel/test_liveness.py` |
| 085 | `tests/kernel/test_locking.py`, `tests/kernel/test_on_failure.py` |
| 086 | `tests/kernel/test_producer_runs_from_declaration.py`, `tests/kernel/test_producer_timeout_error.py` |
| 087 | `tests/kernel/test_resume.py`, `tests/kernel/test_robustness_failures.py` |
| 088 | `tests/kernel/test_robustness_ingestion.py`, `tests/kernel/test_robustness_storage_and_cooldown.py` |
| 089 | `tests/kernel/test_routes.py`, `tests/kernel/test_run_finalised_is_terminal.py` |
| 090 | `tests/kernel/test_runtime.py`, `tests/kernel/test_runtime_liveness.py` |
| 091 | `tests/kernel/test_to_registration.py`, `tests/kernel/test_vocabulary_parity.py` |
| 092 | `tests/kernel/test_typed_topology.py` (its imports only; its layout assertions are card 121), `tests/library/test_composition.py` |
| 093 | `tests/library/test_joins.py`, `tests/command_line/test_command_line.py` |
| 094 | `tests/command_line/test_failure_surfacing.py`, `tests/command_line/test_main_module.py` |
| 095 | `tests/agents/models/test_command_line_responder_errors.py`, `tests/agents/models/test_metering.py` |
| 096 | `tests/agents/tool_loop/test_tool_output_caps.py`, `tests/agents/tools/test_inspect_record.py` |
| 097 | `tests/record/test_blob_claim_check.py`, `tests/record/test_damage_inside_a_record.py` |
| 098 | `tests/record/test_encoding.py`, `tests/record/test_framing.py` |
| 099 | `tests/record/test_graph.py`, `tests/record/test_inspect.py` |
| 100 | `tests/record/test_read_first_envelope.py`, `tests/record/test_read_last_envelope.py` |
| 101 | `tests/record/test_read_range.py`, `tests/record/test_record_integrity.py` |
| 102 | `tests/record/test_record_read_model.py`, `tests/record/test_record_sources_agree.py` |
| 103 | `tests/record/test_record_writer.py`, `tests/record/test_replay.py` |
| 104 | `tests/record/test_runs_on_a_record.py`, `tests/record/test_sidecar.py` |
| 105 | `tests/record/test_topology_manifest.py`, `tests/record/test_unsupported_frame_version.py` |
| 106 | `research/tests/assay/test_assay_control_plane.py`, `research/tests/assay/test_assay_grader_error_and_qualifiers.py` |
| 107 | `research/tests/assay/test_assay_realmodel.py`, `research/tests/assay/test_run_suite_with_salvage.py` |
| 108 | `research/tests/swebench/solver/test_swebench_localize.py` |

**109–114 — the chunk's own files onto the package paths (written by chunk 1b; table above).** Kind: retarget. After 046–053 the part packages hold their code in `__init__.py`; these cards move the chunk's remaining imports of `.definition`, `.standard`, `.context` and `producer.embedded` to the package path.

| Id | Files |
| --- | --- |
| 109 | `src/substrate/predicate/__init__.py`, `src/substrate/trigger/__init__.py` |
| 110 | `src/substrate/embedded.py`, `src/substrate/bus.py` |
| 111 | `src/substrate/topology/registration.py`, `src/substrate/topology/definition.py` |
| 112 | `src/substrate/topology/builder.py`, `src/substrate/topology/join.py` |
| 113 | `src/substrate/runtime/run_start.py`, `src/substrate/runtime/trigger_firing.py` |
| 114 | `src/substrate/__init__.py` |

**115–131 — the old places go, and the packages become modules (115–120 and 122–129 written by chunk 1b; 121, 130 and 131 not written).**

| Id | Kind | Files | What |
| --- | --- | --- | --- |
| 115 | remove | `src/substrate/producer/failure.py`, `pyproject.toml` | the re-export goes; `substrate.producer.failure` leaves the upper layer and the forbidden list |
| 116 | remove | `src/substrate/producer/embedded.py`, `pyproject.toml` | the re-export goes; `substrate.producer.embedded` leaves the contracts (`substrate.embedded` is there since 050) |
| 117 | retarget | `pyproject.toml` | `substrate.predicate`, `substrate.producer`, `substrate.view`, `substrate.trigger` named in the contracts in place of their `.definition`, `.standard` and `.context` modules. It follows 116: while `producer/embedded.py` exists it is a member of `substrate.producer` that imports an upper layer |
| 118 | remove | `src/substrate/_support/errors.py`, `src/substrate/_support/kinds.py` | |
| 119 | remove | `src/substrate/_support/limits.py`, `src/substrate/_support/names.py` | |
| 120 | remove | `src/substrate/_support/encoding.py`, `src/substrate/_support/contracts.py` | |
| 121 | retarget | `tests/kernel/test_typed_topology.py` | `test_trigger_import_orders_and_exports` names the modules `substrate.predicate` and `substrate.trigger` and stops asserting the two file paths under `trigger/` (inventory T1). The test is changed, not removed: it names paths that cards 122, 123 and 128 remove (C12) |
| 122 | remove | `src/substrate/predicate/definition.py`, `src/substrate/trigger/context.py` | |
| 123 | remove | `src/substrate/trigger/definition.py`, `src/substrate/view/definition.py` | |
| 124 | remove | `src/substrate/view/standard.py`, `src/substrate/producer/definition.py` | |
| 125 | move | `src/substrate/predicate/__init__.py` → `src/substrate/predicate.py` | one `git mv`; relative imports lose one dot; the module path does not change |
| 126 | move | `src/substrate/producer/__init__.py` → `src/substrate/producer.py` | the same |
| 127 | move | `src/substrate/view/__init__.py` → `src/substrate/view.py` | the same |
| 128 | move | `src/substrate/trigger/__init__.py` → `src/substrate/trigger.py` | the same; `substrate.trigger`, which substrate-ui imports, does not change |
| 129 | remove | `src/substrate/_support/__init__.py`, `pyproject.toml` | the package goes (inventory E2, D2); `substrate._support` leaves the four contract lists |
| 130 | retarget (docs) | `docs/architecture/topology-and-runtime.md`, `docs/architecture/public-api-migration.md` | the module paths they name (inventory T5); not yet read |
| 131 | retarget (docs) | `docs/api.md`, `process/WORKING_AGREEMENT.md` | any module path `docs/api.md` names, and the canonical home registry rows for the homes this chunk moved; not yet read for this purpose |

The rows above are the 87 cards as chunk 1a planned them; 57 of them are now written (29 by chunk 1b, 28 by chunk 1c). A supervisor who reads the 109 importers may find a file that needs a card of its own (a path read as a string, a test double of a moved class); such a card is added after 131 and placed in the order where it belongs.

## Coverage: every inventory instance and its card

| Instance | Card |
| --- | --- |
| E1 `py.typed` | 032 |
| E2 `_support/__init__.py` | 129 |
| E3 `runtime/__init__.py` | 030 |
| E4 `topology/__init__.py` | 031 |
| E5 `producer/__init__.py` | 015 |
| P1 `predicate/` | 048, 109, 122, 125 |
| P2 `view/` | 045–047, 123, 124, 127 |
| P3 `trigger/` | 052, 053, 109, 121, 122, 123, 128 |
| P4 `termination/` | none: it stays a package (Settled 2) |
| P5 `producer/` | 013, 015, 049–051, 115, 116, 124, 126 |
| P6 `topology/` | none: it stays a package (Settled 2); 010 and 031 complete it |
| N1 `producer/failure.py` | 013, 115 |
| N2 `_support/errors.py` | 001, 118 |
| N3 `_support/kinds.py` | 002, 118 |
| N4 `_support/limits.py` | 003, 119 |
| N5 `_support/names.py` | 004, 119 |
| N6 `_support/encoding.py` | 005, 120 |
| N7 `_support/contracts.py` | 007, 008, 009, 120 |
| X1 `NonCanonicalValueError` | 006 |
| X2 `RegistrationError` | 010 |
| X3 `RecordNotAtRestError` | 011 |
| X4, X5 `EmbeddedRunFailed`, `InnerRootRequired` | 012 |
| X6 `_EventCapExceeded` | none: it stays (Settled 4) |
| D1, D15 | 034 |
| D2 | 129 (the file is removed) |
| D3 | 009 |
| D4 | 005 |
| D5 | 001 |
| D6 | 002 |
| D7 | 003 |
| D8 | 004 |
| D9, D10 | 033 |
| D11, D12 | 042 |
| D13, D30 | 043 |
| D14 | 013 |
| D16, D17 | 035 |
| D18, D19 | 036 |
| D20, D21 | 037 |
| D22, D24 | 038 |
| D23, D25 | 039 |
| D26, D29 | 041 |
| D27, D28 | 040 |
| D31, D32 | 044 |
| D33 the three bare `__init__.py` | 046, 048, 051 (the fold writes the description, Settled 5: 046 writes a new sentence; 048 and 051 move in the file that holds the sentence 042 wrote) |
| T1 `test_typed_topology.py` | 092, 121 |
| T2 `test_errors_name_the_value.py:95` | none: the three paths it names do not move |
| T3 two tests that import a package's submodule by name | 080; 084 (its `substrate.runtime.lifecycle_events` stays) |
| T4 `pyproject.toml` contracts | 014, 045, 050, 115–117, 129 |
| T5 three documents | 130, 131 |
| the canonical home registry of `process/WORKING_AGREEMENT.md` | 131 |
| NOTE comments 1–14, 19 | none removes or rewrites one; 013 carries NOTE 14 with `on_failure`; 046, 048, 049 and 051 carry NOTEs 9, 10, 13 and 14 with the files they move, and 125, 126 and 127 carry 10, 14 and 9 again to the root modules |
| importers inside the chunk | 016–029, 109–114 |
| importers outside the chunk (109) | 054–081 (56 files); 082–108 (53 files) |
| the text of a topology module inside a test string, `tests/command_line/test_command_line.py:27,199,300,350` and `tests/command_line/test_failure_surfacing.py:46` ("Chunk 1d corrections", 1) | 093, 094 |
| `tests/kernel/test_external_event.py:27`, `RegistrationError` taken from `substrate.topology.definition` (found by reading; "Chunk 1c corrections", 1) | 081 |
| the 6 chunk-1 paths substrate-ui imports | none changes: `substrate`, `substrate.event`, `substrate.runtime.lifecycle_events`, `substrate.termination.recipes`, `substrate.topology.definition`, `substrate.trigger` |

## Settled

Each choice was settled on the three grounds of `../sdd-kit-3/AGENTS.md` "Resolve-and-record": the project (the Architect's directions and comments, the plan, the code), SDD practice, and engineering practice with a named source. None is left as a question. `process/BLACKBOARD.md` was not written; these entries are the record.

1. **The NOTE comments and the checks.** Decision: no command is narrowed and no per-file setting is added; every card runs `ruff check .` and `python scripts/strip_comments.py --check` over the whole tree. Grounds: project — at `2f3fb7fc` both exit 0 with all 15 NOTE comments in place, because `scripts/strip_comments.py:126-134` (`note_lines`) keeps any comment block that opens `# NOTE:`, and NOTE 2 sits inside a module docstring, which the script keeps whole; SDD — a command's exit code is the contract (`AGENTS.md`, dual contract; checklist C11); practice — a check is scoped by its own rule, not by excluding files. A NOTE that a card moves keeps its first line `# NOTE:` and its lines together. Revisit if a NOTE is ever written in another form.
2. **`termination/` and `topology/` stay packages through pass 1.** Decision: neither becomes a root module in this pass; their `__init__.py` files state their parts (039, 031, 041) and `topology/` gains `exceptions.py` (010). Grounds: project — substrate-ui imports `substrate.termination.recipes` (5 files) and `substrate.topology.definition` (1 file), the plan says "Every path substrate-ui imports keeps working" until pass 5 moves substrate-ui and pass 6 removes the old path, and a module `termination.py` cannot hold a submodule `recipes`; the plan also keeps a package "where a folder holds several modules"; SDD — hard rule 6, a chain that keeps the code working after every card; practice — the Python import system resolves `a.b` only when `a` is a package (Python reference, "The import system", section 5.2). Revisit in pass 6, after substrate-ui imports `substrate.termination` and `substrate.topology`.
3. **Where each piece of `_support/` goes.** **Wrong, overruled 2026-12-17.** This put modules named for kinds of code at the package root. The root holds the parts and nothing else (plan, pass 1); every piece lives in the part it serves.  Decision: a piece that describes one part moves into that part's module; a piece several parts use becomes a root module named for what it holds. `kinds.py` → `event.py` (the values of `Event.kind`); the shapes of `contracts.py` → beside Producer, View and the Trigger's context; `errors.py` → `exceptions.py`; `limits.py`, `names.py`, `encoding.py` → root modules of the same name. Grounds: project — the plan, "Each piece moves to the part it serves", and plan pass 2, "The lifecycle kinds move beside Event"; `limits`, `names` and `encoding` are each imported by three or more parts (inventory, "Importers"), so no one part can hold them without the others importing that part; SDD — hard rule 7, one home per name; practice — Fowler, *Move Function* ("move it to the context it references most") and *Move Field*; Martin's acyclic dependencies principle for the shared leaves. Revisit in pass 2 or 3 if the Bus or the record takes sole use of a limit.
4. **One exceptions module per package.** **Wrong, overruled 2026-12-17.** This put modules named for kinds of code at the package root. The root holds the parts and nothing else (plan, pass 1); every piece lives in the part it serves.  Decision: `src/substrate/exceptions.py` for the root package, `topology/exceptions.py`, `runtime/exceptions.py`. The record-only classes stay in the root module until chunk 2 reads `record/`. The embedded-run exceptions go to the root module because their code becomes a root module (Settled 10). `_EventCapExceeded` stays in `runtime/producer_supervisor.py`. Grounds: project — the plan's row "One exceptions module per package"; SDD — hard rule 6 (chunk 2's files are not this chunk's to cut); practice — requests `exceptions.py`, httpx `_exceptions.py` (the plan's own sources), and PEP 8 on a leading underscore as "weak internal use": a private exception raised and caught inside one function is not part of a package's exception surface. Revisit when chunk 2 gives `record/` its exceptions module.
5. **Who writes a file's description.** Decision: a card that creates or refills a file writes its one-sentence docstring; a docstring-only card exists for each file no such card touches. Grounds: project — the working agreement, "A file may open with one description of what it is", and the plan's gate, "Every module docstring opens with one plain sentence"; SDD — one concept per card, and a new file's description is part of creating it; practice — PEP 257, a one-line summary. Revisit never.
6. **How an old place re-exports.** Decision: a whole-module re-export lists its names in `__all__`; a single re-exported name uses `from x import Y as Y`. Grounds: project — `mypy --strict` is a gate and `src/substrate/trigger/__init__.py:11-19` already uses the second form; SDD — command exit codes; practice — PEP 484, "Stub Files" (the `import X as X` and `__all__` export rules), which mypy's `--no-implicit-reexport` applies. Revisit never.
7. **`runtime/__init__.py` resolves its names on first use.** Decision: the ten names are imported under `TYPE_CHECKING`, listed in `__all__`, and resolved by a module `__getattr__` (030). Grounds: project — `bus.py:55-57` imports three `runtime` submodules while `runtime/execution.py:44` imports `bus`, so an eager `from .execution import Runtime` fails when `bus` is imported first; the trigger package already uses the construction; the plan's gate asks for "an `import` and an `__all__`"; SDD — behavior unchanged; practice — PEP 562, module `__getattr__`. Revisit in pass 3, when the Bus stops reaching into the Runtime.
8. **`py.typed` holds `partial`.** Decision: the file carries the one line `partial` (032), not a build step. Grounds: project — the plan offers both and names `partial` first; a generated file would be absent from the source tree an editable install reads; SDD — the simplest change that meets the gate; practice — PEP 561 defines `partial\n` as the marker's one content, and mypy reads it only in stub packages (`mypy/modulefinder.py:474-485`). Revisit if a type checker is found that treats an inline package marked `partial` differently.
9. **What a new description says, and what happens to the old text.** Decision: one sentence saying what the file does when pass 1 ends, in the nine parts' words; nothing about how the code came to be; where the Architect's comment rejects what the file does, the card's notes say so and name the pass that changes it. The old paragraphs go, the "OPERATOR NOTE" paragraph of `producer/embedded.py` among them: it is docstring text, not one of the 32 comments. Grounds: project — direction 1 ("the comments are the requirements"), direction 10 ("organize everything", the modules a later pass removes included), the working agreement ("The reason for a change goes in its commit message"); SDD — a description that names a wished-for state is the lossy step the kit exists to remove; practice — PEP 257. Revisit if the Architect wants the operator paragraph kept in `docs/`.
10. **The embedded-run module becomes `src/substrate/embedded.py`.** **Wrong, overruled 2026-12-17.** This put modules named for kinds of code at the package root. The root holds the parts and nothing else (plan, pass 1); every piece lives in the part it serves.  Decision: when `producer/` is collapsed, `embedded.py` moves to the package root (049) and is not folded into `producer.py`. Grounds: project — it imports `runtime.execution` (line 63), which imports `bus`, `trigger` and `topology`, all of which import the Producer module; the plan's "its module moves up a level"; SDD — code works after every card; practice — a module-level import cycle fails at import time (Python reference, 5.4.2). Revisit in pass 3, which replaces the inner and outer machinery.
11. **`trigger.py` beside `predicate.py`.** Decision: `predicate` imports `Ctx` from `trigger` at module level, as today; `trigger` imports `Predicate` only under `TYPE_CHECKING` and serves `substrate.trigger.Predicate` through its module `__getattr__`, as today. Grounds: project — `tests/kernel/test_typed_topology.py:93` evaluates `Predicate.__value__` and requires `Ctx`, so `predicate` needs `Ctx` at run time; `trigger/definition.py` uses `Predicate` only in an annotation; SDD — behavior unchanged; practice — PEP 563 and PEP 562. Revisit in pass 3, which makes the Predicate a rule object.
12. **No substrate-ui file changes in pass 1.** Decision: the six chunk-1 paths substrate-ui imports stay as they are; no card names a substrate-ui file. Grounds: project — the plan, pass 5 moves substrate-ui; direction 8, "substrate first, substrate-ui last"; SDD — n/a; practice — parallel change (Fowler), callers move after the new form exists. Revisit in pass 5.
13. **An old place that substrate-ui does not import is removed inside pass 1.** Decision: the `_support` modules, `producer/failure.py` and the part packages' inner modules go once nothing imports them (115–129). Grounds: project — direction 11, "whole passes, never half-done", and the checklist's `remove` kind; SDD — hard rule 6; practice — Fowler, *Remove Dead Code*. Revisit never.
14. **The pass-1 gate checks are not in this chunk.** Decision: the hook and CI checks for a zero-byte file and for an `__init__.py` without an import and an `__all__` are cut by chunk 2 or at the close of the pass. Grounds: project — the checks fail until chunk 2's 18 `__init__.py` files conform, and the checklist forbids a card whose command does not exit 0; SDD — C11; practice — a gate lands with the last change it guards. Revisit when chunk 2's deck is written.
15. **Header- or docstring-only `__init__.py` under `tests/` and `research/`: removed, not filled.** Decision: of the eleven files the search prints, ten hold only the licence header or a header and one docstring line, and are removed (132–136); the folders then import as namespace packages. The eleventh, `research/assay/coding_problems/__init__.py`, imports its modules and defines `coding_problem_bank` but has no `__all__`; it gets `__all__ = ["coding_problem_bank"]` (137). Leaf markers go before their parents, so no folder is ever a package below a folder that is not. Grounds: project — direction 6 and the plan ("A folder with nothing to state is not a package"); `tests/` already has no `__init__.py`, 20 of its tracked subfolders have none, and `tests.support.*` and `tests.record.support` already import through namespace packages, as do `research/swebench/` and `research/scripts/`; the root `conftest.py` sits in no package, so pytest's `prepend` mode puts the repository root on `sys.path` in every run, and every dotted import (`research.tests.assay.case_results`, `tests.examples.code_evolution_task`, `tests.support.*`, `research.assay.*`) resolves without the markers; no two test modules share a base name (`git ls-files 'tests/*.py' 'research/tests/*.py' | xargs -n1 basename | sort | uniq -d` prints only `__init__.py` and `conftest.py`), and pytest 9.0.3 clears `sys.modules["conftest"]` before importing a conftest outside a package (`_pytest/config/__init__.py`, `_importconftest`); SDD — hard rule 6, one concept, two files a card; practice — PEP 420 (a folder without `__init__.py` is a namespace portion), pytest "Good Integration Practices" (with the default `prepend` mode and no `__init__.py`, test files need unique base names, which holds here), and PEP 8 on `__all__` for a module's public names. Filling the ten with an `import` and an `__all__` was rejected: a test folder has no public surface to state, and an `__all__` invented for the gate is an empty file by another name. Revisit if two test modules come to share a base name, or if pytest's import mode is changed to `importlib`.
16. **Where the part-specific names of `names.py` go.** Decision: `TriggerId` and `always` into `trigger.py` (139), `ProducerKind` into `producer.py` (140), `RouteId` into `route.py` (141), `ViewName` into `view.py` (planned 142–152); `names.py` keeps `InstanceId`, `ContentHash`, `CanonicalValue`, `kebab` and `_wire_kind`. Each card runs after the card that makes the part's module (128, 126, 127; `route.py` exists from the start) and after 131, and 139–141 run in order because each removes lines of `names.py` and quotes it as the one before leaves it. The unused private alias `_always_pred` in `topology/definition.py` goes first (138) so that `always` has one importer. Grounds: project — the review's direction ("each moves beside its part … `names.py` keeps only what several parts share") and Settled 3; `git grep -nwE 'TriggerId|ProducerKind|RouteId' -- '*.py'` finds each used by its own part's module only; SDD — hard rule 7, one home per name; practice — Fowler, *Move Function* and *Move Field* ("move it to the context it references most"). `_wire_kind`, used only by `topology/definition.py`, was not in the review's list and stays. Revisit when `topology.py` becomes a single module (pass 6), for `_wire_kind`.

## Checklist C on the 44 written cards

- **C1–C2, C10.** Each card has one scope paragraph naming one change and one checkable property, every section of `../sdd-kit-3/templates/SPRINT_CARD.md`, a signal contract that reads "None — behavior-preserving", and its six self-review boxes ticked. Checked by reading each card, and by counting the nine `##` sections and six ticks in each of the 44 files.
- **C3.** No card changes more than two files: 35 change two, 9 change one. No card creates or changes a test file.
- **C4.** Every old line a card quotes was read from the file at `2f3fb7fc`; where an earlier card changes the same lines, the card quotes them as that card leaves them and names it as a prerequisite. A move of a whole file is given as `git mv` plus the lines that change, not as a retyped body.
- **C5.** The paths the cards create: `src/substrate/exceptions.py`, `limits.py`, `names.py`, `encoding.py`, `topology/exceptions.py`, `runtime/exceptions.py`. None exists at `2f3fb7fc` and none shares a name with a folder beside it.
- **C6.** Every test file, script and source file a card names exists at `2f3fb7fc` or is created by a prerequisite card; checked by testing each path the cards name.
- **C7–C8.** Every content assertion is a `grep`, `sed -n`, `test` or `python -c` line. Every card lists `ruff check .`, `mypy` and `lint-imports` under `uv run --locked --extra dev --python 3.12`, and the test files that cover what it changes.
- **C9.** Every card names `python scripts/diff_regenerated_records.py` and its expected last line; no card changes a record.
- **C11.** At `2f3fb7fc` these exit 0: `ruff check .`, `ruff format --check .`, `mypy`, `lint-imports`, `python scripts/strip_comments.py --check`, `substrate conformance --no-perf`, `python scripts/diff_regenerated_records.py`, and pytest over `tests/kernel tests/library tests/topology tests/record tests/test_public_api.py tests/command_line tests/conformance/test_conformance.py tests/test_installed_public_examples.py`, which holds every test file the cards name. The assertions of cards 008 and 016 that hold before the card runs, and the import-order scenario of card 030, were run and exit 0. **No card has been carried out.** An assertion that can hold only after its card's edit was reasoned from the files and not run: the supervisor may not apply edits by program, and applying 44 cards by hand to a copy was not done. No card records a count of findings in place of a check.
- **C12.** No card removes or skips a test. One unwritten card, 121, changes a test, for the reason the table gives.

## Chunk 1b corrections

Written by the chunk 1b supervisor, 2026-12-16. No row was wrong in its kind or its files. Each entry says where a card does more than its row, or does it another way, and why.

1. **045.** The row moves `substrate.view.standard` "from the upper layer and the forbidden list into the bottom layer". The card also adds it to `source_modules` of the contract "core implementations remain closed to helpers and higher layers", as card 014 did for each module that joined the bottom layer. The two long `source_modules` lines of the other two contracts already hold the name and are left alone.
2. **046, 048, 051.** The row says the code moves "into the package `__init__`". Each card does it with `git mv -f <package>/definition.py <package>/__init__.py` and then writes a new `definition.py`, so the history follows the code and no body is retyped. In 046 the import of `.standard` stands below the two classes, with `# noqa: E402`, for the length of one card: `view/standard.py` imports `View` back through `view/definition.py`, and `View` must exist first. Card 047 removes that import.
3. **050.** The row says `substrate.embedded` is "named beside `substrate.producer.embedded`". In the forbidden list and the two source lists it is. In `layers` it takes an entry of its own, between the fourth entry and the bottom one: the fourth's members are joined by `|` and so may not import each other, `producer/embedded.py` (a member) imports `substrate.embedded`, and import-linter refuses an entry that mixes `|` and `:` (`importlinter/contracts/layers.py:75`). `layers` has six entries from card 050 on; cards 115, 116, 117 and 129 count on that.
4. **053.** Two details the row does not give: `__getattr__` of `trigger/__init__.py` serves `Predicate` only, the other ten names being defined in the file; and the decorator `@_dataclass(frozen=True)` above `class Trigger` is respelled `@dataclass(frozen=True)`, since the three mid-file imports marked `# noqa: E402` go to the top of the file.
5. **115.** The row says `substrate.producer.failure` "leaves the upper layer and the forbidden list". The card also takes it out of the two long `source_modules` lines: import-linter raises `Module '...' does not exist.` for a source module that is not in the graph (`importlinter/contracts/forbidden.py:178-183`). Card 116 does the same for `substrate.producer.embedded`.
6. **117.** The card also rewrites one comment line above `[tool.importlinter]`, which named `Predicate.definition`. `substrate.view.standard`, which card 045 put in the bottom layer, leaves the contracts here together with `substrate.view.definition`; `substrate.view` stands for both.
7. **129.** The card also rewrites the comment line above `[tool.importlinter]` that reads "Runtime and _support contain only core modules".
8. **125–128.** The row says "one `git mv`; relative imports lose one dot". Each card also removes the folder left on disk when it holds only an untracked `__pycache__`, so that no folder shares the new module's name. Card 129 does the same for `_support/`.
9. **The remove cards (115, 116, 118–120, 122–124, 129).** Each opens with a search that returns 0 when nothing names the module, and each lists `python -m pytest tests research/tests --collect-only -q`, which imports every test module (1,489 tests collected at `93d58d4c`). The searches for `_support` use `(^|[^a-z])_support import`: the plain `_support import` matches `from substrate.testing_support import runtime_faults` in `tests/kernel/test_cancel_before_start.py:22` and `tests/kernel/test_hold_resumed_run_start.py:12`.
10. **Prerequisites.** The rows gave none. The table "Written by chunk 1b" gives them. Where a card needs the importers outside the chunk to have moved, it names 054–108 as a range and proves the point with its search.

**What chunks 1c and 1d need from these cards.**

- Every card from 054 to 108 runs after 053, so each target path exists: `substrate.view` holds `View` and `ViewShape` (046) and the standard Views (047); `substrate.predicate` holds `Predicate` and `completed` (048); `substrate.embedded` holds the embedded-run names (049); `substrate.producer` holds `Producer`, `Body`, `ContextBody`, the three shapes and `on_failure` (051); `substrate.trigger` holds `Ctx` and `TriggerContext` (052) and the Trigger, policies and cooldowns (053).
- Five names are importable from their package without being in its `__all__`: `ViewShape` (`substrate.view`), `ProducerShape`, `ProducerFactory`, `EmbeddedShape` (`substrate.producer`), `TriggerContext` (`substrate.trigger`). `substrate.embedded` also holds `EmbeddedSubstrate` and the private `_inner_root_from_input`, both imported by `tests/library/test_composition.py`.
- `substrate.embedded` sits one layer above the core in the import contract. A file in the bottom layer (the `record` modules among them) may not import it; `conformance/` and `examples/` may.
- Three references that are not plain import lines, each of which a remove card's search will find if it is left: `tests/kernel/test_declaration_state_shared.py:22` (`from substrate.producer import definition as _prod`, with `_prod.Body` and `_prod.Producer`); `tests/command_line/test_command_line.py:199` and `:300` (the text `from substrate.producer.definition import Producer` inside a string).
- **Card 121.** Cards 122, 123, 125 and 128 run `tests/kernel/test_typed_topology.py` and need it to pass. After 121 the test must import none of `substrate.predicate.definition`, `substrate.trigger.context` and `substrate.trigger.definition`, assert no file path under `trigger/`, and pass both while `predicate/` and `trigger/` are folders (121 runs before 122) and after they are `predicate.py` and `trigger.py`. `substrate.trigger.__all__` keeps its eleven names; `Predicate` is the object `substrate.predicate` holds and the other ten are defined in `substrate.trigger`. Under a bare `substrate` package, importing `substrate.trigger` does not load `substrate.predicate` (Settled 11), and `substrate.trigger.Predicate` loads it on first use.

## Checklist C on the 29 cards of chunk 1b

- **C1–C2, C10.** Each card has one scope paragraph naming one change and one checkable property, every section of `../sdd-kit-3/templates/SPRINT_CARD.md`, a signal contract that reads "None — behavior-preserving", and its six self-review boxes ticked. Checked by reading each card, and by counting nine `##` sections and six ticks in each of the 29 files.
- **C3.** No card changes more than two files. Eight change one (045, 050, 114, 117, and the four moves 125–128, each one file from its old path to its new one); 21 change two. No card creates or changes a test file.
- **C4.** Every old line a card quotes was read from the file at `93d58d4c`, or worked out by hand from the exact edits of cards 001–044 and of the earlier 1b cards, which the card names as prerequisites. Line numbers given for a file an earlier card shortens (047, 052, 053) are counted from that card's replacement and stated in the card's notes. A whole file moves by `git mv` plus the lines that change; a fold names the lines to carry by number and by their first and last text.
- **C5.** The paths the cards create: `src/substrate/embedded.py`, `predicate.py`, `producer.py`, `view.py`, `trigger.py`. None exists at `93d58d4c`. `embedded` shares a name with no folder. Each of the other four takes the name of a folder that cards 115, 116 and 122–124 have emptied and that the move card removes. Cards 046, 048 and 051 create `definition.py` again in the step after `git mv -f` moves the old one.
- **C6.** Every test file, script and source file a card names exists at `93d58d4c` or is created by a prerequisite card; the 31 test and script paths were checked with `test -e`.
- **C7–C8.** Every content assertion is a `grep`, `test`, `sh -c` or `python -c` line. Every card lists `ruff check .`, `mypy` and `lint-imports` under `uv run --locked --extra dev --python 3.12`, and tests by real path; the fold, move and remove cards run `tests/kernel tests/library tests/topology tests/record tests/test_public_api.py`, because nearly every test imports a part package.
- **C9.** Every card names `python scripts/diff_regenerated_records.py` and its expected last line; no card changes a record. The six cards that change `pyproject.toml` (045, 050, 115, 116, 117, 129) also name the last line of `lint-imports`.
- **C11.** Run at `93d58d4c` and exiting 0: `python -m pytest tests research/tests --collect-only -q`, `python scripts/check_package_names.py`, `bash scripts/check_string_loads.sh`. The other gates were run by chunk 1a at `2f3fb7fc`, whose source is the same (`git diff --stat 2f3fb7fc 93d58d4c -- src tests pyproject.toml scripts research` prints nothing). **No card has been carried out.** An assertion that can hold only after its card's edit was reasoned from the files and not run. Three questions about the tools were answered by probes on small files typed for the purpose in a scratch folder, none a copy of a repository file and none a source of card text: ruff 0.15.17 accepts `# noqa: E402` on the first line of a parenthesised import and leaves it as formatted (046); `mypy --strict` and Python accept a package whose `__init__.py` defines a class, then imports a sibling that imports it back through a re-export module (046); `mypy --strict`, ruff and Python, in four import orders, accept the arrangement of 053 and 109, a trigger package that serves `Predicate` through `__getattr__` beside a predicate package that imports `Ctx` from it. No card records a count of findings in place of a check; every search a remove card runs is written `sh -c "! git grep ..."`, which returns 0 when nothing is found.
- **C12.** No card removes or skips a test. Cards 122, 123, 125 and 128 remove or move paths that `test_trigger_import_orders_and_exports` names; the test is changed, not removed, by card 121, which each of them names as a prerequisite.

## Chunk 1c corrections

Written by the chunk 1c supervisor, 2026-12-16. No row was wrong in its kind or its files, and no file changed cards. Each entry says where a card does more than its row, or where the code differs from what the row's wording leads a reader to expect.

1. **081, an instance the searches did not find.** `tests/kernel/test_external_event.py:27` reads `from substrate.topology.definition import Initial, RegistrationError, Topology`. It takes `RegistrationError` from a module that only imports the class. Search S8 looks for `registration import .*RegistrationError` and does not print the line; it was found by reading the file. Card 081 splits it into `from substrate.topology.definition import Initial, Topology` and `from substrate.topology.exceptions import RegistrationError`. `git grep -nE 'definition import .*RegistrationError' -- '*.py' ':(exclude)process' ':(exclude)docs'` at `888e2f70` prints that one line, so no file of chunk 1d holds another.
2. **076 and 081 each add one line to a test file.** One import line names two modules after the move, so it becomes two: `tests/kernel/test_append_at_rest.py` goes from 203 lines to 204 (`RecordNotAtRestError` from `substrate.runtime.exceptions`, `append_at_rest` still from `substrate.runtime.external_event`), and `tests/kernel/test_external_event.py` from 103 to 104 (entry 1). Every other card of 054–081 changes lines in place and leaves each file's line count as it is. No written card cites either file by line number.
3. **080, the form of the retarget.** `tests/kernel/test_declaration_state_shared.py:22`, `from substrate.producer import definition as _prod`, becomes `import substrate.producer as _prod`. The name `_prod` stays, so `_prod.Body` and `_prod.Producer` (lines 27–28) are untouched. Line 23, `from substrate.topology import definition as _topo`, stays: `substrate.topology.definition` does not move. This settles the first of the three references "Chunk 1b corrections" lists for chunks 1c and 1d; the other two, in `tests/command_line/test_command_line.py`, are card 093's.
4. **Imports that look like old paths and stay.** S8 prints a file when any one line of it matches. In these files other lines name a chunk-1 module that keeps its place, and the cards leave them: `substrate.topology.registration` for `Budget`, `Cap` and `ProducerKindReg` (`tests/kernel/test_budget.py:27,30,140`, `test_budget_wall_seconds.py:33`, `test_cancel_producer.py:34`); `substrate.runtime.external_event` for `append_at_rest` and `ExternalEvent` (`src/substrate/conformance/run_checks.py:31`, `tests/kernel/test_append_at_rest.py`, `tests/kernel/test_external_event.py:22`); `substrate.topology.definition`, `substrate.topology.join`, `substrate.termination.policy` and `substrate.termination.recipes` wherever they occur (Settled 2).
5. **`testing_support` is not `_support`.** `tests/kernel/test_cancel_before_start.py:22` and `tests/kernel/test_errors_name_the_value.py:25` import from `substrate.testing_support`, and `src/substrate/testing_support/time_budget.py` lives there. The content assertions of cards 078 and 081 search for `substrate\._support`; a search for the bare text `_support` would fail on a file that is correct ("Chunk 1b corrections", 9, says the same of the remove cards).
6. **One statement per changed line.** Where a file ends with two or three one-line imports from the same module (for instance `from ..view import ViewShape` and `from ..view import View` in `conformance/performance.py`, or three imports from `substrate.event` in `examples/spec_references/pipeline.py`), the cards leave them as separate statements, as cards 022, 026 and 027 did, so that every change is one line for one line and no line grows past 100 columns. `ruff` here selects no import-sorting rule (`pyproject.toml`, `[tool.ruff.lint]`: the defaults plus `BLE`, `S`, `W505`).
7. **Absolute stays absolute, relative stays relative.** Eight of the 39 source files import the library both ways (`cli/inspect.py`, `cli/resume.py`, `cli/run.py`, `cli/tail.py`, `conformance/performance.py` and the `best_of_n`, `code_review` and `coding_flow` topology packages). Each new line keeps the spelling of the line it replaces: `from .._support.errors` becomes `from ..exceptions`, `from substrate._support.errors` becomes `from substrate.exceptions`, and under `record/projections/` and `topologies/*/` the relative form keeps three dots.
8. **NOTE comments in the 56 files.** Two of the Architect's comments sit in files these cards change, both in chunk 2's list: NOTE 16 in `src/substrate/cli/__init__.py:5-6` (card 061) and NOTE 15 in `src/substrate/conformance/performance.py:29-30` (card 064). Each card names the comment in its invariants and asserts its first and last line; neither card changes a line next to it.
9. **Docstrings are left alone.** Many of the 39 source files open with a docstring that cites a sprint, wave, stage or section mark (`record/blobstore.py`, `record/framing.py`, `cli/inspect.py`, `examples/adversarial_pair.py` and `topologies/code_review/__init__.py` among them), and `conformance/record_checks.py`, `conformance/run_checks.py` and `testing_support/time_budget.py` have none. Those are chunk 2's instances of the docstring concern (CHUNKS.md puts every one of these files in chunk 2); cards 054–081 change import lines only and say so in their notes.
10. **The record comparison covers some of these files and not others.** `python scripts/diff_regenerated_records.py`, run at `888e2f70`, regenerates twelve records: `adversarial_pair`, `code_review`, `debate`, `game_of_life`, `game_of_life_glider`, `intel_asymmetry`, `natural_conversation`, `natural_conversation_bare`, `pair_coding`, `prisoners_dilemma`, `recursive_decomposition`, `swebench_repair`. The tool loop, code evolution and the three spec references are not among them; cards 067, 068, 069, 071 and 072 name the test files that run those topologies.

**What chunk 1d needs from these cards.**

- After 054–081 run, none of the 56 files names `substrate._support`, `substrate.producer.definition`, `substrate.producer.embedded`, `substrate.producer.failure`, `substrate.view.definition`, `substrate.view.standard`, `substrate.trigger.context` or `substrate.predicate.definition`, as an import or as text. The remove cards' searches (115, 116, 118–120, 122–124) will find nothing in them.
- Of the four files outside the chunk that import `substrate.producer.embedded`, cards 065 and 071 move two (`conformance/run_checks.py`, `examples/spec_references/codesynth.py`); `tests/kernel/test_to_registration.py` (091) and `tests/library/test_composition.py` (092) remain. Of the two that import `substrate.producer.failure`, card 067 moves `topologies/coding_flow/__init__.py`; `tests/kernel/test_on_failure.py` (085) remains.
- Of the nine files outside the chunk that take `RegistrationError` from `substrate.topology.registration`, cards 062, 063, 069, 076 and 080 move five (`cli/resume.py`, `cli/run.py`, `examples/conversation/engine.py`, `tests/kernel/test_append_at_rest.py`, `tests/kernel/test_error_hierarchy.py`). Four remain: `tests/kernel/test_inject_event.py` (082), `test_resume.py` (087), `test_robustness_failures.py` (087), `test_runtime_liveness.py` (090).
- Four helper modules that tests import now take the parts from the packages: `tests/support/pause_resume.py`, `tests/support/typed_ensemble.py` (074), `tests/record/support.py`, `tests/kernel/robustness_topologies.py` (075). A 1d card whose test imports one of them needs no change on that account.
- `tests/kernel/typed_topology_negatives.py` (076) is the file `tests/kernel/test_typed_topology.py:148-162` runs `mypy --strict` over. Card 076 changes two import lines and keeps its 60 lines; cards 092 and 121 change the test that reads it.

## Checklist C on the 28 cards of chunk 1c

- **C1–C2, C10.** Each card has one scope paragraph naming one change and one checkable property, every section of `../sdd-kit-3/templates/SPRINT_CARD.md`, a signal contract that reads "None — behavior-preserving", and its six self-review boxes ticked. Checked by reading each card, and by counting nine `##` sections and six ticks in each of the 28 files.
- **C3.** Every card changes two files and no more. Eight cards (074–081) change files under `tests/`: five helper modules that hold no test function (the two of 074, the two of 075, and the negatives file of 076) and eleven test files. Each changes import lines only, and each card states the number of test functions its files keep.
- **C4.** Every old line a card quotes was read from the file at `888e2f70` by the supervisor, with the file open in full; cards 001–053 change none of the 56 files (`git diff --stat 93d58d4c 888e2f70 -- src tests pyproject.toml scripts research` prints nothing, and the cards' own file lists name only chunk-1 files and `pyproject.toml`). A multi-line import is changed at its first line; the card gives the number of names that follow and the line of the closing `)`. No card asks the builder to choose a form.
- **C5.** No card creates a path.
- **C6.** Every source file, test file and script a card names exists at `888e2f70`; the 86 test and helper paths the 28 cards name were checked with `test -e`, and none was missing. Every module a new line imports is created by a prerequisite card (table "Written by chunk 1c").
- **C7–C8.** Every content assertion is a `grep`, `test`, `sh -c` or `python -c` line. Every card lists `ruff check .`, `ruff format --check .`, `mypy`, `lint-imports` and `python scripts/strip_comments.py --check` under `uv run --locked --extra dev --python 3.12`, and tests by real path that import or run the two files.
- **C9.** Every card names `python scripts/diff_regenerated_records.py` and its expected last line; no card changes a record. Cards 060 and 065 also name the last line of `lint-imports`, and 064 and 065 the summary of `substrate conformance --no-perf`.
- **C11.** Run at `888e2f70` and exiting 0: `ruff check .`; `ruff format --check .` (473 files); `mypy` (164 source files); `lint-imports` (8 kept, 0 broken); `python scripts/strip_comments.py --check`; `bash scripts/check_string_loads.sh`; `substrate conformance --no-perf` (15 passed, 0 failed, 1 deferred, 1 skipped); `python scripts/diff_regenerated_records.py` (12 of 12); `python scripts/run_tool_agent.py --help`; `python -m pytest tests research/tests --collect-only -q` (1,489 collected); and pytest over the 81 test files the 28 cards name (533 passed, 1 skipped, the skip being the opt-in floor gate of `tests/conformance/test_performance.py`). The figures the observation contracts of 076–081 quote (`7 passed`, `1 passed`, `18 passed`, `9 passed`, `11 passed`, `3 passed`, `13 passed`) were run and read off at that commit; a retarget changes none of them. **No card has been carried out.** An assertion that can hold only after its card's edit, and after the prerequisite cards have made the new modules, was reasoned from the files and not run: `substrate.exceptions`, `substrate.limits`, `substrate.names`, `substrate.encoding` and `substrate.embedded` do not exist at `888e2f70`. Two probes were run, neither a source of card text: `import substrate.cli.inspect as i` (and `resume`, `run`, `tail`) binds the submodule, not the click command it defines (cards 062, 063); `tests.support.pause_resume`, `tests.support.typed_ensemble`, `tests.record.support` and `tests.kernel.robustness_topologies` import by dotted name from the repository root (cards 074, 075). No card records a count of findings in place of a check; each search is written `sh -c "! grep -q ..."`, which returns 0 when nothing is found.
- **C12.** No card removes, skips or renames a test. No test in the 56 files names a file or path that these cards move; `tests/kernel/test_errors_name_the_value.py:95` names three files that keep their places, and card 081 asserts the line is unchanged.

## Chunk 1d corrections

Written by the chunk 1d supervisor, 2026-12-16. No row was wrong in its kind; no file changed cards. Each entry says where a card does more than its row, or where the code differs from what the deck led a reader to expect.

1. **093 and 094, four string lines the deck did not list.** "Chunk 1b corrections" (what chunks 1c and 1d need) names two string references in `tests/command_line/test_command_line.py`, lines 199 and 300. Reading the file in full found two more: lines 27 and 350, at column 0 inside the triple-quoted module strings `_PAUSE_RESUME_MODULE` and `_VALIDATE_MODULE`. `tests/command_line/test_failure_surfacing.py:46` is the same kind of line inside `_BROKEN`. Each is `from substrate.producer.definition import Producer`, written to disk and loaded by `substrate run`, `resume` or `validate`; card 124's search over `tests` would find each. Cards 093 and 094 change all five.
2. **121, how the test keeps its checks.** The row says the test "names the modules `substrate.predicate` and `substrate.trigger` and stops asserting the two file paths". The card also drops the `first_module` cases of the three inner modules (eight cases become four; the file's count goes from 15 to 11) and the per-name owner check, which compared each name with the module that defined it. In their place it checks that the Trigger module's namespace holds each of the eleven names, that `Predicate` is the Predicate module's object, and, new, that under a bare package importing `substrate.trigger` first does not load `substrate.predicate` (Settled 11). The last property is the one card 128 already asserts of `trigger.py`; the card's notes give why each check holds before and after 125 and 128. Checklist C12: the test is changed, not removed, and the cases that go are those naming modules 122 and 123 remove.
3. **131, the registry is older than this chunk.** Most rows of the canonical home registry name homes earlier refactors moved (`substrate/kernel/...`, `substrate/agents/...`, `substrate/record_views/...`, `substrate/language/...`, `substrate/views.py`, `substrate/failure.py`, `substrate/composition.py`). The deck's row asks for "the canonical home registry rows for the homes this chunk moved", and card 131 changes those: twelve rows (61, 63, 69, 70, 72, 88, 115–117, 125, 126, 133) and two lines that name a moved home (80, `VOCAB_VERSION`; 233, the encoding module in the rfc8785 bridge). The other stale rows are left; they name no module chunk 1 moves, and correcting them belongs to the pass that owns each concern (chunk 2 for `record/`, `models/`, `tools/`, `topologies/`, `examples/`).
4. **098, `NonCanonicalValueError` stays with `substrate.encoding`.** `tests/record/test_encoding.py:9-14` imports it with three encoding functions. Card 006 defines the class in `substrate.exceptions` and has `substrate.encoding` import it back as `NonCanonicalValueError as NonCanonicalValueError`. Card 098 keeps the four names in one import from `substrate.encoding`, as the deck's rule for 054–108 maps `._support.encoding` to `substrate.encoding`; the class is one object either way.
5. **096 and 107, counts that a machine can change.** `tests/agents/tool_loop/test_tool_output_caps.py` skips one test where `sips` is absent, and `research/tests/assay/test_assay_realmodel.py` skips both of its tests where a local Ollama model is not reachable. At `bac064fc`, on the machine the cards were written on, all ran and passed. Each card's observation contract states both outcomes; the pytest command exits 0 in either. Card 107 adds a `--collect-only` assertion so the changed import is checked where the model is absent.
6. **108, the end-of-range search.** Card 108 carries one assertion that holds only after 054–108 have all run: no import line under `tests`, `research` or `scripts` names an old chunk-1 path. At `bac064fc` the same search lists 69 files, every one in a row of 054–108 (checked by matching each path against this deck).

**What the remove and move cards need from these cards.**

- After 082–108 run, no file under `tests` or `research` names `substrate._support`, `substrate.producer.definition`, `substrate.producer.embedded`, `substrate.producer.failure`, `substrate.view.definition`, `substrate.view.standard`, `substrate.trigger.context` or `substrate.predicate.definition` as an import or as text, except `tests/kernel/test_typed_topology.py`, whose strings card 121 changes. Cards 115, 116, 118–120 and 122–124 find nothing in them.
- After 121, `tests/kernel/test_typed_topology.py` reports `11 passed`. Cards 122, 123, 125 and 128 run it in their observation contracts.
- 130 and 131 change no code; they run after 129 so that every path they name exists.

## Checklist C on the 30 cards of chunk 1d

- **C1–C2, C10.** Each card has one scope paragraph naming one change and one checkable property, every section of `../sdd-kit-3/templates/SPRINT_CARD.md`, a signal contract that reads "None — behavior-preserving", and its six self-review boxes ticked.
- **C3.** No card changes more than two files. 108 and 121 change one; the other 28 change two. Twenty-seven cards change test files: import lines only, except 093 and 094 (the same import as text in a test's module string) and 121 (the import-order test, for the reason row 121 gives).
- **C4.** Every old line a card quotes was read from the file at `bac064fc` with the file open in full. No card before 082 changes any of these files; 121 quotes lines 092 does not touch. A probe, run after the cards were typed and supplying no card text, matched every quoted old line of 082–108, 121, 130 and 131 with a whole line of the file the card names (`grep -xF`), and found none missing.
- **C5.** No card creates a path.
- **C6.** Every file a card names exists at `bac064fc`; every module a new line imports is created by a prerequisite card.
- **C7–C8.** Every content assertion is a `grep`, `sed -n`, `test`, `sh -c` or `python -m pytest --collect-only` line. Every card lists `ruff check .`, `ruff format --check .`, `mypy`, `lint-imports` and `python scripts/strip_comments.py --check` under `uv run --locked --extra dev --python 3.12`, and the test files that import or run what it changes; 130 and 131 run `tests/test_public_api.py`.
- **C9.** Every card names `python scripts/diff_regenerated_records.py` and its expected last line; no card changes a record.
- **C11.** Run at `bac064fc` and exiting 0: pytest over the 53 test files of 082–108 (`421 passed`, no skip on this machine), and `python -m pytest tests research/tests --collect-only -q`, from which each card's test count was read. The other gates were run by chunk 1c at `888e2f70`, whose source is the same. **No card has been carried out.** An assertion that can hold only after its card's edit and its prerequisites was reasoned from the files and not run. No card records a count of findings in place of a check; each search is written `sh -c "! grep ..."`.
- **C12.** No card removes or skips a test. Card 121 drops four parametrized cases of one test, each naming a module that cards 122 and 123 remove; the test stays and its other checks stay (correction 2).

## Review corrections

2026-12-16, at substrate `0aaa53d0`. Four cards were corrected and ten written. Every edit was typed by hand; no program wrote card text, and no other agent was started.

**The four fixes.**

1. **130, first content assertion.** The pattern `_support|producer/|view/|trigger/|predicate/` also matched prose the card leaves alone (`topology-and-runtime.md:78` "producer/view objects"; `public-api-migration.md:37` "code-review/" and `:77` "producer/trigger identities"), so it could not exit 0 after the card. It is now ``_support|(producer|view|trigger|predicate)/(definition|standard|context|embedded|failure)|`(producer|view|trigger|predicate)/` ``: the old module paths and the old folders as backticked paths. Run at `0aaa53d0` it prints exactly the twelve lines steps 1–5 change and none of the three prose lines. The scope's property sentence was narrowed to match.
2. **046.** `view/definition.py` after 008, 019 and 044 is 35 lines, not 37; corrected in the prerequisites, `context_files` and step 1.
3. **121, scope.** The isolated-import check (importing `substrate.trigger` first under a bare package does not load `substrate.predicate`) is a new check; the old test did not make it. The scope now says so.
4. **025, notes, first bullet.** It now gives the real module-level imports: `view/definition.py` after 008 and 019, `collections.abc`, `dataclasses`, `typing`, `from ..names import ViewName`, `from ..event import Event, Subscription`; `trigger/context.py` after 009, `collections.abc`, `dataclasses`, `typing`, `msgspec`, `from ..event import Event, ProducerRef`. "Through the re-export until sprint 019" is gone: 019 has run before 025.

**The new cards** (table "Written in review: 132–141").

- **Gap A, empty `__init__.py` under `tests/` and `research/`: 132–137.** Found with `for f in $(git ls-files 'tests/*__init__.py' 'research/*__init__.py'); do grep -qE '^(from|import) ' "$f" && grep -q '__all__' "$f" || echo "$f"; done`, which prints eleven files at `0aaa53d0`: `research/__init__.py`, `research/assay/coding_problems/__init__.py`, `research/tests/__init__.py`, `research/tests/assay/__init__.py`, `research/tests/swebench/__init__.py`, `research/tests/swebench/solver/__init__.py`, `tests/examples/__init__.py`, `tests/examples/code_evolution/__init__.py`, `tests/examples/conversation/__init__.py`, `tests/examples/spec_references/__init__.py`, `tests/support/__init__.py`. Ten are removed (132–136); one is given `__all__` (137). Settled 15 records why. After 136 the search prints nothing.
- **Gap C, part-specific names in `names.py`: 138–141 written; 142–153 planned.** Settled 16 records the placement. 138 removes the unused alias `_always_pred`; 139 moves `TriggerId` and `always` to `trigger.py`; 140 `ProducerKind` to `producer.py`; 141 `RouteId` to `route.py`. The `ViewName` chain (142–153) has its rows above and no card text.
- **Gap B, docstrings in `tests/`, `research/` and `scripts/`: listed, no cards.** One instance, `research/assay/coding_problems/__init__.py`, is settled by card 137.

**Gap B, every file.** Search: for each file of `git ls-files 'tests/*.py' 'research/*.py' 'scripts/*.py'`, `ast.get_docstring` of the module, matched (case ignored) against `\b(?:sprint|stage|wave|round)s? ?#?[0-9]|§|\bdecision #?[0-9]|\bamendment|\b[Rr][0-9]+:|\bADR-?[0-9]`, and every repository-style path in it (`(src|tests|research|scripts|docs|process|examples)/…`) tested for existence as written, under `src/substrate/` and under `src/`, leaving out `src/flask/…` (a path inside a SWE-bench task repository) and `process/runs/…`. The bare words ("round", "stage") also occur in their plain senses in these files (a game round, a pipeline stage), so the pattern asks for a number after them. 150 files print at `0aaa53d0`, 20,896 lines in all. Each line below is the search's output: the path, the citations found, and any path named that does not exist. Some "missing" paths are not stale: `src/substrate/encoding.py` exists after card 005, `docs/contract_types/index.md` is a page of import-linter's own documentation, and `tests/bash` is a fragment of prose; the docstrings of those files are listed for their citations, or are left if they have none.

```
research/assay/__init__.py  round1 sprint 2 §
research/assay/coding_problems/__init__.py  missing: tests/test_coding_problems.py   (card 137)
research/assay/control_check.py  sprint 3 §
research/assay/oracle.py  round1 sprint 2 §
research/assay/report.py  sprint 3 sprint 4 §
research/assay/run.py  sprint 1 sprint 4 §
research/assay/suite.py  sprint 4 §
research/scripts/assay_swebench_confirmatory.py  sprint 1  missing: process/assay_smoke/records
research/scripts/flask_solve.py  stage 1 stage 2
research/scripts/smoke_container_arm_n5.py  sprint 1 §
research/scripts/smoke_shim_under_load.py  sprint 1  missing: process/smokes
research/scripts/solve_instance.py  sprint 4
research/scripts/summarize_wire_check.py  sprint 9 §
research/swebench/container.py  missing: tests/bash
research/swebench/container_agent.py  missing: tests/bash
research/swebench/errors.py  missing: src/substrate/errors.py
research/swebench/grade_producer.py  sprint 1 §
research/swebench/harness.py  sprint 5 §
research/swebench/solver/applier.py  §
research/swebench/solver/ci_configuration.py  sprint 1
research/swebench/solver/localize.py  §
research/tests/assay/test_assay_cells.py  sprint 1
research/tests/assay/test_assay_control_plane.py  sprints 3
research/tests/assay/test_assay_grader_error_and_qualifiers.py  sprints 1
research/tests/assay/test_assay_oracle.py  round1 sprint 2 §
research/tests/assay/test_assay_preregistration.py  sprint 1
research/tests/assay/test_assay_report_reproduction.py  sprint 1 §
research/tests/assay/test_run_suite_with_salvage.py  sprint 1
research/tests/swebench/solver/test_container_events.py  sprint 1
research/tests/swebench/solver/test_swebench_applier.py  sprint 1 §
research/tests/swebench/solver/test_swebench_firewall_parser.py  sprint 1
research/tests/swebench/solver/test_swebench_localize.py  sprint 1
research/tests/swebench/solver/test_swebench_repair.py  sprint 1
research/tests/swebench/solver/test_swebench_repair_declared_384.py  sprint 3 stage 5
research/tests/swebench/solver/test_swebench_repair_topology_dual_mode.py  sprint 1 §
research/tests/swebench/solver/test_swebench_select_docker.py  missing: scripts/docker_runner_smoke.py
research/tests/swebench/solver/test_swebench_solver.py  sprint 4
research/tests/swebench/test_assay_swebench.py  sprint 5
research/tests/swebench/test_assay_swebench_harness_binding.py  sprint 1  missing: scripts/swebench_smoke.py tests/test_assay_swebench_harness_binding.py
research/tests/swebench/test_assay_swebench_suite.py  sprint 1
research/tests/swebench/test_confirmatory_runner_exception_scope.py  sprint 1 §
research/tests/swebench/test_container_solve_and_grade_arm.py  sprint 1
research/tests/swebench/test_container_solve_and_grade_arm_e2e.py  sprint 1
research/tests/swebench/test_grade_producer.py  sprint 1
research/tests/swebench/test_harness_events.py  sprint 1  missing: tests/test_assay_swebench_harness_binding.py
research/tests/swebench/test_image_pull_events.py  sprint 1 §
research/tests/swebench/test_log_projection_oracle_producer_failed.py  sprint 2
research/tests/swebench/test_per_cell_timeout.py  sprint 1
research/tests/swebench/test_repo_clone_events.py  sprint 1 §
research/tests/swebench/test_solve_and_grade_arm_and_suite.py  sprint 1
research/tests/swebench/test_solve_and_grade_topology.py  sprint 1
scripts/build_lexicon_kobak.py  sprint 3  missing: scripts/03-figures.ipynb
scripts/build_lexicon_liwc2007.py  sprint 3
scripts/check_package_names.py  missing: docs/contract_types/index.md
scripts/gen_walkthrough_records.py  missing: examples/tests/spec_references/test_reference_topologies.py
scripts/probe_provider_rate_limit.py  sprint 1  missing: process/probes
scripts/run_tool_agent.py  §
tests/agents/models/test_command_line_responder_cancel.py  sprint 1
tests/agents/models/test_command_line_responder_working_folder.py  sprint 1
tests/agents/models/test_ensemble.py  sprint 1 stage 6
tests/agents/models/test_metering.py  sprint 1
tests/agents/models/test_model_request.py  sprint 3
tests/agents/models/test_ollama_context_tokens.py  sprint 2 §
tests/agents/models/test_ollama_context_truncation_real_model.py  sprint 0
tests/agents/models/test_ollama_stream.py  sprint 5
tests/agents/models/test_rate_limit.py  sprint 1 stage 6
tests/agents/models/test_respond_seam.py  stage 6
tests/agents/models/test_stream_parsers.py  §
tests/agents/models/test_system_channel_requests.py  §
tests/agents/patterns/test_best_of_n.py  sprint 1
tests/agents/patterns/test_code_review.py  sprint 1
tests/agents/patterns/test_code_review_declared.py  sprint 3 stage 5
tests/agents/patterns/test_code_review_golden_master.py  sprint 3
tests/agents/patterns/test_coding_flow_declared.py  sprint 3
tests/agents/patterns/test_coding_flow_drafter_failure.py  sprint 4
tests/agents/patterns/test_coding_gate_python_home.py  sprint 1
tests/agents/tool_loop/test_tool_context.py  sprint 4
tests/agents/tool_loop/test_tool_loop.py  wave 1
tests/agents/tool_loop/test_tool_loop_declared.py  sprint 3 stage 5
tests/agents/tools/test_argument_decode.py  sprint 4
tests/agents/tools/test_background_commands.py  sprint 1  missing: docs/en/tools-reference process/sprints/sprint-103-supervised-background-commands.md
tests/agents/tools/test_bash_arguments.py  sprint 4
tests/agents/tools/test_bash_cut_marker.py  sprint 4
tests/agents/tools/test_bash_deadline.py  sprint 1
tests/agents/tools/test_edit_and_write_arguments.py  sprint 4
tests/agents/tools/test_fetch_and_calculator_arguments.py  sprint 4
tests/agents/tools/test_inspect_record.py  sprint 2
tests/agents/tools/test_read_tool_arguments.py  sprint 4
tests/agents/tools/test_tool_schemas.py  sprint 4
tests/agents/tools/test_walking_tools_bounded.py  sprint 1
tests/command_line/test_command_line.py  §
tests/command_line/test_python_home.py  sprint 1
tests/conformance/test_conformance.py  §
tests/conformance/test_performance.py  amendment §
tests/examples/code_evolution/test_code_evolution_join.py  sprint 4
tests/examples/conversation/test_conversation_declared.py  sprint 3
tests/examples/conversation/test_conversation_demos.py  wave 1
tests/examples/conversation/test_conversation_engine.py  wave 1
tests/examples/conversation/test_natural_conversation_ablation.py  wave 1
tests/examples/spec_references/test_reference_topologies.py  §
tests/examples/test_adversarial_pair.py  wave 1
tests/examples/test_code_evolution_declared.py  sprint 3
tests/examples/test_game_of_life.py  wave 1
tests/examples/test_game_of_life_declared.py  sprint 3
tests/examples/test_golden_master.py  sprint 3
tests/examples/test_pair_coding.py  sprint 1
tests/examples/test_real_model_demos.py  r1:
tests/examples/test_recursive_decomposition.py  sprint 1
tests/examples/test_recursive_decomposition_declared.py  sprint 3
tests/kernel/test_attach.py  §
tests/kernel/test_budget.py  sprint 1
tests/kernel/test_budget_wall_seconds.py  sprint 1
tests/kernel/test_cancel_others.py  §
tests/kernel/test_cancel_producer.py  sprint 2
tests/kernel/test_errors_name_the_value.py  sprint 2 §
tests/kernel/test_event_types.py  missing: src/substrate/types.py
tests/kernel/test_failure_frames.py  sprint 3 stage 4
tests/kernel/test_input_check.py  §
tests/kernel/test_lifecycle_structs.py  stage 3
tests/kernel/test_liveness.py  §
tests/kernel/test_locking.py  §
tests/kernel/test_on_failure.py  sprint 4
tests/kernel/test_resume.py  missing: process/Runtime
tests/kernel/test_routes.py  decision #8
tests/kernel/test_runtime.py  §
tests/kernel/test_runtime_liveness.py  sprint 2
tests/kernel/test_to_registration.py  sprint 4
tests/kernel/test_typed_topology.py  sprint 3
tests/kernel/test_vocabulary_parity.py  sprint 3  missing: src/substrate/lifecycle.py
tests/kernel/typed_topology_negatives.py  sprint 3
tests/library/test_composition.py  §
tests/library/test_joins.py  sprint 4 stage 9
tests/record/test_blob_claim_check.py  sprint 0 §
tests/record/test_damage_inside_a_record.py  §
tests/record/test_encoding.py  §  missing: src/substrate/encoding.py
tests/record/test_framing.py  §
tests/record/test_graph.py  wave 1
tests/record/test_inspect.py  §
tests/record/test_narrate.py  wave 1
tests/record/test_record_comparator.py  sprint 3
tests/record/test_record_integrity.py  sprint 2
tests/record/test_record_read_model.py  sprint 4 stage 1
tests/record/test_record_sources_agree.py  sprint 4 stage 1
tests/record/test_record_writer.py  §
tests/record/test_replay.py  §
tests/record/test_sidecar.py  §
tests/record/test_topology_manifest.py  sprint 4 stage 1
tests/record/test_unsupported_frame_version.py  sprint 4 stage 1
tests/support/manifest_field.py  sprint 4
tests/support/tool_bytes.py  sprint 4
```

How the gap-B cards are to be cut: two files a card, each file's docstring replaced by one plain sentence saying what the file tests or does (PEP 257; deck Settled 9), the folder order of the list, one card per pair; 149 files give 75 cards. A file that a card of 054–108 already changes (for instance `tests/kernel/test_routes.py`, 089) is given its own docstring card after that card, quoting the file as it leaves it. Each card runs `ruff check` and `ruff format --check` on its two files and the tests in them, or for a helper or script the tests that import it.

**What was not done, and why.**

- **Gap B cards.** Checklist K4 requires every file a card changes to be read in full, and a docstring sentence can only be written from the whole file. The 149 files hold 20,896 lines (768 KB); with the deck, the cards and the files of gaps A and C, they do not fit one session's reading. Direction 18b forbids cutting the reading short. The list above is the inventory for the session that writes them.
- **`ViewName` chain, 142–153.** The same rule: 20 files to read in full (about 3,500 lines), beyond what remained of this session. The rows give each card's files and prerequisites.
- **The canonical home registry.** After 139–141 the row card 131 leaves, "The naming rule (the id NewTypes, kebab case, `_wire_kind`) | `substrate/names.py`", names homes three of the NewTypes no longer have. Planned card 153 changes it with `docs/api.md`.

## What the next card-writing session reads first

`INVENTORY-chunk-1.md`; this deck, "Chunk 1b corrections", "Chunk 1c corrections", "Chunk 1d corrections" and "Review corrections" included; cards 001–141. Cards 142–153 and the gap-B cards remain to be written, each from its files read in full. Then checklist R on the deck.

The paragraph left here before review: `INVENTORY-chunk-1.md`; this deck, "Chunk 1b corrections", "Chunk 1c corrections" and "Chunk 1d corrections" included; cards 001–131. All 131 cards of chunk 1 are written. The next step is checklist R on the deck.

The paragraph chunk 1c left here, kept as written: `INVENTORY-chunk-1.md`; this deck, "Chunk 1b corrections" and "Chunk 1c corrections" included; cards 001–081; then, for each card it writes, both files the card names, in full. Cards 082–108, 121, 130 and 131 remain. Cards 109–120 and 122–129 are written and come after them in the order of the deck, except 109–114, which need only 046–053.

## Cards 154–228: module docstrings in tests, research and scripts

Written by five writers from the gap-B list, two files a card in list order; each file read in full; each card runs after the card before it. Kind: fold (docstring). Prerequisites beyond deck order, where an earlier card changes an import line in the same file:

| Cards | Files (gap-B entries) | Prerequisites |
|---|---|---|
| 154–168 | entries 1–30, `research/assay/__init__.py` to `test_swebench_firewall_parser.py` | 164, 165: 106; 167: 107 |
| 169–183 | entries 31–60, `test_swebench_localize.py` to `test_metering.py` | 169: 108; 181: 073; 183: 095 |
| 184–198 | entries 61–90, `test_model_request.py` to `test_command_line.py` | 196: 096; 198: 093 |
| 199–213 | entries 91–120, `test_python_home.py` to `test_locking.py` | 208: 077; 209: 078, 079; 210: 079, 081; 211: 082; 212: 083, 084; 213: 084, 085 |
| 214–228 | entries 121–149, `test_on_failure.py` to `tests/support/tool_bytes.py` | 214: 085, 087; 215: 089, 090; 216: 090, 091; 217: 091, 092, 121; 218: 076, 092, 149; 219: 093, 097, 150, 151; 220: 097, 098; 221: 098, 099; 222: 099; 223: 101; 224: 102, 151; 225: 103; 226: 104, 105; 227: 105 |

Left outside these cards, by the docstring concern's scope: "Sprint" in assertion messages and printed strings inside code (five tests, `research/scripts/smoke_shim_under_load.py:214,222,223`), the file names `test_swebench_repair_declared_384.py` and `tests/fixtures/tool_schemas_437.json`, and `tests/support/manifest_field.py`, which nothing imports.

The deck holds 228 cards.
