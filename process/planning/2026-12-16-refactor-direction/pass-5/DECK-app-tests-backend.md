# Deck: what is left in the server's tests, cards 986–1006

The files are the rows of "Files that need a change of their own" in `DECK-app-tests-repeated.md` that stand under `support/`, `fixtures/`, `command_line/`, `backend/` and `scripts/` in `tests/` of substrate-ui. The cards are written against substrate-ui `c8944615`. They take each file at the place cards 941 to 957 give it, as cards 961 to 973 leave it. Numbers 1007 to 1010 are unused.

All are committed in substrate-ui. They run in the order of their numbers after 973, **but for two**. 1003 runs after 957 and before 961. 1006 runs after 1017 and before 1018. The reasons are under "Cross-package".

**What is done and what is not.** Every row has its card, or its reason for none. No card has been applied and no card's commands have been run. The new tests of some cards were typed as probes and run on today's code, and "Probes" says which.

## Concerns

1. No test of the server reads or replaces a private member of the app or of a helper (rule 21).
2. No `Any` in the head of a function (rule 16), no swallowed error (rule 19).
3. A fixture or a helper that two files write has one home (rule 12).
4. A test stands where the code it checks is (rule 10).
5. A long test, fixture or constructor is made of named steps (rule 14).
6. No test, case or assertion is lost.

## Searches

Run from the root of substrate-ui at `c8944615`.

**S1. The codes.** `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select <code> --output-format concise tests --exclude tests/orchestration`:

| Code | Findings | Card |
| --- | --- | --- |
| `ANN401` | 64, of which 971 settles a part | 986, 988, 991, 993, 994, 995, 996, 997 |
| `SLF001` | 27 | 993, 994, 995 |
| `N806` | 3, all in `test_server_session_list.py` | 1000 |
| `S110` | 2 | 987 |
| `BLE001` | 0; the one of the rows stands under `tests/orchestration/applications/` | 991 |

`test_program_owners.py` and the tests of the command line stand under `tests/orchestration/` at this commit. The same command over that folder gave their findings, and 992 ends the 27 of the first.

**S2. Private members by their names in text**, which ruff does not see. `git grep -nE 'setattr\([^,]+, "_' -- tests` and by reading. Ruff does not report `_static` in `test_handler_dispatch.py`, and it stays. Card 994 gives the reason.

**S3. Copies.** The rows of the earlier deck, and the files read side by side.

### Found by reading

| Where | What | Card |
| --- | --- | --- |
| `tests/support/model_call_stubs.py` | no file imports it | 986 |
| `test_language_shift_route.py` | a fifth copy of the scripted driver, in no row | 989 |
| `test_daemon_descriptor_bound.py` | lines printed for a person, whose numbers are all asserted | 997 |
| `test_file_routes_write.py`, `test_workspace_write.py` | their rows say "reads the text of a source file". Both read files of the test's own workspace | no change |
| `test_write_temp_hidden.py` | it does read the text of `routes_write.py`; its row does not say so | 995 |
| `test_check_baseline_gates.py` | `_secret` is in a text the gate must report | no change |
| `test_chat_last_reply.py` | its private members end with cards 438 and 439 | no change |
| `test_server_security_boundary.py`, `test_records_by_path_no_longer_serves_tmp` | its second assertion follows from its first | left |

## Cards

| Card | Slug | Kind | Files | Prerequisites |
| --- | --- | --- | --- | --- |
| 986 | the-shared-helpers-of-the-app-tests-say-what-they-take | finish | seven helpers; one goes | 407, 408, 442, 453, 468, 618, 941, 948, 961, 962, 965, 971, 972 |
| 987 | a-wait-for-the-model-passes-over-a-record-being-written | finish | `serving.py`, `test_server_session_interrupt.py` | 961, 965, 971, 972 |
| 988 | the-ci-session-is-put-together-in-steps | finish | `session_ci_topology.py` | 942, 961, 971 |
| 989 | two-helpers-of-two-folders-stand-in-support | fold | two new modules, three tests | 617, 945, 946, 948, 961, 965, 971 |
| 990 | a-fixture-of-two-files-stands-in-their-folder | fold | two `conftest.py`, seven tests | 435–440, 607, 617, 618, 946, 948, 961–972, 989 |
| 991 | one-stand-in-for-the-runtime-of-an-application-run | fold | `test_one_shot_runs_report.py` | 604, 607, 619, 947, 961, 971, 972 |
| 992 | the-owners-of-the-program-are-seen-at-work | finish | `test_program_owners.py` | 504, 565, 574, 617–619, 947, 961–972 |
| 993 | a-stop-is-tested-with-the-sessions-it-is-given | finish | four tests of the stop | 425, 453, 613, 617–619, 947, 961–972, 986 |
| 994 | a-test-of-the-server-asks-it-from-outside | finish | seven tests, two helpers | 602–619, 941–946, 961–972, 986 |
| 995 | a-test-of-the-workspace-asks-it-from-outside | finish | one new helper, six tests, two baselines | 627–633, 645, 944, 961–972 |
| 996 | the-stand-ins-of-the-server-tests-say-what-they-give | finish | five tests, annotations | 501, 573, 617, 626, 640, 945–947, 961–972 |
| 997 | each-test-of-the-descriptor-bound-stands-with-its-code | move | one test cut in three; `conftest.py` | 609–631, 946, 961–972, 990, 995 |
| 998 | the-test-of-the-record-routes-holds-the-record-routes | move | one test cut in four | 407, 501, 503, 582, 607, 822, 946, 953, 961–972 |
| 999 | two-tests-of-the-whole-server-hold-the-server | move | two tests cut; four new files, three that gain a test | 501, 609–626, 852, 857, 945–952, 961–972, 990, 994 |
| 1000 | a-pair-of-tests-shares-its-helper | fold | two new modules, six tests | 572, 617, 630, 944, 945, 961–972 |
| 1001 | two-long-tests-of-a-session-ask-one-thing-each | finish | two tests | 448, 562, 613, 617, 945, 961–972 |
| 1002 | two-long-tests-of-the-workspace-routes-ask-one-thing-each | finish | two tests | 627–632, 944, 961–972 |
| 1003 | the-install-test-starts-a-program-of-its-own | move | three new files, one test | 1145, 418, 452, 453, 851, 866, 949, 957; **before 961** |
| 1004 | a-launch-in-a-test-is-a-table | finish | `test_read_trace.py` | 855, 949, 961, 971, 972 |
| 1005 | the-disposable-install-is-written-in-steps | finish | `test_sync_kernel.py` | 403, 602, 691, 821, 851, 854, 949, 961, 971, 972 |
| 1006 | a-check-and-a-folder-of-two-tests-stand-in-support | fold | one new module, `session_turns.py`, four tests | 945, 952, 953, 961–971, 986–1005, 1011–1017; **before 1018** |

The prerequisites are shortened here. Each card lists its own.

## Every row of the earlier deck

| Rows | Card |
| --- | --- |
| `support/`: `quit_daemon`, `quit_lock_holder`, `registry_build`, `sandbox`, `model_call_stubs`, `slow_predicate`, `turn_threads`; `command_line/session_records.py` | 986 |
| `support/serving.py`, `test_server_session_interrupt.py` | 987 |
| `fixtures/session_ci_topology.py` | 988 |
| `test_language_verb.py`, `test_server_topology_run.py` | 989 |
| `test_bundle_verbs.py`, `test_bundle_wizard.py`, `test_chat_slash_commands.py`, `test_session_verbs.py`, `test_server_topology_status.py`, `test_server_session_tags.py` | 990 |
| `test_one_shot_runs_report.py` | 991 |
| `test_program_owners.py` | 992 |
| `test_program_stop.py`, `test_quit_clocks.py`, `test_quit_queued_turn.py`, `test_shutdown_interrupts_running_turn.py` | 993 |
| `test_runs_clear_during_start.py`, `test_daemon_open_file_limit.py`, `test_handler_dispatch.py`, `test_second_daemon_refused.py`, `test_server_faults.py`, `test_no_size_limit.py`, the cap in `test_server_security_boundary.py` | 994 |
| `test_compare_one_file.py`, `test_file_lines.py`, `test_file_routes_watch.py`, `test_hunks_any_encoding.py`, `test_workspace_watch.py`, `test_write_temp_hidden.py` | 995 |
| `test_work_refused_while_stopping.py`, `test_pty_routes.py`, `test_api_record_projection.py`, `test_server_signals.py`, `test_continue_from.py` | 996 |
| `test_daemon_descriptor_bound.py` | 997 |
| `test_read_api.py` | 998 |
| `test_server_composition.py`, the two subjects of `test_server_security_boundary.py` | 999 |
| `test_server_session_list.py`, the two cascade tests, the two search tests, `test_workspace_write.py` | 1000 |
| `test_esc_while_a_long_session_loads.py`, `test_language_answers.py` | 1001 |
| `test_file_routes_listing.py`, `test_file_routes_search.py` | 1002 |
| `test_installed_substrate_boundary.py` | 1003 |
| `test_read_trace.py` | 1004 |
| `test_sync_kernel.py` | 1005 |
| no row of this group: `_assert_turns_serialized`, `_folder_of_repositories`, named in the rows of `topologies/session/` | 1006 |
| `test_chat_last_reply.py`, `test_file_routes_write.py`, `test_check_baseline_gates.py` | none; "Found by reading" |

## What differs

- **987.** The wait asks for a whole record at each poll. The old one could return on events read before a fault.
- **988.** The body of the CI session no longer takes turn 0 when its input names none. Nothing starts it so. Its Trigger's `when` is a Predicate, where it was a bare function. Neither committed record shows that: `RunStarted` holds a Trigger's id, events, policy and Producer, and the Trigger has a name of its own.
- **989.** The held topology's Trigger takes its name from its event and has no `when`, so it takes the default, the Predicate `always`, in place of a bare function. No committed record holds this topology. Its second Producer is given `None`. A script with too few replies raises `RuntimeError` in place of `IndexError`. The driver of `test_language_shift_route.py` reports counted tokens under the model `Scripted`, where it reported none under `scripted`.
- **991.** The test of the limit catches two errors where it caught all. Every wait for a report ends after ten seconds; two ended after five.
- **993.** Two tests ran on a topology with no tools and four steps to a turn. They run on the app's own. A queued turn's test catches `StoppingError` where it caught all.
- **994.** Two tests of the named fault, and the one of the three folders, became one test with three cases. This is the one place where test names go. What each asked is in the card's table.
- **995.** The cut of a snapshot was asked at one file, and is asked at the app's 20,000 by a test that stands. Two names of tests in `test_workspace_watch.py` and one in `test_write_temp_hidden.py` are new.
- **998.** The test of a worktree is four tests, so three names are new.
- **1001.** Five names are new, for the parts of one long test. A turn that does not come back ends the test with `TimeoutError` in place of a failed assertion.
- **1003.** The program imports substrate before it compares the installed files. An install too old to import fails there, without the line that names the refresh script.
- The polls of `wait_for` are 0.02 seconds apart, where one copy waited 0.05.

## Gaps filled

| Gap | Filled so | Ground |
| --- | --- | --- |
| The names of the new modules of `tests/support/` | `held_topology.py`, `scripted_replies.py`, `watch_stream.py`, `workspace_folders.py` | rule 7: a module is named for what it holds |
| The names of the files that hold a cut test | for what the test checks, in the folder of the module it checks | rule 10 and the form, "Tests" |
| Where a helper of two tests of one folder goes | a module beside them | `tests/command_line/served_daemon.py` stands so |
| The limit of a body in a test | 4 MiB in `tests/support/serving.py` | `test_file_routes_search.py` pins the number in the answer |
| What stands between a run's folder and its start | `Path.mkdir` is held | `_admit` forgets the finished runs on the next line |

## Cross-package

- **`app-tests-repeated`, card 961: its program breaks a test.** It moves every import inside a function to the top of its file. `test_installed_substrate_boundary.py` starts itself with `.venv/bin/python -I -S -B`, where nothing installed can be imported until the file has extended its path. `.venv/bin/python -I -S -B -c "from msgspec import Struct"` ends with `ModuleNotFoundError`. Card 418 states the reason for the inner imports. With 1003 built first, the program finds none there. The build order puts it so.
- **`app-tests-topology`.** 1017 uses the two modules of 989. The shared driver names its model `Scripted`, because the stream 1017 leaves as it is holds that name. 1012 takes the copy of `Capture` out of `tests/command_line/test_handoff_verb.py`. 1018 takes `S110`, `BLE001`, `N806`, `ANN401` and `SLF001` out of the line for `tests/**`; after these cards no file of this group needs any of them. 999 and 998 add `test_driver_catalog.py` and `test_session_worktree.py` to that writer's folders.
- **`app-tests-topology`, the order of 1006.** It changes files that 1012, 1013 and 1014 change, so it runs after 1017. 1011, 1012, 1013 and 1015 ask for 986 to 1005, and 1018 for 986 to 1006. 1006 asserts that the five folders of this group break none of the codes 1018 turns on.
- **`app-tests-topology`, card 1015.** Two lines of its new test of the quit used forms that cards 613 and 618 end. They were reported, and the card is corrected.
- **`app-tests-topology`, the files of 1015.** No card here makes a path or a file name that 1015 makes. Of the files 1015 changes, 990 changes `test_bundle_wizard.py`, and runs before it. 1015 adds a test at that file's end and quotes nothing of it.
- **`closing`.** The row of `WORKING_AGREEMENT.md` that names the helpers of the tests gains `held_topology.py`, `scripted_replies.py`, `watch_stream.py` and `workspace_folders.py`, and loses `model_call_stubs.py`.
- **`closing`, the structure test.** `tests/scripts/` has two modules that are no tests, `installed_substrate_probe.py` and `disposable_checkout.py`; `tests/backend/sessions/` has `session_pair.py` and `tests/backend/workspace/` has `search_places.py`.
- **Open from the earlier deck.** `gen_demo_records.py` gives a Topology `baseline=`, and `test_read_api.py` reads it. No card here changes that. It is a question for the supervisor.

## How it was read

Read whole: the standard, first, in one Read, and its template; the runbook, the directions, the plan, the checklist and both forms; the kit `sdd-kit-3/`, part of it printed; the six decks the brief names; every file of the rows and the helpers they use, at `c8944615`.

Read whole of the earlier cards: 900, 943, 947, 961, 964 to 971, 973, 617 and 618. Read in part, at the steps that change these files: 401, 403, 418, 419, 425, 435, 448, 453, 468, 501, 504, 505, 574, 582, 602, 607, 609, 611 to 615, 626 to 633, 691, 821, 822, 851, 852, 854, 855, 857, 878, 879, 944 to 946, 949, 953, 962 and 972. The others were searched for the names of the files. Of `CHUNKS.md`, the tables and last sections. Of `WORKING_AGREEMENT.md`, its rules and the rows that name `tests/`, with long lines cut.

The writer's context was summarized after card 992. Cards 993 to 1006 and the change to 989 were written before the documents were read again, against T1a. They were then read again with Read, whole: the standard, the runbook, the directions, the plan, the checklist, the app's form and the decks `app-tests-layout` and `app-tests-repeated`. After that, cards 992 to 999 were read whole beside the files they change, and 989 and 1000 to 1006 were checked as they stood in the context, where they had been written. "Corrected after the second reading" says what changed. For 1006, cards 1015, 1018 and 989 were printed whole, and 1012, 1013, 1014 and 1017 in part.

### Corrected after the second reading

| Card | What was wrong | Rule or item |
| --- | --- | --- |
| 992 | three parts of the program were replaced, where the test needs only to note the call | 21 |
| 993 | a class was named with a verb phrase | 17 |
| 994 | two methods had names that did not say what they do; a constant stood between two tests | 17, 7 |
| 995, 996 | prerequisites were missing: 617; 425, 604 and 613 | C13 |
| 997 | two functions that act were named as states; the description of `tests/backend/conftest.py` no longer told what it holds | 17, 8 |
| 998 | one test asked four things and is four; a helper nothing calls and an argument nothing reads stood; an import was given with a condition | 21, 11, C4 |
| 999 | four tests were moved by a sentence and are written out; a file held two subjects, so the test of the probe goes to `test_ollama_probe_one_request.py` | C4, 10 |
| 1000 | the shared helper was named `rows` | 17 |
| 1002 | constants stood between the tests | 7 |
| 1003 | one function was written in two modules; a method that writes was named `describe` | 12, 17 |
| 1005 | the five methods were told by a sentence and are written out; its comparison of texts would have failed on the new types | C4, C7 |
| 1006 | its place after 1017 was not among its prerequisites | C13 |

989, 1001 and 1004 needed nothing.

**618 was cut in two after that reading.** `App.opening` went, and 619 holds what 618 did to `shutdown.py`, `one_shot_runs.py` and `test_program_stop.py`. Both were read whole as they stand.

| Card | Changed |
| --- | --- |
| 991 | takes `one_shot_runs.py` as 619 leaves it; 619 is a prerequisite |
| 992 | reads the opening from `app.sessions.opening`, and no longer compares it with itself; takes `shutdown.py` as 619 leaves it; 619 is a prerequisite |
| 993 | takes `shutdown.py` as 619 leaves it; 619 is a prerequisite, and changes `test_program_stop.py` |
| 994 | 619 is a prerequisite, the last card to change `one_shot_runs.py` |

986, 990, 996, 999, 1000 and 1001 name 618 for the app that is made in one step and for the tests it changes. That is still in 618, so they stay.

### Corrected after the review

By the writer of `DECK-app-tests-topology.md`, who read both cards and this deck whole:

| Card | What was wrong | Rule or item |
| --- | --- | --- |
| 988, 989 | a bare function as a Trigger's `when`, a deprecated form | the plan's gate: no deprecated form in substrate-ui |
| 989 | the shared driver would have changed the model's name in a pinned stream | C9 |

## Probes

Typed by hand in the scratch folder, with today's module names, and run on `c8944615`. None is a card applied to a tree. `git status` of substrate-ui was clean after each.

| Probe | Result | For |
| --- | --- | --- |
| the cut lines, the name of a save's temporary file, the watch's counts, the held start, the stop with a held lock, the dispatch with a real host, a fault's place | 11 passed | 993, 994, 995 |
| the owners, the reports of a run, the stop with a driver of its own | 17 passed | 991, 992, 993 |
| the held topology, the scripted replies, the CI session's Trigger | 3 passed | 988, 989 |
| after the review: the pinned stream with the driver's `_model`, the CI session's Trigger with a Predicate | 2 passed | 988, 989 |
| a scan at the start of an app | 1 passed | 992 |
| the watch read over its route, the dispatch of every case, one file without a scratch index | 5 passed | 994, 995 |
| the watch above descriptor 1100, the refused accepts | 3 passed | 997 |
| the disposable checkout with one package, its four tests | 4 passed in 2.4 s | 1003 |
| three imports below an extended path, under `-I -S -B` | each found | 1003 |
| the lines and lanes of `/language`, the prepared replaces, the interrupt of a long session | 4 passed | 1001, 1002 |

A script read the Python of the cards and looked for text that does not parse, lines over 100 columns and abbreviated names. It wrote nothing. Its findings were mended by hand.

## Not done

- No card's commands were run. The builder runs them first.
- Not probed: 996, 998, 999, 1000, 1004, 1005, 1006, the terminal test of 997, and the test of the language route in 989.
- `test_daemon_open_file_limit.py` and `test_refused_accepts.py` each start a server under a limit. They are not joined, and 997 says why.
- `test_pair_coding_composite.py` and `test_server_faults.py` load the applications in a way of their own. 990 says why they are left.
