# DECK: pass 1, chunk 2 — the remaining rows and the missing descriptions

*2026-12-17. Checklist items A, B4 and C. Written against substrate `fbddbee4` (cards 001–228 built). Card numbers 621–669 of the block 621–680; 670–680 are not used. Cards 660–669 were added on 2026-12-17 to correct the second-half review (`REVIEW-2026-12-17-second-half.md`), typed with the Write tool, each file they change read in full at `fbddbee4`. Every card was typed by this supervisor; no program wrote, laid out or filled any part of one, and no other agent was started. No source file was edited, no card was applied to any tree, and `process/BLACKBOARD.md` was not written.*

**State: 49 cards written (621–669).**

**Correction under K3.** While this deck was first written, short Python scripts and `sed -i` were run on nine card files to patch prerequisites, line counts and notes after search S4 found new earlier cards: 621, 623, 624, 626, 629, 631, 634 (Python) and 626, 643, 653 (`sed`). K3 forbids that. Each of the nine was then rewritten whole with the Write tool, typed, with the content it should hold. No program touched a card file after that, and none touched 656–659.

## What the block covers

1. Rows 499 and 500 of `DECK-chunk-2-conformance-installation-evaluation.md`: the last three `research/` importers of `substrate.evaluation.assay_format` (621, 622).
2. Rows R-a and R-b of `DECK-chunk-2-record.md`: the registry row and the import contracts for `substrate/record/exceptions.py` (623, 624).
3. Group 3: every module of the second half of `src/substrate/` with no module docstring and no card that gives it one (625–628).
4. Group 4: the research files listed under "Seen outside the chunk" in the conformance deck, and every other `research/`, `tests/` or `scripts/` module whose docstring cites a sprint, stage, wave, round, §, decision or amendment, or that has no docstring (629–655), and the docstrings that cite a review finding by number (656–659).
5. Group 5, from the second-half review: the Producer body type restated in four examples (660, 661), and sixteen docstrings that cite a card id, an audit finding, a review crack, a research item or a missing path (662–669).

## Inventory

### Governing documents read in full

`DIRECTIONS-2026-12-16.md`, `PROCESS-2026-12-16-pass-to-sprint-cards-r4.md`, `../sdd-kit-3/templates/SPRINT_CARD.md`, `../sdd-kit-3/AGENTS.md`; "Settled" of `DECK-chunk-1.md` (lines 431–451) and its sections "What the next card-writing session reads first" and "Cards 154–228" (lines 743–765); `DECK-chunk-2-conformance-installation-evaluation.md`; `DECK-chunk-2-record.md`; `DECK-chunk-2-testing-support.md`; cards 485, 489, 494, 498 (form), 339 and 358 in full; the scope and prerequisites of 340–357; the steps of 014, 270, 350, 351, 352, 354, 361, 467, 487, 501, 505, 506, 509–512, 514, 519–522, 524, 531, 574 and 584 (each read where it changes a file a card here changes).

### Files a card here changes, each read in full

Group 1: `research/swebench/confirmatory.py` (397), `research/scripts/assay_swebench_confirmatory.py` (416), `research/tests/assay/test_run_suite_with_salvage.py` (401). Group 2: `process/WORKING_AGREEMENT.md` (413), `pyproject.toml` (291). Group 3: `src/substrate/testing_support/` `background_task_start.py` (10), `claude_harness_lines.py` (48), `claude_token_texts.py` (6), `exception_repr_sites.py` (16), `harness_stream_replay.py` (18), `runtime_faults.py` (35), `time_budget.py` (21), `tool_argument_tables.py` (28). Group 4: the 61 files of the table below, each read in full with `cat -n` before its card was written.

Read at one fact: `importlinter/contracts/layers.py` lines 20–21 (`:` is the non-independent layer delimiter), for 624.

### Searches, at `fbddbee4`, from the substrate root

**S1, group 3.** For each `git ls-files` path under `src/substrate/{examples,testing_support,record,models,topologies,cli,tools,conformance,installation,evaluation}/*.py`, `ast.get_docstring` of the module; print `NONE` where it is `None`. 35 files print. Then, for each, the cards 229–498 that list it under "Files created" or "Files modified" (`sed -n '/### Files created/,/### Content assertions/p'` of each card, `grep -F "<path>\`"`). Every file has a card except eight in `testing_support/` (table G3). Those eight were left by Settled T3 of `DECK-chunk-2-testing-support.md`, whose revisit condition this block meets.

**S2, group 4, no docstring.** The same `ast.get_docstring` test over `git ls-files 'research/*.py' 'tests/*.py' 'scripts/*.py'`: 37 files print `NONE`.

**S3, group 4, citations.** Over the same files, each module docstring matched case-insensitively against `\bsprints? [0-9]|\bsprint\b|\bstages? [0-9]|\bwaves?\b|\bround [0-9]|§|\bdecision|\bamendment|\bamended`, then a wider pass adding `\bstage|\bround|\bphase[- ]?[0-9]|\bD-[0-9]+|\bK[0-9]{3}\b|review #`, with each hit printed in 90 characters of its context and read. Kept as citations (Settled G2): "Sprint"/"sprint-by-sprint" (`test_assay_coding.py`, `test_assay_realmodel.py`, `research/swebench/solver/__init__.py`), "Wave-0" (`research/swebench/suite.py`), "round-3 fold" (`research/assay/preregistration.py`), "D-8"/"D-5" (`scripts/gen_topology_records.py`, `tests/examples/test_topology_pressure.py`, `tests/examples/test_topology_replay.py`), "Phase-8 item N" (`tests/kernel/test_inject_event.py`, `tests/agents/tool_loop/test_tool_progress.py`), the kernel card ids K267, K268, K340, K348, K354, and "pre-stage-6" (`tests/support/frozen_model_calls.py`). 16 files. Not kept: "decisions" in its plain sense (`tests/examples/test_code_evolution.py`, `tests/record/test_inspect.py`), "round-robin", "round-trips", "correction round", "staged" (plain senses). "review #N" is kept as a citation too (Settled G3): 8 more files, 24 in all.

**S4, earlier cards on the same files.** For each file a card here changes, every card 229–620 present on 2026-12-17 that names it under "Files created" or "Files modified" (same `sed`/`grep` as S1). Hits, each read and named as a prerequisite where it applies: 350, 351, 352, 354 (record tests), 361, 467, 487, 493–496, 501, 505, 506, 509–512, 514, 519–522, 524, 531, 574, 584. None changes a docstring line a card here quotes. Cards 499–620 were being written by other supervisors during this session; the search was rerun after the last card here was written.

**S5, baseline.** At `fbddbee4`: `ruff check`, `ruff format --check` exit 0 on the three group-1 files and the eight group-3 files; `mypy` exit 0 on the eight group-3 files; `lint-imports` 8 kept, 0 broken; pytest on every test file named in cards 621–659 passed; `ruff check` and `ruff format --check` exit 0 on the eight files of 656–659 (skips only where a card says so).

### Instances

| Id | Path | What | Card |
| --- | --- | --- | --- |
| I23 | `research/swebench/confirmatory.py:15` | imports `substrate.evaluation.assay_format` | 621 |
| I24 | `research/scripts/assay_swebench_confirmatory.py:22` | same | 621 |
| I25 | `research/tests/assay/test_run_suite_with_salvage.py:16` | same | 622 |
| R-a | `process/WORKING_AGREEMENT.md:88` | names only `substrate/exceptions.py` for the error types | 623 |
| R-b | `pyproject.toml:197, 214–215` | the contracts do not name `substrate.record.exceptions` | 624 |
| G3-1 | `src/substrate/testing_support/background_task_start.py` | no docstring | 625 |
| G3-2 | `src/substrate/testing_support/claude_harness_lines.py` | no docstring | 626 |
| G3-3 | `src/substrate/testing_support/claude_token_texts.py` | no docstring | 627 |
| G3-4 | `src/substrate/testing_support/exception_repr_sites.py` | no docstring | 627 |
| G3-5 | `src/substrate/testing_support/harness_stream_replay.py` | no docstring | 626 |
| G3-6 | `src/substrate/testing_support/runtime_faults.py` | no docstring | 628 |
| G3-7 | `src/substrate/testing_support/time_budget.py` | no docstring | 628 |
| G3-8 | `src/substrate/testing_support/tool_argument_tables.py` | no docstring | 625 |
| G4-1 | `research/swebench/confirmatory.py` | no docstring | 629 |
| G4-2 | `research/tests/assay/case_results.py` | no docstring | 629 |
| G4-3 | `research/tests/assay/test_assay_report_arm_fields.py` | no docstring | 630 |
| G4-4 | `research/tests/assay/test_assay_report_unpublishable.py` | no docstring | 630 |
| G4-5 | `research/tests/assay/test_assay_coding.py:3` | "Sprint (review cracks 1, 2, 6)" | 631 |
| G4-6 | `research/tests/assay/test_assay_realmodel.py:8` | "the Sprint-1 review" | 631 |
| G4-7 | `research/swebench/solver/__init__.py:10` | "Built sprint-by-sprint under SDD" | 632 |
| G4-8 | `research/swebench/suite.py:12` | "the Wave-0-carry discipline" | 632 |
| G4-9 | `research/assay/preregistration.py:21` | "the roadmap round-3 fold" | 633 |
| G4-10 | `scripts/gen_topology_records.py:11` | "D-8 log-equivalence" | 633 |
| G4-11 | `tests/examples/test_topology_pressure.py:6` | "D-8 log-equivalent" | 634 |
| G4-12 | `tests/examples/test_topology_replay.py:3,6` | "Phase-2", "S-11", "D-5", "A1.1" | 634 |
| G4-13 | `tests/kernel/test_inject_event.py:8` | "Phase-8 item 7" | 635 |
| G4-14 | `tests/agents/tool_loop/test_tool_progress.py:3` | "Phase 8 item 8" | 635 |
| G4-15 | `tests/agents/models/test_command_line_prompt_on_standard_input.py:3` | "K348" | 636 |
| G4-16 | `tests/agents/models/test_command_line_and_ollama_responders.py` | no docstring | 636 |
| G4-17 | `tests/kernel/test_append_at_rest.py:3` | "K340" | 637 |
| G4-18 | `tests/kernel/test_cancel_before_start.py:3` | "K354" | 637 |
| G4-19 | `tests/kernel/test_input_isolation.py:3` | "K267" | 638 |
| G4-20 | `tests/record/test_read_range.py:3` | "K268" | 638 |
| G4-21 | `tests/support/frozen_model_calls.py:3–4` | "pre-stage-6", "card 407c" | 639 |
| G4-22 | `tests/support/model_call_stubs.py` | no docstring | 639 |
| G4-23 | `tests/agents/models/test_command_line_responder_errors.py` | no docstring | 640 |
| G4-24 | `tests/agents/models/test_ollama_reasoning_effort.py` | no docstring | 640 |
| G4-25 | `tests/agents/models/test_ollama_request.py` | no docstring | 641 |
| G4-26 | `tests/agents/models/test_ollama_stream_tools.py` | no docstring | 641 |
| G4-27 | `tests/agents/models/test_responder_protocol.py` | no docstring | 642 |
| G4-28 | `tests/agents/models/test_stream_parsers_reasoning.py` | no docstring | 642 |
| G4-29 | `tests/agents/patterns/test_best_of_n_fragment.py` | no docstring | 643 |
| G4-30 | `tests/agents/patterns/test_best_of_n_join.py` | no docstring | 643 |
| G4-31 | `tests/agents/patterns/test_code_review_join.py` | no docstring | 644 |
| G4-32 | `tests/agents/test_token_count.py` | no docstring | 644 |
| G4-33 | `tests/agents/tool_loop/test_parse_tool_call.py` | no docstring | 645 |
| G4-34 | `tests/agents/tool_loop/test_tool_output_caps.py` | no docstring | 645 |
| G4-35 | `tests/agents/tools/test_background_task_table.py` | no docstring | 646 |
| G4-36 | `tests/agents/tools/test_file_tools.py` | no docstring | 646 |
| G4-37 | `tests/examples/code_evolution_task.py` | no docstring | 647 |
| G4-38 | `tests/kernel/robustness_topologies.py` | no docstring | 647 |
| G4-39 | `tests/kernel/test_error_hierarchy.py` | no docstring | 648 |
| G4-40 | `tests/kernel/test_record_runs.py` | no docstring | 648 |
| G4-41 | `tests/kernel/test_robustness_failures.py` | no docstring | 649 |
| G4-42 | `tests/kernel/test_robustness_storage_and_cooldown.py` | no docstring | 649 |
| G4-43 | `tests/kernel/test_run_finalised_is_terminal.py` | no docstring | 650 |
| G4-44 | `tests/record/support.py` | no docstring | 650 |
| G4-45 | `tests/record/test_read_first_envelope.py` | no docstring | 651 |
| G4-46 | `tests/record/test_runs_on_a_record.py` | no docstring | 651 |
| G4-47 | `tests/support/best_of_n_parts.py` | no docstring | 652 |
| G4-48 | `tests/support/host_tools.py` | no docstring | 652 |
| G4-49 | `tests/support/pause_resume.py` | no docstring | 653 |
| G4-50 | `tests/support/python_home.py` | no docstring | 653 |
| G4-51 | `tests/support/tool_argument_suite.py` | no docstring | 654 |
| G4-52 | `tests/support/trigger_firings.py` | no docstring | 654 |
| G4-53 | `tests/support/typed_ensemble.py` | no docstring | 655 |
| G4-54 | `research/swebench/solver/docker_test_runner.py:13` | "review #67" | 656 |
| G4-55 | `research/swebench/solver/records.py:8` | "review #57 / #58" | 656 |
| G4-56 | `research/swebench/solver/repair.py:11` | "review #59" | 657 |
| G4-57 | `research/swebench/solver/select_regression.py:3,6,12,23` | "review #65", "review #69" | 657 |
| G4-58 | `research/tests/swebench/solver/test_swebench_select_regression.py:3` | "review #65" | 658 |
| G4-59 | `scripts/_deprecated/regression_seam_smoke.py:3` | "review #69" | 658 |
| G4-60 | `tests/command_line/test_failure_surfacing.py:3` | "review #19 DX-1, CLI-1" | 659 |
| G4-61 | `tests/record/test_blob_path_traversal.py:3` | "review #20" | 659 |
| A-1 | `src/substrate/examples/adversarial_pair.py:44` | `_Body = Callable[[Any], AsyncIterator[Any]]` | 660 |
| A-2 | `src/substrate/examples/conversation/engine.py:61–62` | `_Body = …`, `_Factory = Callable[[], _Body]` | 661 |
| A-3 | `src/substrate/examples/recursive_decomposition.py:38` | `_Body = Callable[[Any], AsyncIterator[Any]]` | 660 |
| A-4 | `src/substrate/examples/research_sweep.py:33` | `_Body = Callable[[Any], AsyncIterator[Any]]` | 661 |
| B-1 | `tests/kernel/test_declaration_state_shared.py:3–13` | "Card 388", "Card 365" | 662 |
| B-2 | `tests/kernel/test_subscription_index.py:3–14` | "card 370" | 662 |
| B-3 | `tests/agents/models/test_metadata_probes.py:3–15` | "Card 402", "the card-400 finding" | 663 |
| B-4 | `tests/agents/models/test_ollama_connection.py:3–4` | "card A12" | 663 |
| B-5 | `tests/kernel/test_producer_timeout_error.py:3–10` | "lens audit F014", a scratchpad probe | 664 |
| B-6 | `tests/kernel/test_robustness_ingestion.py:3–6` | "Priority-1", "the external-review findings" | 664 |
| B-7 | `tests/agents/patterns/test_coding_gate_kills_its_group.py:3–8` | "lens audit F176" | 665 |
| B-8 | `tests/record/test_read_last_envelope.py:3` | "lens audit F310" | 665 |
| B-9 | `research/assay/coding.py:3–27` | "review cracks 1, 2, 6", "crack 5" | 666 |
| B-10 | `research/assay/statistics.py:3–25` | "external-review folds", "crack 4", "crack 3" | 666 |
| B-11 | `research/assay/agency.py:3–18` | "RESEARCH R-13/R-16" | 667 |
| B-12 | `research/tests/assay/test_agency.py:3–10` | "RESEARCH R-13/R-16" | 667 |
| B-13 | `research/scripts/agency_assay.py:4–17` | "RESEARCH R-13" | 668 |
| B-14 | `research/scripts/assay_workspace_gate.py:3–10` | "Step-1 anti-fake gate" | 668 |
| B-15 | `tests/examples/conversation/test_score_command.py:3` | names `python -m examples.conversation.score`, a missing path | 669 |
| B-16 | `research/tests/assay/test_assay_stats.py:3–8` | "the external review" | 669 |

Rows A-1 to A-4 and B-1 to B-16 come from the second-half review of 2026-12-17, not from searches S1–S4: `git grep -n '_Body = Callable' -- src/substrate/examples` at `fbddbee4` prints the four A rows; the B rows were named by the reviewer, and each file was read in full before its card was written.

`research/assay/cells.py` (named in the conformance deck's "Seen outside the chunk" for its multi-paragraph docstring naming "the substrate-ui server") prints neither `NONE` nor a citation in S2 and S3; its docstring is several paragraphs but cites no history, so it is not an instance under this block's concern (Settled G4).

### Order

Group 1 needs 485 and, for 621's line count, 531. Group 2 needs 358 (623) and 339, 358, 361 (624). Groups 3 and 4 touch no import line; each card runs after every earlier card that changes the same file (column "Prerequisites"), so it quotes the file as that card leaves it.

## The cards

| Card | Slug | Kind | Files | Prerequisites |
| --- | --- | --- | --- | --- |
| 621 | retarget-confirmatory-runner-and-script | retarget | `research/swebench/confirmatory.py`, `research/scripts/assay_swebench_confirmatory.py` | 485, 531 |
| 622 | retarget-run-suite-with-salvage-test | retarget | `research/tests/assay/test_run_suite_with_salvage.py` | 485; 488–498, 621 |
| 623 | registry-names-the-record-exceptions-home | retarget (docs) | `process/WORKING_AGREEMENT.md` | 358, 467, 584 |
| 624 | import-contracts-name-record-exceptions | retarget (config) | `pyproject.toml` | 339, 358, 361, 487 |
| 625 | background-task-start-and-tool-argument-tables-docstrings | docstring | `testing_support/background_task_start.py`, `testing_support/tool_argument_tables.py` | none |
| 626 | claude-harness-lines-and-harness-stream-replay-docstrings | docstring | `testing_support/claude_harness_lines.py`, `testing_support/harness_stream_replay.py` | 574 |
| 627 | claude-token-texts-and-exception-repr-sites-docstrings | docstring | `testing_support/claude_token_texts.py`, `testing_support/exception_repr_sites.py` | none |
| 628 | runtime-faults-and-time-budget-docstrings | docstring | `testing_support/runtime_faults.py`, `testing_support/time_budget.py` | none |
| 629 | confirmatory-and-case-results-docstrings | docstring | `research/swebench/confirmatory.py`, `research/tests/assay/case_results.py` | 621, 531, 493 |
| 630 | report-arm-fields-and-unpublishable-tests-docstrings | docstring | `research/tests/assay/test_assay_report_arm_fields.py`, `…/test_assay_report_unpublishable.py` | 495, 496 |
| 631 | assay-coding-and-assay-realmodel-tests-docstrings | docstring | `research/tests/assay/test_assay_coding.py`, `…/test_assay_realmodel.py` | 494, 524 |
| 632 | swebench-solver-package-and-swebench-suite-docstrings | docstring | `research/swebench/solver/__init__.py`, `research/swebench/suite.py` | none |
| 633 | preregistration-and-gen-topology-records-docstrings | docstring | `research/assay/preregistration.py`, `scripts/gen_topology_records.py` | none |
| 634 | topology-pressure-and-topology-replay-tests-docstrings | docstring | `tests/examples/test_topology_pressure.py`, `tests/examples/test_topology_replay.py` | 519, 520 |
| 635 | inject-event-and-tool-progress-tests-docstrings | docstring | `tests/kernel/test_inject_event.py`, `tests/agents/tool_loop/test_tool_progress.py` | none |
| 636 | command-line-standard-input-and-responders-tests-docstrings | docstring | `tests/agents/models/test_command_line_prompt_on_standard_input.py`, `…/test_command_line_and_ollama_responders.py` | 505 |
| 637 | append-at-rest-and-cancel-before-start-tests-docstrings | docstring | `tests/kernel/test_append_at_rest.py`, `tests/kernel/test_cancel_before_start.py` | 352 |
| 638 | input-isolation-and-read-range-tests-docstrings | docstring | `tests/kernel/test_input_isolation.py`, `tests/record/test_read_range.py` | 354 |
| 639 | frozen-model-calls-and-model-call-stubs-docstrings | docstring | `tests/support/frozen_model_calls.py`, `tests/support/model_call_stubs.py` | 521 |
| 640 | command-line-responder-errors-and-ollama-reasoning-effort-tests-docstrings | docstring | `tests/agents/models/test_command_line_responder_errors.py`, `…/test_ollama_reasoning_effort.py` | 506, 509 |
| 641 | ollama-request-and-ollama-stream-tools-tests-docstrings | docstring | `tests/agents/models/test_ollama_request.py`, `…/test_ollama_stream_tools.py` | 509, 510 |
| 642 | responder-protocol-and-stream-parsers-reasoning-tests-docstrings | docstring | `tests/agents/models/test_responder_protocol.py`, `…/test_stream_parsers_reasoning.py` | 511, 512 |
| 643 | best-of-n-fragment-and-join-tests-docstrings | docstring | `tests/agents/patterns/test_best_of_n_fragment.py`, `…/test_best_of_n_join.py` | none |
| 644 | code-review-join-and-token-count-tests-docstrings | docstring | `tests/agents/patterns/test_code_review_join.py`, `tests/agents/test_token_count.py` | 514 |
| 645 | parse-tool-call-and-tool-output-caps-tests-docstrings | docstring | `tests/agents/tool_loop/test_parse_tool_call.py`, `…/test_tool_output_caps.py` | none |
| 646 | background-task-table-and-file-tools-tests-docstrings | docstring | `tests/agents/tools/test_background_task_table.py`, `…/test_file_tools.py` | none |
| 647 | code-evolution-task-and-robustness-topologies-docstrings | docstring | `tests/examples/code_evolution_task.py`, `tests/kernel/robustness_topologies.py` | none |
| 648 | error-hierarchy-and-record-runs-tests-docstrings | docstring | `tests/kernel/test_error_hierarchy.py`, `tests/kernel/test_record_runs.py` | 350 |
| 649 | robustness-failures-and-storage-tests-docstrings | docstring | `tests/kernel/test_robustness_failures.py`, `…/test_robustness_storage_and_cooldown.py` | 351 |
| 650 | run-finalised-is-terminal-and-record-support-docstrings | docstring | `tests/kernel/test_run_finalised_is_terminal.py`, `tests/record/support.py` | none |
| 651 | read-first-envelope-and-runs-on-a-record-tests-docstrings | docstring | `tests/record/test_read_first_envelope.py`, `…/test_runs_on_a_record.py` | none |
| 652 | best-of-n-parts-and-host-tools-docstrings | docstring | `tests/support/best_of_n_parts.py`, `tests/support/host_tools.py` | none |
| 653 | pause-resume-and-python-home-support-docstrings | docstring | `tests/support/pause_resume.py`, `tests/support/python_home.py` | none |
| 654 | tool-argument-suite-and-trigger-firings-docstrings | docstring | `tests/support/tool_argument_suite.py`, `tests/support/trigger_firings.py` | none |
| 655 | typed-ensemble-docstring | docstring | `tests/support/typed_ensemble.py` | 522 |
| 656 | docker-test-runner-and-solver-records-docstrings | docstring | `research/swebench/solver/docker_test_runner.py`, `…/records.py` | none |
| 657 | solver-repair-and-select-regression-docstrings | docstring | `research/swebench/solver/repair.py`, `…/select_regression.py` | 563 |
| 658 | select-regression-test-and-regression-seam-smoke-docstrings | docstring | `research/tests/swebench/solver/test_swebench_select_regression.py`, `scripts/_deprecated/regression_seam_smoke.py` | none |
| 659 | failure-surfacing-and-blob-path-traversal-tests-docstrings | docstring | `tests/command_line/test_failure_surfacing.py`, `tests/record/test_blob_path_traversal.py` | none |
| 660 | producer-body-type-in-adversarial-pair-and-recursive-decomposition | fold | `examples/adversarial_pair.py`, `examples/recursive_decomposition.py` | 269, 566, 277, 571 |
| 661 | producer-body-type-in-conversation-engine-and-research-sweep | fold | `examples/conversation/engine.py`, `examples/research_sweep.py` | 239, 568, 572 |
| 662 | declaration-state-shared-and-subscription-index-tests-docstrings | docstring | `tests/kernel/test_declaration_state_shared.py`, `tests/kernel/test_subscription_index.py` | none |
| 663 | metadata-probes-and-ollama-connection-tests-docstrings | docstring | `tests/agents/models/test_metadata_probes.py`, `…/test_ollama_connection.py` | 504, 503 |
| 664 | producer-timeout-error-and-robustness-ingestion-tests-docstrings | docstring | `tests/kernel/test_producer_timeout_error.py`, `tests/kernel/test_robustness_ingestion.py` | none |
| 665 | coding-gate-kills-its-group-and-read-last-envelope-tests-docstrings | docstring | `tests/agents/patterns/test_coding_gate_kills_its_group.py`, `tests/record/test_read_last_envelope.py` | none |
| 666 | assay-coding-and-assay-statistics-docstrings | docstring | `research/assay/coding.py`, `research/assay/statistics.py` | none |
| 667 | assay-agency-and-agency-test-docstrings | docstring | `research/assay/agency.py`, `research/tests/assay/test_agency.py` | none |
| 668 | agency-assay-and-assay-workspace-gate-scripts-docstrings | docstring | `research/scripts/agency_assay.py`, `research/scripts/assay_workspace_gate.py` | 527 |
| 669 | score-command-and-assay-stats-tests-docstrings | docstring | `tests/examples/conversation/test_score_command.py`, `research/tests/assay/test_assay_stats.py` | none |

Paths under `testing_support/` are under `src/substrate/`; paths under `examples/` are under `src/substrate/`. Deck order is the table's order. Numbers 670–680 are not used. Cards built at `fbddbee4` that changed a file of 662–669 (080, 086, 088, 100) are named in each card's header.

## Coverage

Every instance in the inventory table has exactly one card, named in its last column; no card covers an instance outside it.

## Settled

Each on the three grounds of `../sdd-kit-3/AGENTS.md` "Resolve-and-record". Chunk 1's Settled 1–16 bind these cards.

- **G1. A module with no docstring is an instance.** Decision: the eight `testing_support/` modules and the 37 `research/`/`tests/`/`scripts/` modules with no docstring each get one sentence. Grounds: project — the task for this block names "has none" as the concern, which is the revisit condition of Settled T3 of `DECK-chunk-2-testing-support.md`; chunk 1 Settled 5 and 9; plan gate "Every module docstring opens with one plain sentence"; SDD — one concept per card; practice — PEP 257. Revisit never.
- **G2. What counts as a citation.** Decision: a sprint, stage, wave, round, §, decision or amendment cited in any spelling counts: "Sprint-1", "sprint-by-sprint", "Wave-0", "round-3", "pre-stage-6"; a kernel card id (K267 and the like) is a sprint id; "Phase-8 item N" names a stage of an old plan; "D-5" and "D-8" are product-spec decision ids. The words in their plain senses ("round-robin", "a correction round", "decisions" of an algorithm) do not count. Grounds: project — direction 4 ("the comments name patterns"), and the gap-B search of `DECK-chunk-1.md`, which required a number right after the word and so missed these; SDD — the instance list comes from reading each hit; practice — n/a. Revisit never.
- **G3. "review #N" is carded.** Decision: a docstring that cites a review finding by number cites project history, as a sprint number does. The eight files (`research/swebench/solver/docker_test_runner.py`, `records.py`, `repair.py`, `select_regression.py`; `research/tests/swebench/solver/test_swebench_select_regression.py`; `scripts/_deprecated/regression_seam_smoke.py`; `tests/command_line/test_failure_surfacing.py`; `tests/record/test_blob_path_traversal.py`) each get one sentence, in cards 656–659 (rows G4-54 to G4-61). Grounds: project — the coordinator's ruling of 2026-12-17, after this deck's first version had left them as rows; direction 4 (the comments name patterns); SDD — one concept per card; practice — PEP 257. Revisit never.
- **G4. A long docstring without a citation is not an instance.** Decision: `research/assay/cells.py` gets no card. Grounds: project — this block's concern is citation or absence; length alone is chunk 1's gap-B scope, which listed only files with citations; SDD — B2; practice — n/a. Revisit with the same condition as G3.
- **G5. Where a docstring goes when line 3 is blank.** Decision: insert the sentence after line 2 and keep the blank line under it. Where lines 3 and 4 are both blank, replace line 3 only when the next line is not a `def`, `class` or decorator (for example an `import`); one blank line then separates the docstring from the code. Where the next line is a `def`, `class` or decorator, insert after line 2 and keep both blank lines: `ruff format` requires two blank lines between a module docstring and a top-level definition, and one between a docstring and an `import` (probe 2026-12-17, `ruff format --check --stdin-filename x.py -` on typed text: one blank line before `def`, `class` or `@d` exits 1, two blank lines before `import` exits 1). Card 648 follows the second rule; card 645 the first. Grounds: project — `ruff format --check` is in every card; SDD — C4, the exact new lines; practice — PEP 257 and ruff's formatter. Revisit never.
- **G6. 624 places `substrate.record.exceptions` among the record modules.** Decision: between `substrate.record.blobstore` and `substrate.record.framing` in both contracts, as card 014 put `substrate.topology.exceptions` among the topology modules. Grounds: project — row R-b ("beside `substrate.topology.exceptions`, as chunk 1's card 014 did") and the order of each list; SDD — one concept; practice — import-linter treats `:` siblings as non-independent (`importlinter/contracts/layers.py`, `_NON_INDEPENDENT_LAYER_DELIMITER`), so the module may import `substrate.exceptions`. Revisit never.

- **G7. What a restated body factory type folds onto.** Decision: `_Factory = Callable[[], _Body]` in `examples/conversation/engine.py` becomes `Callable[[], Body[Any, Any]]` at its one use (`instrument`'s `factory`), the type `substrate.producer` gives a Producer's body factory (`Producer.state: Callable[[], Body[In, Out]] | None`). `substrate.producer` names no alias for it, and pass 1 adds no public name to the Producer module. Grounds: project — the review's correction A ("the producer's factory type for `_Factory`"); cards 403 and 404, which fold `_Body` onto `Body[Any, Any]`; SDD — one concept per card; practice — PEP 484, a generic Protocol parameterised at the use. Revisit if a later pass gives the Producer module a named factory type.
- **G8. A citation of an audit finding, a review crack or a research item is carded.** Decision: "lens audit F176", "crack 4", "external-review findings", "RESEARCH R-13", "Card 402" and "card A12" cite project history as "review #N" does (G3) and a card id does (G2); the sixteen files of rows B-1 to B-16 each get one sentence (662–669). Grounds: project — the second-half review of 2026-12-17; direction 4; SDD — one concept per card; practice — PEP 257. Revisit never.

## Checklist C on 660–669

- C1, C3: one paragraph, one property; two files a card.
- C2: every template section is filled; each signal contract reads "None — behavior-preserving".
- C4, C13: every old line is quoted from the file read in full at `fbddbee4`, with line numbers as the named earlier cards leave it (269, 566, 277, 571 for 660; 239, 568, 572 for 661; 503, 504 for 663; 527 for 668); every line count was checked on scratch copies.
- C5: no card creates a path.
- C7, C11: every assertion is `sed`, `grep`, `test` or `sh -c` and passes on exit 0; no `wc` stands alone.
- C8: each card runs the tests that import its files, `ruff check` and `ruff format --check` on them, `mypy` on the `src/substrate` files and their callers (660, 661), and `py_compile` where no test imports a script (668).
- C9, C12: no record changes by design; no test is removed or skipped.

## Checklist C on 621–659

- C1, C3: one paragraph, one property; at most two files a card (622, 623, 624 and 655 change one).
- C2: every template section is filled; each signal contract reads "None — behavior-preserving".
- C4: every old line is quoted from the file as read in full at `fbddbee4`, or as the named earlier card leaves it; every new line is given in full; every line count states the earlier cards' effect.
- C5: no card creates a path.
- C6: every named test file exists at `fbddbee4` and was run (S5).
- C7: every assertion is a `sed`, `grep`, `test`, `wc` or `python -c`.
- C8: each card runs the tests that are or import its files, `ruff check` and `ruff format --check` on them, `mypy` on changed `src/substrate` files (625–628), `lint-imports` only on 624, and `py_compile` where no test imports a script (621, 633).
- C9: no record changes by design.
- C11: every check passes on exit 0; no count of findings stands in for a check. 631 collects `test_assay_realmodel.py` with `--collect-only` instead of running it, because every test in it is marked `realmodel` and needs a live model, and a run that deselects them all exits 5.
- C12: no test is removed or skipped.
