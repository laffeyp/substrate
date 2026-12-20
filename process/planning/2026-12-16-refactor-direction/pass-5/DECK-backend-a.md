# Deck: backend, writer a, cards 601–619

The group is one part of the files `CHUNKS.md` lists under "backend", all in substrate-ui: the modules at the top of `daemon/`, `daemon/application_services/`, `launch/` with its manifests, bundles and README, `server.py` and `signals_gen.py`. `writer-backend-b` has `daemon/drivers/`, `daemon/runs/`, `daemon/sessions/` and `daemon/workspace/`. The cards are written against substrate-ui `c8944615` and quote each file as the earlier cards leave it. Cards 620–625 are unused.

All cards are committed in substrate-ui. They run after 583, in the order of their numbers, and the app works after each. 601 and 602 are the moves; every card of `writer-backend-b` comes after 602. No card of this deck changes a file of 626 and after but `backend/runs/routes_topology.py`, one call (604), and `backend/app_state.py` (618).

**What is done and what is not.** Every file has its card or its reason. The branches of the routes for an app without sessions, which 618 makes unreachable, go in cards 631 and 633 to 641 of `writer-backend-b`.

## Concerns

1. `daemon/` is `backend/`, and `launch/` is `backend/applications/`, the lowest layer of it (comments 21, 24 and 25).
2. Everything that names either path follows in the card that moves it.
3. `launch` leaves the sources of `session-below-daemon`.
4. Faces, docstrings without history, no empty file.
5. Rules 11 to 21, and every code of the standard.
6. `OneShotRuns.start` takes its boolean by name, with `ApplicationStarter` and every caller. `Runtime.run` stays where a thread holds the run.
7. `App` and `ProgramOwners` are complete once made, and `install_registry` goes (rule 15, by the supervisor's ruling on this deck). What allowed for an app without sessions goes with it.

## Searches

Run from the root of substrate-ui at `c8944615`, each without `_deprecated/`, `runs/`, `process/`, `captures/`, `harness/fixtures/`, `BLACKBOARD.md` and `KIT_DIARY.md`.

**S1. The imports.** `git grep -nP '^\s*(from|import) (daemon|launch)\b' -- '*.py'`: 71 files. Three more lines hold such an import in a string, `harness/file_service_parity.ts:2939,3865,4063`. The pattern of card 601 takes every import of `daemon`, 131 lines; that of 602 every one of `launch` but `import launch` in `test_server_faults.py:19`, changed by hand.

**S2. The paths.** `git grep -nP '(?<![\w./-])(daemon|launch)/'`:

```
.pre-commit-config.yaml 104,107        electron-builder.config.js 58,60,73,75     setup.cfg 20,22
README.md 69,71                        RUNBOOK-2026-12-18 47,48,72,256,302,456,457
docs/architecture/session-and-substrate.md 15,16,68
electron/service_host/  files 9,40; git 7,15; listing 7; py_regex 5; search 8; write 7,29
harness/shakeout/main_free.ts 15       web/editor/FileTree.tsx 12, search_rows.ts 5
scripts/  check_server_refs.py 3,70; read_trace.py 6; smallest_test_set.ts 14,16,193,197
tests/    check_complexity 214,217; check_server_refs 33; observation_tool 146,152; sync_kernel 436
scripts/baselines/names.json 26 entries, private_imports.json 1
scripts/complexity_baseline.json 12, dead_code_baseline.json 7
WORKING_AGREEMENT.md, in the registry, the checks and line 849
```

Left: `tests/test_build_breakdown.py:87,88`, whose `daemon/http/` is a made-up path, and the log of `WORKING_AGREEMENT.md`, whose rows open with a date.

**S3. The names in strings and lists.** `git grep -nP '["\x27](daemon|launch)(\.[a-z_]+)*["\x27]'`: `.jscpd.json`, `check_complexity.py`, `check_dead_code.py`, `check_vocabulary_parity.ts`, `sync-kernel.sh`, `catalog.py:140`, `bundles.py:62`, `trace.py:139`, and ten tests. The rest are no path: the verb, `[daemon]` of the configuration, `slash_source="daemon"`, folders the harness and the tests make.

**S4. Lists of folders on a command.** `daemon topologies launch` in `package.json`, `.pre-commit-config.yaml:46` and `RUNBOOK-2026-12-18:136,294`; `server.py daemon web/` in the tone canon of `WORKING_AGREEMENT.md`.

**S5. What starts or packs the backend.** Electron, `harness/flows/test_server.ts`, `scripts/relaunch.sh`, `command_line/daemon.py` and the user's `config.toml` start `server.py` by its path, and none names the folder. `electron-builder.config.js` packs it. `fetch-python-runtime.sh`, `install-local-substrate.sh` and `release.sh` name neither folder.

**S6. The contracts.** `.importlinter` names `daemon` or `launch` in eight contracts and in the root packages.

**S7. The codes.** `ruff check --isolated` with the codes of the standard:

| Where | Findings | Card |
| --- | --- | --- |
| `application_services/`, `launch/__init__.py` | 2 `D104`, 1 `D100` | 602, 603 |
| `exchange.py` | 1 `FBT001`; 2 `N818` are card 422's | 609 |
| `waits.py` | 1 `ANN401` | 609 |
| `listeners.py` | 2 `ANN401` | 612 |
| `process.py` | 1 `ANN401`, 1 `PLC0415` | 614 |
| `trace.py` | 1 `FBT001`, 1 `ANN401` | 604, 615 |
| `launch/builders.py`, `catalog.py`, `pair_coding.py` | 3 `ANN401` | 605, 606 |
| `launch/one_shot_runs.py` | 1 `FBT001`, 9 `ANN401` | 604, 607 |
| `server.py` | 2 `PLW0603` names, 1 `PLC0415`, complexity 11 | 616 |

**S8. The second step.** `git grep -n install_registry`, outside `process/`, `runs/` and `BLACKBOARD.md`: `owners.py`, `server.py`, three rows of `WORKING_AGREEMENT.md`, one value of `invariants_server_pairing.spec.ts`, one comment of `fault_signals.ts`, one line of `proposals.json`, which is history, and 88 files of `tests/`. Of those, 81 call it on the fixture's app and follow by command; seven make an app of their own or patch the name, and are changed by hand.

**S9. An app without sessions.** The routes answer for one in 25 places, all in `daemon/sessions/` and `daemon/workspace/`. The tests that use one:

| Test | What it asks | Can a running server give it |
| --- | --- | --- |
| `test_reread_language_characterization.py:249` | 503, "session registry not initialized (boot ordering)" | no: `server.py` makes both steps before it opens a listener |
| `test_reread_tables_characterization.py:110` | 404 for an unknown session's tasks | yes, and the test asks the same of an app with sessions a few lines above |
| `test_session_owners.py:27` | `app.sessions is None` | no |
| `test_program_stop.py`, four tests | a stop made without a catalog and an ending | no; they get an empty store (619) |
| eight files and single tests of three more, named in 617 | nothing of the sessions, or sessions of their own | they ask for no such answer |

**S10. The opening.** `git grep -nP '\.opening\b' -- '*.py'`: `App.opening` is set in `owners.py` and read by no code of the app, only by 13 lines of eleven tests. `Sessions.opening` holds the same object. `Sessions` is made without a program, and so without an opening, in `make_registry` and in `harness/shakeout/fixtures/write_session_shapes.py`.

### Found by reading

| Where | What | Card |
| --- | --- | --- |
| `catalog.py:144` | a check for one name in two packages of manifests, which no run can reach | 605 |
| `one_shot_runs.py` | a run is a dict of up to nine keys; an outcome and an abandoned caller share another | 607 |
| `handler.py:234–307` | three methods find their route by branches, two by a table | 611 |
| `process.py` | six functions pass the app and both servers along | 614 |
| `shutdown.py:97–139` | broad `except` lines with no reason | 613 |
| `server.py:116` | the address of the command line is written over the module's defaults | 616 |
| `launch/README.md`, five manifests | sprints, sections, line numbers of files that have gone | 608 |
| `pair_coding.bundle/per-turn.md` | an empty file | 608 |

## Cards

| Card | Slug | Kind | Files | Prerequisites |
| --- | --- | --- | --- | --- |
| 601 | the-daemon-folder-is-the-backend | move | `daemon/`, by command; every file that names it | 1143–1145, 402–583 |
| 602 | the-applications-are-in-the-backend | move | `launch/`, by command; `.importlinter`, `trace.py`, `bundles.py`, eight tests by hand | 411, 424, 425, 510, 565, 601 |
| 603 | the-backend-says-what-it-holds | finish | two `__init__.py`, the head of `owners.py` | 601, 602 |
| 604 | a-run-says-by-name-whether-it-is-awaited | finish | `one_shot_runs.py`, `run_topology.py`; three callers, four tests by command | 408, 425, 513, 565, 602, 603 |
| 605 | a-manifest-is-read-key-by-key | finish | `catalog.py`; one line of `server.py`, two tests, one entry of `dead_code_baseline.json` | 424, 602 |
| 606 | the-builders-say-what-they-are-given | finish | `builders.py`, `pair_coding.py` | 411, 605 |
| 607 | an-application-run-has-a-type | finish | `one_shot_runs.py`; three tests | 425, 581, 604–606 |
| 608 | the-applications-are-described-as-they-are | docstring | the README, five manifests; an empty file goes | 411, 602, 605 |
| 609 | a-body-says-by-name-whether-it-is-capped | finish | `exchange.py`, `waits.py` | 415, 419, 422, 601 |
| 610 | each-encoding-is-a-row-of-a-table | finish | `text_forms.py` | 462, 601 |
| 611 | every-method-answers-from-its-table | finish | `handler.py`, its test | 602, 609 |
| 612 | a-listener-is-made-with-its-app | finish | `listeners.py` | 601 |
| 613 | the-stop-ends-one-session-at-a-time | finish | `shutdown.py`; one function of `process.py`, the tests that read a count by command, one line of `vulture_whitelist.py` | 425, 429, 603 |
| 614 | the-quit-is-given-what-it-stops | finish | `process.py`, `server.py` | 605, 613 |
| 615 | the-trace-names-the-backends-folder | finish | `trace.py`, its test | 602, 604 |
| 616 | the-server-starts-in-named-steps | finish | `server.py` | 419, 431, 605, 614 |
| 617 | a-tests-app-comes-with-its-sessions | finish | `tests/conftest.py`, five tests by hand, 81 by command | 601, 602, 613, 616 |
| 618 | an-app-is-complete-once-made | finish | `owners.py`, `app_state.py`; their callers: `server.py` and eleven tests by hand, twelve by command | 565, 603, 604, 613, 616, 617 |
| 619 | the-stop-always-has-its-sessions | finish | `shutdown.py`, `one_shot_runs.py`, one test | 607, 613, 618 |

Changed by more than one card, in the order of the numbers: `.importlinter` (601, 602); `trace.py` (602, 604, 615); `one_shot_runs.py` (602, 604, 607, 619); `owners.py` (603, 604, 618); `shutdown.py` (613, 619); `app_state.py` (601, 618, then 626); `server.py` (605, 614, 616, 618); `process.py` (613, 614); `application_services/__init__.py` (603, 613); `test_server_faults.py` (602, 615); `names.json` (601, 611, 614); `dead_code_baseline.json` (601, 602, 605, 607); `vulture_whitelist.py` (613, then 628); `complexity_baseline.json` (601, 616); `WORKING_AGREEMENT.md` (601, 602, 604, 605, 607, 613, 614, 618); `test_program_stop.py` (613, 619); the tests of 617 that 618 changes again.

## Coverage

| Files | Card |
| --- | --- |
| `daemon/__init__.py`, `application_services/__init__.py` | 601, 603 |
| `app_state.py` | 618. Its line `cli_pty_sessions` belongs to the card that types a sign-in, 626 |
| `exceptions.py` | card 422 makes it; moved by 601 |
| `exchange.py`, `waits.py`, `text_forms.py` | 609, 610 |
| `handler.py`, `listeners.py` | 611, 612 |
| `paths.py` | no change after 601: it finds the window's files two folders above itself, which stays true |
| `process.py`, `trace.py` | 614, 615 |
| `owners.py`, `shutdown.py` | 603, 604, 618; 613, 619 |
| `launch/__init__.py`, `exceptions.py` | 602 |
| `builders.py`, `pair_coding.py`, `catalog.py`, `one_shot_runs.py` | 606, 606, 605, 607 and 619 |
| `launch/README.md`, the five manifests | 608 |
| the four bundles | moved by 602; read, and no change but the empty file (608) |
| `server.py` | 605, 614, 616, 618 |
| `signals_gen.py` | no change: no code finds anything in it, and its docstring is one sentence of what it is and how it is made. Its generator is `app-scripts`' |

Assertions that go (C12), each because it named a path a move takes away: in 602 `trace._LAUNCH_DIR`, `"launch" in command`, and the entry `launch` of two lists. The card says what asks the same now. In 618 three assertions go that only an app between its two steps could meet, the first three rows of S9, and three that would compare an attribute of the app with itself. No test function goes.

## What differs

- **The name of a file in a fault.** `API_REFUSED.cause` holds a function and a line. The function stays in every case, and the line moves, as it does with any edit.
- **`git_status` of an update.** `sync-kernel.sh` reads the folders `backend`, `topologies` and `command_line` for uncommitted changes, where it read four.
- **The folder of the socket** is made before the app and not after it (616).
- **The length of a turn queue** is read from the configuration just before the app is made, and not between its two steps (618).
- **An app without sessions** can no longer be made, and its 503 with it. No running server gave that answer (S9).
- **`App.opening`** goes. It was a second name for `App.sessions.opening`, and nothing of the app read it (S10).
- Nothing else: routes, answers, status codes, headers, tags, lines on standard output, options, defaults, time limits and the order of the stop are as today.

## Gaps in the plan that were filled

| Gap | Filled so | Ground |
| --- | --- | --- |
| The face of `backend/applications/` | a collection | a code fact: `bundles.py` finds the bundles through `importlib.resources.files`, which imports the package; a full face would load the runs and the example topologies at each listing. Its modules also build on one another |
| The face of `backend/` | a collection | the form's rule: its modules stand in ten layers |
| The face of `application_services/` | `ProgramOwners`, `ProgramStop`, `StopCounts` | its modules stand in one layer |
| The ids of the contracts | they stay, but for `launch-below-session-service`, now `applications-below-session-service` | the form calls one by its id, `session-below-daemon`; the one that bore the name of the folder that goes takes the new name |
| What `launch` loses with `session-below-daemon` | nothing | `daemon-not-server`, `public-names-only`, `no-test-helpers-or-command-line-of-substrate` and `daemon-layers` name each module it was kept from |
| The variable `_DAEMON_DIR` | `_BACKEND_DIR` | it is the name of a path |
| The runbook of 2026-12-18 | its paths and commands follow | the form: "the commands in `README.md`, the runbooks and `docs/`"; it is the runbook in force |
| Names of private steps, types and tests | chosen by the cards | a name inside a part is left to the writer |

## Corrected after the review

The report is `reviewer-08.md`; its findings 1, 2, 3, 7 and 8 were of this group.

| Finding | Card | Correction |
| --- | --- | --- |
| 1 | 604, 607 | `StartReport.__call__` has no `/`: with it vulture takes the method for an unused function |
| 2 | 605 | `default_bundle` has an entry in `scripts/dead_code_baseline.json` |
| 3 | 613 | `background_stopped` has a line in `vulture_whitelist.py` |
| 7 | 611 | `_answer_for` finds the answer and sends nothing; each method sends it, or its own 404. The trace's `cause` names the same five methods |
| 8 | 607 | a run changes by `attach`, `enter`, `finish`, `fail` and `close`. Its loop, task, runtime and end are its own, and the three tests that register a run use the methods |

Every later card was searched for the changed text. None quotes it: 619 changes other lines of `one_shot_runs.py`, 628 replaces another line of the whitelist, 991 and 994 use `OneShotRuns` and `StartedRun` from outside, 998 takes an argument from the head of one test that registers a run, and 1011 and 1015 move or rewrite tests beside the one that does.

## Cross-package

- **`writer-backend-b`** was told by message of the numbers of the moves, the new mypy command, the faces that are theirs, the two signatures, and that the trace names the function that refuses. It was then told of 617 and 618: that its new tests which call `install_registry` (in 636, 638 and the two cards after 639) drop the line, that the import lines 626 quotes in `app_state.py` change, and that the branches for `sessions is None` in its files are for its cards to take out. It has done all three: the branches go in 631 and 633 to 641, 626 quotes the imports as 618 leaves them, and no card from 626 to 644 names `install_registry`. mypy passes over the branches, so the app works between 618 and those cards.
- **`app-tests-backend`** follows 618 and 619: card 992 no longer reads `app.opening`, and 947, 966, 991, 992 and 993 name 619 where they rely on it.
- **`electron-hosts`** may be built before or after. The commands of 601 rewrite the paths in whatever file of `electron/` stands.
- **`electron-main`** and **`window-move`** find `backend/` in the comments of `electron/`, `web/` and `harness/`.
- **`app-scripts`** has the generator of `signals_gen.py`, and `scripts/check_server_refs.py`, where a variable is still named `daemon`. When it moves the three `run_*.py`, the README of the applications names them.
- **`app-tests-daemon`** and **`app-tests-session`** have the docstrings of the tests changed here in a few lines, and the tests of `tests/orchestration/applications/`, which go to `tests/backend/applications/`.
- **`closing`** has two lines of substrate's `docs/design/string-literal-discipline.md`, 139 and 217, which name `launch/catalog.py`; the sentence of `docs/architecture/session-and-substrate.md` that says the library owns the manifests, untrue since 2026-12-19; and the `emit_site` notes of the locked vocabulary, which name files of `daemon/` and which no check reads.

## To report

1. **`_refuse_foreign_host` does four checks in one method.** The trace names the method that refuses, so cutting it would change a payload. The same holds for every route: a refusal moved into a helper is traced under the helper's name. The supervisor has ruled that it stays so.
2. **Three `@dataclass` results stay in `one_shot_runs.py`** until after pass 6 (direction 27).

## How it was read, and the probes

Read whole with Read: the standard, first, in one Read, and its template; the runbook, the directions, the plan, the checklist, both forms, `CHUNKS.md`, the six decks the brief names; of the kit its seven documents at the top, `grammar/`, `foundations/` and the card template; every Python file of the group but `signals_gen.py`, and `launch/README.md`; `.importlinter` and `.pre-commit-config.yaml`; `run_topology.py`, `routes_topology.py`, `test_one_shot_runs_report.py`, `test_runs_in_their_windows.py` and `test_modules_import_alone.py`.

Read whole with `cat`: the manifests and bundles; the rest of the kit's text, its `AGENTS.md` as the session loads it; cards 405, 407, 410, 411, 415, 416, 419, 420, 422, 424, 425, 429, 565 and 581; `test_handler_dispatch.py`, `test_program_stop.py`, `test_session_owners.py`, `test_server_faults.py`, `test_check_server_refs.py`, `test_shipped_bundles.py`, `test_builders.py`, `test_shipped_manifests.py`, `gen_signals.py`, `threads.py` and the settings `package.json`, `electron-builder.config.js`, `setup.cfg`, `.coveragerc` and `.jscpd.json`.

Read whole with Read after the cards were written, and then against them: `bundles.py`, `test_application_manifests.py`, `test_server.py`, `test_server_topology_status_225d.py`, `test_check_complexity.py`, `test_check_dead_code.py`, `test_sync_kernel.py` and `test_harness_driver_profiles.py`. Nothing in a card changed for it. K4 asks for that reading before the card is written.

For 617 and 618, before they were written: read whole with Read, `test_server_daemon_shutdown.py`, the tests of creating, deleting, patching and isolating a session, `test_server_session_role.py`, `test_server_session_create_tools.py`, `test_server_agent_compat.py`, the two of the composite cascade, `test_server_shutdown_skips_fresh_sessions.py`, the two `test_session_registry_*`, `conftest.py`, `fault_signals.ts` and `invariants_server_pairing.spec.ts`. Read whole with `cat`: `owners.py`, `app_state.py`, `test_session_owners.py`, `test_program_stop.py`, `_quit_lock_holder.py`, `served_daemon.py`, `registry_build.py`, `test_server_session_queue_cap.py`, `test_old_tilde_workspace_159.py`, `test_server_composition_111.py`, `test_work_refused_while_stopping.py`, `test_quit_queued_turn_699.py`, `test_reread_tables_characterization.py`, `test_session_tasks_endpoints_105.py`. `test_reread_language_characterization.py` was read in two parts that cover it. K4 asks for Read without a range on those changed by hand.

The context was summarized before 617 and 618 were written, and the documents were read again only after, with Read and no range: the standard, the directions, the plan, the checklist, the form of substrate-ui and this deck. Then the cards were read whole, beside cards 607 and 613 and, with Read and no range, `owners.py`, `shutdown.py`, `sessions.py`, `app_state.py`, `server.py` and the eleven tests named above as read with `cat` or in parts, but for `test_work_refused_while_stopping.py` and `registry_build.py`, which no card changes by hand. That reading gave four corrections. 618 changed five modules by hand, and C3 allows two, so 619 takes two of them. `App.opening` was a second home of one fact (rule 16), and goes with the assertion it needed. 617 lists the files its commands change (C3), and compares the number of tests by exit code and not by eye (C11). The tests a command alone changes were read at the call and its surroundings.

Read in part, at the lines a card quotes or a search found: `signals_gen.py`, its head and its end; `README.md`, `docs/architecture/session-and-substrate.md`, and the scripts and tests that a command alone changes; cards 408, 427, 431, 454, 462, 501, 510, 513 and 516. `WORKING_AGREEMENT.md` was read in "Comments", "Tone canon", "Build and verification commands" and "Observation contract environment", after the cards were written, and in the rows above line 500 that name either folder, some of them cut at 1,500 characters.

Probes, in the scratch folder `backend-a/`:

- The three classes of `listeners.py` typed over in a small file: mypy takes them, a TCP listener binds, and the shared class stands before `TCPServer` in the order of lookup.
- A script read the cards and changed none. Each new block that parses went through ruff on standard input. Each old block was looked up in the tree, with the two moves' words turned back. Those it did not find, or found more than once, were checked by eye: they are lines an earlier card writes, or lines that stand once in the file the card names.
- The four modules given whole in 605, 607, 609 and 614 went alone through mypy, with the modules that do not exist yet passed over, and through the complexity check: nothing found.
- For 617, a script read the tests and wrote none. It listed each call of `install_registry` with what runs before it, and worked out in memory which lines the commands take and which arguments are then unused: every call is taken, and 68 functions lose `tmp_path`. The commands themselves were run on small samples typed for it, on standard input.
- For 618, the server of today was started once on a temporary state root whose `sessions` is a file. It exits with 1, and its trace holds one record, `SERVER_UNCAUGHT`, `FileExistsError`, `where` `__init__`. A small typed copy of the constructor's shape went through mypy.
- After the review: the search of 611 and the Protocol of 604 were typed in a small file, which mypy takes and which answers each path from its own row. The modules 605 and 607 give whole went through mypy, the complexity check, the format and vulture. vulture names one thing this group must answer for, `default_bundle`, which 605 now puts in the baseline. A typed class with the count of 613 is reported without its line in the whitelist, and not with it.
- The patterns of 601 and 602 were run with `git grep`, which changes nothing, to see what they take and what they leave.

No card was applied to any copy of the tree. No command of a move was run, and `lint-imports`, the dead-code check and the tests have not seen the new code: the build is their first run.
