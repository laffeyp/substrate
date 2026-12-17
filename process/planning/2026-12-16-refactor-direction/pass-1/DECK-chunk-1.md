# DECK: pass 1, chunk 1 — the parts and the core

*2026-12-16. Checklist items B4 and C. Written against substrate `2f3fb7fc` and substrate-ui `ca6087b5`, from `INVENTORY-chunk-1.md`. Cards are in `cards/`. Every card was typed by the card-writing supervisor; no program wrote, laid out or filled any part of one, and no other agent was started.*

**State of the deck: 44 cards are written (001–044); 87 are not (045–131).** The 44 change only files of chunk 1 and `pyproject.toml`, all read in full. The 87 depend on files outside the chunk that have not been read (109 importers, three documents, one test), or on those cards having run. They are listed below, each with its kind and its files, and must be written by a card-writing supervisor that has read each file a card names. Cards 001–044 leave the library working and every gate green on their own; they may be reviewed and carried out before the rest are written.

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

### Not written: 045–131

**045–053 — new homes for the packages that become modules.** Chunk-1 files and `pyproject.toml` only. Each needs cards 001–044 to have run, because each quotes those files as they then stand.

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

**054–108 — the 109 importers outside the chunk, two files a card.** Kind: retarget. Each card moves every import in its two files that names an old chunk-1 path to the path that holds the thing when pass 1 ends: `substrate._support.errors` → `substrate.exceptions`; `._support.kinds` → `substrate.event`; `._support.limits`, `.names`, `.encoding` → `substrate.limits`, `substrate.names`, `substrate.encoding`; `._support.contracts` and the `.definition`, `.standard`, `.context`, `.failure` modules of the four part packages → `substrate.producer`, `substrate.view`, `substrate.trigger`, `substrate.predicate`; `substrate.producer.embedded` → `substrate.embedded`; `RegistrationError` → `substrate.topology.exceptions`; `RecordNotAtRestError` → `substrate.runtime.exceptions`. Which of these each file holds is in the inventory ("Importers ... outside the chunk", searches S8–S10). The supervisor reads both files in full before writing the card.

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

**109–114 — the chunk's own files onto the package paths.** Kind: retarget. After 046–053 the part packages hold their code in `__init__.py`; these cards move the chunk's remaining imports of `.definition`, `.standard`, `.context` and `producer.embedded` to the package path.

| Id | Files |
| --- | --- |
| 109 | `src/substrate/predicate/__init__.py`, `src/substrate/trigger/__init__.py` |
| 110 | `src/substrate/embedded.py`, `src/substrate/bus.py` |
| 111 | `src/substrate/topology/registration.py`, `src/substrate/topology/definition.py` |
| 112 | `src/substrate/topology/builder.py`, `src/substrate/topology/join.py` |
| 113 | `src/substrate/runtime/run_start.py`, `src/substrate/runtime/trigger_firing.py` |
| 114 | `src/substrate/__init__.py` |

**115–131 — the old places go, and the packages become modules.**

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

The list is 87 cards. A supervisor who reads the 109 importers may find a file that needs a card of its own (a path read as a string, a test double of a moved class); such a card is added after 131 and placed in the order where it belongs.

## Coverage: every inventory instance and its card

| Instance | Card |
| --- | --- |
| E1 `py.typed` | 032 |
| E2 `_support/__init__.py` | 129 (not written) |
| E3 `runtime/__init__.py` | 030 |
| E4 `topology/__init__.py` | 031 |
| E5 `producer/__init__.py` | 015 |
| P1 `predicate/` | 048, 122, 125 (not written) |
| P2 `view/` | 045–047, 123, 124, 127 (not written) |
| P3 `trigger/` | 052, 053, 121–123, 128 (not written) |
| P4 `termination/` | none: it stays a package (Settled 2) |
| P5 `producer/` | 013, 015; 049–051, 115, 116, 124, 126 (not written) |
| P6 `topology/` | none: it stays a package (Settled 2); 010 and 031 complete it |
| N1 `producer/failure.py` | 013; 115 (not written) |
| N2 `_support/errors.py` | 001; 118 (not written) |
| N3 `_support/kinds.py` | 002; 118 (not written) |
| N4 `_support/limits.py` | 003; 119 (not written) |
| N5 `_support/names.py` | 004; 119 (not written) |
| N6 `_support/encoding.py` | 005; 120 (not written) |
| N7 `_support/contracts.py` | 007, 008, 009; 120 (not written) |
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
| D33 the three bare `__init__.py` | 046, 048, 051 (not written; the fold writes the description, Settled 5) |
| T1 `test_typed_topology.py` | 092, 121 (not written) |
| T2 `test_errors_name_the_value.py:95` | none: the three paths it names do not move |
| T3 two tests that import a package's submodule by name | 080, 084 (not written) |
| T4 `pyproject.toml` contracts | 014; 045, 050, 115–117, 129 (not written) |
| T5 three documents | 130, 131 (not written) |
| NOTE comments 1–14, 19 | none removes or rewrites one; 013 carries NOTE 14 with `on_failure`; 046, 048, 049, 051 will carry 9, 10, 13, 14 |
| importers inside the chunk | 016–029; 109–114 (not written) |
| importers outside the chunk (109) | 054–108 (not written) |
| the 6 chunk-1 paths substrate-ui imports | none changes: `substrate`, `substrate.event`, `substrate.runtime.lifecycle_events`, `substrate.termination.recipes`, `substrate.topology.definition`, `substrate.trigger` |

## Settled

Each choice was settled on the three grounds of `../sdd-kit-3/AGENTS.md` "Resolve-and-record": the project (the Architect's directions and comments, the plan, the code), SDD practice, and engineering practice with a named source. None is left as a question. `process/BLACKBOARD.md` was not written; these entries are the record.

1. **The NOTE comments and the checks.** Decision: no command is narrowed and no per-file setting is added; every card runs `ruff check .` and `python scripts/strip_comments.py --check` over the whole tree. Grounds: project — at `2f3fb7fc` both exit 0 with all 15 NOTE comments in place, because `scripts/strip_comments.py:126-134` (`note_lines`) keeps any comment block that opens `# NOTE:`, and NOTE 2 sits inside a module docstring, which the script keeps whole; SDD — a command's exit code is the contract (`AGENTS.md`, dual contract; checklist C11); practice — a check is scoped by its own rule, not by excluding files. A NOTE that a card moves keeps its first line `# NOTE:` and its lines together. Revisit if a NOTE is ever written in another form.
2. **`termination/` and `topology/` stay packages through pass 1.** Decision: neither becomes a root module in this pass; their `__init__.py` files state their parts (039, 031, 041) and `topology/` gains `exceptions.py` (010). Grounds: project — substrate-ui imports `substrate.termination.recipes` (5 files) and `substrate.topology.definition` (1 file), the plan says "Every path substrate-ui imports keeps working" until pass 5 moves substrate-ui and pass 6 removes the old path, and a module `termination.py` cannot hold a submodule `recipes`; the plan also keeps a package "where a folder holds several modules"; SDD — hard rule 6, a chain that keeps the code working after every card; practice — the Python import system resolves `a.b` only when `a` is a package (Python reference, "The import system", section 5.2). Revisit in pass 6, after substrate-ui imports `substrate.termination` and `substrate.topology`.
3. **Where each piece of `_support/` goes.** Decision: a piece that describes one part moves into that part's module; a piece several parts use becomes a root module named for what it holds. `kinds.py` → `event.py` (the values of `Event.kind`); the shapes of `contracts.py` → beside Producer, View and the Trigger's context; `errors.py` → `exceptions.py`; `limits.py`, `names.py`, `encoding.py` → root modules of the same name. Grounds: project — the plan, "Each piece moves to the part it serves", and plan pass 2, "The lifecycle kinds move beside Event"; `limits`, `names` and `encoding` are each imported by three or more parts (inventory, "Importers"), so no one part can hold them without the others importing that part; SDD — hard rule 7, one home per name; practice — Fowler, *Move Function* ("move it to the context it references most") and *Move Field*; Martin's acyclic dependencies principle for the shared leaves. Revisit in pass 2 or 3 if the Bus or the record takes sole use of a limit.
4. **One exceptions module per package.** Decision: `src/substrate/exceptions.py` for the root package, `topology/exceptions.py`, `runtime/exceptions.py`. The record-only classes stay in the root module until chunk 2 reads `record/`. The embedded-run exceptions go to the root module because their code becomes a root module (Settled 10). `_EventCapExceeded` stays in `runtime/producer_supervisor.py`. Grounds: project — the plan's row "One exceptions module per package"; SDD — hard rule 6 (chunk 2's files are not this chunk's to cut); practice — requests `exceptions.py`, httpx `_exceptions.py` (the plan's own sources), and PEP 8 on a leading underscore as "weak internal use": a private exception raised and caught inside one function is not part of a package's exception surface. Revisit when chunk 2 gives `record/` its exceptions module.
5. **Who writes a file's description.** Decision: a card that creates or refills a file writes its one-sentence docstring; a docstring-only card exists for each file no such card touches. Grounds: project — the working agreement, "A file may open with one description of what it is", and the plan's gate, "Every module docstring opens with one plain sentence"; SDD — one concept per card, and a new file's description is part of creating it; practice — PEP 257, a one-line summary. Revisit never.
6. **How an old place re-exports.** Decision: a whole-module re-export lists its names in `__all__`; a single re-exported name uses `from x import Y as Y`. Grounds: project — `mypy --strict` is a gate and `src/substrate/trigger/__init__.py:11-19` already uses the second form; SDD — command exit codes; practice — PEP 484, "Stub Files" (the `import X as X` and `__all__` export rules), which mypy's `--no-implicit-reexport` applies. Revisit never.
7. **`runtime/__init__.py` resolves its names on first use.** Decision: the ten names are imported under `TYPE_CHECKING`, listed in `__all__`, and resolved by a module `__getattr__` (030). Grounds: project — `bus.py:55-57` imports three `runtime` submodules while `runtime/execution.py:44` imports `bus`, so an eager `from .execution import Runtime` fails when `bus` is imported first; the trigger package already uses the construction; the plan's gate asks for "an `import` and an `__all__`"; SDD — behavior unchanged; practice — PEP 562, module `__getattr__`. Revisit in pass 3, when the Bus stops reaching into the Runtime.
8. **`py.typed` holds `partial`.** Decision: the file carries the one line `partial` (032), not a build step. Grounds: project — the plan offers both and names `partial` first; a generated file would be absent from the source tree an editable install reads; SDD — the simplest change that meets the gate; practice — PEP 561 defines `partial\n` as the marker's one content, and mypy reads it only in stub packages (`mypy/modulefinder.py:474-485`). Revisit if a type checker is found that treats an inline package marked `partial` differently.
9. **What a new description says, and what happens to the old text.** Decision: one sentence saying what the file does when pass 1 ends, in the nine parts' words; nothing about how the code came to be; where the Architect's comment rejects what the file does, the card's notes say so and name the pass that changes it. The old paragraphs go, the "OPERATOR NOTE" paragraph of `producer/embedded.py` among them: it is docstring text, not one of the 32 comments. Grounds: project — direction 1 ("the comments are the requirements"), direction 10 ("organize everything", the modules a later pass removes included), the working agreement ("The reason for a change goes in its commit message"); SDD — a description that names a wished-for state is the lossy step the kit exists to remove; practice — PEP 257. Revisit if the Architect wants the operator paragraph kept in `docs/`.
10. **The embedded-run module becomes `src/substrate/embedded.py`.** Decision: when `producer/` is collapsed, `embedded.py` moves to the package root (049) and is not folded into `producer.py`. Grounds: project — it imports `runtime.execution` (line 63), which imports `bus`, `trigger` and `topology`, all of which import the Producer module; the plan's "its module moves up a level"; SDD — code works after every card; practice — a module-level import cycle fails at import time (Python reference, 5.4.2). Revisit in pass 3, which replaces the inner and outer machinery.
11. **`trigger.py` beside `predicate.py`.** Decision: `predicate` imports `Ctx` from `trigger` at module level, as today; `trigger` imports `Predicate` only under `TYPE_CHECKING` and serves `substrate.trigger.Predicate` through its module `__getattr__`, as today. Grounds: project — `tests/kernel/test_typed_topology.py:93` evaluates `Predicate.__value__` and requires `Ctx`, so `predicate` needs `Ctx` at run time; `trigger/definition.py` uses `Predicate` only in an annotation; SDD — behavior unchanged; practice — PEP 563 and PEP 562. Revisit in pass 3, which makes the Predicate a rule object.
12. **No substrate-ui file changes in pass 1.** Decision: the six chunk-1 paths substrate-ui imports stay as they are; no card names a substrate-ui file. Grounds: project — the plan, pass 5 moves substrate-ui; direction 8, "substrate first, substrate-ui last"; SDD — n/a; practice — parallel change (Fowler), callers move after the new form exists. Revisit in pass 5.
13. **An old place that substrate-ui does not import is removed inside pass 1.** Decision: the `_support` modules, `producer/failure.py` and the part packages' inner modules go once nothing imports them (115–129). Grounds: project — direction 11, "whole passes, never half-done", and the checklist's `remove` kind; SDD — hard rule 6; practice — Fowler, *Remove Dead Code*. Revisit never.
14. **The pass-1 gate checks are not in this chunk.** Decision: the hook and CI checks for a zero-byte file and for an `__init__.py` without an import and an `__all__` are cut by chunk 2 or at the close of the pass. Grounds: project — the checks fail until chunk 2's 18 `__init__.py` files conform, and the checklist forbids a card whose command does not exit 0; SDD — C11; practice — a gate lands with the last change it guards. Revisit when chunk 2's deck is written.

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

## What the next card-writing session reads first

`INVENTORY-chunk-1.md`; this deck; cards 001–044; then, for each card it writes, both files the card names, in full. Cards 045–053, 109–120 and 122–129 can be written from the chunk's 47 files and `pyproject.toml` as cards 001–044 leave them; cards 054–108, 121, 130 and 131 need the outside files read first.
