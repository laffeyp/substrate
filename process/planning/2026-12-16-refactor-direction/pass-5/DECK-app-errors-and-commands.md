# Deck: app-errors-and-commands, cards 421–440

The group is the 67 files `CHUNKS.md` lists under "app-errors-and-commands", all in substrate-ui. The cards are written against substrate-ui `c8944615` and quote each file as cards 401 to 420 leave it. The block is full, and no row is left unwritten.

All cards are committed in substrate-ui. They run after 420, in the order of their numbers.

## Concerns

From the plan, pass 5; `FORM-substrate-ui.md`, "Errors, internal code, tooling"; and `CHUNKS.md`:

1. Each package of the app's Python keeps its errors in its own `exceptions.py`, with the names of the form's table, at the path the package has now.
2. The text of a fault begins with the new name of its class.
3. `exceptions` takes its place in the contracts that list every module.
4. `command_line/` has a face, and its bodies and tests meet rules 11 to 21.
5. The baselines and the rows of `WORKING_AGREEMENT.md` follow in the same cards.

## Searches

Run from the root of substrate-ui at `c8944615`, each without `_deprecated/`, `runs/` and `process/`.

### S1. The classes

`git grep -nP 'class \w+\(\w*(Exception|Error)\)' -- '*.py'`. 31 lines, 29 of them in the app, with the card:

```
command_line/daemon_client.py:16,20             DaemonNotRunning, DaemonError                     421
daemon/exchange.py:33,37                        BodyTooLarge, BadContentLength                    422
daemon/workspace/listing.py:41, read.py:27      SearchQueryError, WorkspaceConflictError          423
launch/catalog.py:35                            ManifestError                                     424
session_vocabulary/refusals.py:9–48             the seven refusals                                425
language_analysis/child_process.py:54,58,62     ChildAbandoned, ChildrenStopped, ChildDied        426
guidance_bundles/bundles.py:31–47               BundleError and its four                          427
guidance_bundles/template.py:28                 TemplateError                                     427
session_catalog/name_index.py:20                NameCollision                                     428
turn_execution/dispatcher.py:34–46              four errors of a turn                             429
workspace_access/folder.py:24                   WorkspaceEscapeError                              430
```

The two others are in tests: `test_context_tokens_cache.py:47` and `tests/orchestration/support/sandbox.py:48`.

### S2. Their readers

`git grep -nP` for the names of S1, over every kind of file: 57 of the 67 files hold one, and the other ten are modules of `command_line/`. Outside the list: `harness/file_service_parity.ts:4102`, which holds Python in a string (423); `WORKING_AGREEMENT.md`; `substrate_boundary.py`, which card 419 removes; and `harness/shakeout/run_panes.ts:13`, where "Stopping" is a word of a sentence. `BLACKBOARD.md` and `KIT_DIARY.md` are history.

### S3. Who prints the name of a class

`git grep -nE 'type\((exc|error|link|e)\).__name__|describe_error'` over the app: the faults of `daemon/exchange.py`, the traces of `daemon/trace.py`, the reports of runs and children, and three lines of the command line. One test reads such a text, `tests/test_language_in_child_722.py:135` (426). No code of `web/`, `electron/` or `harness/` looks for a class by its name.

### S4. The codes

`ruff check --isolated` with the codes of the standard: 29 findings in `command_line/` and 37 in `tests/orchestration/command_line/`, of which 13 are `INP001`, which does not apply to tests. Cards 421 and 431 to 440 leave none in the package.

### S5. The settings

`.importlinter` names each module that gets an `exceptions` beside it, in `session-layers`, `session-language-layers`, the contracts of the members and the forbidden contracts of the peers (425 to 430). `tests/orchestration/test_modules_import_alone.py` lists every module of `topologies/` and `launch/` (424 to 430). `scripts/complexity_baseline.json` has three entries of `command_line/`, and `names.json` three, with two of its tests (437 to 440).

### Found by reading

| Where | What | Card |
| --- | --- | --- |
| `daemon_client.py` | eight functions each compare a status and raise | 432 |
| `daemon_client.py:168` | `_status`, a key nobody reads | 432 |
| `configuration.py:39–42` | three defaults read and given to nobody | 433 |
| `daemon.py:37,70` | the path of the server checked twice | 434 |
| `builder.py:38` | every exception caught, where one can be raised | 434 |
| `builder.py` | no test; `test_verbs_listed.py` only finds its name in the help | 434 |
| `bundle.py:122` | a table of four names to themselves | 436 |
| `chat_stream.py:58,65` | every exception caught, so a fault in the code is silent | 437 |
| `chat.py:63` | one function of 136 lines that changes its caller's dict | 438 |
| `test_chat_slash_commands.py` | a test sets the driver the session already has | 438 |

## Cards

| Card | Slug | Kind | Files | Prerequisites |
| --- | --- | --- | --- | --- |
| 421 | the-command-line-has-a-module-of-errors | move | `command_line/exceptions.py`, `daemon_client.py`; three readers | 405, 412, 419 |
| 422 | the-daemon-has-a-module-of-errors | move | `daemon/exceptions.py`, `exchange.py`; two readers | 415, 419 |
| 423 | the-workspace-routes-have-a-module-of-errors | move | `daemon/workspace/exceptions.py`, `listing.py`, `read.py`; six readers | 422 |
| 424 | the-applications-have-a-module-of-errors | move | `launch/exceptions.py`, `catalog.py`; a test | 419 |
| 425 | the-refusals-are-the-sessions-errors | move | `topologies/session/exceptions.py`, from `refusals.py`; thirteen readers by command | 408, 416, 419, 420, 424 |
| 426 | the-language-child-has-a-module-of-errors | move | `language_analysis/exceptions.py`, `child_process.py`; three readers | 410, 419, 425 |
| 427 | the-guidance-bundles-have-a-module-of-errors | move | `guidance_bundles/exceptions.py`, `bundles.py`, `template.py`; three readers | 419, 426 |
| 428 | a-taken-name-has-its-error | move | `session_catalog/exceptions.py`, `name_index.py`; seven readers | 419, 425, 427 |
| 429 | the-errors-of-a-turn-have-their-module | move | `turn_execution/exceptions.py`, `dispatcher.py`; fourteen readers | 408, 419, 422, 425, 428 |
| 430 | a-path-outside-the-workspace-has-its-error | move | `workspace_access/exceptions.py`, `folder.py`; seven readers | 421–429 |
| 431 | the-command-line-lists-its-modules | finish | `command_line/__init__.py` | 421 |
| 432 | a-call-says-which-answers-it-accepts | finish | `daemon_client.py` | 405, 421 |
| 433 | the-defaults-of-a-chat-have-a-type | finish | `configuration.py`, two lines of `chat.py` | 405, 421 |
| 434 | the-path-of-the-server-is-checked-once | finish | `daemon.py`, `builder.py`; a new test, `test_builder.py` | 405, 432, 433 |
| 435 | the-bundle-verbs-are-tested-in-a-state-folder | finish | two tests | 405 |
| 436 | the-bundle-wizard-names-its-steps | finish | `bundle.py`, a test | 405, 427, 435 |
| 437 | the-terminal-draws-each-kind-of-event | finish | `chat_stream.py`, its test | 412, 421, 432 |
| 438 | each-slash-command-is-a-function | finish | `chat.py`, its test | 421, 432, 433 |
| 439 | the-chat-loop-names-its-steps | finish | `chat.py`, its test | 421, 432, 433, 437, 438 |
| 440 | a-sessions-row-and-its-age-are-found-in-one-place | finish | `session.py`, `handoff.py` | 421, 431–439 |

Changed by more than one card, in the order of the numbers: `.importlinter` (422, 425–430), `test_modules_import_alone.py` (424–430), `WORKING_AGREEMENT.md` (421–431, 433, 438, 439), `names.json` (437–440), `complexity_baseline.json` (437–439), `chat.py` (421, 433, 438, 439), `routes_write.py` (422, 423, 429, 430), `routes_search.py` (422, 423, 430), `routes_agent.py` (425, 428, 429), `routes_edit.py` (427, 428), `routes_turn.py` and `shutdown.py` (425, 429), `test_program_stop.py` (425, 429), `test_session_search_435.py` (423, 430), `test_chat_last_reply.py` (421, 439).

## Coverage of the 67 files

| Files | Cards |
| --- | --- |
| `command_line/`, 13 files | 421, 431–440. `__main__.py`, `console.py` and `language.py` were read against rules 11 to 21 and need no change |
| `daemon/`, 14 files | 422, 423, 425–430: the import and the name of each error. Their bodies are `backend`'s |
| `launch/catalog.py`, `one_shot_runs.py` | 424, 425 |
| `topologies/session/`, 11 files | 425–430 |
| `tests/`, 27 files | 421, 423–430 and 439 |

Outside the list the cards change five tests of the command line's own (435, 437, 438) and of the wizard (436), `harness/file_service_parity.ts` (423), `tests/orchestration/test_modules_import_alone.py` and the settings of S5.

Card 434 adds `tests/orchestration/command_line/test_builder.py`: three cases that pin what `builder` does today, run on the old module before the card changes it. Card 948 takes it to `tests/command_line/`.

No test goes. `test_chat_loop.py`, `test_chat_slash_commands.py` and `test_chat_last_reply.py` are written again, and each card says where the old assertions are.

## Gaps in the plan that were filled

| Gap | Filled so | Ground |
| --- | --- | --- |
| The layer of the five `exceptions.py` inside packages of the session | beside the module each error leaves | a code fact: `TornRecordOnResumeError` reads `damage_words`, so it cannot stand in the layer of the session's own errors. The contracts of the members are exhaustive and ask for each |
| The forbidden contracts that list each module of a package | the new module joins each list that names the one it leaves | rule 9: the errors were in those lists, and no contract is made weaker |
| `daemon/exceptions.py` in `daemon-layers` | the lowest layer | that contract names each module of `daemon/`, and this one imports none |
| The face of `command_line/` | a collection: it lists its modules and imports none | rule 5: five verbs bear the name of their module, and `server.py` needs the client alone |
| Where the slash commands stand | in `chat.py` | the form: "its modules keep their names, with exceptions.py beside them" |
| The names `SlashRouter`, `run_loop`, `Defaults`, the private steps and the tests | chosen by the cards | a name inside a part is left to the writer |

## Cross-package

- **`session-forms`** finds `turn_execution.exceptions` in the contracts, and `topologies/session/exceptions.py` for the face of the session.
- **`session-prompts-and-drivers`** has the docstrings and bodies of `bundles.py` and `template.py`, and the face of `guidance_bundles/`; **`session-records-and-language`** has those of `child_process.py`, and the faces of the packages that got an `exceptions.py`.
- **`backend`** moves the three new modules of `daemon/` and `launch/` with their folders, and renames two lines of the contracts. `session_patch` still catches every exception to find `NameCollisionError`.
- **`app-tests-session`** has `tests/orchestration/command_line/`. Left there: `Any` in two parameters of `session_records.py`, one import inside a function of `test_session_verbs.py`, and the abbreviations of `test_chat.py`, `test_chat_signals.py` and `test_session_verbs.py`. `test_refusals.py` keeps its name.

## To report

- **`session set-name` says it renamed a session when the daemon answered 409.** `patch_session` accepts that status and the verb does not look at it. It is so today, and the cards leave it: a refactor changes no printed text.
- **Two texts change by design.** A fault of the language child answers `ChildDiedError: …` and `ChildrenStoppedError: …`, and the trace's `error_type` holds the same names, as the form says.

## How it was read, and the probes

Read whole with Read: the 67 files; the standard and its template; the runbook, the directions, the plan, the checklist, both forms, `CHUNKS.md` and the three decks; and of the kit its seven documents at the top, `grammar/`, `foundations/`, `templates/`, `handoffs/` and `lib/sdd.py`. Its `example/` was read whole with `cat`, and its `AGENTS.md` and `CLAUDE.md` as the session loads them. Read whole with `cat`: cards 137, 186, 405, 407 to 412, 415, 416, 419 and 420; the other tests of `tests/orchestration/command_line/`, `test_wizard_templates.py` and `test_modules_import_alone.py`; `.importlinter`, the hook's settings, the checks of the hook and the two `conftest.py`. `WORKING_AGREEMENT.md` was read in "Comments", in the rows that name a file changed by hand, and in the build line; `harness/file_service_parity.ts` at the lines card 423 quotes.

Probes, in the scratch folder `app-errors/`:

- A package of two modules, typed for it, with a face that lists them and imports none: ruff, mypy and vulture take it.
- A script read the cards and changed none. Each old block stands once in the file its card names. Each new file went alone through ruff on standard input: its format holds, and the codes of the standard find nothing.

- The test of card 434, typed in the scratch folder, ran against `command_line/` at `c8944615`: three passed.

No card was applied to any copy of the tree. mypy, `lint-imports` and the tests have not seen the new modules: the build is their first run.
