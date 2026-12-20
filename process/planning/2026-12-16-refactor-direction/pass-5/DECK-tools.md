# Deck: tools, cards 061–085

The group is the 29 files `CHUNKS.md` lists under "tools", all in substrate. The cards are written against substrate `68338c95`, whose source is that of `de6c351f` for these files, and quote each file as cards 001 to 028 leave it. substrate-ui was read at `a435a978`, one commit after `d2914853`; that commit changes two lines of `launch/builders.py` and nothing here. Cards 086–110 are unused.

All cards are committed in substrate. They run after 028, in the order of their numbers.

## Concerns

From the plan, pass 5, the form, "What pass 5 changes", and `CHUNKS.md`:

1. `tools/` to `substrate_tools`, with every setting that names it, and re-exports at the paths substrate-ui imports.
2. `runner.py` with class `ToolRunner`, beside the old `topologies/tool_loop/tool_runner.py`.
3. Rules 11 to 21 for each module, rule 21 for each test, and the ruff ignore of the package out.

## Searches

Run from the root of each repository.

### S1. `substrate.tools` in substrate

`git grep -nE 'substrate[./]tools' -- ':(exclude)process'`, without the package and its own tests: 53 lines. In `pyproject.toml` 172, 292, 335, 341, 348; in `docs/` `api.md:10`, `architecture/public-api-migration.md:16`, `tool-loop/tool-loop-agent.md:98,99`; in `examples/tool_loop/` three files; in `research/` `assay/agency.py` and `scripts/agency_assay.py`; in `scripts/` `eval_agent_models.py` and `run_tool_agent.py`; in `src/substrate/` `testing_support/calculator.py`, `testing_support/tool_arguments.py`, `topologies/coding_flow/gate.py` and `model_step.py`, `tool_runner.py` and `topology.py` of `topologies/tool_loop/`; in `tests/` `examples/tool_loop/test_topology.py`, two files of `support/` and six of `topologies/tool_loop/`. No relative import reaches the package from outside.

### S2. What substrate-ui imports

`git grep -hoE '^ *(from|import) substrate\.(tools|topologies\.tool_loop)[A-Za-z_.]*( import .*)?' -- '*.py'`, without `_deprecated/`, `runs/` and `process/`. Eight modules: `background_tasks`, `calculator`, `file_tools`, `record_tools`, `shell_tool`, `suite`, `tool`, `tool_arguments`; none of `exceptions`, `image_tools`, `utils` or `web_tools`. Every name imported is in the `__all__` of the old path that card 061 writes. `from substrate.tools import background_tasks` stands only in text a harness fixture holds, and `from substrate.tools import record_tools` in `tests/orchestration/tools/test_substrate_tool_arguments.py`.

### S3. The old runner

`git grep -n tool_runner`. In substrate: `topologies/tool_loop/topology.py:28,57`, `tests/topologies/tool_loop/test_tool_loop_declared.py:12,33,34`, `test_tool_runner_write_guard.py:11,24`, and the name of the Producer's body in the two committed records of `examples/tool_loop/`. In substrate-ui: `topologies/session/producers/lifecycle.py:14,89` and `tests/orchestration/session/test_session_declared.py:32,123,124`.

### S4. The codes

`ruff check --isolated` with the 30 codes of the standard, over `tools/`, `tool_runner.py` and `tests/tools/`. In the package, eleven findings, all `ANN401`:

```
file_tools.py:90            card 067
record_tools.py:292         card 072
shell_tool.py:197           card 066
tool_arguments.py:36,83,83  card 070
utils.py:13,27,33,37,37     card 062
```

`tool_runner.py` has four, and goes whole. The tests have 52 of `ANN401`, `PLC0415` and `PT011`, in nine files, and 15 of `INP001`, which does not apply to them.

### Found by reading

| Where, at `de6c351f` | What | Card |
| --- | --- | --- |
| `tool.py:13–19` | re-exports an error and four helpers that live elsewhere | 063, 064 |
| `tool.py:56,61` | a private name two modules need; a runtime typed `Any` | 064 |
| `background_tasks.py:33` | one function runs `ps` and works out a family | 065 |
| `background_tasks.py:163`, `shell_tool.py:45` | the group is killed in two places; `stop` has a flag, `by_model` | 065 |
| `background_tasks.py:73,74,78` | the number of one process is held three times | 065 |
| `shell_tool.py:56–194` | `bash` is one function of 140 lines, with two nested ones that change its variables | 066 |
| `shell_tool.py:23,41,42` | 120 and 600 are each written twice | 066 |
| `file_tools.py:58–148` | three functions that number, count and catch in one body | 067 |
| `image_tools.py:30–45,58–72,104–121` | `sips` is asked and read twice; Chrome's command is written twice; files removed by hand | 068 |
| `web_tools.py:28` | asks whether an answer of `urlopen` has headers | 069 |
| `tool_arguments.py:83–112` | finds the end of a JSON object by counting braces | 070 |
| `suite.py:62`, `calculator.py:35` | each tool's name is written twice | 071 |
| `record_tools.py:134–285` | one function of 150 lines with a chain of tests on the format | 072 |
| `test_background_commands.py:123` | a test writes to `TaskTable._cap` by its name in a string, which `SLF001` does not see | 081 |
| nine tests | a suite built by hand where `tests/support/tool_argument_suite.py` builds it; tables read by a copy of `table_rows` | 076–078, 080, 082, 083 |

## Cards

| Card | Slug | Kind | Files | Prerequisites |
| --- | --- | --- | --- | --- |
| 061 | the-tools-are-a-package | move | the folder, its tests, its importers, `pyproject.toml`; three lines of the form's trees | 010, 011, 012, 014, 020 |
| 062 | what-a-model-gives-is-read-by-its-type | finish | `utils.py`, its test | 061 |
| 063 | the-helpers-are-tested-beside-them | retarget | two tests | 062 |
| 064 | a-tool-names-only-its-own-parts | finish | `tool.py` | 061, 063 |
| 065 | a-task-is-stopped-in-named-steps | finish | `background_tasks.py`, `shell_tool.py` | 061 |
| 066 | bash-names-its-steps | finish | `shell_tool.py` | 064, 065 |
| 067 | a-file-tool-does-one-job | finish | `file_tools.py` | 062 |
| 068 | an-image-is-measured-in-one-place | finish | `image_tools.py` | 062 |
| 069 | a-page-says-how-long-it-is | finish | `web_tools.py` | 061 |
| 070 | the-json-reader-finds-the-call | finish | `tool_arguments.py` | 061 |
| 071 | a-suites-keys-are-its-tools-names | finish | `suite.py`, `calculator.py` | 061 |
| 072 | each-format-of-a-record-has-its-reader | finish | `record_tools.py`, a test in `test_inspect_record.py` | 062, 064 |
| 073 | a-runner-runs-the-tools-of-one-run | add | `runner.py`, its test; a line of the form's tree | 061, 062, 064, 070 |
| 074 | the-face-names-the-runner | finish | `substrate_tools/__init__.py` | 073 |
| 075 | the-codes-are-on-for-the-tools | finish | `pyproject.toml` | 062, 066, 067, 070, 072–074 |
| 076 | one-suite-serves-the-tests-of-the-tools | finish | `tests/support/tool_argument_suite.py`, `test_tool_schemas.py` | 010, 061, 070, 071 |
| 077 | the-decoding-of-a-call-is-tested-case-by-case | finish | `test_argument_decode.py` | 063, 066, 067, 070, 076 |
| 078 | the-read-tools-read-the-shared-tables | finish | `test_read_tool_arguments.py` | 063, 067, 068, 076 |
| 079 | the-recorded-calls-are-compared-by-type | finish | two tests | 067, 069, 071, 076 |
| 080 | the-recorded-commands-run-on-one-suite | finish | `test_bash_arguments.py` | 066, 076 |
| 081 | the-cap-is-given-to-the-table | finish | `test_background_commands.py` | 065, 066 |
| 082 | what-a-command-leaves-is-tested | finish | two tests | 065, 066 |
| 083 | a-commands-end-and-its-environment-are-tested | finish | two tests | 066 |
| 084 | reading-and-searching-are-tested-one-by-one | finish | two tests | 067 |
| 085 | a-record-is-inspected-as-a-model-asks | finish | `test_inspect_record.py` | 072 |

`shell_tool.py` is changed by 061, 065 and 066, and the two tests of 063 by 061, 063 and 077 or 078, each in that order.

## Coverage of the 29 files

| File | Card after 061 |
| --- | --- |
| `__init__.py` | 074 |
| `background_tasks.py` | 065 |
| `calculator.py`, `suite.py` | 071 |
| `exceptions.py` | no change. The alias `ToolCancelled` is one of the old names without `Error`, and stays until pass 6 |
| `file_tools.py` | 067 |
| `image_tools.py` | 068 |
| `record_tools.py` | 072 |
| `shell_tool.py` | 065, 066 |
| `tool.py` | 064 |
| `tool_arguments.py` | 070 |
| `utils.py` | 062 |
| `web_tools.py` | 069 |
| `topologies/tool_loop/tool_runner.py` | its imports, in 061; `example-topologies` removes it |
| `test_argument_decode.py` | 063, 077 |
| `test_background_commands.py` | 081 |
| `test_background_task_table.py`, `test_bash_cut_marker.py` | 082 |
| `test_bash_arguments.py` | 080 |
| `test_bash_deadline.py`, `test_bash_environment.py` | 083 |
| `test_edit_and_write_arguments.py`, `test_fetch_and_calculator_arguments.py` | 079 |
| `test_exceptions.py` | no change. It tests the alias, and breaks no code |
| `test_file_tools.py`, `test_walking_tools_bounded.py` | 084 |
| `test_inspect_record.py` | 072, 085 |
| `test_read_tool_arguments.py` | 063, 078 |
| `test_tool_schemas.py` | 076 |

No test goes without its assertions: card 063 names where the three it takes out are made, and the cards that split or join tests name the new ones.

## The two runners, and who moves off the old one

`ToolRunner` has one user when this group is built: its test. The old `tool_runner` has two, which the groups below move. There is then one runner.

Both hand `ToolRunner` the call, and build their own events from what it yields:

```python
async with aclosing(runner.run(tool, arguments, call_id)) as pieces:
    async for piece in pieces:
        if isinstance(piece, ToolOutput):
            yield ToolProgress(call_id, tool, step, piece.chunk, piece.offset, piece.eof)
        else:
            yield ToolResult(call_id, tool, piece.output, step, piece.ok, piece.error)
```

`aclosing` is needed. A Producer that is cancelled while one of its events is being taken is not waiting in the runner, and only the close of the generator then runs the tool's hooks.

**`session-events`**, in substrate-ui:

- `topologies/session/producers/lifecycle.py`, `session_tool_factory`: make one `ToolRunner(config.tools)` for each run, where the `state` of the `tool` Producer makes it today, because the runner remembers the last write.
- Read the call from the Producer's input as `tool_runner.py:110–118` does, with the same defaults: `""`, `[]`, `"?"`, `0` and the origin `reply`.
- Put `origin` on the `ToolResult`. The runner does not know it. Deliver an answer of origin `mcp` to the channel after the `ToolResult` is yielded, as `lifecycle.py:95–109` does.
- `producers/registrations.py:116`: the `tool` Producer declares `ToolProgress` beside `ToolResult`.
- `tests/orchestration/session/test_session_declared.py:123,124` ask that `tool_runner` can be called, and change with the import.

**`example-topologies`**, in substrate:

- `topologies/tool_loop/topology.py:57–68`: the same, without an origin, in class `ToolLoop`.
- Remove `tool_runner.py` with `emit_tool_progress` and `build_tool_context`, and `INJECTED_EVENT_KINDS` with `origin`.
- `tests/topologies/tool_loop/test_tool_runner_write_guard.py` tests the old module alone; each of its five tests has its like in `test_runner.py`. `test_tool_loop_declared.py:32–40` imports the old name.
- `test_tool_progress.py:44,45` asks that a `ToolProgress` has no Producer. By the form it has one now. `test_tool_context.py:32` reads the list of hooks through `__self__`, which holds for both runners.
- The two committed records name the body of the `tool` Producer, `tool_runner.<locals>.run_tool`; they are written again for `origin` in any case.

## What `closing` removes

Once the group `app-imports` has moved substrate-ui:

- `src/substrate/tools/`: `__init__.py`, `background_tasks.py`, `calculator.py`, `file_tools.py`, `record_tools.py`, `shell_tool.py`, `suite.py`, `tool.py`, `tool_arguments.py`
- in `pyproject.toml`, `"substrate.tools"` from the `forbidden_modules` of two contracts, and `substrate.tools.* -> substrate_tools.*` from the contract "the packages beside the core …"
- in the form's tree, the line `tools/`, and in `tests/test_structure.py` the same name of `OUTSIDE_LIBRARY`

## Cross-package

Files outside the group that a card changes:

- 061: every importer S1 lists, by the command of the card; two trees of the form.
- 076: `tests/support/tool_argument_suite.py` (`example-topologies`), whole.
- 073: one line of the form's tree.

For the groups that follow:

- **`testing-and-commands`** takes `substrate.testing_support.* -> substrate_tools.*` out of the contract when it moves `testing_support/`, and **`example-topologies`** takes out `substrate.topologies.** -> substrate_tools.*`. `testing_support/calculator.py` has no user left in this group's tests after 077 and 079. `tests/topologies/tool_loop/test_tool_context.py:62`, `test_tool_loop.py:7` and whatever substrate-ui imports still use it.
- **`app-imports`**: a command that only changes `substrate.tools` to `substrate_tools` breaks two files. `topologies/session/session_tools/listings.py:14` and `run_topology.py:15` import `positive_integer` and `require_argument` from `substrate.tools.tool`; their home is `substrate_tools.utils`. The same holds for any `ToolCancelled` imported from there: `substrate_tools.exceptions`.
- **`app-imports`** also meets `scripts/baselines/names.json:577–584` of substrate-ui, which names eight files under `substrate/src/substrate/tools/`, and runs `tests/orchestration/tools/test_substrate_tool_arguments.py`, whose pinned table holds card 072 to every answer of `inspect_record`.
- **`closing`** brings up to date what describes the tools in words: `README.md:134`, and the rows of `process/WORKING_AGREEMENT.md` at 110, 114, 142, 143, 146, 148–153 and 209.

## Gaps in the plan that were filled

| Gap | Filled so | Ground |
| --- | --- | --- |
| The tree of `substrate_tools/` lists `runner.py`, and the package is made before it | card 061 takes the line out, and 073 puts it back with the file | checklist F4: a line of a tree changes in the commit that changes the code; card 012: the test fails for a listed file that is not there |
| Where the helpers come from at the old path `substrate/tools/tool.py` | from `substrate_tools.utils`, their home | rule 11; the plan keeps the paths substrate-ui imports |
| How a running tool's reports reach the caller in order | a queue the loop alone touches, filled from the thread by `call_soon_threadsafe`; the end of the work is put in it last | the Python documentation, "Developing with asyncio", "Concurrency and Multithreading"; rule 20 |
| A caller that stops listening before the tool ends | it ends the tool as a cancel does | rule 20: the owner waits for its task or cancels it |
| The return type of `run` | `AsyncGenerator`, so that `contextlib.aclosing` takes it | the form says it yields |
| Names of private functions and of `stop_for_the_model` | chosen by the cards | a name inside a part is left to the writer |
| What `filter` of `inspect_record` is checked against | nothing at the door; each value is read where it is compared, as today | a refactor never removes functionality; a test of substrate-ui pins `InspectRecordArgs` to `Any` |

## To report

- **Build finding, 2026-12-20: explicit constructors, resolved.** Cards 065, 066, 072 and 073 give `_Process`, `_Shown`, `_Request` and `_Write` explicit constructors and read-only fields under rule 15. No caller uses tuple operations on these private types; the repeated-write guard compares their `file` fields. The bounded corrections are built in `38efd749`, `1133a91a`, `fa662a1e` and `4a2558e4`, respectively. Every prescribed assertion, command and commit hook passed; the test runs passed 768, 807, 377 and 367 tests. The first correction of 072 failed mypy because `object` did not match `positive_integer`'s declared input; its corrected constructor, property and `_continued` parameter now use that helper's `str | SupportsInt | None` type without new runtime checks. The existing `Tool` type is not a new class in this pass. The four new absence assertions were verified to fail on the old source.

- **`parse_tool_call` still gives `tuple[str, Any]`.** Rule 16 would give it a type of its own. Its readers are in the groups `example-topologies`, `session-prompts-and-drivers` and `app-tests-session`, and the form gives it no new shape.
- **`write_file` answers "wrote N bytes" with the number of characters.** The recorded table pins it, so it stays.
- **The thread that watches background output never ends.** One is started for each `TaskTable` that holds a task, as today.

## How it was read, and the probes

Every file of the group was read whole with Read. Read whole with `cat`: the other modules of `topologies/tool_loop/` and its tests, but for `test_model_step_wrap_up.py` and `test_parse_tool_call.py`, which no card changes; `testing_support/` as far as these tests use it; `producer/supervisor.py`, `producer/producer.py`, `topology/run_result.py`; both fixtures of recorded calls. Read in part: `record/read_model.py` and `record/projections/graph.py`, and the files of substrate-ui. Cited at single lines only: `README.md`, `docs/`, `process/WORKING_AGREEMENT.md`.

Probes, each on lines typed by the writer in the scratch folder: the generator of card 073 gives a thousand reports in order in each of thirty runs, and runs every hook on a cancel, on an early close and when the caller is cancelled between two pieces; `sips` scales into a file that does not exist, and gives no size for a missing or an empty one; mypy takes the signatures of cards 062, 065, 070 and 072; the numbers the tests of card 085 expect are those today's code gives for the same record; a `time_range` that holds NaN leaves no event out today, and the comparison of card 072 answers as today's does for ordinary, reversed, string and NaN bounds.

One script read the cards' code blocks, checked their format and their whole files with ruff, and looked each old block up in the tree. mypy read the two whole modules of cards 066 and 073 by themselves. All of it wrote to the scratch folder alone and changed no card. No card was applied to any copy of the tree, so no test a card writes has been run.
