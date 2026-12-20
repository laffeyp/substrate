# Deck: what is left in the session's tests, cards 1011–1018

The files are the rows of "Files that need a change of their own" in `DECK-app-tests-repeated.md` that stand under `tests/topologies/session/` of substrate-ui. The cards are written against substrate-ui `c8944615` and take each file at the place cards 941 to 957 give it, as cards 961 to 973 leave it. `t/s` stands for `topologies/session`. Numbers 1019 to 1040 are unused.

All are committed in substrate-ui and run in the order of their numbers, after the cards 986–1005 of `writer-app-tests-backend`.

**What is done and what is not.** Every row has its card. Two helpers shared with the other writer have theirs in 1006, which runs after 1017 and before 1018. No card has been applied, so the tests have not run on the new code.

## Concerns

1. No test of the session reads a private member, and none replaces one but the three under "Findings that last" (rule 21).
2. A driver, a stand-in, a fixture or a helper that several files write has one home (rules 7 and 12).
3. No `Any` in the head of a function (rule 16).
4. A test stands where the code it checks is (rule 10).
5. A long test is made of named steps (rule 14).
6. No code of rules 11 to 21 is set aside for `tests/**`.
7. No test, case or assertion is lost.

## Searches

Run from the root of substrate-ui at `c8944615`.

**S1. The codes that are left.** `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select SLF001,S110,BLE001,N806 --output-format concise tests`, and the same with `--select ANN401` over `tests/orchestration`, `tests/language` and the four files of the top of `tests/` that go to `t/s`.

| Code | In these files | Card |
| --- | --- | --- |
| `SLF001` | 9: `_cmu` 1, `_call` 2, `_cwd` 3, `_runs` 1, `_run_on_thread` 1, `_execute` 1 | 859 for `_cmu`, which it names `known_syllables`; 1011 for the other 8 |
| `ANN401` | those the rows count, after 971 | 1011 for `test_app_cli_folder.py` and `test_runs_in_their_windows.py`, 1012 for the stand-ins for the runs, 1014 for the rest |
| `S110`, `BLE001`, `N806` | none | — |

**S2. Private members by their names in text**, which ruff does not see. `git grep -nE '"_[a-z_]+"' -- tests` and by reading: `_bundles_root_cli` (card 436 has ended it), `_default_bundles_root` (1011), `_SHIPPED_SESSION_BUNDLES` and `_shipped_skills_dir` (below), `_STOP_GRACE_S` (below).

**S3. Copies.** `git grep -nE 'def (_wait|_open|_cleanup|_bundle|_envelope|_env|_ev|_event|_lifecycle|_started)\('` and `git grep -nE 'class Scripted|def scratch_ws|_folder_of_repositories'` over `tests`, and the rows of the earlier deck. Cards 1012, 1013 and 1017. `git grep -nE '^class Capture[(:]' -- tests` gives seven files: the shared one and six copies, all in 1012. `git grep -E` on this machine does not know `\b`, so no assertion of these cards uses it there.

**S4. `noqa` without a reason.** `git grep -nE 'noqa: [A-Z0-9, ]*(S110|BLE001|N806|ANN401|SLF001)[A-Z0-9, ]*$' -- 'tests/*.py'`: four lines. Card 1018.

### Found by reading

| Where | What | Card |
| --- | --- | --- |
| `test_guidance_mid_session.py`, `test_length_tone_controls.py` | their `Capture.respond` is no coroutine, so every turn of those tests ends with `model_error` | 1012 |
| `test_run_session.py`, `_Fails` | a `respond` that is no coroutine, and an `arespond` nothing calls | 1014 |
| `test_background_task_tools.py` | one test checks the owner of a task and the stop of the program | 1015 |
| `test_session_compaction_real_model.py` | a list at the top of the file gathers what one driver observes | 1016 |
| `test_language_lines.py` | a `ROOT` nothing reads | 1017 |
| the rows "reads the text of a source file" of `test_review.py` and `test_workspace.py` | both read files the test itself wrote into its worktree, and no source of the app | no change |

## Cards

| Card | Slug | Kind | Files | Prerequisites |
| --- | --- | --- | --- | --- |
| 1011 | a-session-test-sees-a-run-from-outside | finish | six tests and one `conftest.py` | 425, 504, 604, 607, 859, 941–957, 961, 965, 966, 971, 986–1005 |
| 1012 | a-stand-in-of-the-session-tests-is-written-once | fold | three new modules, `session_turns.py`; twelve tests | 408, 453, 511, 578, 604, 607, 941–957, 961–971, 986–1005 |
| 1013 | a-helper-of-the-session-tests-is-written-once | fold | four new modules, two of `tests/support/`, `conftest.py`; seventeen tests | 383, 390, 463, 467, 941–957, 961–971, 1011, 1012 |
| 1014 | what-a-session-test-takes-and-gives-has-a-type | finish | 28 tests, annotations | 425, 448, 450, 453, 501, 504, 517, 565, 566, 574, 576, 604, 986, 1011–1013 |
| 1015 | a-session-test-stands-where-the-code-it-checks-is | move | sixteen tests cut; eighteen new files, four of them in `tests/support/` | 435, 436, 501, 559, 576, 691, 821, 961–972, 1011–1014 |
| 1016 | a-long-session-test-names-its-steps | finish | four tests | 453, 467, 961–971, 1012–1014 |
| 1017 | the-session-tests-use-the-shared-stand-ins | retarget | four tests | 989, 961–971, 1012, 1014 |
| 1018 | every-code-of-the-standard-is-on-for-the-tests | finish | `ruff.toml`; four comments | 973, 986–1006, 1011–1017 |

Each card is one kind of change over many files (C3). 1011 to 1014 and 1016 change each file by hand, because no two changes are equal.

## Coverage of the rows

| Row | Card |
| --- | --- |
| `test_native_streaming_frames.py` | 1012 |
| `test_harness_reasoning_frames.py`, `test_respond_streaming_frames.py` | 1012, 1013, 1014 |
| `test_prompt_vocabulary.py` | 1015 |
| `test_reply_and_return.py`, `test_run_session.py`, `test_continued_session_source.py`, `test_fragment_source_failure.py`, `test_old_continuation_as_history.py`, `test_system_channel.py`, `test_skill_arguments.py`, `test_append_event.py`, `test_cancel_wait.py`, `test_interrupt_pending.py`, `test_running_handles.py`, `test_background_work.py`, `test_session_ending.py`, `test_old_tilde_workspace.py`, `test_session_tool_suite_composition.py`, `test_run_build_review_arguments.py`, `test_context_tokens_cache.py`, `test_mcp_channel.py`, `test_substrate_tool_arguments.py`, `test_run_sequence.py`, `test_threads.py` | 1014 |
| `test_session_topology_failure_modes.py`, `test_delegate_standing_real_model.py`, `test_session_compaction_real_model.py` | 1014, 1016 |
| `test_app_cli_folder.py`, `test_runs_in_their_windows.py`, `test_harness_driver_profiles.py` | 1011, 1015 |
| `test_harness_driver_streams.py`, `test_shipped_bundles.py` | 1011 |
| `test_language_measures.py` | 859, of another group: `_cmu` is `known_syllables`, and the test reads nothing private |
| no row: `test_dellm.py`, and `tests/command_line/test_handoff_verb.py` of the other writer, a copy of `Capture` each | 1012 |
| `test_review.py` | 1013, 1016 |
| `test_run_table_ownership.py` | 1011, 1013, 1014 |
| `test_delegate_via_standing_session.py` | 1013; 1006 for its check of the order of turns |
| `test_final_reply_rule.py`, `test_language_lines_record_order.py`, `test_boot_scan_restart.py`, `test_name_collision.py`, `test_delegate_reaches_an_ended_or_vanished_session.py`, `test_task_table_owner.py`, `test_turn_state_view.py`, `test_changes_reach_next_prompt.py` | 1013 |
| `test_turn_state_advance.py`, `test_background_notice.py` | 1013, 1014 |
| `test_language_producer.py`, `test_language_view.py` | 1014, 1017 |
| `test_reminder_line_and_session_changed.py` | 1012, 1013 |
| `test_prompt_built_once.py`, `test_guidance_mid_session.py`, `test_length_tone_controls.py`, `test_history_by_reference.py`, `test_prompt_window.py` | 1012 |
| `test_handoff_control.py`, `test_record_shapes_both_read.py`, `test_wizard_templates.py`, `test_background_task_tools.py`, `test_language_vocabulary.py`, `test_run_vocabulary.py`, `test_lazy_turn_index.py`, `test_session_turn_numbering.py`, `test_harness_prompt_measured.py`, `test_old_style_fragments.py` | 1015 |
| `test_delegate_context_slice.py` | 1014, 1015 |
| `test_run_topology.py` | 1012, 1017 |
| `test_sandboxed_tool_spawn_real_model.py` | 1012, 1015 |
| `test_plain_folder.py` | 1014; 1006 for its folder of repositories |
| `test_workspace.py` | no change |

## Findings that last

| Place | Code | Reason, on its line |
| --- | --- | --- |
| `test_language_producer.py`, `_mask_instrument` | `ANN401` | any JSON value of a record |
| the threads of `run_windows.py`, `test_dispatcher.py`, `test_turn_moments.py`, `test_server_session_sse.py` | `BLE001` | the test asserts on what the thread raised |

Three private names are replaced by their names in text, which ruff does not report, so no line can carry an ignore for them:

- `_SHIPPED_SESSION_BUNDLES`, with `files`, in `test_shipped_bundles.py`. They are the places the app ships bundles in, and a test cannot ship one.
- `_shipped_skills_dir` in `test_skill_arguments.py`. The committed table of answers lists one skill, and the shipped ones would stand beside it.
- `_STOP_GRACE_S` in `test_threads.py`. It is the ten seconds a late turn is given. Nothing outside sets it, and the test would wait them out.

## What differs

- **Two tests have turns that are answered (1012).** Every turn of `test_guidance_mid_session.py` and `test_length_tone_controls.py` ended with `model_error`. A probe compared both drivers: the prompts and the events before each reply are the same and in the same order, and the `ModelReply` is new.
- **A run that gets its loop late is held at another point (1011).** It was held in `_run_on_thread` and `_execute`. It is held in the check every start makes, which comes after the run is entered and before it has a loop. What a stop sees is the same: a run in flight with no loop.
- **The folders of an application's roles are those the programs ran in (1011),** where they were those of every responder that was made.
- **One test is two (1015).** The task of the one that checks the quit is started by `bash` itself, and not by the suite of the session.
- **The driver of `test_dellm.py` answers "ok" (1012),** where it answered "rewritten". No assertion reads the answer.
- **Messages of failed assertions are shorter in places (1016).**

The pinned stream `language_producer.frames.json` does not change (1017). It holds the model's name `Scripted`, which was the class of the copied driver, and the shared driver of 989 gives that name as its model.

## Gaps filled

| Gap | Filled so | Ground |
| --- | --- | --- |
| Where a helper of one folder's tests stands | a module beside them | rule 7; `served_daemon.py` and `session_records.py` stand so |
| Where the scan for attribution goes | the top of `tests/` | it reads every folder that ships; `test_substrate_import_boundary.py` stands there for the same reason |
| Where the events of the session that go out and come back are checked | the top of `t/s` | `events.py` stands at the top of the package |
| The names of new files, helpers and tests | chosen by the cards | a file is named for the behavior it checks (the form, "Tests") |

## Cross-package

- **`writer-app-tests-backend`.** 1017 uses `ScriptedReplies` and `held_topology` as card 989 writes them. 1012 takes the copy of `Capture` out of `tests/command_line/test_handoff_verb.py`, which no card of that writer changes. 1006 gives `assert_turns_serialized` and `folder_of_repositories` their homes and changes `test_delegate_via_standing_session.py` and `test_plain_folder.py` as 1013 and 1014 leave them. 1015 adds a test to `tests/command_line/test_bundle_wizard.py` and three files to `tests/backend/`. 1018 closes the line of both writers, and gives a reason to one line of `test_server_session_sse.py`. Cards 986 to 990 were read whole, and of 991 to 1005 the lists of files, with the deck `DECK-app-tests-backend.md`: no file is created twice, and that deck says its files need none of the five codes 1018 turns on. Cards 998 and 999 add `workspace_access/test_session_worktree.py` and `model_drivers/test_driver_catalog.py` to `t/s`.
- **`closing`.** The row of `WORKING_AGREEMENT.md` that opens "The tests' session helpers" names the modules of `tests/support/`. Cards 1012 and 1015 add `scripted_ollama.py`, `run_windows.py`, `folder_program.py`, `turn_shapes.py` and `live_tool_session.py`. The structure test meets `test_no_attribution_ships.py` at the top of `tests/`.

## Not done

Left as they are, seen while reading:

- The creation of a session with the same eight fields stands in many files, as the earlier deck says.
- The four other live tests of sandboxed tools have an `_open` each, with other limits and other words to the model.
- Five tests of `test_run_topology.py` and `test_runs_in_their_windows.py` make `OneShotRuns` with the same callbacks, each with another catalog, check or builder.

## How it was read, and the probes

Read whole with Read: the standard, first, in one Read, and its template; the runbook, the directions, the plan, the checklist and both forms; the five decks the brief names; of the kit its six documents at the top, `foundations/`, `PRINCIPLES.md`, `BOOTSTRAP.md` and the card template; `AGENTS.md` and `CLAUDE.md` of the kit came as the session loads them. The rest of the kit was printed with `cat`, the code and the last two cards of its example read from the file the tool kept. Every test file these cards change was read whole with Read and no line range, but for `tests/command_line/test_bundle_wizard.py`, to which 1015 adds a test and which was read in cards 435 and 990 alone. Five of them were read so only after their cards were written, against K4: `test_language_lines.py`, `test_delegate_reaches_an_ended_or_vanished_session.py`, `test_dispatcher.py`, `test_turn_moments.py` and `test_server_session_sse.py`. The reading changed no card. The helpers of `tests/support/` and the `conftest.py` files that 1011 to 1013 change were printed whole with `cat`.

Read whole, printed: cards 900, 961 to 971, 973, 986 to 990; the edits of 435, 436, 449, 465, 467, 510, 511, 604 and 607; the helpers of `tests/support/`, the three `conftest.py`, and the modules whose private members the tests named.

Read in part: `CHUNKS.md`, its table, the group and the last sections; `WORKING_AGREEMENT.md`, its rules and the rows that name `tests/`, with long lines cut; cards 450, 448, 459, 463, 468, 501, 559, 574, 576, 579, 943, 952, 953, 972, 991 and 992, at the lines that change these files. The other earlier cards were searched for the names of the files.

Probes, in the scratch folder `topology/`, on today's names:

- The turns of the two files with the faulty `Capture`, with that driver and with the shared one: the kinds of the events and the reasons, printed side by side.
- The new text of card 1011: a held run and an application run that get their loop after the stop began, the folder a program writes down, and the arguments and input a program is given. All pass. The first form of the last one named the interpreter in a `#!` line, whose path holds a space, so the shell's search went on to the real `claude` and `codex`. Both stopped with an error on the empty home of the tests. The card starts the stand-in through `/bin/sh`, and passed so. The card's final form gives a list where the probe gave a mapping.
- A script read the Python blocks of the cards and printed lines over 100 columns. It changed none.

- After the review, in `probe_review.py`: the pinned stream of the language with a driver whose `_model` is `Scripted`; the two tests of `test_dellm.py` that start a turn and the one of `test_handoff_verb.py`, with the shared `Capture`; the id and the events of the CI session's Trigger with a Predicate as its `when`. 5 passed. The command of 1015 for `_envelope` was typed over five sample lines and gave the five calls of `frame_fields`.

### Corrected after the review

The writer's context was summarized after the cards were written. The standard, the directions, the plan, the checklist and both forms were then read again, whole, and after them the cards that were corrected. `test_dellm.py` and `test_handoff_verb.py` were read whole before 1012 took them in.

| Card | What was wrong | Rule or item |
| --- | --- | --- |
| 1011 | step 7 changed a line that 859 had changed already; it goes, and 859 is a prerequisite | R3 |
| 1012 | two more copies of `Capture` stood, and its assertion would have failed; both go to the shared one. A count was set outside `__init__`. Two assertions used `\b` in `git grep -E` | 12, 15, C7 |
| 1013 | its assertion forbade two functions that stay, and now names the files that lose a copy | C7 |
| 1015 | `_envelope` had no home for two files; both use `frame_fields` | 12, C4 |
| 1017 | the pinned stream holds the name of the driver's class; 989 keeps it as the model's name. Its assertion used `\b` in `git grep -E` | C9, C7 |

No card was applied to any copy of the tree, and no script wrote to a card. The new text of cards 1012 to 1018 has not run: the build is its first run.
