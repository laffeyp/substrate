# Deck: callers, cards 201–249

The group is the files outside the library's core that name what the pass changes: the 58 files `CHUNKS.md` lists in substrate and substrate-ui, and 37 more that the searches, the earlier decks or the review name. The cards are written against substrate `c29702a5` and substrate-ui `34f3a730`, with every file that cards 001–161 change quoted as those cards leave it. Cards 247–249 were added after the review. Cards 250–260 are unused.

The cards were first written from files printed with `cat`, `sed` and `grep`. Afterwards every existing file that a card changes was read in full with the Read tool, with no line range, and each card was checked against it; "Checks made" gives the corrections. The nine files of the group that no card changes were only printed.

## Concerns

From pass 3 of the plan, the parts that fall in these files:

- The last four of the nine error names gain `Error`: three in `models/`, one in `tools/`. Every caller of the nine uses the new names.
- The `Registration` goes. `DECK-run.md` leaves it to this group: 25 files read it, and the last card removes its module.
- The gate: "Every new public form exists and is covered by tests and conformance". The conformance checks use the new forms.
- The gate: `N818` is on for the library and finds nothing.
- The View's old form, outside the examples and the session (`DECK-parts.md`, S3).
- The Fragment, outside the examples and the session (`DECK-run.md`, "For `callers`").
- The guides that show the old forms (both decks).

## Searches

Run from the root of the substrate worktree at `c29702a5`. `UI` is `../substrate-ui`, searched outside `process/` and `_deprecated/`. `git grep -E` on this machine does not read `\b`, so `-P` is used where it matters.

### S1. Error names

`uv run --locked --extra dev --python 3.12 ruff check --isolated --target-version py312 --select N818 --output-format concise src/substrate`: nine findings. Four are this group's: `models/exceptions.py:8,12,24` and `tools/exceptions.py:6`.

`git grep -nP "\b(IntrospectionUnavailable|ContextLengthUnknown|ProviderRateLimited|ToolCancelled)\b"`, outside `process/` and `docs/specs/`:

```
research/swebench/confirmatory.py:32,49
research/tests/swebench/test_log_projection_oracle_producer_failed.py:116
src/substrate/models/__init__.py:13,14,15,32,34,41
src/substrate/models/exceptions.py:8,12,24
src/substrate/models/model_capabilities.py:10,11
src/substrate/models/ollama/connection.py:12,128
src/substrate/models/ollama/introspection.py:7,14,20,28
src/substrate/models/rate_limit.py:11,84,90
src/substrate/tools/__init__.py:6,46
src/substrate/tools/exceptions.py:6
src/substrate/tools/file_tools.py:16,99
src/substrate/tools/tool.py:13
tests/models/ollama/test_ollama_connection.py:13,251
tests/models/ollama/test_ollama_context_tokens.py:11,84,92
tests/models/test_rate_limit.py:12,121,137,183,192,312
tests/tools/test_walking_tools_bounded.py:12,47
```

The same for the five names earlier cards rename, less the files those cards change: `cli/inspect.py:11,58,70`, `conformance/record_checks.py:16,81`, `tests/producer/test_composition.py:379,384`, and `tests/runtime/test_lifecycle_structs.py:175,179`, which is sample text.

In UI, for all nine: `daemon/runs/routes_records.py:160`; `substrate_boundary.py:110,112,148,150`; `topologies/session/model_drivers/context_window.py:35,36,201`; `tests/orchestration/drivers/test_context_tokens_cache.py:20,99`; `harness/fixtures/code/tools.py:249,270`, a class of its own.

No `*.jsonl` or `*.json` file outside `process/` holds one of the four names followed by a colon, the way a record writes an error.

### S2. The Registration

`git grep -nP 'to_registration|topology\.registration|\bRegistration\b|ProducerKindReg|TriggerReg|RouteReg|InitialReg' -- '*.py' '*.md' '*.toml'`, outside `process/`, `docs/specs/`, `bus/`, `runtime/`, `producer/` and `topology/`:

```
docs/api.md:29,35,38,41,608,612
pyproject.toml:229,263
research/tests/swebench/test_assay_swebench_matrix.py:109,120
research/tests/swebench/test_container_solve_and_grade_arm.py:29,46,63,90
research/tests/swebench/test_solve_and_grade_arm_and_suite.py:80
research/tests/swebench/test_solve_and_grade_topology.py:42
src/substrate/__init__.py:67,125
src/substrate/cli/validate.py:31
tests/cli/test_command_line.py:373,377
tests/producer/test_composition.py:296,311
tests/runtime/test_budget.py:9,12,24,27,30,122
tests/runtime/test_budget_wall_seconds.py:14,121,138
tests/runtime/test_cancel_producer.py:17
tests/runtime/test_producer_timeout_error.py:16
tests/runtime/test_robustness_failures.py:64
tests/runtime/test_runtime_liveness.py:20,125
tests/topology/test_builder_equivalence.py:110
tests/topology/test_declaration_state_shared.py:41
tests/topology/test_describe.py:43
tests/topology/test_to_registration.py:3,37,41,49
tests/topology/test_typed_topology.py:249
```

Two files under `docs/cradle-x-substrate/` and `docs/design/` use the word in papers about an older version.

In UI: `scripts/gen_kinds.py`, `.importlinter` (two contracts) and seven files of `tests/orchestration/`.

### S3. The View's old form

`git grep -nP '\bView\(|\bKindCount\b|\bKindBuffer\b|\bBufferView\b|\bPerKindLatest\b' -- src tests research docs`. Outside `view/`, the package root and the examples: `conformance/performance.py`, `conformance/record_checks.py`, the topologies `best_of_n`, `code_review` and `tool_loop`, `research/swebench/solver/assemble.py`, `docs/tutorial.md`, and in `tests/` `test_composition.py`, `record_topologies.py`, `test_blob_claim_check.py`, `test_inspect.py`, `test_record_read_model.py`, `test_record_sources_agree.py`, `robustness_topologies.py`, `test_failure_frames.py`, `test_input_isolation.py`, `test_robustness_failures.py` and `test_joins.py`.

### S4. The Fragment

`git grep -nP 'as_fragment|\bFragment\b|best_of_n_fragment' -- src tests research docs`. Outside the core and the examples: `topologies/__init__.py`, `topologies/best_of_n/`, `topologies/coding_flow/topology.py`, `research/swebench/solve_and_grade.py`, `research/swebench/solver/assemble.py`, `research/tests/swebench/solver/test_swebench_repair.py`, `tests/support/best_of_n_parts.py`, `tests/topologies/best_of_n/test_best_of_n_fragment.py`, `tests/topology/test_typed_topology.py`, `docs/adding-a-topology.md`, `docs/api.md`.

### S5. The conformance checks

Read in full: `run_checks.py`, `record_checks.py`, `performance.py`. They use `Runtime(root).run(topology)` 20 times, `Embedded`, `append_at_rest`, `KindCount`, a bare function as `when` three times, and no new form. `run_checks.py` is not in `CHUNKS.md`.

### S6. The guides

`git grep -nE 'Runtime\(|TopologyBuilder|as_fragment|KindCount|definition\.py|registration\.py' -- README.md docs/*.md docs/architecture docs/tool-loop`: `README.md:19`, `docs/tutorial.md:26,48,63,221,226`, `docs/adding-a-topology.md:20,22,181–183`, `docs/architecture/topology-and-runtime.md:13–23,38,76,87,100,107`, `docs/architecture/public-api-migration.md:12,28`, `docs/tool-loop/tool-loop-agent.md:94,115`, `docs/tool-loop/tool-loop-futures.md:36,37`.

A wider search after the review, over every tracked `*.md` outside `process/`, `docs/specs/` and `docs/proof/`, for `Subscription`, `input_builder`, `predicate=`, `b.view`, `b.trigger`, `embedded_substrate`, the old projections and the nine old error names, adds `docs/tool-loop/tool-loop-futures.md:38–45,69–77` and `docs/tool-loop/tool-loop-tool-suite.md:86`. What else it finds needs no card:

| Pages | Why |
| --- | --- |
| `docs/cradle-x-substrate/`, `docs/design/`, `docs/research/`, `docs/benchmarking/`, `docs/swebench/`, `.substrate/memory/` | dated proposals, design drafts and research notes, which speak of the code of their day |
| `CHANGELOG.md` | says what past releases held |
| `docs/walkthroughs/README.md:101,127`, `src/substrate/examples/README.md:72` | tell what the examples do, which use these forms until pass 4 |

### S7. Baselines of substrate-ui that name files of substrate

`grep -l source_files ../substrate-ui/scripts/check_*.py`: `check_names.py`, `check_private_imports.py` and `check_file_size.py` read both repositories. The first two were run, in memory, on the text the cards leave: `trigger/trigger.py:50 fn`, moved by card 073, is in no baseline, and `runtime/producer_supervisor.py`, removed by card 161, is in both.

### Found by reading

- The search in `cli/validate.py` for an undeclared event kind can find nothing in a `Topology`, whose constructor refuses one first; and its line on a missing TerminationPolicy could never print. Card 213.
- `assemble.py` declared a second View named `verdicts` beside the loop's own. Card 226.
- `swebench_repair` has a committed record that lists Producers in order, so that Topology cannot use `includes`. Card 226.
- `test_to_registration.py` tests what four other files test. Card 244 removes it with the method.
- `external` also admits lifecycle events. See "Gaps".
- `README.md:130` counts `runtime/` in the computation core, and this pass leaves only deprecated paths there. Card 235.

## Cards

| Card | Slug | Kind | Files | Prerequisites |
| --- | --- | --- | --- | --- |
| 201 | model-errors-end-in-error | add | `models/exceptions.py`, `tests/models/test_exceptions.py` (new) | none |
| 202 | ollama-raises-the-renamed-errors | retarget | `models/ollama/connection.py`, `models/ollama/introspection.py` | 201 |
| 203 | the-rate-limiter-raises-the-renamed-error | retarget | `models/rate_limit.py`, `tests/models/test_rate_limit.py` | 201 |
| 204 | the-ollama-tests-catch-the-renamed-errors | retarget | `test_ollama_connection.py`, `test_ollama_context_tokens.py` | 201 |
| 205 | the-tool-error-ends-in-error | add | `tools/exceptions.py`, `tests/tools/test_exceptions.py` (new) | none |
| 206 | the-file-walk-raises-the-renamed-error | retarget | `tools/file_tools.py`, `tests/tools/test_walking_tools_bounded.py` | 205 |
| 207 | model-and-tool-faces | finish | `models/__init__.py`, `tools/__init__.py` | 201, 205 |
| 208 | the-benchmark-catches-the-renamed-error | retarget | `research/swebench/confirmatory.py`, `test_log_projection_oracle_producer_failed.py` | 201 |
| 209 | inspect-catches-the-renamed-errors | retarget | `cli/inspect.py` | 001 |
| 210 | the-performance-probe-uses-the-new-forms | finish | `conformance/performance.py` | 064, 067, 071, 073, 138, 148 |
| 211 | record-checks-use-the-new-forms | finish | `conformance/record_checks.py` | 001, 071, 072, 148 |
| 212 | run-checks-use-the-new-forms | finish | `conformance/run_checks.py` | 067, 073, 126, 134, 148–154 |
| 213 | validate-asks-the-topology | finish | `cli/validate.py`, `tests/cli/test_command_line.py` | 132, 153 |
| 214 | composition-tests-read-the-producers | retarget | `tests/producer/test_composition.py` | 062, 064, 065, 132 |
| 215 | budget-tests-read-the-producer | retarget | `tests/runtime/test_budget.py`, `test_budget_wall_seconds.py` | 069, 132, 135 |
| 216 | refusal-tests-ask-the-topology | retarget | `tests/runtime/test_robustness_failures.py`, `test_runtime_liveness.py` | 069, 126, 132 |
| 217 | cancel-and-timeout-tests-budget-import | retarget | `tests/runtime/test_cancel_producer.py`, `test_producer_timeout_error.py` | 069, 215, 216 |
| 218 | a-body-for-each-run-is-tested-by-running | retarget | `tests/topology/test_declaration_state_shared.py` | 148 |
| 219 | topology-tests-read-the-parts | retarget | `tests/topology/test_describe.py`, `test_typed_topology.py` | 074, 132, 153 |
| 220 | the-builder-is-no-topology | retarget | `tests/topology/test_builder_equivalence.py` | 132, 148, 213–216, 218, 219 |
| 221 | arm-tests-read-the-parts | retarget | `test_assay_swebench_matrix.py`, `test_container_solve_and_grade_arm.py` | 066, 132 |
| 222 | grading-tests-read-the-producers | retarget | `test_solve_and_grade_arm_and_suite.py`, `test_solve_and_grade_topology.py` | 131, 221 |
| 223 | best-of-n-is-a-topology | add | `topologies/best_of_n/topology.py`, `test_best_of_n_fragment.py` | 064, 067, 071, 073, 131, 153 |
| 224 | topology-faces-name-best-of-n | finish | `topologies/best_of_n/__init__.py`, `topologies/__init__.py` | 223 |
| 225 | coding-flow-includes-the-loop | retarget | `topologies/coding_flow/topology.py`, `tests/support/best_of_n_parts.py` | 154, 224 |
| 226 | the-swe-bench-topologies-use-the-new-forms | retarget | `research/swebench/solver/assemble.py`, `research/swebench/solve_and_grade.py` | 071, 154, 223, 224 |
| 227 | the-repair-test-includes-the-loop | retarget | `test_swebench_repair.py` | 154, 224–226 |
| 228 | code-review-and-tool-loop-use-the-new-forms | retarget | `topologies/code_review/topology.py`, `topologies/tool_loop/topology.py` | 061, 064, 067, 071, 073, 131 |
| 229 | the-tool-runner-reads-the-run-from-its-new-path | retarget | `topologies/tool_loop/tool_runner.py`, `test_tool_context.py` | 146 |
| 230 | blob-tests-read-a-kind-latest | retarget | `tests/record/test_blob_claim_check.py`, `test_record_read_model.py` | 012, 013, 071, 072 |
| 231 | record-and-isolation-tests-use-kind-buffer | retarget | `tests/record/record_topologies.py`, `tests/runtime/test_input_isolation.py` | 071, 074 |
| 232 | failing-views-are-views | retarget | `tests/runtime/robustness_topologies.py`, `test_failure_frames.py` | 064, 065, 140 |
| 233 | the-first-guides-show-the-new-forms | finish | `docs/tutorial.md`, `docs/adding-a-topology.md` | 078, 154, 158, 223–225 |
| 234 | the-architecture-pages-describe-the-run | finish | `docs/architecture/topology-and-runtime.md`, `public-api-migration.md` | 134, 138, 142–146, 148, 154, 158, 161 |
| 235 | the-readme-and-agent-guide-run-the-topology | finish | `README.md`, `docs/tool-loop/tool-loop-agent.md` | 142–146, 148, 158, 161 |
| 236 | the-tool-checks-let-the-registration-go | finish | `pyproject.toml` | 079, 157, 201, 205 |
| 237 | ui-boundary-names-the-renamed-errors | retarget | UI `substrate_boundary.py`, `daemon/runs/routes_records.py` | 015, 249 |
| 238 | ui-context-window-catches-the-renamed-errors | retarget | UI `context_window.py`, `test_context_tokens_cache.py` | 201, 202, 249 |
| 239 | ui-kind-generator-reads-the-parts | retarget | UI `scripts/gen_kinds.py`, `web/vocabulary/envelope_kinds.gen.ts` | 066, 121, 249 |
| 240 | ui-prompt-and-producer-tests-read-the-topology | retarget | UI `test_seed_alone_exceeds.py`, `test_session_producers.py` | 066, 132, 249 |
| 241 | ui-name-tests-read-the-topology | retarget | UI `test_kind_names.py`, `test_trigger_names.py` | 131, 249 |
| 242 | ui-declaration-tests-read-the-topology | retarget | UI `test_scripted_session_declaration.py`, `test_session_topology_refuses_all_completed.py` | 066, 123, 132, 249 |
| 243 | ui-order-test-and-contracts-drop-the-registration | retarget | UI `test_session_topology_order.py`, `.importlinter` | 009, 011, 066, 131, 134, 237–242 |
| 244 | the-topology-lowers-to-nothing | remove | `topology/topology.py`, `tests/topology/test_to_registration.py` (removed) | 132, 154, 213–222, 237–243 |
| 245 | the-public-api-drops-the-registration | remove | `src/substrate/__init__.py`, `docs/api.md` | 078, 158, 244 |
| 246 | the-registration-goes | remove | `topology/registration.py` (removed), `topology/__init__.py`, the form's tree | 146, 156, 217, 236, 244, 245 |
| 247 | the-review-configuration-names-the-topology | retarget | `topologies/code_review/ci_configuration.py` | 131, 210–212, 223–225, 228 |
| 248 | the-tool-loop-pages-sketch-in-the-new-forms | finish | `docs/tool-loop/tool-loop-futures.md`, `tool-loop-tool-suite.md` | 078, 158 |
| 249 | ui-baselines-follow-the-parts | finish | UI `scripts/baselines/names.json`, `private_imports.json` | 073, 161, 201–236, 247, 248 |
| 250 | the-library-reads-a-views-subscription | finish | UI `vulture_whitelist.py` | 249 |

**Build order: 201–236, 247–249, 237, 238, 250, 239–246, after every card of `run`.** Card 250 was written in the build, when the dead-code check of substrate-ui stopped card 239. Cards 249, 250 and 237–243 are committed in the substrate-ui worktree, on its branch `pass3-run2`; the rest in substrate's. The removal, 244–246, comes after substrate-ui has moved, so substrate-ui works after every card. Card 249 comes first there because its commit hook reads the two baselines: from card 073 until it, nothing can be committed in substrate-ui. Card 246 ends by installing the new substrate there and running the tests that read it.

No file is changed by two cards of this deck. No card changes a committed run record; cards 223, 225, 226 and 228 run `scripts/diff_regenerated_records.py`, because they change topologies that have one.

## Every instance and its card

| Instance | Card |
| --- | --- |
| S1 `models/exceptions.py`, `tools/exceptions.py` | 201, 205 |
| S1 the raisers | 202, 203, 206 |
| S1 the tests | 203, 204, 206, 208 |
| S1 the faces | 207 |
| S1 `confirmatory.py`, `inspect.py`, `record_checks.py` | 208, 209, 211 |
| S1 `test_composition.py` | 214 |
| S1 `model_capabilities.py:10,11`, `tools/tool.py:13` | none: old paths that give the old names until pass 6 |
| S1 in UI | 237, 238 |
| S1 the last two ignores of `N818` | 236 |
| S2 `validate.py`, `test_command_line.py` | 213 |
| S2 the tests in `tests/` | 214–220 |
| S2 the tests in `research/` | 221, 222 |
| S2 in UI | 239–243 |
| S2 `pyproject.toml` | 236 |
| S2 `to_registration`, `describe`, the public name, the module | 244, 245, 246 |
| S3 the conformance checks | 210, 211 |
| S3 the topologies | 223, 228 |
| S3 `assemble.py` | 226 |
| S3 the tests | 214, 230, 231, 232 |
| S3 `docs/tutorial.md` | 233 |
| S3 the four tests of old projections | none; see below |
| S4 the loop and its composers | 223–227 |
| S4 `test_typed_topology.py` | none: it tests the deprecated form |
| S5 | 210, 211, 212 |
| `namespaced()` and `Runtime.start_producer` in the conformance checks | 212, checks 2 and 3 |
| the last import of an old `definition.py` in `conformance/` and `topologies/` | 247 |
| S6 | 233, 234, 235, 248 |
| S7 | 249; the name `res` that card 213 would have added is `result` |

## Every file of the group

The files of `CHUNKS.md` that no card of this deck changes:

| File | Why |
| --- | --- |
| `src/substrate/models/model_capabilities.py` | gives the two old names to importers until pass 6 |
| `src/substrate/tools/tool.py` | the same for `ToolCancelled` |
| `tests/producer/test_producer_runs_from_declaration.py` | tests `ProducerFactory`, an alias that stays on the old path until pass 6 (card 070) |
| `tests/record/test_inspect.py` | done by 012 and 072; its `KindCount` covers an old projection under `view_at` |
| `tests/record/test_unsupported_frame_version.py` | done by 002 |
| `tests/runtime/test_lifecycle_structs.py` | its `EmbeddedRunFailed` is sample text (card 062) |
| `tests/runtime/test_subscription_index.py` | removed by 144 |
| `tests/test_exceptions.py` | done by 001 |
| UI `harness/fixtures/code/tools.py` | an old copy of a tools file shown to a model as text; it defines a `ToolCancelled` of its own |

The other 49 each have one card, in the table above.

## Gaps

1. **A Trigger on a lifecycle event has no new form.** The constructor asks that a Producer emit what a Trigger or Route listens to, or that `external` name it. `ProducerFailed`, `ProducerCancelled`, `RunStarted` and the like are emitted by the run, so every Trigger on one needs `external`: the session of substrate-ui (four kinds), conformance check 1, `test_cancel_producer.py`, the example `pipeline.py`. Card 158 marks `external` deprecated in favour of `input_producer`, which cannot emit a reserved kind. Pass 6 removes `external`; before that the constructor has to take a lifecycle event without being told. The plan does not name this, so no card here does it; cards 261 to 263 of `closing` do.
2. **A tool's progress** still enters through `Runtime.inject_event` (`tool_runner.py:49`). Its new form is an input Producer in every topology that runs tools, the session among them (card 229).
3. **`docs/tool-loop/tool-loop-agent.md`** names modules that earlier work removed: `substrate.adapters`, `CliResponder`, `full_suite`, `FULL_SUITE`, `topologies/tool_loop/{__init__,tools}.py`. Card 235 changes only the lines on running a topology.

## Left to later passes

- **The examples** use the old View form in six modules, the Fragment in four and bare functions as `when`. The plan's pass 4: "No example uses a deprecated form."
- **The session of substrate-ui** uses the old Views, the Fragment, `external`, `inject_event` and `Runtime.run`. The plan's pass 5 moves it.
- **The old module paths** still stand in 117 files after this deck: 62 under `tests/`, 31 in the examples, 15 under `research/`, 5 in the rest of `src/` and 4 in `scripts/`. They work until pass 6.
- **`Runtime(root).run(topology)`** stands in 90 files, 55 of them tests. It works until pass 6.
- **A bare function as a Trigger's `when`** stands in twelve files of `tests/` outside the examples: `test_command_line.py`, `record_topologies.py`, `test_blob_claim_check.py`, `test_inspect.py`, `test_record_read_model.py`, `test_replay.py`, `test_sidecar.py`, `pause_resume.py`, `typed_ensemble.py`, `test_builder_equivalence.py`, `test_typed_topology.py` and `typed_topology_negatives.py`; and in two that cards of `run` create, `tests/bus/test_open_bus.py` and `tests/topology/test_composition.py`. Pass 5 rewrites the tests.
- **Four tests of old projections** stay with the form they test until pass 6: `test_inspect.py`, `test_joins.py` (a View of payload dicts), `test_record_sources_agree.py` (counts by kind string, for which there is no event type) and `test_empty_view_subscription_rejected` in `test_robustness_failures.py`.
- **`Subscription` and `ViewShape`** stay, unused by the core's runs, for the old View form and `view_at`.

## Cross-package

Files that no list of `CHUNKS.md` gives to this group, and why a card changes each:

| File | Card | Named by |
| --- | --- | --- |
| `conformance/run_checks.py` | 212 | the gate on conformance |
| `test_cancel_producer.py`, `test_producer_timeout_error.py` | 217 | `DECK-run.md` |
| `topologies/__init__.py`, `best_of_n/`, `coding_flow/topology.py`, `code_review/topology.py`, `tool_loop/topology.py`, and the two tests of the loop | 223–225, 228 | `DECK-parts.md` S3, `DECK-run.md` |
| `research/swebench/solve_and_grade.py`, `solver/assemble.py`, `test_swebench_repair.py` | 226, 227 | the same |
| `test_blob_claim_check.py`, `record_topologies.py`, `test_input_isolation.py`, `robustness_topologies.py`, `test_failure_frames.py` | 230–232 | `DECK-parts.md` S3 |
| the five guides and `README.md` | 233–235 | `DECK-run.md`, `DECK-parts.md` |
| `pyproject.toml` | 236 | `DECK-record.md`, card 016 |
| `topology/topology.py`, `topology/__init__.py`, `topology/registration.py`, `src/substrate/__init__.py` | 244–246 | `DECK-run.md`, "Not done here" |
| UI `.importlinter`, `web/vocabulary/envelope_kinds.gen.ts` | 243, 239 | S2; the generator |
| `topologies/code_review/ci_configuration.py`, `docs/tool-loop/tool-loop-futures.md`, `tool-loop-tool-suite.md` | 247, 248 | the review; S6 |
| UI `scripts/baselines/names.json`, `private_imports.json` | 249 | the review; S7 |

For the cards that close the pass, `process/WORKING_AGREEMENT.md`: rows 62 to 64 (the Registration and the lowering), and the rows and paragraphs that name the four renamed errors (140, 153, 156, 206, 241, 244). `CHANGELOG.md` has no entry for the pass. `docs/api.md` still gives `RegistrationError` its meaning and needs nothing.

## Settlements

- **A form that stays until pass 6 is moved here only where the gate or an earlier deck asks.** Grounds: the plan's pass 3 gate asks that each old form be marked deprecated, not that nobody use it; its passes 4 and 5 name the examples, the packages that leave, `tests/`, `research/`, `scripts/` and substrate-ui as their own. In a file a card changes, the View, the Fragment and the Registration all move; imports and `Runtime.run` move where the card already edits those lines, and throughout `conformance/` and `topologies/`.
- **The `Registration` is removed and not deprecated further.** Ground: the plan's table of internal concepts, "Removed". substrate-ui names it in tests, one script and a contract, and no product code imports it, so cards 237–243 move substrate-ui before the module goes.
- **An old error name in `models/` or `tools/` is marked deprecated in its module's docstring.** Ground: `docs/api.md` lists the package root only, and the code holds no comments below the top of a file.
- **`best_of_n_topology`** is the name of the loop. Ground: rule 17, one word for one thing; its neighbours are `code_review_topology`, `coding_flow_topology` and `tool_loop_topology`. `best_of_n_fragment` is a plain alias, like an old error name.
- **`substrate validate` has no search of its own.** Ground: rules 11 and 12; the constructor and `validate()` hold every refusal. Its note on a missing policy now prints, as F-CLI-3 asks.
- **Conformance check 6 expects one decision more on two runs**, because the outside event now comes from a Producer whose start is a decision (card 212).
- **Tests.** One test file is removed, `test_to_registration.py`, by card 244 with the method it tests, and that card gives the place of each of its cases. One check in `test_best_of_n_fragment.py`, that the loop is a `Fragment`, goes with the Fragment. No other check is lost.

## Checks made

- Reading each changed file whole with the Read tool corrected eight cards: one missed instance (`README.md:130`, card 235); line ranges that were 1 to 5 lines off (226, 227, 242, 243, 246); and earlier cards whose text a card quotes but did not name as prerequisites (236, 245, 246). No other old block, new block or instance changed. A script then compared each stated line range with the file at that place.
- After the review, cards 212, 213, 218, 220, 234, 237–242, 244 and 246 were corrected and 247–249 written; card 244 also quotes `topology/topology.py` as the corrected card 153 leaves it. The checks below were run again on the result.
- substrate-ui's `check_names.py` and `check_private_imports.py` were run from memory on the text the cards leave after 248 and after each of 237–246 and 261–267. Against the baselines card 249 writes, neither finds anything, and no count rises but `PerKey.fn`, which moved.
- A script read cards 001–267 in their build order and compared each old block with the text of its file, held in memory, as the cards before it leave it. Each old block of this deck occurs once. The script wrote nothing into either tree and no card.
- The final text of each of the 72 Python files this deck changes was given, from memory, to `ruff format` and `ruff check` with its repository's settings. No finding is left.
- The content assertions that read single files with `grep` were run on those texts, each as its card leaves them, in `sh` and in `zsh`, and hold. After the deck no file under `src`, `tests`, `research` or `scripts` holds a name of the Registration.
- `mypy --strict` passes on a small file typed for the purpose, with the shapes of the library's parts: the probe's `defstruct` types and Predicates, a `Predicate` made from a named function and from `Join.ready`, `topology_producer` with `record_root=Path`, `input_producer`, and a `kind_buffer` under a `StrEnum` name.
- The tests the cards run pass today: 1,271 passed and 4 skipped in substrate's `tests/`, 172 passed and 4 skipped in `research/tests/swebench`, 59 passed in the ten test files of substrate-ui, whose 44 import contracts hold.

No card was applied to any tree. The new code has not been run, and `mypy` has not read it inside the library.

While the cards were being checked, a `uv run` in the substrate-ui worktree replaced its `.venv` with an empty one for Python 3.12. `bash scripts/install-local-substrate.sh` made it again, on Python 3.14.4, with the substrate of `c29702a5`; card 249 runs the same script. No tracked file changed.
