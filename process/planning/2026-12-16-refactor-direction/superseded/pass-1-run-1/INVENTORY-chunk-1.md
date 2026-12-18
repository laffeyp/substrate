# INVENTORY: pass 1, chunk 1 — the parts and the core

*2026-12-16. Checklist items K4 and A1–A5. Taken at substrate `2f3fb7fc` and substrate-ui `ca6087b5`. Every command below ran from the substrate repository root unless it says otherwise. Typed by the card-writing supervisor; no program wrote any part of it.*

## A1 — The concerns, in the plan's words

From `PLAN-2026-12-16-refactor-direction-r3.md`, "Pass 1 — Organization to Python standards (substrate)":

1. **No empty files.** "The rule is that no file in either codebase is empty. An `__init__.py` that holds only a license header or a docstring holds nothing, so it counts as empty. A folder is a package only if its `__init__.py` imports the package's public parts and lists them in `__all__`. A folder with nothing to state is not a package; its module moves up a level."
2. **The parts.** "six are packages with one or two modules each. `predicate/` holds `definition.py`; `view/` holds `definition.py` and `standard.py`; `trigger/` holds `context.py` and `definition.py`; `termination/` holds `policy.py` and `recipes.py`; `producer/` holds `definition.py`, `embedded.py` and `failure.py`; `topology/` holds `builder.py`, `definition.py`, `join.py` and `registration.py`." The layout produced: "one per part at the package root: `producer.py`, `event.py`, `bus.py`, `view.py`, `predicate.py`, `trigger.py`, `route.py`, `termination.py`, `topology.py`, plus `record/` for the run record." "Packages: kept only where a folder holds several modules, and each states its parts in `__init__.py`."
3. **Other zero-byte files.** "`src/substrate/py.typed` ... `py.typed` carries the text PEP 561 allows (`partial`), or is generated at build time."
4. **Names that say what the thing is.** "`producer/failure.py` | `on_failure`, a Producer-body wrapper ... | Named for what it does, beside Producer." "`_support/` | errors, encoding, kinds, limits, names, contracts: 25 classes | Each piece moves to the part it serves." "exceptions | split across `_support/errors.py` (16 classes), `topology/registration.py`, `runtime/external_event.py`, `producer/embedded.py` ... | One exceptions module per package."
5. **Docstrings.** "54 module docstrings in `src/substrate` cite stages, sprints, rounds, section marks, decisions or amendments ... Each file opens with one plain sentence saying what it does."
6. **Tests that name the current layout.** "`tests/kernel/test_typed_topology.py` asserts the paths `trigger/context.py` and `trigger/definition.py` ... Each changes in the card that changes what it names."
7. **The NOTE comments.** "They stay in their files. When a card moves or folds a file, its NOTE comment goes with the code it concerns. A NOTE comment is removed by the card that carries it out."
8. **Every path substrate-ui imports keeps working.** "When a substrate module moves, its old path stays as a re-export until pass 5 moves substrate-ui to the new path; pass 6 removes the re-export."

## A2 — The searches

| # | Finds | Command |
| --- | --- | --- |
| S1 | zero-byte files in the chunk | `find src/substrate -maxdepth 1 -size 0; find src/substrate/_support src/substrate/predicate src/substrate/producer src/substrate/runtime src/substrate/termination src/substrate/topology src/substrate/trigger src/substrate/view -size 0` |
| S2 | `__init__.py` files without an import or without `__all__` | `for f in src/substrate/__init__.py src/substrate/{_support,predicate,producer,runtime,termination,topology,trigger,view}/__init__.py; do grep -qE '^(from\|import) ' "$f" && grep -q '__all__' "$f" \|\| echo "$f"; done` |
| S3 | modules per folder | `wc -l src/substrate/{_support,predicate,producer,runtime,termination,topology,trigger,view}/*.py` |
| S4 | exception classes | `git grep -nE '^class [A-Za-z_]+\((.*Error.*\|Exception\|ValueError\|RuntimeError)\)' -- src/substrate/__init__.py src/substrate/bus.py src/substrate/event.py src/substrate/route.py src/substrate/_support src/substrate/predicate src/substrate/producer src/substrate/runtime src/substrate/termination src/substrate/topology src/substrate/trigger src/substrate/view` |
| S5 | docstrings that cite history | `git grep -nE '(stage [0-9]\|sprint [0-9]\|§\|round [0-9]\|decision #\|amendment\|r[0-9]+:)' --` the same paths as S4 |
| S6 | NOTE comments | `git grep -n 'NOTE:' --` the same paths as S4 |
| S7 | the module paths substrate-ui imports | in `../substrate-ui`: `git grep -hoE '^\s*(from\|import) substrate(\.[A-Za-z_0-9.]+)?' -- '*.py' ':(exclude)_deprecated' ':(exclude)runs' ':(exclude)process' \| sed -E 's/^[[:space:]]*(from\|import) //' \| sort \| uniq -c` |
| S8 | files outside the chunk that import a path the chunk moves | `git grep -lE "substrate\._support\.\|\.\._support\.\|substrate\.(predicate\.definition\|producer\.(definition\|embedded\|failure)\|view\.(definition\|standard)\|trigger\.(context\|definition))\|\.(predicate\.definition\|producer\.(definition\|embedded\|failure)\|view\.(definition\|standard)\|trigger\.(context\|definition)) import\|registration import .*RegistrationError\|external_event import .*RecordNotAtRestError\|substrate\.producer import definition" -- '*.py' ':(exclude)process' ':(exclude)docs'`, less the 47 chunk files |
| S9 | importers of one `_support` module | `git grep -lE "_support\.<name>( \|$)\|_support import .*<name>" -- '*.py' ':(exclude)process' ':(exclude)docs'` for `<name>` in errors, kinds, limits, names, encoding, contracts |
| S10 | the exact import lines from `_support.encoding`, `.names`, `.contracts` | `git grep -hE "_support\.(encoding\|names\|contracts) import" -- '*.py' ':(exclude)process' ':(exclude)docs' \| sort \| uniq -c` |
| S11 | chunk modules named as strings or file paths | `git grep -nE '"(src/substrate/)?(_support\|runtime\|topology\|producer\|trigger\|view\|predicate\|termination)/[a-z_]+\.py"\|"(bus\|event\|route)\.py"\|"substrate\.(_support\|runtime\|topology\|producer\|trigger\|view\|predicate\|termination\|bus\|event\|route)[a-z_.]*"' -- tests scripts research src` |
| S12 | code that reads a module's identity | `git grep -nE '__module__\|getsource\|getsourcefile\|inspect\.getfile\|__value__' -- src tests scripts research` |
| S13 | non-Python files that name the chunk's paths | `git grep -lE '_support\|predicate\.definition\|producer\.(definition\|embedded\|failure)\|view\.(definition\|standard)\|trigger\.(context\|definition)\|topology\.(join\|builder\|registration)\|termination\.policy\|py\.typed' -- ':(exclude)process' ':(exclude)*.py'` |
| S14 | importers of a package facade | `git grep -nE "^(from\|import) substrate\.(topology\|producer\|runtime\|termination\|view\|predicate)( import\|$)" -- '*.py' ':(exclude)process'` |

The state of the gates at `2f3fb7fc`, each run with `uv run --locked --extra dev --python 3.12` and each exiting 0: `ruff check .`; `ruff format --check .` (473 files); `mypy` (164 source files); `lint-imports` (8 contracts kept); `python scripts/strip_comments.py --check`; `python -m pytest tests/kernel tests/library tests/topology tests/record tests/test_public_api.py -q` (434 passed); `python -m pytest tests/command_line tests/conformance/test_conformance.py -q` (47 passed); `substrate conformance --no-perf` (15 passed, 0 failed, 1 deferred, 1 skipped); `python scripts/diff_regenerated_records.py` (12 of 12 records match).

## A3 — Every instance found

### Concern 1 and 3 — empty files, and what an `__init__.py` states

| Id | Path | What is there |
| --- | --- | --- |
| E1 | `src/substrate/py.typed` | 0 bytes (S1) |
| E2 | `src/substrate/_support/__init__.py` | two licence lines; no import, no `__all__` (S2) |
| E3 | `src/substrate/runtime/__init__.py` | lines 3–4 a docstring, lines 6–7 NOTE 19; no import, no `__all__` (S2) |
| E4 | `src/substrate/topology/__init__.py:4-7` | imports and lists `TopologyBuilder`, `Fragment`, `Initial`, `Topology`; the package's other public names (`Join`, `Registration`, `RegistrationError`, `Budget`, `Cap`, imported by `src/substrate/__init__.py:25,80`) are absent |
| E5 | `src/substrate/producer/__init__.py:4-6` | lists `Producer`, `Body`, `ContextBody`; `on_failure` (`src/substrate/__init__.py:23`) is absent |

S2 printed E2 and E3 only. `src/substrate/__init__.py`, `predicate/__init__.py`, `termination/__init__.py`, `trigger/__init__.py` and `view/__init__.py` hold imports and an `__all__` that match their packages' public names. E4 and E5 were found by reading (A4).

### Concern 2 — the parts as packages

| Id | Folder | Modules (S3) |
| --- | --- | --- |
| P1 | `src/substrate/predicate/` | `definition.py` (40 lines) |
| P2 | `src/substrate/view/` | `definition.py` (25), `standard.py` (121) |
| P3 | `src/substrate/trigger/` | `context.py` (48), `definition.py` (136); `__init__.py` is a lazy facade (PEP 562 `__getattr__`, lines 37–53) |
| P4 | `src/substrate/termination/` | `policy.py` (71), `recipes.py` (87) |
| P5 | `src/substrate/producer/` | `definition.py` (49), `embedded.py` (260), `failure.py` (42) |
| P6 | `src/substrate/topology/` | `builder.py` (71), `definition.py` (268), `join.py` (66), `registration.py` (97) |

### Concern 4 — names

| Id | Path | What is there |
| --- | --- | --- |
| N1 | `src/substrate/producer/failure.py:28` | `on_failure`, in a module named `failure` |
| N2 | `src/substrate/_support/errors.py:15-105` | `describe_error` and 15 exception classes |
| N3 | `src/substrate/_support/kinds.py:24-96` | `VOCAB_VERSION`, `RESERVED_PREFIX`, the twelve kind constants, `LIFECYCLE_SCHEMA_VERSION`, `LIFECYCLE_KINDS`, `FAILURE_KINDS`, `is_reserved`, and four enums (`InvalidReason`, `RunStatus`, `RunFailureReason`, `RunPhase`): 22 names |
| N4 | `src/substrate/_support/limits.py:11-25` | 13 constants |
| N5 | `src/substrate/_support/names.py:6-25` | seven id `NewType`s, `kebab`, `_wire_kind`, `always` |
| N6 | `src/substrate/_support/encoding.py:35-160` | `NonCanonicalValueError`, `SafeCanonical`, `to_canonical_builtins`, `canonical_bytes`, `sha256_hex`, `content_hash`, `safe_raw`, `try_canonical`, and the private `_check`, `_stringify_non_canonical` |
| N7 | `src/substrate/_support/contracts.py:21-50` | `ProducerShape`, `ProducerFactory`, `EmbeddedShape` (Producer), `ViewShape` (View), `TriggerContext` (Trigger) |
| X1 | `src/substrate/_support/encoding.py:35` | `class NonCanonicalValueError(ValueError)` outside an exceptions module (S4) |
| X2 | `src/substrate/topology/registration.py:33` | `class RegistrationError(SubstrateError)` (S4) |
| X3 | `src/substrate/runtime/external_event.py:73` | `class RecordNotAtRestError(RuntimeError)` (S4) |
| X4 | `src/substrate/producer/embedded.py:69` | `class EmbeddedRunFailed(SubstrateError)` (S4) |
| X5 | `src/substrate/producer/embedded.py:236` | `class InnerRootRequired(ValueError)` (S4) |
| X6 | `src/substrate/runtime/producer_supervisor.py:46` | `class _EventCapExceeded(Exception)`, private, raised and caught inside `_producer_task` (S4) |

The plan's "25 classes" in `_support/` is 15 (errors) + 2 (encoding) + 4 (kinds) + 4 (contracts).

### Concern 5 — docstrings

A file is an instance when its module docstring cites a stage, sprint, section mark, round, decision or amendment (S5), runs past one description, or is absent.

| Id | Path | Lines | What is there |
| --- | --- | --- | --- |
| D1 | `src/substrate/__init__.py` | 3–14 | three paragraphs; names "kernel spec (v15), product spec (DRAFT 7), technical spec (DRAFT 5)" |
| D2 | `src/substrate/_support/__init__.py` | — | none |
| D3 | `src/substrate/_support/contracts.py` | 3–10 | cites "design spec §9.6", "technical spec §16" |
| D4 | `src/substrate/_support/encoding.py` | 3–20 | cites "technical spec §4", §4.1, §4.2, §3.3 |
| D5 | `src/substrate/_support/errors.py` | 3–8 | cites "design spec §6.3" |
| D6 | `src/substrate/_support/kinds.py` | 3–17 | names versions v0.5–v0.8, "building blocks B9", `kernel/lifecycle.py` |
| D7 | `src/substrate/_support/limits.py` | 3–7 | cites "technical spec §19" |
| D8 | `src/substrate/_support/names.py` | — | none |
| D9 | `src/substrate/bus.py` | 3–28 | five paragraphs; cites "technical §6.1, §6.2, §8", "Decision #25" |
| D10 | `src/substrate/event.py` | 3–10 | cites "technical spec §3.4", "§16", "F-PROD-3" |
| D11 | `src/substrate/predicate/definition.py` | 3–8 | cites "r4:923" |
| D12 | `src/substrate/producer/definition.py` | 3–4 | cites "r4:907", "stage 12" |
| D13 | `src/substrate/producer/embedded.py` | 3–42 | 40 lines; cites "technical §20", "F-COMP-1..3", "conformance check 7" |
| D14 | `src/substrate/producer/failure.py` | 3–15 | cites "stage 9" |
| D15 | `src/substrate/route.py` | 3–4 | cites "r4:911"; "Split out of declaration.py" |
| D16 | `src/substrate/runtime/execution.py` | 3–23 | three paragraphs; cites "technical §6, §7", "§6.1" |
| D17 | `src/substrate/runtime/lifecycle_events.py` | 3–40 | 38 lines; cites "Stage 3", "SEQUENCE-2026-11-09", "stage 4", "stage 10" |
| D18 | `src/substrate/runtime/payload_resolution.py` | 3–10 | two paragraphs; cites "technical §3.7, §8.1" |
| D19 | `src/substrate/runtime/producer_supervisor.py` | 3–20 | cites "refactor stage 4" |
| D20 | `src/substrate/runtime/run_terminator.py` | 3–14 | cites "technical §6.1, §6.3" |
| D21 | `src/substrate/runtime/subscription_index.py` | 3 | cites "technical §6.5" |
| D22 | `src/substrate/runtime/trigger_firing.py` | 3 | cites "technical §6.2, §10" |
| D23 | `src/substrate/termination/__init__.py` | — | none |
| D24 | `src/substrate/termination/policy.py` | 3–10 | cites "kernel §8; F-TERM-1, F-LIFE-2" |
| D25 | `src/substrate/termination/recipes.py` | 3–8 | cites "kernel §8; F-TERM-1, F-LIFE-2" |
| D26 | `src/substrate/topology/__init__.py` | — | none |
| D27 | `src/substrate/topology/definition.py` | 3–7 | a comment banner in place of a docstring; cites "r4:912-917" |
| D28 | `src/substrate/topology/join.py` | 3–17 | cites "refactor stage 9" |
| D29 | `src/substrate/topology/registration.py` | 3–16 | cites "design §4.1"; holds NOTE 2 at lines 10–14 |
| D30 | `src/substrate/trigger/definition.py` | 3–9 | cites "kernel §6; technical §10" |
| D31 | `src/substrate/view/definition.py` | 3 | cites "r4:908"; "Split out of declaration.py" |
| D32 | `src/substrate/view/standard.py` | 3–8 | cites "F-VIEW-2", "N-DET-1" |
| D33 | `src/substrate/predicate/__init__.py`, `producer/__init__.py`, `view/__init__.py` | — | none |

Read and found to open with one plain sentence, with no citation: `__main__.py:3-4`, `runtime/__init__.py:3-4`, `runtime/external_event.py:3`, `runtime/producer_input.py:3`, `runtime/run_finalisation.py:3-4`, `runtime/run_manifest.py:3`, `runtime/run_result.py:3`, `runtime/run_start.py:3-4`, `topology/builder.py:3`, `trigger/__init__.py:3`, `trigger/context.py:3`.

### Concern 6 — tests and other files that name the layout

| Id | Path | What is there |
| --- | --- | --- |
| T1 | `tests/kernel/test_typed_topology.py:52-55,77-80` | the strings `substrate.predicate.definition`, `substrate.trigger.context`, `substrate.trigger.definition`, `substrate.trigger` (S11) |
| T2 | `tests/kernel/test_errors_name_the_value.py:95` | the paths `runtime/execution.py`, `bus.py`, `topology/definition.py` (S11); none of the three moves in this pass |
| T3 | `tests/kernel/test_declaration_state_shared.py:22-23`, `tests/kernel/test_lifecycle_structs.py:19` | `from substrate.producer import definition as _prod`, `from substrate.topology import definition as _topo`, `from substrate.runtime import lifecycle_events` (S14) |
| T4 | `pyproject.toml:196,203-227,229-235,252,259` | the import-linter contracts name `substrate._support`, `substrate.trigger.context`, `substrate.predicate.definition`, `substrate.producer.definition`, `substrate.producer.embedded`, `substrate.producer.failure`, `substrate.trigger.definition`, `substrate.view.definition`, `substrate.view.standard` (S13); import-linter raises on a named module that does not exist (`importlinter/contracts/layers.py:244`, `forbidden.py:183`) |
| T5 | `docs/api.md`, `docs/architecture/public-api-migration.md`, `docs/architecture/topology-and-runtime.md` | name `_support`, `producer.failure` or `trigger/context` (S13); not yet read |

S12 printed two lines. `tests/kernel/test_vocabulary_parity.py:44` compares `__module__` against `substrate.runtime.lifecycle_events`, a module this pass does not move. `tests/kernel/test_typed_topology.py:93` evaluates `Predicate.__value__` and requires its argument to be `substrate.trigger.context.Ctx`.

T1 in full, read at lines 36–100: `test_trigger_import_orders_and_exports` runs eight times. It imports one of the four modules first, four times under a bare `substrate` package whose `__init__.py` has not run, then asserts the files `substrate/trigger/context.py` and `substrate/trigger/definition.py`, asserts that `substrate.trigger.__all__` is exactly eleven names (`Trigger`, `Ctx`, `Predicate`, `Once`, `PerEvent`, `PerKey`, `WhileTrue`, `Logical`, `WallClock`, `Cooldown`, `FiringPolicy`), and that each is the object its defining module holds. Any card that changes what `trigger/context.py`, `trigger/definition.py` or `predicate/definition.py` import must keep each importable first and alone.

### Concern 7 — the NOTE comments in the chunk (S6)

All fifteen stay. Comment numbers are the plan's. S6 also prints `src/substrate/producer/embedded.py:15`, "OPERATOR NOTE", a line of that file's old docstring (D13) and not one of the 32 comments.

| # | Path | Lines |
| --- | --- | --- |
| 1 | `src/substrate/bus.py` | 68–73 |
| 2 | `src/substrate/topology/registration.py` | 10–14, inside the docstring |
| 3 | `src/substrate/topology/definition.py` | 72–74 |
| 4 | `src/substrate/topology/definition.py` | 53–54 |
| 5 | `src/substrate/runtime/trigger_firing.py` | 27–35 |
| 6 | `src/substrate/event.py` | 38–39 |
| 7 | `src/substrate/event.py` | 62–63 |
| 8 | `src/substrate/runtime/subscription_index.py` | 12–13 |
| 9 | `src/substrate/view/definition.py` | 14–15 |
| 10 | `src/substrate/predicate/definition.py` | 22–25 |
| 11 | `src/substrate/runtime/external_event.py` | 39–41 |
| 12 | `src/substrate/runtime/lifecycle_events.py` | 43–44 |
| 13 | `src/substrate/producer/embedded.py` | 44–47 |
| 14 | `src/substrate/producer/failure.py` | 23–25 |
| 19 | `src/substrate/runtime/__init__.py` | 6–7 |

### Concern 8 — the paths substrate-ui imports (S7)

S7 printed 47 paths. Six are chunk-1 paths: `substrate` (274 import lines), `substrate.event` (1), `substrate.runtime.lifecycle_events` (1), `substrate.termination.recipes` (5), `substrate.topology.definition` (1), `substrate.trigger` (1). No substrate-ui file is changed by this chunk.

### Importers of the paths the chunk moves

Inside the chunk (read in full, K4), by old path:

- `_support.errors`: `__init__.py:30`, `bus.py:50`, `producer/embedded.py:60`, `runtime/execution.py:37`, `runtime/producer_input.py:14`, `runtime/producer_supervisor.py:34`, `runtime/run_finalisation.py:13`, `runtime/run_start.py:16`, `runtime/trigger_firing.py:15`, `topology/definition.py:31`, `topology/registration.py:26`.
- `_support.kinds`: `__init__.py:49`, `_support/encoding.py:32`, `bus.py:38,54`, `predicate/definition.py:15`, `producer/embedded.py:59`, `runtime/execution.py:35,43`, `runtime/external_event.py:16`, `runtime/lifecycle_events.py:52`, `runtime/payload_resolution.py:21`, `runtime/producer_supervisor.py:27`, `runtime/run_finalisation.py:14`, `runtime/run_manifest.py:12`, `runtime/run_result.py:13`, `runtime/run_start.py:17`, `runtime/run_terminator.py:21`, `runtime/trigger_firing.py:13`, `topology/definition.py:29`, `view/standard.py:19`.
- `_support.limits`: `__init__.py:27`, `_support/encoding.py:31`, `runtime/execution.py:34`, `runtime/external_event.py:14`, `runtime/payload_resolution.py:19`, `runtime/producer_input.py:12`, `runtime/run_start.py:14`.
- `_support.names`: `__init__.py:78`, `route.py:14`, `producer/definition.py:13`, `topology/definition.py:30,33`, `trigger/definition.py:19`, `view/definition.py:11`, `view/standard.py:25`.
- `_support.encoding`: `bus.py:49`, `runtime/external_event.py:24`, `runtime/payload_resolution.py:20`, `runtime/producer_input.py:13`, `runtime/run_finalisation.py:12`, `trigger/definition.py:18`.
- `_support.contracts`: `bus.py:51`, `runtime/run_start.py:28`, `runtime/trigger_firing.py:17`, `topology/definition.py:13`, `topology/join.py:27`, `topology/registration.py:27`.
- `RegistrationError` from `topology.registration`: `__init__.py:80`, `runtime/execution.py:51`, `runtime/external_event.py:29`, `topology/definition.py:14-21`.
- `RecordNotAtRestError`, `EmbeddedRunFailed`, `InnerRootRequired`, `on_failure` by their modules: `__init__.py:48`, `:16-22`, `:23`.

Outside the chunk (S8), 109 files, none yet read:

- `research/tests/` (5): `assay/test_assay_control_plane.py`, `assay/test_assay_grader_error_and_qualifiers.py`, `assay/test_assay_realmodel.py`, `assay/test_run_suite_with_salvage.py`, `swebench/solver/test_swebench_localize.py`.
- `scripts/` (1): `run_tool_agent.py`.
- `src/substrate/` (39): `cli/__init__.py`, `cli/_common.py`, `cli/inspect.py`, `cli/resume.py`, `cli/run.py`, `cli/tail.py`, `conformance/performance.py`, `conformance/record_checks.py`, `conformance/run_checks.py`, `examples/adversarial_pair.py`, `examples/code_evolution.py`, `examples/conversation/engine.py`, `examples/game_of_life.py`, `examples/pair_coding.py`, `examples/recursive_decomposition.py`, `examples/spec_references/codesynth.py`, `examples/spec_references/ensemble.py`, `examples/spec_references/pipeline.py`, `examples/spec_references/walkthrough.py`, `record/blobstore.py`, `record/framing.py`, `record/inputs.py`, `record/live.py`, `record/locking.py`, `record/projections/divergence.py`, `record/projections/graph.py`, `record/projections/narration.py`, `record/projections/provenance.py`, `record/projections/summary.py`, `record/read_model.py`, `record/record_reader.py`, `record/record_writer.py`, `record/replay.py`, `testing_support/time_budget.py`, `topologies/best_of_n/__init__.py`, `topologies/code_review/__init__.py`, `topologies/coding_flow/__init__.py`, `topologies/tool_loop/tool_runner.py`, `topologies/tool_loop/topology.py`.
- `tests/agents/` (4): `models/test_command_line_responder_errors.py`, `models/test_metering.py`, `tool_loop/test_tool_output_caps.py`, `tools/test_inspect_record.py`.
- `tests/command_line/` (3): `test_command_line.py`, `test_failure_surfacing.py`, `test_main_module.py`.
- `tests/kernel/` (34): `robustness_topologies.py`, `test_append_at_rest.py`, `test_attach.py`, `test_budget.py`, `test_budget_wall_seconds.py`, `test_cancel_before_start.py`, `test_cancel_others.py`, `test_cancel_producer.py`, `test_declaration_state_shared.py`, `test_error_hierarchy.py`, `test_errors_name_the_value.py`, `test_external_event.py`, `test_failure_frames.py`, `test_inject_event.py`, `test_input_check.py`, `test_input_isolation.py`, `test_lifecycle_structs.py`, `test_liveness.py`, `test_locking.py`, `test_on_failure.py`, `test_producer_runs_from_declaration.py`, `test_producer_timeout_error.py`, `test_resume.py`, `test_robustness_failures.py`, `test_robustness_ingestion.py`, `test_robustness_storage_and_cooldown.py`, `test_routes.py`, `test_run_finalised_is_terminal.py`, `test_runtime.py`, `test_runtime_liveness.py`, `test_to_registration.py`, `test_typed_topology.py`, `test_vocabulary_parity.py`, `typed_topology_negatives.py`.
- `tests/library/` (2): `test_composition.py`, `test_joins.py`.
- `tests/record/` (19): `support.py`, `test_blob_claim_check.py`, `test_damage_inside_a_record.py`, `test_encoding.py`, `test_framing.py`, `test_graph.py`, `test_inspect.py`, `test_read_first_envelope.py`, `test_read_last_envelope.py`, `test_read_range.py`, `test_record_integrity.py`, `test_record_read_model.py`, `test_record_sources_agree.py`, `test_record_writer.py`, `test_replay.py`, `test_runs_on_a_record.py`, `test_sidecar.py`, `test_topology_manifest.py`, `test_unsupported_frame_version.py`.
- `tests/support/` (2): `pause_resume.py`, `typed_ensemble.py`.

S10 showed that no file outside the chunk imports a private name from `_support`; inside it, `topology/definition.py:30` imports `_wire_kind`.

## A4 — Instances the searches could not find

Found by reading the 47 files:

- E4, E5: an `__init__.py` that has an import and an `__all__` but leaves out public parts of its package.
- `src/substrate/topology/definition.py:3-7`: a comment banner where the module description belongs (D27). S5 matches it; that it is not a docstring was seen on reading.
- `src/substrate/topology/registration.py:10-14`: NOTE 2 sits inside the docstring, so the card that sets this file's description keeps those five lines word for word.
- `src/substrate/trigger/__init__.py:37-53`: the facade is lazy because `predicate/definition.py:16` imports `..trigger.context` while `trigger/definition.py:22` imports `..predicate.definition`. A single `trigger.py` beside a single `predicate.py` would import each other at module level.
- `src/substrate/bus.py:55-57` imports three `runtime` submodules while `runtime/execution.py:44` and `runtime/producer_supervisor.py:36` import `bus`. An `__init__.py` in `runtime/` that imports `.execution` eagerly fails when `bus` is the first of the two to be imported.
- `src/substrate/producer/embedded.py:63` imports `runtime.execution`, so its code cannot sit in a module that `trigger`, `topology` or `runtime` import.
- `pyproject.toml:195-196`: the layers contract puts `producer.embedded`, `topology.join`, `termination.recipes`, `view.standard` and `producer.failure` one layer above the definitions; a facade that imports one of them carries that edge to every core module that imports the facade (the comment at `pyproject.toml:175-183` says so).
- `src/substrate/_support/contracts.py` has no `__all__`; under `mypy --strict` a module re-exports a name only through `__all__` or `import X as X`.

## A5 — The order

Leaves first. The module-level imports of the 47 files, read from each file, give this order (a module comes before every module that imports it):

1. `_support/errors.py`, `_support/kinds.py`, `_support/limits.py`, `_support/names.py`, `event.py`, `termination/policy.py` — these import no substrate module.
2. `_support/encoding.py` (limits, kinds); `_support/contracts.py` (event); `route.py` (names); `trigger/context.py` (event); `view/definition.py` (names); `producer/definition.py` (names); `producer/failure.py` (none); `termination/recipes.py` (policy).
3. `predicate/definition.py` (kinds, trigger.context); `view/standard.py` (event, kinds, names, view.definition).
4. `trigger/definition.py` (encoding, names, context, event, predicate.definition, producer.definition).
5. `topology/registration.py` (errors, contracts, event, termination.policy, trigger).
6. `topology/definition.py`; then `topology/join.py`, `topology/builder.py`.
7. `runtime/lifecycle_events.py`, `runtime/run_result.py`, `runtime/subscription_index.py`, `runtime/payload_resolution.py`, `runtime/producer_input.py`, `runtime/run_finalisation.py`, `runtime/run_manifest.py`, `runtime/external_event.py`.
8. `runtime/run_start.py`, `runtime/trigger_firing.py`.
9. `bus.py`; then `runtime/run_terminator.py`, `runtime/producer_supervisor.py`, `runtime/execution.py`.
10. `producer/embedded.py`; then `src/substrate/__init__.py`.

The deck follows it: the new homes are made in order 1 to 6, the chunk's own files are moved onto them in the same order, and files outside the chunk follow.

## Files read

In full, at `2f3fb7fc` unless marked.

**Directions, plan, process.** `process/planning/2026-12-16-refactor-direction/DIRECTIONS-2026-12-16.md`; `PLAN-2026-12-16-refactor-direction-r3.md`; `PROCESS-2026-12-16-pass-to-sprint-cards-r3.md`; `pass-1/CHUNKS.md`; `process/WORKING_AGREEMENT.md`; `process/signals/current.json`; `process/BLACKBOARD.md` — its 102 `user` and `agent-resolved` entries and its last 60 lines, not the whole file.

**The kit, `../sdd-kit-3/`.** `AGENTS.md`, `CLAUDE.md`, `README.md`, `TECHNIQUES.md`, `ADDENDUMS.md`, `ADDENDUM_PROMPT.md`, `process-not-prompt-research.md`, `process-not-prompt-summary.md`; `foundations/01-signal-driven-development.md`, `02-sdd-practice.md`, `03-sdd-team-model.md`, `04-sdd-claude-design.md`; `grammar/README.md`, `PRINCIPLES.md`, `BOOTSTRAP.md`; `templates/SPRINT_CARD.md`, `SIGNAL_REPORT.md`, `WORKING_AGREEMENT.md`, `BLACKBOARD.md`, `KIT_DIARY.md`, `VOCABULARY.json`; `handoffs/README.md`, `TEMPLATE-handoff.md`; `lib/sdd.py`; `example/README.md`, `BLACKBOARD.md`, `KIT_DIARY.md`, `WORKING_AGREEMENT.md`, `signals/0.1.json`, `sprints/sprint-001-vocabulary-and-scaffold.md`, `sprint-002-counter-and-scanner.md`, `sprint-003-cli-and-jsonl-sink.md`, `src/wordcount/__init__.py`, `__main__.py`, `counter.py`, `report.py`, `scanner.py`, `types.py`, `tests/conftest.py`, `test_cli.py`, `test_counter.py`, `test_report.py`, `test_scanner.py`, `tests/fixtures/sample_tree/hello.txt`, `nested/world.md`, and the four text files under `example/.pytest_cache/`. Not read: the compiled `.pyc` files, `example/tests/fixtures/sample_tree/image.png` (binary), the zero-byte `example/tests/__init__.py`, and `_prior-2026-10-29/`.

**Chunk 1, all 47.** `src/substrate/__init__.py`, `__main__.py`, `py.typed`, `bus.py`, `event.py`, `route.py`; `_support/__init__.py`, `contracts.py`, `encoding.py`, `errors.py`, `kinds.py`, `limits.py`, `names.py`; `predicate/__init__.py`, `definition.py`; `producer/__init__.py`, `definition.py`, `embedded.py`, `failure.py`; `runtime/__init__.py`, `execution.py`, `external_event.py`, `lifecycle_events.py`, `payload_resolution.py`, `producer_input.py`, `producer_supervisor.py`, `run_finalisation.py`, `run_manifest.py`, `run_result.py`, `run_start.py`, `run_terminator.py`, `subscription_index.py`, `trigger_firing.py`; `termination/__init__.py`, `policy.py`, `recipes.py`; `topology/__init__.py`, `builder.py`, `definition.py`, `join.py`, `registration.py`; `trigger/__init__.py`, `context.py`, `definition.py`; `view/__init__.py`, `definition.py`, `standard.py`.

**Outside the chunk.** `pyproject.toml`; `.githooks/pre-commit`; `scripts/strip_comments.py`. Read in part, for one fact each, and named where used: `tests/kernel/test_error_hierarchy.py` lines 1–40; `tests/kernel/test_typed_topology.py` lines 36–100; `tests/test_installed_public_examples.py` lines 1–30; `scripts/diff_regenerated_records.py` lines 1–30. None of the 109 importers listed above has been read in full; no written card changes one, and each must be read in full before its card is written.

## Chunk 1b — searches and files read

*2026-12-16, at substrate `93d58d4c` (source as at `2f3fb7fc`) and substrate-ui as it stood that day. Checklist items K4 and A2 for cards 045–053, 109–120 and 122–129. Typed by the chunk 1b supervisor; no other agent was started and no program wrote any part of a card.*

### Searches (each from the substrate repository root)

| # | Finds | Command |
| --- | --- | --- |
| B1 | import lines outside the chunk that name an inner module of the four part packages, by module | `git grep -nE "(from\|import) +(substrate\|\.+)\.?<module>( \|$)" -- '*.py' ':(exclude)process' ':(exclude)docs'` for `<module>` in `view\.definition`, `view\.standard`, `predicate\.definition`, `producer\.definition`, `producer\.embedded`, `producer\.failure`, `trigger\.context`, `trigger\.definition` |
| B2 | a package's submodule imported by name | `git grep -nE "from +(substrate\|\.+)\.?(producer\|view\|trigger\|predicate) +import +(definition\|standard\|context\|embedded\|failure)" -- '*.py' ':(exclude)process'` |
| B3 | every line, import or not, that names an inner module | `git grep -nE '<a>\.<b>\|<a> import <b>' -- src tests scripts research` for each of the eight pairs |
| B4 | the names read from `producer/embedded.py` other than its public five | `git grep -nwE "ExportRule\|_default_transform\|_inner_kind\|_to_rule\|_INNER_ROOT_MESSAGE\|_inner_root_from_input\|EmbeddedSubstrate" -- src tests scripts research` |
| B5 | a module patched by name | `git grep -nE "(setattr\|patch)\(.*(embedded\|definition\|standard\|context\|failure\|_support)" -- tests research scripts src` |
| B6 | file paths of the part packages and `_support` in any tracked file | `git grep -nE '(_support\|predicate\|producer\|view\|trigger)/(definition\|standard\|context\|embedded\|failure\|__init__\|errors\|kinds\|limits\|names\|encoding\|contracts)\|substrate/(_support\|predicate\|producer\|view\|trigger)\b' -- ':(exclude)process' ':(exclude)docs' \| grep -v '^src/substrate/examples/.*records'` |
| B7 | what `_support import` matches | `git grep -nE '_support import' -- src tests scripts research`, and the same with `(^\|[^a-z])_support import` |
| B8 | the chunk-1 paths substrate-ui imports under the part packages | in `../substrate-ui`: `git grep -hoE '^\s*(from\|import) substrate\.(view\|producer\|predicate\|trigger\|_support\|embedded)[A-Za-z_0-9.]*' -- '*.py' ':(exclude)_deprecated' ':(exclude)runs' ':(exclude)process'` |

What they printed:

- B1, less the lines in the chunk's own files: `view.definition` 18 lines; `view.standard` 22; `predicate.definition` 4; `producer.definition` 66, two of them inside strings; `producer.embedded` 6 lines in 4 files; `producer.failure` 2; `trigger.context` 4; `trigger.definition` none.
- B2: one line, `tests/kernel/test_declaration_state_shared.py:22`.
- B3: beyond the import lines, six lines of `tests/kernel/test_typed_topology.py` (52–54, 78–80) and two strings in `tests/command_line/test_command_line.py` (199, 300).
- B4: `tests/library/test_composition.py` imports `EmbeddedSubstrate` (line 13) and `_inner_root_from_input` (lines 383–387); no other file reads a private name of the module.
- B5: nothing.
- B6: two lines, `tests/kernel/test_typed_topology.py:81-82`.
- B7: the plain pattern prints `tests/kernel/test_cancel_before_start.py:22` and `tests/kernel/test_hold_resumed_run_start.py:12`, both `from substrate.testing_support import runtime_faults`; the second pattern prints nothing.
- B8: one line, `from substrate.trigger`.

### Read in the installed tools, for one fact each

- `.venv/lib/python3.12/site-packages/importlinter/contracts/layers.py`, lines found by `grep`: line 75, "Layer cannot have a mixture of independent and non-independent elements."
- `.venv/lib/python3.12/site-packages/importlinter/contracts/forbidden.py`, lines 55–125 and 170–190: source modules are checked to exist (`_check_all_modules_exist_in_graph`, 178–183); a forbidden module not in the graph is skipped (line 78).
- import-linter is 2.11; ruff is 0.15.17.

### Files read

In full, at `93d58d4c`.

**Directions, plan, process.** `process/planning/2026-12-16-refactor-direction/DIRECTIONS-2026-12-16.md`; `PLAN-2026-12-16-refactor-direction-r4.md`; `PROCESS-2026-12-16-pass-to-sprint-cards-r4.md`; `pass-1/CHUNKS.md`; `pass-1/INVENTORY-chunk-1.md`; `pass-1/DECK-chunk-1.md`.

**The kit.** `../sdd-kit-3/AGENTS.md`; `../sdd-kit-3/templates/SPRINT_CARD.md`. No other kit file is cited by a 1b card.

**The cards.** `pass-1/cards/sprint-001-…` to `sprint-044-…`, all 44.

**Chunk 1, 46 of its 47 files.** `src/substrate/__init__.py`, `__main__.py`, `bus.py`, `event.py`, `route.py`; `_support/__init__.py`, `contracts.py`, `encoding.py`, `errors.py`, `kinds.py`, `limits.py`, `names.py`; `predicate/__init__.py`, `definition.py`; `producer/__init__.py`, `definition.py`, `embedded.py`, `failure.py`; `runtime/__init__.py`, `execution.py`, `external_event.py`, `lifecycle_events.py`, `payload_resolution.py`, `producer_input.py`, `producer_supervisor.py`, `run_finalisation.py`, `run_manifest.py`, `run_result.py`, `run_start.py`, `run_terminator.py`, `subscription_index.py`, `trigger_firing.py`; `termination/__init__.py`, `policy.py`, `recipes.py`; `topology/__init__.py`, `builder.py`, `definition.py`, `join.py`, `registration.py`; `trigger/__init__.py`, `context.py`, `definition.py`; `view/__init__.py`, `definition.py`, `standard.py`. The 47th, `src/substrate/py.typed`, is zero bytes (`wc -c` prints 0); there is nothing in it to read.

**Outside the chunk, in full.** `pyproject.toml`; `tests/kernel/test_typed_topology.py`; `tests/kernel/test_declaration_state_shared.py`; `scripts/strip_comments.py`; `scripts/check_package_names.py`.

**Outside the chunk, in part, for one fact each.** `tests/library/test_composition.py`, lines 355–395 (the names it imports from `substrate.producer.embedded`); `.githooks/pre-commit`, its first 80 lines, which end at its `exit $fail` (the gates a commit runs); `scripts/diff_regenerated_records.py`, lines 1–30 (what the comparison is). No 1b card changes any of the three.

No 1b card changes a file outside the 47 and `pyproject.toml`. Each file a 1b card changes was read in full before the card was written; the state a card quotes is that file after the exact edits of cards 001–044 and of the 1b cards before it, worked out by hand.

## Chunk 1c — files read

*2026-12-16, at substrate `888e2f70` (source as at `2f3fb7fc`: `git diff --stat 93d58d4c 888e2f70 -- src tests pyproject.toml scripts research` prints nothing) and substrate-ui `ca6087b5`. Checklist items K4 and A2 for cards 054–081. Typed by the chunk 1c supervisor; no other agent was started, no program wrote or filled any part of a card, and no edit was applied by script.*

### Searches (each from the substrate repository root)

| # | Finds | Command |
| --- | --- | --- |
| C1 | every line of the 56 files that names an old chunk-1 path, with its line number | `grep -nE "_support\|predicate\.definition\|producer\.(definition\|embedded\|failure)\|view\.(definition\|standard)\|trigger\.(context\|definition)\|\.registration import\|registration import\|external_event import\|producer import definition\|(predicate\|producer\|view\|trigger) import (definition\|standard\|context\|embedded\|failure)"` over the 56 paths |
| C2 | a moved exception taken from a module that only passes it on | `git grep -nE "definition import .*RegistrationError" -- '*.py' ':(exclude)process' ':(exclude)docs'`; `git grep -nE "external_event import .*RecordNotAtRestError" -- '*.py' ':(exclude)process' ':(exclude)docs'`; `git grep -lE "registration import .*RegistrationError" -- '*.py' ':(exclude)process' ':(exclude)docs'` |
| C3 | importers of `producer.failure` | `git grep -nE "producer\.failure\|producer import failure" -- '*.py' ':(exclude)process' ':(exclude)docs'` |
| C4 | the tests that use a helper or a module a card changes | `grep -rln` over `tests` (and `src`, `scripts` where it says) for `pause_resume`, `typed_ensemble`, `tests.record.support`, `robustness_topologies`, `typed_topology_negatives`, `time_budget`, `first_divergence`, `view_at`, `narrate`, `acquire_lock`, `projections.summary`, `recursive_decomposition`, `spec_references` |
| C5 | which source files import the library both absolutely and relatively | for each of the 39 source files, `grep -qE "^from substrate[. ]"` and `grep -qE "^from \.+[a-z_.]* import\|^from \. import"` |
| C6 | the test and helper paths the 28 cards name | `grep -ohE "(tests\|research/tests)/[A-Za-z0-9_/]+\.py"` over the 28 card files, each path then tested with `test -e` |

What they printed:

- C1: 146 lines. All are import lines of the forms the deck's 054–108 paragraph lists, except `tests/kernel/test_cancel_before_start.py:22`, `tests/kernel/test_budget_wall_seconds.py:35` and `tests/kernel/test_errors_name_the_value.py:25`, which name `substrate.testing_support`, and the lines that import `Budget`, `Cap`, `ProducerKindReg`, `append_at_rest` or `ExternalEvent` from a module that keeps them (deck, "Chunk 1c corrections", 4 and 5). No line names an old path inside a string or a comment.
- C2: one line for the first pattern, `tests/kernel/test_external_event.py:27` (deck, "Chunk 1c corrections", 1). Two for the second: `src/substrate/__init__.py:48` (card 029) and `tests/kernel/test_append_at_rest.py:24` (card 076). Twelve files for the third: three of chunk 1 (`src/substrate/__init__.py`, `runtime/execution.py`, `runtime/external_event.py`; cards 029 and 027), and nine outside it, five of them in cards 062, 063, 069, 076 and 080.
- C3: three lines: `src/substrate/__init__.py:23` (card 029), `src/substrate/topologies/coding_flow/__init__.py:41` (card 067), `tests/kernel/test_on_failure.py:14` (card 085, chunk 1d).
- C5: eight files.
- C6: 86 paths, 81 of them test files; none missing.

### Probes (K3)

Two, both a single `python -c` line typed for the purpose, run on the tree as it stands; neither supplied card text.

- `import substrate.cli.inspect as i, substrate.cli.resume as r, substrate.cli.run as u, substrate.cli.tail as t` then `type(...).__name__` of each: prints `module` four times. A card's assertion may therefore read an imported name off these submodules, although each defines a click command with the submodule's own name.
- `import tests.support.pause_resume, tests.support.typed_ensemble, tests.record.support, tests.kernel.robustness_topologies` from the repository root: returns 0. The helpers import by dotted name without pytest.

### Files read

**Directions, plan, process, in full.** `process/planning/2026-12-16-refactor-direction/DIRECTIONS-2026-12-16.md`; `PLAN-2026-12-16-refactor-direction-r4.md`; `PROCESS-2026-12-16-pass-to-sprint-cards-r4.md`; `pass-1/CHUNKS.md`; `pass-1/INVENTORY-chunk-1.md`; `pass-1/DECK-chunk-1.md`.

**The kit, in full.** `../sdd-kit-3/AGENTS.md`; `../sdd-kit-3/templates/SPRINT_CARD.md`; `../sdd-kit-3/CLAUDE.md`. No other kit file is cited by a 1c card.

**The cards, in full.** `pass-1/cards/sprint-001-…` to `sprint-053-…`, all 53. Cards 109–129 were not read; no 1c card depends on their text, only on the deck's rows for them.

**The 56 files cards 054–081 change, each in full before its card was written.**

- `src/substrate/record/` (14): `blobstore.py`, `framing.py`, `inputs.py`, `live.py`, `locking.py`, `read_model.py`, `record_reader.py`, `record_writer.py`, `replay.py`, `projections/divergence.py`, `projections/graph.py`, `projections/narration.py`, `projections/provenance.py`, `projections/summary.py`.
- `src/substrate/cli/` (6): `__init__.py`, `_common.py`, `inspect.py`, `resume.py`, `run.py`, `tail.py`.
- `src/substrate/conformance/` (3): `performance.py`, `record_checks.py`, `run_checks.py`.
- `src/substrate/testing_support/` (1): `time_budget.py`.
- `src/substrate/topologies/` (5): `best_of_n/__init__.py`, `code_review/__init__.py`, `coding_flow/__init__.py`, `tool_loop/tool_runner.py`, `tool_loop/topology.py`.
- `src/substrate/examples/` (10): `adversarial_pair.py`, `code_evolution.py`, `conversation/engine.py`, `game_of_life.py`, `pair_coding.py`, `recursive_decomposition.py`, `spec_references/codesynth.py`, `spec_references/ensemble.py`, `spec_references/pipeline.py`, `spec_references/walkthrough.py`.
- `scripts/` (1): `run_tool_agent.py`.
- `tests/support/` (2): `pause_resume.py`, `typed_ensemble.py`.
- `tests/record/` (1): `support.py`.
- `tests/kernel/` (13): `robustness_topologies.py`, `typed_topology_negatives.py`, `test_append_at_rest.py`, `test_attach.py`, `test_budget.py`, `test_budget_wall_seconds.py`, `test_cancel_before_start.py`, `test_cancel_others.py`, `test_cancel_producer.py`, `test_declaration_state_shared.py`, `test_error_hierarchy.py`, `test_errors_name_the_value.py`, `test_external_event.py`.

They hold 8,906 lines (`wc -l`).

**Read in part, for one fact each. No 1c card changes any of these.**

- `pyproject.toml`, lines 125–171 (`[tool.ruff]`: line length 100, the selected rules, no import sorting; `[tool.mypy]`: `files = ["src/substrate"]`) and lines 170–265 (`[tool.importlinter]` and its first four contracts: which layer or list each of the 39 source files stands in).
- `src/substrate/_support/kinds.py`, lines 20–60 (the values of the kind constants two assertions compare: `substrate.RunFinalised`, `substrate.ProducerCancelled`).
- `src/substrate/__init__.py`, lines 81–124, and the lines a `grep -n` printed for sixteen names (which names the package root exports, for the cards' `python -c` assertions).
- `tests/kernel/test_typed_topology.py`, lines 140–175 (how the test runs `mypy --strict` over `typed_topology_negatives.py` and what it looks for; card 076).
- `tests/conformance/test_performance.py`, lines 1–40, and line 51 by `grep` (its floor gate is opt-in and one test always runs; card 064).

**Commands run at `888e2f70`, each exiting 0** (checklist C11; the deck's "Checklist C on the 28 cards of chunk 1c" gives the figures): `ruff check .`, `ruff format --check .`, `mypy`, `lint-imports`, `python scripts/strip_comments.py --check`, `bash scripts/check_string_loads.sh`, `substrate conformance --no-perf`, `python scripts/diff_regenerated_records.py`, `python scripts/run_tool_agent.py --help`, `python -m pytest tests research/tests --collect-only -q`, and `python -m pytest` over the 81 test files the cards name.

No 1c card changes a file of chunk 1 or `pyproject.toml`, and none changes a substrate-ui file.

## Chunk 1d — files read

*2026-12-16, at substrate `bac064fc` (source as at `2f3fb7fc`). Checklist items K4 and A2 for cards 082–108, 121, 130 and 131. Typed by the chunk 1d supervisor; no other agent was started, no program wrote or filled any part of a card, and no edit was applied by script.*

### Searches (each from the substrate repository root)

| # | Finds | Command |
| --- | --- | --- |
| D1 | the files under `tests`, `research` and `scripts` whose import lines name an old chunk-1 path | `git grep -lE '^ *(from\|import) (substrate\._support\|substrate\.(predicate\.definition\|producer\.(definition\|embedded\|failure)\|view\.(definition\|standard)\|trigger\.(context\|definition)))' -- tests research scripts`, each path then looked up in `DECK-chunk-1.md` |
| D2 | the remaining `RegistrationError` imports from a module that does not define it | `git grep -nE '(from\|import) +\.\.?_support\|definition import .*RegistrationError\|registration import .*RegistrationError' -- tests research scripts` |
| D3 | what reads `docs/api.md`, `docs/architecture/` or the working agreement | `git grep -nE 'api\.md\|architecture/\|WORKING_AGREEMENT' -- tests scripts research src pyproject.toml .githooks` |
| D4 | each test file's collected count | `python -m pytest tests research/tests --collect-only -q`, the ids cut at `::` and counted per file |

What they printed: D1, 69 files, every one in a row of 054–108. D2, seven lines: the four files "Chunk 1c corrections" left (082, 087 twice, 090) and three that 076, 080 and 081 already cover. D3: `tests/test_public_api.py` reads `docs/api.md` (its `###` headings); nothing reads the two architecture documents or the registry. D4: the per-file counts the cards' observation contracts give.

### Probe (K3)

One, after the cards were typed: a shell loop that took each "Old" block of cards 082–108, 121, 130 and 131 and looked for each of its lines, whole, in the files the card names (`grep -xF`). It printed nothing missing. It supplied no card text; it checked text already typed.

### Files read

**Directions, plan, process, in full.** `process/planning/2026-12-16-refactor-direction/DIRECTIONS-2026-12-16.md`; `PLAN-2026-12-16-refactor-direction-r4.md`; `PROCESS-2026-12-16-pass-to-sprint-cards-r4.md`; `pass-1/CHUNKS.md`; `pass-1/INVENTORY-chunk-1.md`; `pass-1/DECK-chunk-1.md`.

**The kit, in full.** `../sdd-kit-3/AGENTS.md`; `../sdd-kit-3/templates/SPRINT_CARD.md`; `../sdd-kit-3/CLAUDE.md`.

**The cards.** In full: `sprint-081-…`, `sprint-122-…`, `sprint-128-…`. Read for one fact each, by `grep` or `sed -n` on the lines named: `sprint-005-…` (line 98, `__all__` of `encoding.py`), `sprint-006-…` (lines 14–20 and 73, `NonCanonicalValueError` imported back by `encoding.py`), `sprint-012-…` (lines 16, 43, 73, 90–104, the two embedded exceptions), `sprint-049-…` (lines 42–128, the names `substrate.embedded` holds), `sprint-053-…` (lines 45, 114–148 and 230, `__getattr__` and its `globals()` store). The other cards of 001–081 and 109–129 were not read in full by this supervisor; the 1d cards depend on them through the deck's tables, "Chunk 1b corrections" and "Chunk 1c corrections", which were read in full.

**The 53 files cards 082–108 change, each in full before its card was written.**

- `tests/kernel/` (21): `test_failure_frames.py`, `test_inject_event.py`, `test_input_check.py`, `test_input_isolation.py`, `test_lifecycle_structs.py`, `test_liveness.py`, `test_locking.py`, `test_on_failure.py`, `test_producer_runs_from_declaration.py`, `test_producer_timeout_error.py`, `test_resume.py`, `test_robustness_failures.py`, `test_robustness_ingestion.py`, `test_robustness_storage_and_cooldown.py`, `test_routes.py`, `test_run_finalised_is_terminal.py`, `test_runtime.py`, `test_runtime_liveness.py`, `test_to_registration.py`, `test_vocabulary_parity.py`, `test_typed_topology.py` (also card 121's).
- `tests/library/` (2): `test_composition.py`, `test_joins.py`.
- `tests/command_line/` (3): `test_command_line.py`, `test_failure_surfacing.py`, `test_main_module.py`.
- `tests/agents/` (4): `models/test_command_line_responder_errors.py`, `models/test_metering.py`, `tool_loop/test_tool_output_caps.py`, `tools/test_inspect_record.py`.
- `tests/record/` (18): `test_blob_claim_check.py`, `test_damage_inside_a_record.py`, `test_encoding.py`, `test_framing.py`, `test_graph.py`, `test_inspect.py`, `test_read_first_envelope.py`, `test_read_last_envelope.py`, `test_read_range.py`, `test_record_integrity.py`, `test_record_read_model.py`, `test_record_sources_agree.py`, `test_record_writer.py`, `test_replay.py`, `test_runs_on_a_record.py`, `test_sidecar.py`, `test_topology_manifest.py`, `test_unsupported_frame_version.py`.
- `research/tests/` (5): `assay/test_assay_control_plane.py`, `assay/test_assay_grader_error_and_qualifiers.py`, `assay/test_assay_realmodel.py`, `assay/test_run_suite_with_salvage.py`, `swebench/solver/test_swebench_localize.py`.

**The four documents cards 130 and 131 change, each in full.** `docs/architecture/topology-and-runtime.md` (124 lines), `docs/architecture/public-api-migration.md` (81), `docs/api.md` (780), `process/WORKING_AGREEMENT.md` (413).

**Read in part, for one fact each. No 1d card changes any of these.**

- `tests/test_public_api.py`, all 27 lines (what it reads of `docs/api.md`).
- `src/substrate/trigger/__init__.py`, lines 30–60 (`__getattr__` stores what it serves in the module's globals; card 121).
- `src/substrate/_support/limits.py` line 25, `src/substrate/_support/kinds.py` lines 24 and 33, `src/substrate/_support/names.py` lines 15–24, by `grep` (`INITIAL_TRIGGER_ID`, `VOCAB_VERSION`, `RESERVED_PREFIX`, the naming functions; cards 091, 105).

**Commands run at `bac064fc`, each exiting 0:** `python -m pytest` over the 53 test files of 082–108 (`421 passed`); `python -m pytest tests research/tests --collect-only -q`.

No 1d card changes a file of chunk 1, `pyproject.toml` or a substrate-ui file.
