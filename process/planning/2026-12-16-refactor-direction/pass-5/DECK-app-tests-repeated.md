# Deck: the repeated changes of the app's tests, cards 961–975

The files are every Python file under `tests/` of substrate-ui: the groups `app-tests-daemon` and `app-tests-session` of `CHUNKS.md`, and those earlier cards add. The cards are written against substrate-ui `c8944615` and take each file at the place cards 941 to 957 give it (`DECK-app-tests-layout.md`, "The map"). Each card is one change over many files (C3, direction 25), but for 963, 964, 970, 973 and 975, which change one or two. Numbers 976 to 985 are unused.

All are committed in substrate-ui and run in the order of their numbers, after 957 and 1003 and before 986. 974 and 975 were added after the review. 974 stands after 973 because it looks for the `resume_with` of 962 and changes files that 963 to 972 change, and before 986 because 1012 and 1016 quote or rewrite those files. 975 needs 857, 946 and 972, and stands before 998, which changes the same test.

**What is done and what is not.** The changes that repeat have their cards. The files that need a change of their own are listed at the end, and have none. No card has been applied, so the tests have not run on the new code.

## Concerns

1. No test uses a deprecated form of substrate.
2. Imports stand at the top (rule 9).
3. A helper that several files write again has one home (rules 7 and 12).
4. No `bool` by its place (rule 14), no error matched too broadly (rule 21), no `global` (rule 18), and a type where the code settles one (rule 16).
5. A description says what the file checks, with no history (rule 8).
6. The codes that no file breaks any more are on.
7. No test, case or assertion is lost.

## Searches

Run from the root of substrate-ui at `c8944615`.

**S1. The codes.** `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select <the standard's codes without INP001> tests`: 556 findings, the count of `DECK-app-scripts-b.md`.

| Code | Findings | Files | Card |
| --- | --- | --- | --- |
| `ANN401` | 262 | 94 | 971 settles 147; 115 in 59 files are left |
| `PLC0415` | 175 | 57 | 961 |
| `SLF001` | 63 | 20 | rows |
| `FBT001` | 24 | 18 | 966 |
| `D100` | 13 | 13 | 972 |
| `PT011` | 8 | 4 | 967 |
| `N806` | 3 | 1 | row |
| `ASYNC210` | 2 | 2 | 969 |
| `PLW0603` | 2 | 2 | 970 |
| `S110` | 2 | 2 | rows |
| `BLE001` | 1 | 1 | row |
| `D400` | 1 | 1 | 972 |

**S2. Imports inside functions.** The same command with `--select PLC0415`. Eleven are in `conftest.py`, changed by hand, and 164 in 56 files. The most: `test_server.py` 10, `test_substrate_tools_comprehension_real_model.py` 10, `test_app_cli_folder_115.py` 9, `test_chat_loop.py`, `test_session_end_stops_tasks.py` and `_serving.py` 6. A scan of the syntax trees found no import whose name the file binds to anything else at its top, and none that stands alone in a block.

**S3. `Runtime.resume`.** A scan for calls of `.resume(`: 48 calls in 33 files, all with `resume_event=`. `git grep -n 'resume_event='` finds 57 calls; the other nine give it to `turn_sync`, which is the app's own. The files:

`session_records.py` and `session_turns.py`, which are helpers; `test_delegate_standing_real_model`, `test_delegate_to_named_session`, `test_delegate_via_standing_session`, `test_language_lines`, `test_language_producer`, `test_language_view`, `test_compaction_clearing`, `test_compaction_counts_the_tools`, `test_compaction_follows_the_window`, `test_compaction_real_drivers`, `test_guidance_mid_session`, `test_history_by_reference`, `test_length_tone_controls`, `test_prompt_built_once`, `test_prompt_window`, `test_reminder_line_and_session_changed`, `test_session_compaction_real_model`, `test_session_open_fragments`, `test_model_thinking`, `test_parked_session_resumes`, `test_session_exit_no_model_call`, `test_session_producers`, `test_session_topology_failure_modes`, `test_session_topology_scripted_turns`, `test_session_topology_three_turns`, `test_settings_change`, `test_callers_hold`, `test_review`, `test_dellm`, `test_turn_predicate_budget`, `test_installed_substrate_boundary`. When 962 runs, card 1003 has put the call of the last one in `installed_substrate_probe.py`, whose imports carry `# noqa: E402`; the import that 962 adds carries it too.

**S4. The other deprecated forms.** `git grep -nE 'inject_event|append_at_rest|external=|baseline=|KindCount' -- 'tests/*.py'`, without what cards 444 to 450 take: `test_prompt_fragment_interrupt.py` and `test_server_session_interrupt.py:96` (963), `test_api_record_projection.py:69` and `test_parked_session_record_sources_agree.py` (964). `baseline=` in `test_environment_baseline.py` is a setting of the session, and stays. Outside the tests, `gen_demo_records.py:71` gives a Topology `baseline=`, and `test_server.py:156` asks for its value (975).

**S4a. `Runtime.run`.** A scan of the syntax trees for `.run(` on a `Runtime(...)` or on a name that holds one: 108 calls in 67 files, 85 direct and 23 on a name. Four of the names are used while the run goes on, and stay; 974 lists them. One direct call is in `test_installed_substrate_boundary.py`, which 1003 rewrites. The other 103, in 65 files, are 974's. The first writing of this deck did not search for this form; the review found it.

**S5. Warnings passed over.** `git grep -n 'ignore:' -- tests`: twelve files (968). `git grep -n 'warnings.warn'` finds no code that gives the warning.

**S6. History.** A scan of the descriptions for sprints, stages, cards, marks of decisions, reviews, dates and "Before:" found 237 files, and 13 have no description. Card 972 names 246: these, without the files earlier cards have mended or removed, and with the three a code or a moved fixture asks for. No test function bears a sprint's number; the numbers found are limits, sizes and status codes.

**S7. Helpers written again.** A scan compared the syntax trees of every function and class at the top of a file, with its name set aside: 184 copies in 61 groups. The program of 965 also sets the names of arguments and locals aside.

### Helpers

Counted with the matcher of card 965, which only read the files:

| Home | Copies at `c8944615` |
| --- | --- |
| `support/server_trace.py`: `trace_mark`, `trace_records`, `traced_refusals`, `TRACE` | 8, 6, and the two that `file_routes.py` and `reread.py` hold |
| `support/record_frames.py`: `read_frames`, `frames_of_kind`, `frame_fields` | 10, 11, 3 |
| `support/session_turns.py`: `record_events` (it stands), `last_reply` | 5, 4 |
| `support/git_commands.py`: `git`, `git_value` | 8, 4 |
| `support/serving.py`: `post`, `post_accepted`, `create_session` | 9, 4, 7 |
| `backend/sessions/conftest.py`: the fixture `compute_in_a_child` | 3, each a fixture its file takes unasked; a command of 965 replaces them, not its matcher |
| `support/file_routes.py`: `wait_for`; `support/tool_argument_calls.py`: `recorded_arguments` (both stand) | 1, 1 |
| `backend/conftest.py`: the fixtures `base` and `base_and_store` | 27 and 8, as card 617 leaves them |
| `topologies/session/model_drivers/conftest.py`: `cache` | 3 |
| `support/live_models.py`: `require_models` (969) | 13 |

`base` could not be matched today, because card 617 takes a line out of each copy first. Card 965 matches the form 617 leaves.

A second scan looked for functions that equal a form of 965 in all but their decorators. It found the three of `compute_in_a_child` and no other.

### The types

What the rules of 971 settle: `object` 78, `Topology` 27, `UserMessage | None` 24, `pytest.MonkeyPatch` 5, `tuple[Path, Topology]` 5, `SessionManifest` 3, `Iterator[None]` 3, `Path` 1, `UserMessage` 1. They are in 69 files.

## Cards

| Card | Slug | Kind | Files | Prerequisites |
| --- | --- | --- | --- | --- |
| 961 | the-tests-import-at-the-top | finish | `conftest.py`; 56 by program | 900, 941–957, 1003 |
| 962 | a-tests-later-turn-comes-from-the-sessions-input | retarget | 33 by program; one assertion; two pinned streams | 443, 446, 447, 887, 941–957, 961, 1003 |
| 963 | the-interrupt-in-a-small-topology-has-its-producer | retarget | `test_prompt_fragment_interrupt.py`, `test_server_session_interrupt.py` | 443, 444, 446, 448, 507, 637, 945, 951, 961 |
| 964 | two-tests-of-records-use-no-deprecated-form | retarget | two tests | 946, 957, 961 |
| 965 | a-helper-of-the-tests-is-written-once | fold | four new modules, six helpers; the copies by program, three by command | 617, 618, 941–957, 961, 962 |
| 966 | a-yes-or-no-in-a-test-is-given-by-its-name | finish | 18 by program | 604, 613, 618, 941–957 |
| 967 | a-test-names-the-refusal-it-expects | finish | four tests, eight places | 567, 941–957, 966 |
| 968 | a-test-passes-over-no-warning-nobody-gives | remove | twelve by command | 453, 941–957, 965 |
| 969 | a-live-test-asks-for-its-model-in-one-place | fold | one new module; ten by program, three by hand | 941–957, 961, 965 |
| 970 | a-sessions-number-in-a-test-is-counted | finish | two tests | 947, 954, 961, 965 |
| 971 | what-the-helpers-of-a-test-take-has-a-type | finish | 69 by program | 941–957, 961, 965, 969 |
| 972 | a-test-file-says-what-it-checks | docstring | 246 by program | 941–957, 963, 965, 967–971 |
| 973 | seven-codes-are-on-for-the-tests | finish | `ruff.toml` | 900, 940, 961, 966, 967, 969, 970, 972 |
| 974 | a-topology-of-a-test-runs-itself | retarget | 65 by program; four tests keep their Runtime | 941–957, 961–972, 1003 |
| 975 | a-demo-record-holds-no-baseline | retarget | `gen_demo_records.py`, `test_read_api.py` | 445, 446, 857, 946, 961, 964, 965, 972 |

## What differs

- **Two assertions changed (962, 963).** A message and an interrupt from outside had no Producer on the record, and have `session_input` now. The form names this.
- **Two pinned streams change by design (C9, 962):** `language_producer.frames.json` and `settings_change.frames.json`. The card proves that they gain the input Producer's events and lose nothing.
- **Eight expectations ask more than before (967).** Each names the words of the refusal, which is what `PT011` asks. The words are today's.
- **A topology of a test has no `baseline` (964).** No assertion read its value. The fallback of `session_records/views.py` to `RunStarted.baseline` is held by the test card 445 adds, and over HTTP by the one 975 adds.
- **The question about the baseline has a test of its own (975).** It was one assertion on `demo_solo_chat`. It is asked now, of both routes, about the `RunStarted` of a record from 5 December 2026.
- **`trace_records` gives an empty list when there is no trace (965),** where most copies raised.
- **A create in the test of the queue waits 30 seconds for its answer (965),** where its copy waited 60.
- **The reason of a skipped live test no longer begins with a name for the suite (969).**

## Gaps filled

| Gap | Filled so | Ground |
| --- | --- | --- |
| The names of the new modules in `tests/support/` | `server_trace.py`, `git_commands.py`, `live_models.py` | rule 7: each module of the folder is named for what it holds. The brief asks for homes there, and no document names them |
| Where a fixture that several files write goes | the `conftest.py` of the folder whose tests take it | the form, "Tests": "the `conftest.py` of a folder that has fixtures of its own" |
| When a copy goes | from three copies up, or when `tests/support/` holds it already | a pair is left to the writer who reads both files |
| How `tests/conftest.py` imports the app at its top | below the four variables, with `noqa: E402` | a code fact: the app reads its state root when it is imported; `quit_lock_holder.py` does the same |
| The text of each description | written here, from the one the file has | rule 8 |
| Whether `ANN401` waits for every file | the settled kinds go now, the rest are rows | the brief: what is left needs a reader |

## Files that need a change of their own

Places are under `tests/`; `t/s` stands for `topologies/session`. "Two subjects" is the list of `DECK-app-tests-layout.md`. "Private" names what the file reads or replaces inside the app. A number after `Any` is how many 971 leaves. A test of 70 lines or more is named with its length at `c8944615`. The table shows what the searches found; rules 14 and 21 in the bodies are for the writer who reads the file.

| File | What is wrong in it |
| --- | --- |
| `support/quit_daemon.py`, `support/quit_lock_holder.py` | `Any` 1 and 2 |
| `support/registry_build.py`, `support/sandbox.py` | `Any` 2 each |
| `support/model_call_stubs.py`, `support/slow_predicate.py`, `support/turn_threads.py` | `Any` 1 each |
| `support/serving.py` | `S110`: `wait_model_started` catches every error and passes |
| `fixtures/session_ci_topology.py` | `Any` 2; `ci_session_topology`, 71 lines |
| `command_line/session_records.py` | `Any` 1 |
| `command_line/test_bundle_verbs.py`, `command_line/test_bundle_wizard.py` | private `_bundles_root_cli`; one fixture written in both |
| `command_line/test_chat_last_reply.py` | private `_repl` 3, `_readline_with_interrupt` |
| `command_line/test_chat_slash_commands.py`, `command_line/test_session_verbs.py` | one fixture, `daemon_base`, written in both |
| `command_line/test_language_verb.py` | the driver `Scripted`, also in `test_language_lines.py` |
| `backend/applications/test_one_shot_runs_report.py` | `Any` 8; `BLE001`; five stand-ins for `Runtime` |
| `backend/application_services/test_program_owners.py` | private 27: it compares the insides of two objects |
| `backend/application_services/test_program_stop.py` | private `_one_shot_runs`; `Any` 1; `_stop` takes a flag |
| `backend/application_services/test_quit_clocks.py` | private `_session_topology_factory` 2 |
| `backend/application_services/test_quit_queued_turn.py`, `test_shutdown_interrupts_running_turn.py` | private `_session_topology_factory` |
| `backend/application_services/test_work_refused_while_stopping.py` | `Any` 1 |
| `backend/drivers/test_daemon_descriptor_bound.py` | two subjects; `Any` 2 |
| `backend/drivers/test_pty_routes.py` | `Any` 1 |
| `backend/runs/test_api_record_projection.py` | `Any` 3 |
| `backend/runs/test_read_api.py` | two subjects; `_topology_run` takes a flag |
| `backend/runs/test_runs_clear_during_start.py` | private `_forget_finished` |
| `backend/runs/test_server_topology_run.py` | `Any` 2; its held topology is also in `test_run_topology.py` |
| `backend/runs/test_server_topology_status.py` | a fixture `base` also in `test_server_topology_run.py` |
| `backend/test_daemon_open_file_limit.py` | private `_kern_maxfilesperproc` |
| `backend/test_handler_dispatch.py` | private `_refuse_foreign_host`; `Any` 1 |
| `backend/test_second_daemon_refused.py` | private `_process` of `QuitDaemon`, 5 |
| `backend/test_server_composition.py` | two subjects; a fixture `base` also in `test_server_security_boundary.py` |
| `backend/test_server_faults.py` | private `_DAEMON_DIR`, `_TOPOLOGIES_DIR` and the third folder; `Any` 1 |
| `backend/test_server_security_boundary.py` | two subjects; private `_MAX_BODY_BYTES` |
| `backend/test_server_signals.py` | `Any` 1 |
| `backend/sessions/test_continue_from.py` | `Any` 2 |
| `backend/sessions/test_esc_while_a_long_session_loads.py` | one test of 72 lines |
| `backend/sessions/test_language_answers.py` | one test of 144 lines |
| `backend/sessions/test_server_session_interrupt.py` | `S110`; `_wait_for_model_started` does what `wait_model_started` of `serving.py` does |
| `backend/sessions/test_server_session_list.py` | `N806`: `_SR` 3; reads the trace without `server_trace.py` |
| `backend/sessions/test_server_session_tags.py` | `Any` 1 |
| `backend/sessions/test_session_composite_cascade_delete.py`, `test_session_composite_cascade_end.py` | `_create_pair` in both, with another workspace |
| `backend/workspace/test_compare_one_file.py` | private `_scratch_index` |
| `backend/workspace/test_file_lines.py` | private `_whole_characters` |
| `backend/workspace/test_file_routes_listing.py` | one test of 78 lines |
| `backend/workspace/test_file_routes_search.py` | one test of 93 lines |
| `backend/workspace/test_file_routes_watch.py` | `Any` 3 |
| `backend/workspace/test_file_routes_write.py` | reads the text of a source file |
| `backend/workspace/test_hunks_any_encoding.py` | private `_decoded_hunks` |
| `backend/workspace/test_no_size_limit.py` | private `_MAX_BODY_BYTES` 2 |
| `backend/workspace/test_search_without_git.py`, `test_search_unsaved_buffers.py` | the helper `rows` in both |
| `backend/workspace/test_workspace_watch.py` | private `_workspace_snapshot`, `_workspace_changes`, 5 |
| `backend/workspace/test_workspace_write.py` | `_session` takes a flag; reads the text of a source file |
| `backend/workspace/test_write_temp_hidden.py` | private `_workspace_snapshot` |
| `scripts/test_check_baseline_gates.py` | a name `_secret` in the code it makes up; read whether it is meant |
| `scripts/test_installed_substrate_boundary.py` | one test of 166 lines |
| `scripts/test_read_trace.py` | the fixture `home`, 107 lines |
| `scripts/test_sync_kernel.py` | a stand-in whose `__init__` has 94 lines; `git` of its own, with a time limit |
| `t/s/test_native_streaming_frames.py` | the driver `_ScriptedOllama`, also in `test_respond_streaming_frames.py` |
| `t/s/test_harness_reasoning_frames.py` | `Any` 2; `_shape`, also in `test_respond_streaming_frames.py` |
| `t/s/test_prompt_vocabulary.py` | two subjects |
| `t/s/test_reply_and_return.py` | `Any` 1 |
| `t/s/test_session_topology_failure_modes.py` | `Any` 2; one test of 74 lines |
| `t/s/build_and_review_runs/test_app_cli_folder.py` | two subjects; private `_cwd` 3; `Any` 2 |
| `t/s/build_and_review_runs/test_review.py` | one test of 75 lines; reads the text of a source file; `_wait`, also in `test_callers_hold.py` |
| `t/s/build_and_review_runs/test_run_build_review_arguments.py` | `Any` 7 |
| `t/s/build_and_review_runs/test_run_session.py` | `Any` 1 |
| `t/s/build_and_review_runs/test_run_table_ownership.py` | private `_runs`; `Any` 1; `_open`, also in `test_task_table_owner.py` |
| `t/s/build_and_review_runs/test_runs_in_their_windows.py` | two subjects; private `_run_on_thread`, `_execute`; `Any` 3 |
| `t/s/child_session_delegation/test_delegate_standing_real_model.py` | one test of 192 lines; `Any` 1, a manifest its test gives as `None` |
| `t/s/child_session_delegation/test_delegate_via_standing_session.py` | `_assert_turns_serialized`, also in `test_server_session_turn.py` |
| `t/s/language_analysis/test_final_reply_rule.py`, `test_language_lines_record_order.py` | the helper that writes one event by hand, in both |
| `t/s/language_analysis/test_language_producer.py`, `test_language_view.py` | `Any` 4 and 1 |
| `t/s/language_analysis/text_measurement/test_language_measures.py` | private `_cmu` |
| `t/s/model_drivers/test_context_tokens_cache.py` | `Any` 1 |
| `t/s/model_drivers/test_harness_driver_profiles.py` | two subjects; private `_call` |
| `t/s/model_drivers/test_harness_driver_streams.py` | private `_call` |
| `t/s/model_drivers/test_mcp_channel.py` | `Any` 1 |
| `t/s/model_drivers/test_respond_streaming_frames.py` | `Any` 4 |
| `t/s/prompt_assembly/test_continued_session_source.py`, `test_fragment_source_failure.py`, `test_old_continuation_as_history.py`, `test_system_channel.py` | `Any` 1 each |
| `t/s/prompt_assembly/test_changes_reach_next_prompt.py`, `test_reminder_line_and_session_changed.py` | `_bundle` in both; the second's `Capture` is also in `test_prompt_built_once.py` |
| `t/s/prompt_assembly/test_guidance_mid_session.py`, `test_length_tone_controls.py` | the driver `Capture` in both |
| `t/s/prompt_assembly/test_history_by_reference.py`, `test_prompt_window.py` | the driver `_Echo` in both |
| `t/s/prompt_assembly/test_handoff_control.py`, `test_record_shapes_both_read.py` | two subjects |
| `t/s/prompt_assembly/test_session_compaction_real_model.py` | `Any` 2; one test of 89 lines |
| `t/s/prompt_assembly/guidance_bundles/test_shipped_bundles.py` | private `_default_bundles_root` |
| `t/s/prompt_assembly/guidance_bundles/test_wizard_templates.py` | two subjects; private `_bundles_root_cli` |
| `t/s/prompt_assembly/model_skills/test_skill_arguments.py` | private `_shipped_skills_dir`; `Any` 1 |
| `t/s/session_inputs/test_append_event.py`, `test_cancel_wait.py`, `test_interrupt_pending.py`, `test_running_handles.py` | `Any` 2, 3, 1 and 1 |
| `t/s/session_management/test_background_work.py`, `test_plain_folder.py`, `test_session_ending.py` | `Any` 1, 1 and 4; the second's folder of repositories is also in `test_create_in_a_plain_folder.py` |
| `t/s/session_management/test_task_table_owner.py`, `t/s/test_background_notice.py` | the fixture `_cleanup` in both; `Any` 2 in the second |
| `t/s/session_management/session_catalog/test_boot_scan_restart.py`, `test_name_collision.py`, and the two tests of a standing session in `child_session_delegation/` | `scratch_ws` four times, under another folder than the one of `serving.py` |
| `t/s/session_management/session_creation/test_old_tilde_workspace.py`, `test_session_tool_suite_composition.py` | `Any` 2 each |
| `t/s/session_records/test_delegate_context_slice.py` | two subjects; `Any` 1 |
| `t/s/session_tools/test_background_task_tools.py` | two subjects |
| `t/s/session_tools/test_run_topology.py` | `Any` 2; its stand-in for the runs is also in `test_sandboxed_tool_spawn_real_model.py` |
| `t/s/session_tools/test_sandboxed_tool_spawn_real_model.py` | two subjects; `Any` 2 |
| `t/s/session_tools/test_substrate_tool_arguments.py` | `Any` 8 |
| `t/s/session_vocabulary/test_language_vocabulary.py`, `test_run_vocabulary.py` | two subjects |
| `t/s/turn_execution/test_lazy_turn_index.py`, `test_session_turn_numbering.py` | two subjects |
| `t/s/turn_execution/test_run_sequence.py`, `test_threads.py` | `Any` 1 and 3 |
| `t/s/views/test_harness_prompt_measured.py`, `test_old_style_fragments.py` | two subjects |
| `t/s/views/test_turn_state_advance.py`, `test_turn_state_view.py` | the helper that writes one event, in both; `Any` 1 in the first |
| `t/s/workspace_access/test_workspace.py` | reads the text of a source file |

A change that the writers of these rows may share: the creation of a session with the same eight fields, `catalog.create(session_id=…, name=None, driver="deterministic", …)`, stands in at least 15 files, each with another id, folder or seed. No card joins them, because no two forms are equal.

Four files hold a `@dataclass` (`file_routes.py`, `reread.py`, `quit_daemon.py`, `test_damage_inside_a_record.py`) and so does `test_parent_links.py`. They come out after pass 6 (direction 27).

`SLF001` was counted at `c8944615`. Cards 618, 627, 628 and 563 to 575 change some of the members named, so a writer counts again.

## Cross-package

- **`closing`.** The row of `WORKING_AGREEMENT.md` that opens "The tests' session helpers" names the helpers of `tests/support/`. Cards 965 and 969 add `server_trace.py`, `git_commands.py` and `live_models.py`, and the row does not name them yet. The row of `conftest.py` in `model_drivers/` names three fixtures, and there are four.
- **The group of `gen_demo_records.py`.** Card 975 takes `baseline=` out of it, as the supervisor settled, and two sentences of 857 say so. `DECK-app-scripts-a.md:119` still leaves it to pass 6.
- **Cards of other writers changed by hand for 974:** 1003 (`_run_a_topology`), 1012 (`long_session.py`) and 1016 (the first turn of the compaction test and the parent's first turn of the delegate test) run their topologies with `Topology.run`. 1012 and 1016 name 974 among their prerequisites. `_run_interrupted` of 1016 reaches its Runtime while it runs, and keeps it.
- **The next writers** take the last five codes out of the line `tests/**` of `ruff.toml`: `S110`, `BLE001`, `N806`, `ANN401`, `SLF001`.

## How it was read, and the probes

Read whole with Read: the standard, first, in one Read, and its template; the runbook, the directions, the plan, the checklist and both forms; the decks `app-tests-layout`, `app-imports`, `session-forms`, `app-scripts-b` and `backend-b`; of the kit the documents at its top, `grammar/`, the card template and foundations 03 and 04; the three `conftest.py` and eight of the nine `tests/_*.py`. Read whole as printed by `cat`: foundations 01 and 02, the other templates, `handoffs/`, `lib/sdd.py`, `example/`, the twelve helpers of `tests/support/`, and `_damaged_record.py`; cards 419, 443, 444, 446, 617, 900, 941, 943, 956 and 957. `cat` is not the Read the brief asks for; the text is the same.

Read whole as printed: `test_prompt_fragment_interrupt.py`, `test_parked_session_record_sources_agree.py`, and the six tests with a counter, a replaced factory or the name `_SR`.

Read whole with Read only after their cards were written, against K4: `test_parked_session_resumes.py` (962), `test_api_record_projection.py` (964), the four tests of 967 and the three of 969. The reading changed two cards. The form of the fixture `cache` in 965 was written without its brackets, and 971 would have given a type to a manifest that a test passes as `None`.

Read in part: `CHUNKS.md`, its tables and last sections; `WORKING_AGREEMENT.md`, its rules and the rows that name `tests/`, with long lines cut; cards 418, 442, 448, 604 and 618, at the lines that change these files. The other earlier cards were searched for the names of the files. Every description that 972 replaces was read whole. Of the other files a program changes, the lines it touches were read by the searches above.

Probes, in the scratch folder `rep/`:

- The programs of 961, 962, 965, 966, 969, 971 and 972, taken from the cards and run on small files typed for them. 961 first wrote a line wrong when two renamed names stood in it; the card was mended by hand and passed. 965, 969 and 971 gave what their cards say. A second run of 965 and of 971 changed nothing.
- `require_models` against a port where nothing listens: it skips.
- The View of 964 over the parked session, as an opened record, a path and a list, at two points: equal to the count of the kinds.
- The two refusals of `control_fragments`, for their words.
- The matcher of 965 and the rules of 971, without their writing parts, over the tests as they stand, for the counts above.
- The table of 972 against the map: every name is in it once, and no line is over 100 columns.

After the review, with the standard, the directions, the plan, the checklist and both forms read again whole, because the context had been summarized:

- The program of 962 on two small files, one with marked imports below code and one without: the first keeps and gains its marks, and `E402` and `F` find nothing in either.
- The fixture of 965 on a small test file and a `conftest.py`: the command puts `pytestmark` in its place, the shared fixture is made before the file's own, and a test can set the value again. The command's pattern, only read against the three files, matches once in each.
- The program of 974 on a small file with each form of call, a name held while the run goes on and a name handed to another function: the last two stay, and a second run changes nothing. Its matcher, only reading the tests, finds 104 runs in 66 files at `c8944615`, with the one that 1003 rewrites, and the four that stay.
- A small topology run and resumed by a Runtime and by itself, with a name and persistent: nine events each, with no divergence.
- The record of 975, one line of the golden record and its manifest in a scratch state root, served by the server of `c8944615`: both routes give its baseline.
- Two small topologies that listen to an event from outside: the one with an input Producer is built, and the one without is refused.

No card was applied to any copy of the tree, and no script wrote to a card. The regeneration of the two streams, the checks and the tests have not run on the new code: the build is their first run.
