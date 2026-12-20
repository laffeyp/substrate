# Deck: session-events, cards 381–394

The group is the 20 files `CHUNKS.md` lists under "session-events", all in substrate-ui, with `scripts/gen_kinds.py`, which the group's row names. The cards are written against substrate-ui `c8944615` and substrate `ab75b5c4`, and use the runner as cards 073 and 074 leave it. Cards 395–400 are unused.

All cards are committed in substrate-ui. They run after 137, in the order of their numbers. Card 381 begins with `bash scripts/install-local-substrate.sh`.

## Concerns

From the plan, pass 5, "The session takes what is its own"; `FORM-substrate-ui.md`, "Events"; `DECK-tools.md`, "The two runners, and who moves off the old one"; and `CHUNKS.md`:

1. The session declares its own `ToolCall`, `ToolResult`, `ToolProgress`, `FinalAnswer` and `ToolCallOrigin` in `topologies/session/events.py`, with the names, fields and defaults they have.
2. Its `tool` Producer runs its tools through `ToolRunner`, declares `ToolProgress` and yields one for each `ToolOutput` before the `ToolResult`, keeps `origin`, and delivers an MCP answer to its channel.
3. `scripts/gen_kinds.py` and `substrate_boundary.py` stop naming `INJECTED_EVENT_KINDS`, and the generated kinds stay the same.
4. Nothing in `topologies/` imports the tool loop.

## Searches

Run from the root of substrate-ui at `c8944615`.

### S1. The tool loop

`git grep -nE 'substrate\.topologies\.tool_loop' -- '*.py' ':(exclude)_deprecated' ':(exclude)runs' ':(exclude)process'`: 25 lines in 21 files. In `topologies/session/`, with the card:

```
build_and_review_runs/run_table.py:30           ToolCall                            386
events.py:12                                    FinalAnswer, ToolProgress           381, 393
model_drivers/response_execution.py:34          ToolCall, ToolCallOrigin            386
predicates.py:11                                ToolCallOrigin                      382
producers/lifecycle.py:13,14                    ToolCallOrigin, ToolResult; runner  388
producers/model_step.py:21                      ToolCall                            387
producers/registrations.py:12                   ToolCall, ToolResult                388
prompt_assembly/model_prompt.py:16              FinalAnswer, ToolCall, ToolResult   384
session_records/context_slice.py:13             FinalAnswer                         385
session_records/handoff_measure.py:11           ToolCall                            385
session_records/session_record.py:16            FinalAnswer                         384
triggers/factories.py:19                        ToolCall, ToolResult                382
views/projections.py:29                         ToolResult                          383
views/turn_state.py:18                          ToolResult                          383
```

In `tests/orchestration/session/`:

```
test_defect_turn_state_view.py:19               ToolResult                          390
test_kind_names.py:16                           four events, three kind strings     381, 393
test_session_declared.py:31,32                  three events; the runner            391
test_session_record_turns.py:44                 FinalAnswer                         391
test_turn_state_advance.py:58                   ToolCall, ToolResult                390
```

`substrate_boundary.py:66,89,90`: the first in 392; the other two stay for `demo_topologies.py`. `command_line/chat_stream.py:14` is in another group (below).

### S2. The kinds a topology injects

`git grep -n INJECTED_EVENT_KINDS -- '*.py' '*.ts'`: `scripts/gen_kinds.py:12,44,74` and `substrate_boundary.py:70,190`. Card 392.

### S3. The old runner and the factories around it

`git grep -nE 'tool_runner|session_tool_factory|tool_state_factory'`: `lifecycle.py`, `registrations.py:38,88`, `test_session_declared.py:32,122–124`, row 304 of `WORKING_AGREEMENT.md`, and the name of the body, `session_tool_factory.<locals>.factory.<locals>.run_tool`, in the five files of `fixtures/characterization/`, `name_map_session.json` and the two CI records. Card 388 keeps that name.

### S4. The kind sets

`git grep -nE 'is_session_kind|SESSION_KINDS' -- '*.py' '*.ts'`: no code of the app reads `SESSION_KINDS` or `is_session_kind`; five test files do. `test_prompt_vocabulary.py:148` asks that `SESSION_KINDS` be exactly the events declared in `events.py`.

### S5. The codes

`ruff check --isolated` with the codes of rules 11 to 21, over `lifecycle.py`, `events.py` and the two tests this group writes in: the new functions and tests have none. Four `ANN401` stay in the older bodies of `lifecycle.py`, for `session-forms`.

### Found by reading

- The Bus refuses an event that is not an instance of the class its Producer declares (`bus/resolution.py`, `_declared_version`). Four files yield or declare a `ToolCall` or a `ToolResult`, so the classes change hands in one edit, after every importer has moved to one path.
- `RunStarted` holds the schemas of every event a Producer declares, so a `tool` Producer that declares `ToolProgress` changes every pinned record of a session.
- `tool_state_factory` only called `session_tool_factory(config)()`. Card 388 takes it out.

## Cards

| Card | Slug | Kind | Files | Prerequisites |
| --- | --- | --- | --- | --- |
| 381 | the-session-names-its-tool-events | add | `events.py`, `test_kind_names.py` | 074, 137 |
| 382 | the-triggers-read-the-sessions-tool-events | retarget | `predicates.py`, `triggers/factories.py` | 381 |
| 383 | the-views-read-the-sessions-tool-events | retarget | `views/turn_state.py`, `views/projections.py` | 381 |
| 384 | a-turn-is-read-by-the-sessions-tool-events | retarget | `model_prompt.py`, `session_record.py` | 381 |
| 385 | a-slice-and-a-handoff-are-read-by-the-sessions-tool-events | retarget | `context_slice.py`, `handoff_measure.py` | 381 |
| 386 | an-mcp-call-is-the-sessions-own-tool-call | retarget | `response_execution.py`, `run_table.py` | 381 |
| 387 | the-model-step-calls-a-tool-by-the-sessions-event | retarget | `model_step.py` | 381 |
| 388 | the-sessions-tools-run-through-the-runner | fold | `lifecycle.py`, `registrations.py`; a baseline entry; seven fixtures | 073, 074, 381–387 |
| 389 | the-output-of-a-running-tool-is-tested-on-the-record | add | a new test | 388 |
| 390 | the-tests-of-the-turn-read-the-sessions-tool-events | retarget | two tests | 383 |
| 391 | the-tests-of-the-session-name-no-tool-loop | retarget | two tests | 384, 388 |
| 392 | the-generated-kinds-come-from-the-producers | finish | `gen_kinds.py`, `substrate_boundary.py` | 381, 388 |
| 393 | the-session-declares-its-own-tool-events | move | `events.py`, `test_kind_names.py`; two baseline entries | 381–388, 390–392 |
| 394 | the-agreement-says-where-the-tool-events-live | finish | `WORKING_AGREEMENT.md` | 388, 393 |

`events.py` and `test_kind_names.py` are changed by 381 and 393, in that order. Every other file has one card. Each of the 20 files is in the table of S1, but for `substrate_boundary.py`, which is in 392.

One test goes (C12): `test_tool_loop_imports_still_resolve`, which names `tool_runner`, the path card 388 moves the session off. Card 391 says where its three names are asserted.

## Committed records and generated files

Card 388 writes seven fixtures again, by design (C9):

- `tests/orchestration/fixtures/records/session/ci_mode.record` and `records/daily/ci_mode.record`, by `scripts/gen_ci_records.py`
- `tests/orchestration/fixtures/characterization/`: `fragment_source_failure`, `interrupt_e2e`, `language_producer`, `mcp_write_file` and `settings_change`, each `.frames.json`, by the test that pins it

The one difference is the schema of `ToolProgress` in what the `RunStarted` says of the `tool` Producer. The card compares each with the committed one and fails for any other.

These do not change: `parked_session.record` and the records under `harness/fixtures/golden_master/`, which stand for earlier versions; the code-review record; and the four files `gen_kinds.py` writes.

On a new record, a `ToolProgress` names the Producer `tool`. It had none.

## Cross-package

Files outside the group that a card changes: the seven fixtures (388); `scripts/dead_code_baseline.json`, one entry out (388) and one in (393); `scripts/baselines/names.json`, one entry (393); and `WORKING_AGREEMENT.md`, two rows (394).

For the groups that follow:

- **`example-topologies`** can take out `tool_runner.py` with `emit_tool_progress` and `build_tool_context`, `INJECTED_EVENT_KINDS`, `ToolCallOrigin` and `origin`: after card 393 the app imports none of them. The app still imports these from the old paths, which must stay until `app-imports`: `FINAL_ANSWER`, `TOOL_CALL`, `TOOL_RESULT` in `tool_loop/events.py`; `model_step` in `tool_loop/model_step.py`; `tool_loop_topology` in `tool_loop/topology.py`; and `DEFAULT_ROLES` in `code_review`.
- **`app-imports`**: `command_line/chat_stream.py:14` reads a session's record by the three strings of the tool loop. The session's own events give them, as `ToolCall.__name__` and its like. `test_kind_names.py` then loses that import and the three assertions on it, or makes them on the new names.
- **`app-imports`** finds `substrate_tools` imported already, in `lifecycle.py` and `test_tool_progress.py`. The contract of `.importlinter` that forbids `example_topologies` to `topologies/` can be added with no exception: `git grep -nE "^ *(from|import) substrate\.topologies" -- topologies` finds nothing after 393.
- **`session-forms`** finds `ToolProgress` still in `SESSION_EXTERNAL`, though a Producer declares it. Three tests pin that tuple (`test_kind_names.py`, `test_session_declared.py`, `test_session_topology_order.py`), and that group takes the whole tuple out. It also finds `tool_state_factory` gone.
- **`app-tests-session`** has the docstrings of the five tests, which tell of sprints and stages.

## Gaps in the plan that were filled

| Gap | Filled so | Ground |
| --- | --- | --- |
| How five classes with 19 importers change hands, two files to a card | `events.py` first gives the tool loop's classes under its own path; the importers move; then it declares them | checklist B3, move and retarget; Fowler, "ParallelChange", which the plan names |
| Whether the four events join `SESSION_KINDS` | they do | `test_prompt_vocabulary.py:148` holds that set to every event of the module; the form, "`events.py` declares every event of the session" |
| What becomes of the factory around the runner | `session_tool_factory(config)` is the state of the Producer, and makes one `ToolRunner` for each run | `FORM-substrate.md`, "one for each run"; rule 11 |
| The input of the `tool` Producer | it becomes a `ToolCall` in `tool_call_of`, with the defaults of the old runner | rule 16; `DECK-tools.md` |
| The path the runner is imported from | the face, `substrate_tools` | rule 5; card 074 |
| Where the new test stands | `tests/orchestration/session/test_tool_progress.py`, beside the session's other tests | rule 10; `app-tests-session` moves the folder |
| Names of private steps and of tests | chosen by the cards | a name inside a part is left to the writer |

## To report

- **mypy, as `npm run build` runs it, fails at `c8944615`.** Five lines of `launch/builders.py` import `examples`, which has no `py.typed` and which `install-local-substrate.sh` installs. `npm run build` stops there, so G1 cannot pass. The trees of the five new packages list a `py.typed`; the tree of `example_topologies/` in `FORM-substrate.md` does not, and the fault would go with the folder. The cards here run `mypy --follow-imports=silent topologies`, which exits 0 before and after them.
- **A ratified line of the app's signal vocabulary describes the old state.** `web/vocabulary/signals/proposals.json`, `P-0.87-RECORD-KINDS-DECLARED`, sets `ToolCall` and `ToolResult` apart from `SESSION_KINDS` and calls `ToolProgress` injected. It is the record of a decision, and no card changes it.

## How it was read, and the probes

Every file of the group and `scripts/gen_kinds.py` were read whole with Read, and so were the standard, the runbook, the directions, the plan, the checklist, the forms, `CHUNKS.md`, the three decks, cards 061, 073 and 074, and the kit, whose templates, handoffs, library and example were read from one listing of their text. Read whole with `cat`: the other tests and fixtures' scripts these cards name, `mcp_channel.py`, `topology_definition.py`, `topology_configuration.py`, the checks of the hook, and in substrate the tool loop, `bus/resolution.py`, `bus/open_bus.py`, `producer/supervisor.py`, `producer/start.py` and `topology/runtime.py`. `WORKING_AGREEMENT.md` was read in its rules and in the rows that name a file of the group.

Probes, all in the scratch folder `session-events/`. A script lifted the cards' code blocks there and changed no card:

- Each quoted old block is found once in its file, as the cards before it leave it, and ruff's format takes every state of every file.
- The final files of the cards, with the text of card 073 as the runner, ran under the app's tests: 602 passed. Twelve failed. Nine were comparisons with the seven fixtures, each at the `topology` of its `RunStarted`; one was the assertion card 381 changes; two ran the old `gen_kinds.py`, which the probe did not replace.
- The two tests the group writes pass on those files. The `gen_kinds.py` of card 392 gives the four committed files, byte for byte.
- mypy takes the final files of `topologies/`.
- vulture 2.16 read the files the gate scans, from memory, as each of cards 381 to 393 leaves them, and its findings were compared with the baseline both ways. Two names change: `eof` gets its first use in 388, which takes its entry out, and `steps` comes in with 393, which adds its own. After each card nothing is new and nothing is stale. The first probe had looked for new names alone and missed `eof`; the review found it.
- The comparison card 388 makes of the fixtures was tried on the committed ones.

No card was applied to any copy of the tree. The fixtures were not written again, and nothing ran on an installed substrate that holds cards 001 to 137.
