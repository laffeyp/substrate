# Deck: session-prompts-and-drivers, cards 501–516, and three rows left

The group is the 34 files `CHUNKS.md` lists under "session-prompts-and-drivers", all in substrate-ui, and the readers of the drivers in `daemon/`. The cards are written against substrate-ui `c8944615` and quote each file as cards 381 to 468 leave it.

All cards are committed in substrate-ui. They run after 468, in the order of their numbers, and before 551. The app works after each.

**What is done and what is not.** Cards 501 to 516 bring in the class `Driver` with its readers, the six faces, and docstrings without history for every module of the group that had one. The bodies of four modules are not brought to rules 11 to 21: they are rows 517 to 519 below. The group is not finished until those are written.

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
| `response_execution.py` | 1 `ANN401` | row 517 |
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

**S5. The baselines.** Of the group's modules, `scripts/complexity_baseline.json` holds nine functions. Cards 501, 510, 512 and 513 take six out: `parse_cursor_agent_list_models`, `load_bundle`, `list_bundles`, the two of `session_prompt_producer.py` and `_make_list_records_impl`. Three stay for the rows: `harness_stream` (28), `event_lines` (12) and `make_delegate` (31).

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
| 510 | a-bundle-is-read-in-named-steps | finish | `bundles.py`, `template.py` | 427, 447, 448, 501 |
| 511 | a-skill-is-asked-for-by-its-name | finish | `skills.py` | 408, 502 |
| 512 | an-opening-and-a-change-are-two-runs | finish | `session_prompt_producer.py` | 408, 510 |
| 513 | the-listing-tools-read-one-folder-at-a-time | finish | `listings.py` | 408, 512 |
| 514 | the-prompt-and-its-window-tell-no-history | docstring | `model_prompt.py`, `history_window.py` | 384, 407 |
| 515 | a-delegated-task-says-what-it-is-given | finish | `child_session.py`, `delegate_tool.py` | 408, 425, 429, 447 |
| 516 | the-prompts-and-the-drivers-have-faces | finish | six `__init__.py` | 427, 454, 455, 501 |

Changed by more than one card, in the order of the numbers: `ollama_probe.py` (501, 502, 503), `responders.py` (501, 504), `roster.py` (501, 503), `test_roster_reasoning_levels.py` (501, 503), `complexity_baseline.json` (501, 510, 512, 513), `dead_code_baseline.json` (501, 503, 505), `names.json` (501, 503, 504, 507), `WORKING_AGREEMENT.md` (501, 502, 503, 505, 511, 516).

## Rows left to write

Each stands alone, and the app works with any of them undone. They are numbered from the block, which has room.

| Row | File | What |
| --- | --- | --- |
| 517 | `model_drivers/response_execution.py` | 1 finding, the `driver` of `native_stream`; `harness_stream`, complexity 28, is one function of 146 lines with three nested ones and a chain of tests on the kind of an item; three generators fill a dict their caller reads, and `DriverAnswer` is built empty and filled later (rule 15); two tasks are held by hand where `asyncio.TaskGroup` may hold them (rule 20). Cards 460 and 461 use `DriverAnswer`, `DriverCall`, `native_call`, `text_or_harness_call`, `streams_events`, `thinking_frames` and `usage_of` |
| 518 | `prompt_assembly/model_prompt.py`, `history_window.py` | `event_lines`, complexity 12, a chain of tests on the kind (rule 13); `head_block` and `plan_history` do several jobs; a turn's size and savings go about as tuples (rule 16). Card 463 and `inputs.py` use their names |
| 519 | `child_session_delegation/delegate_tool.py` | `make_delegate`, complexity 31, one function of 290 lines with six nested ones that change a dict of one number (rules 14 and 15) |

## Coverage of the 34 files

| Files | Card |
| --- | --- |
| the six `__init__.py` | 516 |
| `child_session.py`, `delegate_tool.py` | 515; the body of the second, row 519 |
| `cli_catalog.py`, `cli_versions.py` | 501 |
| `context_window.py`, `mcp_channel.py` | 505, 506 |
| `model_class.py`, `guidance_level.py` | 502 |
| `ollama_probe.py`, `roster.py`, `responders.py` | 501 and 502 to 504 |
| `response_execution.py` | row 517 |
| `baseline.py`, `interrupt_fragment.py` | 507 |
| `continued_session.py`, `resource_names.py` | 508 |
| `fragments.py`, `roles.py` | 509 |
| `bundles.py`, `template.py` | 510 |
| `skills.py`, `session_prompt_producer.py` | 511, 512 |
| `history_window.py`, `model_prompt.py` | 514; their bodies, row 518 |
| `notices.py`, `assembly.py` | no change: read against rules 8 and 11 to 21 |
| `listings.py` | 513 |
| `run_topology.py` | no change here: its one finding is the signature of `OneShotRuns.start` |

## Cross-package

Files outside the group that a card changes: `daemon/drivers/login.py`, `daemon/drivers/routes.py` and `daemon/sessions/routes_turn.py` (501), `topologies/session/producers/lifecycle.py`, one call (506), fifteen tests, `.importlinter`, the baselines and `WORKING_AGREEMENT.md`.

- **`session-forms`**: card 506 changes `McpChannels.deliver` to `deliver(session_id, call_id, output, *, ok)` and the one call of it. Its writer was told by message. No card of 441 to 468 names `deliver`.
- **`session-records-and-language`**: cards 551 to 553 quote two rows of `WORKING_AGREEMENT.md` on faces. Card 516 adds a row of its own and leaves those alone. No name its files use changes.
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

## To report

1. **`list_command` and the sign-in commands are checked to be argv lists in three places, against a type that already says so.** `test_start_refuses_a_cli_it_cannot_spawn` pins the answer 500, and a check may not become looser, so card 501 keeps them.
2. **A bundle that says nothing of retrieval has `retrieval_kind` `"None"`.** It is so today and nothing reads it. Card 510 keeps it.

## How it was read, and the probes

Read whole with Read: the standard, first, in one Read, and its template; the runbook, the directions, the plan, the checklist, both forms, `CHUNKS.md` and the six decks the brief names; of the kit its six documents at the top, `foundations/`, `PRINCIPLES.md`, `BOOTSTRAP.md` and the card template; the 28 files of the group that are not empty; the four readers in `daemon/`; and `tests/test_server.py`. The kit's `AGENTS.md` and `CLAUDE.md` were read as the session loads them, and the rest of its text with `cat`, two listings of it from the file the tool kept.

Read whole with `cat`: cards 384, 386, 388, 405, 407, 408, 415, 419, 425, 427 to 429, 437, 442, 443, 452 to 455, 458, 460, 461, 463 and 062 and 070; the tests of `tests/orchestration/drivers/` but for the two with a live lookup and `test_command_line_context_tokens.py` and `test_ollama_reasoning_request.py`; `test_mcp_channel.py`, `test_defect_closed_loop.py`, `test_guidance_levels.py`, `test_pty_routes_characterization.py`, `test_daemon_descriptor_bound.py`, `test_driver_slash_pass_through_123.py` and `test_server_composition_111.py`, which a card changes; `.importlinter`, the hook's settings, `model_step.py`, `registrations.py`, `inputs.py` and `from_manifest.py`. K4 asks for Read on a file a card changes, and these tests were read whole but with `cat`.

Read in part: card 016, to its line 130 or so; cards 447, 462, 464 to 468 and 551 to 559, in the lists of files they change and the lines a search found; `test_delegate_arguments.py`, `one_shot_runs.py`, `check_dead_code.py` and `check_complexity.py`. `WORKING_AGREEMENT.md` was read in "Comments", "Tone canon", "Build and verification commands" and "Observation contract environment", and in every row above line 500 that names a file of the group.

Not read: cards 382, 383, 385, 387, 391 to 394, 409 to 414, 441, 444 to 446, 448 to 451, 456, 457 and 459. Cards 446, 448, 462 and 468 are named as prerequisites from the deck of their group or from those lists.

Probes, in the scratch folder `session-prompts/`, each on a few lines typed for it:

- msgspec leaves an unset field out of the JSON, writes `None` as `null`, and gives each Struct its own copy of an empty dict by default.
- vulture, run over the app's own folders beside a file of field names typed for it, reports `default_pin_id`, `can_disable` once its one reader is gone, and the member `LIVE`; it does not report `label`.
- A package of two files whose module looks its own package up with `importlib.resources.files` loads through a face that imports that module, on Python 3.14.

A script read the cards and changed none. It looked up each quoted old block in the committed file and sent each new block through ruff on standard input. The four old blocks it does not find are ones that cards 388, 407, 408 and 501 write, each checked by eye.

**One check came near the rule against applying a card.** The text of two new files of card 501, `driver.py` and `cli_catalog.py`, was evaluated in memory and the catalog compared with the committed dict: equal, with 20, 8 and 5 pinned models. Nothing was written and no tree was copied.

No card was applied to any copy of the tree. mypy, `lint-imports` and the tests have not seen the new code: the build is their first run.
