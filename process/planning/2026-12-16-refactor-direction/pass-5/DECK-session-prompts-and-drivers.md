# Deck: session-prompts-and-drivers, cards 501–519

The group is the 34 files `CHUNKS.md` lists under "session-prompts-and-drivers", all in substrate-ui, and the readers of the drivers in `daemon/`. The cards are written against substrate-ui `c8944615` and quote each file as cards 381 to 468 leave it.

All cards are committed in substrate-ui. They run after 468, in the order of their numbers, and before 551. The app works after each.

**What the cards hold.** 501 to 516 bring in the class `Driver` with its readers, the six faces, and docstrings without history for every module of the group that had one. 517 to 519 bring the bodies of the last four modules to rules 11 to 21. Every file of the group is written; none has been built.

## Concerns

From the plan, pass 5; `FORM-substrate-ui.md`, "The Python", "Faces" and "Layers"; `DECK-session-forms.md`, "Cross-package"; and the brief:

1. A driver is the frozen Struct `Driver`, with `ModelFamily` and `ModelPin` (comment 22). Its readers change in the same card, and no module asks for a driver by a chain of names.
2. No `__init__.py` is empty. A folder of several layers lists its modules.
3. Docstrings without history. `interrupt_fragment.py` and `baseline.py` follow the cards of `session-forms`.
4. Rules 11 to 21, and every code of the standard.

## Searches

Run from the root of substrate-ui at `c8944615`, without `_deprecated/`, `runs/`, `process/` and `harness/fixtures/`. `git grep -E` on this machine does not know `\b`, so every pattern that needs it runs with `-P`.

**S1. The readers of the catalog.** `git grep -nE 'KNOWN_CLI_ADAPTERS|cli_catalog'`. In the app: `cli_versions.py:90,107,147`, `ollama_probe.py:81,95,96`, `responders.py:71,85,102,110,124`, `roster.py:42,49`, `login.py:27,61`, `daemon/drivers/routes.py:93`, `routes_turn.py:103`, `routes_agent.py:44,46`. In the tests, eight files. All in 501. `routes_agent.py` reads the names alone and does not change.

**S2. Chains of driver names.** By reading: `cli_versions.py:134,165–169`, `login.py:44–53,75`, and the chain of styles in `responders.py:75–81`. All in 501. One question about one name stays, `context_window.py:140`, because only Codex has a settings file that Substrate reads.

**S3. Who stands in for the version tree.** `git grep -nP '"probe"'` in `tests/`: `test_roster_discovery.py:24`, `test_roster_reasoning_levels.py:111`, `test_server.py:299`. Each gave a dict. All in 501.

**S4. The codes.** `ruff check --isolated` with the codes of the standard, over the four folders, `daemon/drivers/`, `routes_agent.py` and `routes_turn.py`: 44 findings.

| Where | Findings | Card |
| --- | --- | --- |
| the six faces | 6 `D104` | 516 |
| `child_session.py`, `delegate_tool.py` | 5 `ANN401` | 515 |
| `context_window.py` | 1 `PLC0415` | 505 |
| `mcp_channel.py` | 2 `ANN401`, 1 `FBT001` | 506 |
| `ollama_probe.py`, `roster.py` | 1 `ANN401`, 2 `PLC0415` | 503 |
| `responders.py` | 1 `ANN401` | 504 |
| `response_execution.py` | 1 `ANN401` | 517 |
| `continued_session.py` | 1 `PLC0415` | 508 |
| `fragments.py`, `roles.py` | 2 `PLC0415` | 509 |
| `bundles.py`, `template.py` | 1 `PLC0415`, 1 `ANN401` | 510 |
| `interrupt_fragment.py` | 1 `ANN401` | 507 |
| `model_prompt.py` | 1 `ANN401` | 514 |
| `skills.py` | 1 `PLC0415`, 1 `ANN401` | 511 |
| `session_prompt_producer.py` | 1 `ANN401` | 512 |
| `listings.py` | 3 `PLC0415` | 513 |
| `run_topology.py` | 1 `FBT001` | `backend`, below |
| `login.py`, `daemon/drivers/routes.py`, `routes_agent.py`, `routes_turn.py` | 10 | `backend`, below |

**S5. The baselines.** Of the group's modules, `scripts/complexity_baseline.json` holds nine functions. Cards 501, 510, 512 and 513 take six out: `parse_cursor_agent_list_models`, `load_bundle`, `list_bundles`, the two of `session_prompt_producer.py` and `_make_list_records_impl`. Cards 517, 518 and 519 take out the last three: `harness_stream` (28), `event_lines` (12) and `make_delegate` (31).

### Found by reading

| Where | What | Card |
| --- | --- | --- |
| `model_class.py:43` | `is_cli` switches `classify` between two jobs | 502 |
| `responders.py:94` | one method picks, keeps and builds two kinds of Responder | 504 |
| `context_window.py:36–42` | seven constants that are one set of words | 505 |
| `continued_session.py:29–78` | a chain of tests on the kind of an event | 508 |
| `bundles.py:68–73` | a name imported in a function and given to itself | 510 |
| `skills.py:10`, `roles.py:9` | docstrings that place shipped files in folders that have gone | 511, 509 |
| `session_prompt_producer.py:93–138` | one body for two runs, which asks six times which it is | 512 |
| `response_execution.py:121–266` | one function of seven jobs, with a chain of tests on the type of an item; two generators fill a dict their caller reads | 517 |
| `response_execution.py:347` | the answer of a native driver that does not stream has no test | 517 |
| `model_prompt.py:163–211`, `219–252` | a chain of tests on the kind of an event; the four parts of a prompt's head without names | 518 |
| `model_prompt.py:193–197`, `history_window.py:40–44` | one expression written twice, the tool of a result | 518 |
| `history_window.py:91–133` | three jobs, with two functions inside | 518 |
| `delegate_tool.py:89–379` | 290 lines with six functions inside, a count kept in a dict, and the schema | 519 |

## Cards

| Card | Slug | Kind | Files | Prerequisites |
| --- | --- | --- | --- | --- |
| 501 | a-driver-is-a-type | add, fold | `driver.py`, `cli_catalog.py`, `cli_versions.py`; six readers, ten tests, the settings | 407, 419, 425, 429, 437–439, 447, 448, 453, 462, 463 |
| 502 | a-models-class-is-one-of-four | finish | `model_class.py`, `guidance_level.py`; one method, two tests | 501 |
| 503 | the-roster-names-its-steps | finish | `ollama_probe.py`, `roster.py`; two tests | 407, 501, 502 |
| 504 | each-kind-of-responder-is-built-in-one-place | finish | `responders.py` | 407, 501 |
| 505 | a-context-window-names-its-source | finish | `context_window.py`, its test | 407, 463, 503 |
| 506 | the-mcp-channel-answers-each-method-apart | finish | `mcp_channel.py`; one call in `lifecycle.py`, one in a test | 388, 408, 458 |
| 507 | the-interrupt-and-the-baseline-say-what-they-do | finish | `interrupt_fragment.py`, `baseline.py` | 446, 448 |
| 508 | each-continued-event-has-its-builder | finish | `continued_session.py`, `resource_names.py` | 384 |
| 509 | a-role-is-looked-up-layer-by-layer | finish | `roles.py`, `fragments.py` | 408 |
| 510 | a-bundle-is-read-in-named-steps | finish | `bundles.py`, `template.py`; one test | 427, 447, 448, 501 |
| 511 | a-skill-is-asked-for-by-its-name | finish | `skills.py` | 408, 502 |
| 512 | an-opening-and-a-change-are-two-runs | finish | `session_prompt_producer.py` | 408, 510 |
| 513 | the-listing-tools-read-one-folder-at-a-time | finish | `listings.py`; one test | 408, 512 |
| 514 | the-prompt-and-its-window-tell-no-history | docstring | `model_prompt.py`, `history_window.py` | 384, 407 |
| 515 | a-delegated-task-says-what-it-is-given | finish | `child_session.py`, `delegate_tool.py` | 408, 425, 429, 447 |
| 516 | the-prompts-and-the-drivers-have-faces | finish | six `__init__.py` | 427, 454, 455, 501 |
| 517 | a-driver-is-heard-item-by-item | finish | `response_execution.py`; one new test | 386, 407, 408, 452, 460, 461, 506, 513 |
| 518 | each-kind-of-event-has-its-line | finish | `model_prompt.py`, `history_window.py` | 460, 461, 463, 507, 508, 510, 514, 517 |
| 519 | a-delegation-is-asked-in-one-of-three-ways | finish | `delegate_tool.py`; one new test | 515, 516, 518 |

Changed by more than one card, in the order of the numbers: `ollama_probe.py` (501, 502, 503), `responders.py` (501, 504), `roster.py` (501, 503), `test_roster_reasoning_levels.py` (501, 503), `model_prompt.py` and `history_window.py` (514, 518), `delegate_tool.py` (515, 519), `complexity_baseline.json` (501, 510, 512, 513, 517, 518, 519), `dead_code_baseline.json` (501, 503, 505), `names.json` (501, 503, 504, 507, 518, 519), `WORKING_AGREEMENT.md` (501, 502, 503, 505, 511, 516, 517, 518, 519).

**The branches of 517 and 519.** Each card has a table of the branches it moves and the test that pins each. Seven branches of `response_execution.py` and eight of `delegate_tool.py` had none that the reading found; the two new files pin them, without a live model. Each card runs its new file on the old module first, then changes the module. Two things are not pinned: that a child's hook is registered before its turn begins, which `session_child` does and no card changes; and the `KeyError` of a native stream that ends without its reply, which 517 keeps and which the one native driver cannot cause.

**The bytes of 518.** The card runs one script on the old code and on the new, over six committed records, the five pinned frame streams and one typed conversation with the kinds of event they lack, and compares the two outputs. Card 519 compares the description and the schema of `delegate` in the same way.

## Coverage of the 34 files

| Files | Card |
| --- | --- |
| the six `__init__.py` | 516 |
| `child_session.py`, `delegate_tool.py` | 515; the body of the second, 519 |
| `cli_catalog.py`, `cli_versions.py` | 501 |
| `context_window.py`, `mcp_channel.py` | 505, 506 |
| `model_class.py`, `guidance_level.py` | 502 |
| `ollama_probe.py`, `roster.py`, `responders.py` | 501 and 502 to 504 |
| `response_execution.py` | 517 |
| `baseline.py`, `interrupt_fragment.py` | 507 |
| `continued_session.py`, `resource_names.py` | 508 |
| `fragments.py`, `roles.py` | 509 |
| `bundles.py`, `template.py` | 510 |
| `skills.py`, `session_prompt_producer.py` | 511, 512 |
| `history_window.py`, `model_prompt.py` | 514; their bodies, 518 |
| `notices.py`, `assembly.py` | no change: read against rules 8 and 11 to 21 |
| `listings.py` | 513 |
| `run_topology.py` | no change here: its one finding is the signature of `OneShotRuns.start` |

## Cross-package

Files outside the group that a card changes: `daemon/drivers/login.py`, `daemon/drivers/routes.py` and `daemon/sessions/routes_turn.py` (501), `topologies/session/producers/lifecycle.py`, one call (506), the tests the cards name, `.importlinter`, the baselines and `WORKING_AGREEMENT.md`.

- **`session-forms`**: card 506 changes `McpChannels.deliver` to `deliver(session_id, call_id, output, *, ok)` and the one call of it. Its writer was told by message. No card of 441 to 468 names `deliver`. Cards 517 and 518 keep every name that 460, 461 and 463 import, with its parameters in their order.
- **`session-records-and-language`**: cards 551 to 553 quote two rows of `WORKING_AGREEMENT.md` on faces. Card 516 adds a row of its own and leaves those alone. No name its files use changes. Card 576 gives the slice of a record a named tuple; `prefix_context_slice` unpacks it as before, and 519 does not touch that function.
- **`backend`** has the bodies of `login.py`, `routes.py`, `routes_agent.py` and `routes_turn.py`, with ten findings of S4. `cli_pty_start` keeps a sign-in as a dict of seven keys. It also has `OneShotRuns.start(…, await_completion: bool, …)`, whose signature `ApplicationStarter` in `run_topology.py` repeats; the two and their callers change together. `bundles.py` names the package `launch` in a string.
- **`app-tests-session`** and **`app-tests-daemon`** have the docstrings of the tests that cards 501 and 506 change in a line or two.
- **After pass 6**, the annotations of `OllamaAnswer`, `McpCall`, `McpChannel`, `DriverAnswer`, `DriverCall` and `ChildOutcome` come out. No card here writes a new one.

## Gaps in the plan that were filled

| Gap | Filled so | Ground |
| --- | --- | --- |
| Where the behavior that differs by driver goes, when `Driver` has the 15 keys and no more | a table of functions by the driver's name, in the module that needs it | rule 13; the form fixes the fields |
| The type of `mcp_style` | `McpStyle`, a `StrEnum` in `driver.py` | rule 16, "a fixed set of choices is an `Enum`" |
| The type of what `CliVersions.probe` gives | `VersionTree`, whose families are `ModelFamily`, in `cli_versions.py` | rule 16; the answer of `/api/models` keeps its keys |
| The layer of `driver.py` | beside `cli_catalog` | a code fact: it imports nothing of the session, and `session-layers` is exhaustive |
| Which folders are collections | `model_drivers/`, `prompt_assembly/`, `session_tools/` | the form's rule, read against `session-layers` |
| The function `guidance_level`, which bears the name of its module | not in the face | rule 5 |
| Names of private steps, types and tests | chosen by the cards | a name inside a part is left to the writer |

## What differs

- `/api/models`, every prompt, every argv and every refusal stay as they are.
- `mcp_flags` had a `ValueError` for a style it did not know. The type has three styles, so no code can reach it, and it goes.
- A list command whose driver has no parser is not run. No driver of the catalog has one.
- When the generator of a program's step is closed while it waits at a `yield`, its two readers are now cancelled before the channel closes, by `aclosing`. Today the inner generator is left to the event loop to close. The order within the step is the same.

Left as they are, because other cards hold them: `DriverAnswer` is built empty and filled as the call ends, since card 460 builds it and its Events are yielded on the way; the turns `plan_history` is given and the savings of a turn stay tuples, since cards 460 and 463 pass and pin them. `asyncio.TaskGroup` is not used in 517: it would wrap the error of a program in an `ExceptionGroup`, and the record would tell another error than today.

## To report

1. **`list_command` and the sign-in commands are checked to be argv lists in three places, against a type that already says so.** `test_start_refuses_a_cli_it_cannot_spawn` pins the answer 500, and a check may not become looser, so card 501 keeps them.
2. **A bundle that says nothing of retrieval has `retrieval_kind` `"None"`.** It is so today and nothing reads it. Card 510 keeps it.
3. **An MCP call can be left without an answer for an hour.** `harness_stream` moves each call from the channel to a queue of its own. If the program's stream ends with a call still in that queue, the step ends, and the channel, as it closes, answers only the calls it still holds. The thread that asked then waits out `_CALL_WAIT_SECONDS`, 3600. It was found by reading and not made to happen; a program would have to end its stream while a call is on its way. Card 517 keeps it, since a refactor changes no behavior.
4. **One session whose `manifest.json` holds `null` makes `list_records` fail for every session.** Today's answer is `AttributeError: 'NoneType' object has no attribute 'get'`, and a manifest that holds a list or a number fails in the same way. One that is torn, or is no JSON, is left out of the list. Card 513 keeps both answers and has a test for each.

## What the review corrected

The review found three faults in two cards; a fourth was found while the first was mended. Each is back to what today's code does, and each has a case in the card's tests, which also pass on today's code.

| Card | Fault | Correction |
| --- | --- | --- |
| 510 | the lists of the corpus and of the tools were checked after the prose was read, so a bundle with two faults was refused for the other one, and `list_bundles` left it out where it fails today | the schema version, `extends`, the corpus and the tools are worked out in that order above `return Bundle(…)` |
| 510 | a path of the corpus that is a number was made text before it was joined to the folder, and so accepted; today it raises `TypeError`. Not in the review | the path is joined as it came |
| 513 | the time of a row was read before its status was asked, so a row of another status could fail the call | the status is asked first |
| 513 | a manifest that holds `null` was taken for one that cannot be read | the errors of reading are caught where the folder is passed over, and `null` fails as today |

No later card quotes a line that changed. 602 changes another function of `bundles.py`; 951 and 952 move the two test files, and 972 replaces the docstring of one.

## How it was read, and the probes

Read whole with Read: the standard, first, in one Read, and its template; the runbook, the directions, the plan, the checklist, both forms, `CHUNKS.md` and the six decks the brief names; of the kit its six documents at the top, `foundations/`, `PRINCIPLES.md`, `BOOTSTRAP.md` and the card template; the 28 files of the group that are not empty; the four readers in `daemon/`; and `tests/test_server.py`. The kit's `AGENTS.md` and `CLAUDE.md` were read as the session loads them, and the rest of its text with `cat`, two listings of it from the file the tool kept.

Read whole with `cat`: cards 384, 386, 388, 405, 407, 408, 415, 419, 425, 427 to 429, 437, 442, 443, 452 to 455, 458, 460, 461, 463 and 062 and 070; the tests of `tests/orchestration/drivers/` but for the two with a live lookup and `test_command_line_context_tokens.py` and `test_ollama_reasoning_request.py`; `test_mcp_channel.py`, `test_defect_closed_loop.py`, `test_guidance_levels.py`, `test_pty_routes_characterization.py`, `test_daemon_descriptor_bound.py`, `test_driver_slash_pass_through_123.py` and `test_server_composition_111.py`, which a card changes; `.importlinter`, the hook's settings, `model_step.py`, `registrations.py`, `inputs.py` and `from_manifest.py`. K4 asks for Read on a file a card changes, and these tests were read whole but with `cat`.

For 517 to 519, read whole: with Read, the standard again, the four source modules, `child_session.py`, `mcp_channel.py`, `test_mcp_channel.py`, `test_respond_streaming_frames.py`, `test_harness_calls_recorded.py`, `test_harness_reasoning_frames.py`, `test_native_streaming_frames.py`, and `test_delegate_child_session.py`, `_via_standing_session`, `_reaches_an_ended_or_vanished_session` and `_arguments`; with `cat`, cards 446, 448, 460, 462, 463, 468 and 576, `test_delegate_context_slice.py`, `_schema` and `_to_named_session`, `test_tools_say_what_comes_next.py`, and the tests of the prompts, the window, the thinking and the failed turn that the cards name. No test is changed by the three cards.

**Cards 446, 448, 462 and 468 against the cards here.** Nothing had to be mended. 507 rests on 446 and 448, and says of the interrupt and the baseline what they leave. 501 names 448 and 462, and 510 names 448, for the order of `complexity_baseline.json` alone; the entries they take out are others. No card here names 468: it changes `threads.py`, which none of them touches.

Read in part: card 016, to its line 130 or so; cards 447, 464 to 467 and 551 to 559, in the lists of files they change and the lines a search found; `one_shot_runs.py`, `check_dead_code.py` and `check_complexity.py`. `WORKING_AGREEMENT.md` was read in "Comments", "Tone canon", "Build and verification commands" and "Observation contract environment", and in every row above line 500 that names a file of the group.

Not read: cards 382, 383, 385, 387, 391 to 394, 409 to 414, 441, 444, 445, 449 to 451, 456, 457 and 459.

Probes, in the scratch folder `session-prompts/`, each on a few lines typed for it:

- msgspec leaves an unset field out of the JSON, writes `None` as `null`, and gives each Struct its own copy of an empty dict by default.
- vulture, run over the app's own folders beside a file of field names typed for it, reports `default_pin_id`, `can_disable` once its one reader is gone, and the member `LIVE`; it does not report `label`.
- A package of two files whose module looks its own package up with `importlib.resources.files` loads through a face that imports that module, on Python 3.14.
- A generator inside a generator, closed at a `yield`, cancelled in a wait and failing, with `aclosing` and a channel around it: each time the reader ends first and then the channel, and the error comes out as it was raised. mypy accepts the file, `TypeGuard` and `**` of a dict of strings among its lines.

A script read the cards and changed none. It looked up each quoted old block in the committed file and sent each new block through ruff on standard input. The five old blocks it does not find are ones that cards 388, 407, 408, 501 and 514 write, each checked by eye.

**Three texts of the cards were run on the code of today, from the scratch folder, with nothing written in the repository.** They are tests and a comparison, not the changes:

- The new test files of 517 and 519, with the import names of today put back: all pass, the file of 519 again after it was corrected, with 8 tests. So they pin what the old code does.
- The script of 518, on the archive of `c8944615` and on the working tree, which hold the same code: 9,888 lines each, equal. Of 9,074 plans among them, 6,266 have outputs cleared and 812 drop turns.

**518 and 519 were read once more**, whole, beside the modules they change and the cards before them, after the directions, the plan, the checklist and the form had been read again. Corrected:

- 519: its new tests replaced `TurnDispatcher.turn_sync`, a piece of the app (rule 21). They now run sessions through `build_registry` and replace the model alone.
- 518: `event_saving` and `event_lines` still each kept the tool of a harness's call in the same words (rule 12); `keep_harness_tool` does it for both. The check that both modules have left the baselines asked after one of them.

Loaded from the cards' text in memory, the corrected modules pass 515 tests of the delegation, the prompts, the session and the bundles, and 518's script gives the same 9,888 lines as today's code. mypy passes on the three modules.

**The corrected text of 510 and 513 was run in memory, as the review asked.** The review's probe `r07/odd.py` gives the same five lines on today's code and on the cards' text. The two test files with their six new tests pass on both, 26 cases each. With the modules loaded from the cards, 335 tests pass, those two files and the standing tests of the bundles, the tools, the wizard and the memory. mypy passes on the two modules, and no function is over the limit of complexity.

**One check came near the rule against applying a card.** The text of two new files of card 501, `driver.py` and `cli_catalog.py`, was evaluated in memory and the catalog compared with the committed dict: equal, with 20, 8 and 5 pinned models. Nothing was written and no tree was copied.

No card was applied to any copy of the tree. But for what is said here of 510, 513, 518 and 519, the writer ran no new code through mypy or the tests, and `lint-imports` has seen none: the build is its first run.
