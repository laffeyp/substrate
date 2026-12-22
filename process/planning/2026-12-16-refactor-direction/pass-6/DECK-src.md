# Deck: src, cards 001–040

The group is the 30 files `CHUNKS.md` lists under "src", all in substrate. Inventory commit: `28293b028699a7db3a0574d8cacfc354aff6256b` (substrate `pass6`). Cards 025–040 are unused in this block.

## Concerns (plan pass 6, FORM pass 6)

- Delete the 14 old-form modules listed in `FORM-substrate.md` / `CHUNKS.md`.
- Remove deprecated names from the 16 modules that stay (`Fragment`, `Topology.as_fragment`, `Topology.external`, `Topology.baseline`, `RunStarted.baseline`, `ExternalEvent`, `append_at_rest`, `Runtime.inject_event`, `Runtime.resume(..., resume_event=)`, `Embedded`, `EmbeddedInput`, `embedded_substrate`, `TopologyBuilder`, nine `*Error` aliases without `Error`, imports of deleted modules).
- Keep `topology/runtime.py`, `topology/at_rest.py`, `producer/topology_producer.py`, `Predicate` class, `Runtime.run` on a held `Runtime`, `Topology.run`.

## Inventory searches (A2)

Run from repository root `worktrees/pass6/substrate` at commit above.

| Command | Purpose |
| --- | --- |
| `git grep -n Fragment -- src/substrate` | `Fragment` / faces |
| `git grep -n as_fragment -- src/substrate` | `Topology.as_fragment` |
| `git grep -n TopologyBuilder -- src/substrate` | builder |
| `git grep -n ExternalEvent -- src/substrate` | external-event path |
| `git grep -n append_at_rest -- src/substrate` | at-rest external path |
| `git grep -n inject_event -- src/substrate` | live inject |
| `git grep -n resume_event -- src/substrate` | resume external path |
| `git grep -n embedded_substrate -- src/substrate` | embedded machinery |
| `git grep -n 'baseline' -- src/substrate/event/lifecycle.py src/substrate/topology` | baseline fields |
| `git grep -nE 'ProducerNotFound|SequenceOutOfRange|UnsupportedFrameVersion|EmbeddedRunFailed|InnerRootRequired' -- src/substrate src/substrate_language_models src/substrate_tools` | N818 aliases |
| `git grep -nE 'ToolCancelled|IntrospectionUnavailable|ContextLengthUnknown|ProviderRateLimited' -- src/substrate_language_models src/substrate_tools` | adapter aliases |
| `git ls-files src/substrate/runtime src/substrate/*/definition.py src/substrate/producer/embedded.py src/substrate/producer/failure.py src/substrate/topology/builder.py` | modules to delete |

## Instances → card (A3, coverage)

| Instance | Card |
| --- | --- |
| `exceptions.py` aliases `ProducerNotFound`, `SequenceOutOfRange` | 001 |
| `record/exceptions.py` alias `UnsupportedFrameVersion` | 002 |
| `producer/exceptions.py` aliases; `producer/__init__.py` re-exports | 003 |
| `substrate_language_models/exceptions.py` aliases | 004 |
| `substrate_language_models/__init__.py` alias exports | 005 |
| `model_capabilities.py` unused alias imports | 006 |
| `rate_limit.py` alias import/`__all__` | 006 |
| `substrate_tools/exceptions.py`, `substrate_tools/__init__.py` `ToolCancelled` | 007 |
| `RunStarted.baseline` in `event/lifecycle.py` | 008 |
| `Fragment`, `external`, `baseline`, `as_fragment` in `topology/topology.py` | 009 |
| `inject_event`, `resume(..., resume_event=)`, `ExternalEvent` in `topology/runtime.py` | 010 |
| `substrate/__init__.py` deprecated imports and `__all__` | 011 |
| `topology/__init__.py` `Fragment`, `TopologyBuilder` | 012 |
| `record/__init__.py` `UnsupportedFrameVersion` | 013 |
| module `predicate/definition.py` | 014 |
| module `trigger/definition.py` | 015 |
| module `view/definition.py` | 016 |
| module `topology/definition.py` | 017 |
| modules `producer/definition.py`, `producer/failure.py` | 018 |
| modules `runtime/exceptions.py`, `runtime/run_result.py` | 019 |
| module `producer/embedded.py` | 020 |
| modules `runtime/execution.py`, `runtime/lifecycle_events.py` | 021 |
| module `runtime/external_event.py` | 022 |
| module `runtime/__init__.py`; `runtime/` leaves tree | 023 |
| module `topology/builder.py` | 024 |
| `pyproject.toml` import-linter tokens for those modules | 266 |

## Cross-package (A6)

Cards here change these files outside the 30-file list; builders commit them in the same commit as the card that names them.

| File | Cards |
| --- | --- |
| `process/planning/2026-12-16-refactor-direction/FORM-substrate.md` | 014–024 (tree lines per removed module); 023 removes entire `runtime/` block |
| `pyproject.toml` | 266 (`import-linter` layers and `source_modules` drop `substrate.runtime`, `*.definition`, `topology.builder`, `producer.embedded`) |

**Build order.** `pass-6/BUILD-ORDER.md` line F. Card 266 is the only edit of `pyproject.toml` import-linter strings; card 191 asserts after 266 (no second edit). Card 023 deletes `runtime/__init__.py` and the FORM tree block only.

**Tests outside this deck.** `tests/runtime/test_append_at_rest.py`, `test_external_event.py`, `test_inject_event.py`, `test_resume.py`, and other CHUNKS tests-runtime/tests-other files retarget in decks 041–130.

## Card table

| # | slug | kind | files (code) | prereq |
| --- | --- | --- | --- | --- |
| 011 | substrate-init-without-deprecated-forms | finish | `__init__.py` | — |
| 012 | topology-package-face-contract | finish | `topology/__init__.py` | 011 |
| 013 | record-package-face-contract | finish | `record/__init__.py` | 011 |
| 005 | language-models-face-without-aliases | finish | `substrate_language_models/__init__.py` | — |
| 006 | language-models-modules-without-aliases | finish | `model_capabilities.py`, `rate_limit.py` | — |
| 007 | tools-face-without-tool-cancelled-alias | finish | `substrate_tools/exceptions.py`, `substrate_tools/__init__.py` | — |
| 001 | drop-core-error-aliases | finish | `exceptions.py` | 011 |
| 003 | drop-producer-error-aliases | finish | `producer/exceptions.py`, `producer/__init__.py` | 011 |
| 002 | drop-record-frame-version-alias | finish | `record/exceptions.py` | 013 |
| 004 | drop-language-model-error-aliases | finish | `substrate_language_models/exceptions.py` | 005, 006 |
| 008 | run-started-without-baseline | fold | `event/lifecycle.py`, `topology/runtime.py` | — |
| 266 | import-contracts-drop-deleted-modules | finish | `pyproject.toml` | — |
| 014 | remove-predicate-definition-path | remove | `predicate/definition.py` | 011, 266 |
| 015 | remove-trigger-definition-path | remove | `trigger/definition.py` | 011, 266 |
| 016 | remove-view-definition-path | remove | `view/definition.py` | 011, 266 |
| 018 | remove-producer-old-paths | remove | `producer/definition.py`, `producer/failure.py` | 011, 266 |
| 017 | remove-topology-definition-path | remove | `topology/definition.py` | 011, 266 |
| 009 | topology-without-fragment-external-baseline | finish | `topology/topology.py` | 011, 012, 017 |
| 010 | runtime-without-external-event-path | finish | `topology/runtime.py` | 008, 009, 262 |
| 020 | remove-producer-embedded-module | remove | `producer/embedded.py` | 011, 266, 261 |
| 021 | remove-runtime-reexport-pair-b | remove | `runtime/execution.py`, `runtime/lifecycle_events.py` | 020 |
| 022 | remove-runtime-external-event-module | remove | `runtime/external_event.py`, `runtime/__init__.py` | 010, 021, 266 |
| 019 | remove-runtime-reexport-pair-a | remove | `runtime/exceptions.py`, `runtime/run_result.py` | 010, 011, 020, 022 |
| 023 | remove-runtime-package-and-contracts | remove | `runtime/__init__.py` + FORM | 019, 021, 022 |
| 024 | remove-topology-builder-module | remove | `topology/builder.py` | 011, 012, 023 |

## Gaps recorded

None. Module homes and names come from `FORM-substrate.md`, `PLAN` pass 6, and `T0.md`. `Runtime.run` on a constructed `Runtime` stays per `T0.md`.

## Probe (K3)

None.