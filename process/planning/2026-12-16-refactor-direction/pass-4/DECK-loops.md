# Deck: loops, cards 161–204

The group is five examples that call a model in a loop: the adversarial pair, pair coding, recursive decomposition, code evolution and the tool loop, with their records and tests. The cards are written against `14874fa1`. The commits since then, to `71775885`, add cards and change no code. Cards 205–220 are unused.

No earlier card of pass 4 changes a file of this group. The cards use what cards 004, 006, 008, 010, 012, 014 and 016 create, as `DECK-shared.md` states it.

## Concerns

From the plan, pass 4, and `CHUNKS.md`:

1. Each example is a folder of `examples/` with its own `__main__.py` and flags, and a named class.
2. Prompts are template files.
3. New forms only; an example uses `Predicate`.
4. An input is a Struct; no `Any` in a signature, no positional boolean, no flag that chooses between a model and a stand-in.
5. Every example has a committed CI record that a fresh run matches. `code_evolution` runs one candidate at a time for two generations.
6. Every example that calls a model has a real-model test, which reads its claim from the record.
7. `walkthrough_model_step` and its two constants become the tool loop's real-model walkthrough, or go.
8. A test moves with its example, and no checked behavior is lost.

## Searches

Run from the root of substrate over the four modules and the folder `tool_loop` in `src/substrate/examples/`, with `git grep -cE`, and `-cw` for `Any`. Each figure is a count of lines.

| Pattern | adversarial_pair | pair_coding | recursive_decomposition | code_evolution | calculator |
| --- | --- | --- | --- | --- | --- |
| `hasattr\(\|inp\.get\(` | 6 | 4 | 6 | 9 | 0 |
| `Any` | 12 | 7 | 5 | 14 | 3 |
| `walkthrough\|runaway` | 2 | 0 | 4 | 1 | 1 |
| `ModelRequest\(\|prompt \+?=\|system=` | 6 | 2 | 1 | 3 | 0 |
| `KindBuffer\|ViewName\|\.definition import\|testing_support` | 2 | 6 | 2 | 2 | 1 |
| `OllamaResponder\|DeterministicResponder` | 6 | 0 | 0 | 4 | 2 |
| `dataclass\|TopologyBuilder\|Fragment\|external=\|Embedded` | 0 | 0 | 0 | 0 | 0 |

Their users: `git grep -nE 'adversarial_pair|pair_coding|recursive_decomposition|code_evolution|examples[./]tool_loop|support\.tool_loop|name_map_tool_loop'` outside `process/`, `docs/specs/`, `CHANGELOG.md` and the records. Those outside the group are under "Cross-package".

### Found by reading

- `adversarial_pair.py:80`: `severity` is worked out from the bytes of `issue`, and nothing reads it.
- `pair_coding.py:68`: the driver asks its model and throws the answer away. `task`, line 96, is read by nothing. `ChunkBoundary`, `suggested_text` and the navigator's `code_so_far` are written and never read.
- `recursive_decomposition.py:67`: `max_depth` is two facts, the depth at which a subtask is solved and the depth allowed. `runaway` stands in for the second number.
- `code_evolution.py:32`: 1,000,000,000 stands for "no cost". `_decide` returns one of three words with a value of another type for each. `timeout`, `environment` and `cost_fn` are passed by nobody.
- `tests/support/tool_loop.py:10` imports the old calculator, so eight test files outside the example depend on it.

## Instances and order

Leaves first within each example: the class, its templates, its stand-in, its record, its command, its tests. The five examples do not depend on each other.

| # | Instance | Cards |
| --- | --- | --- |
| 1 | `adversarial_pair.py`, its prompts, flags and record | 161–167 |
| 2 | `test_adversarial_pair.py`, and its test in `test_real_model_demos.py` | 168, 169 |
| 3 | `pair_coding.py`, its prompts and record | 170–174 |
| 4 | `test_pair_coding.py`, and its test in `test_real_model_demos.py` | 175, 176 |
| 5 | `recursive_decomposition.py`, its prompt, flag and record | 177–181 |
| 6 | `test_recursive_decomposition.py` | 182 |
| 7 | `test_recursive_decomposition_declared.py` | 182, removed in 183 |
| 8 | its test in `test_real_model_demos.py` | 184 |
| 9 | `code_evolution.py`: the cost | 185, 186 |
| 10 | the selection | 187 |
| 11 | the Topology, its prompt, its first record and its command | 188–192 |
| 12 | `test_code_evolution.py` | 186, 187, removed in 193 |
| 13 | `test_code_evolution_declared.py` | 193, removed in 194 |
| 14 | `test_code_evolution_join.py`; no real-model test | 193, removed in 195 |
| 15 | `code_evolution_task.py` | 196 |
| 16 | `tool_loop/__init__.py`, `calculator.py` and its record; no real-model test | 197–202 |
| 17 | `tests/support/tool_loop.py`, `test_tool_loop_declared.py` | 203 |
| 18 | `tests/golden/name_map_tool_loop_387.json` | 204 |

The old modules and records stay until the closing group removes them.

## Cards

Every card that renders a prompt, runs a record script or uses a shared module names the shared card that creates it, or reaches it through a card it names.

| Card | Slug | Kind | Files | Prerequisites |
| --- | --- | --- | --- | --- |
| 161 | the-adversarial-pair-is-a-class | add | `adversarial_pair/__init__.py`, `topology.py` | 004, 006 |
| 162 | what-the-writer-is-asked | add | `write.j2`, `revise.j2` | 008, 161 |
| 163 | what-the-finder-is-asked | add | `find.j2`, `finder_system.j2` | 008, 161 |
| 164 | who-the-writer-is | add | `writer_system.j2` | 008, 161 |
| 165 | the-adversarial-pair-without-a-model | add | `ci_configuration.py` | 008, 014, 161–163 |
| 166 | the-record-of-the-adversarial-pair | add | `records/ci_mode.record/` | 165 |
| 167 | the-adversarial-pair-is-a-command | add | `command_line.py`, `__main__.py` | 006, 008, 010, 012, 162–165 |
| 168 | the-adversarial-pair-is-tested | add | `test_topology.py`; the old test removed | 008, 101, 161–163 |
| 169 | the-adversarial-pair-with-a-model | add | `test_command_line.py`, `test_real_model.py` | 016, 101, 167 |
| 170 | pair-coding-is-a-class | add | `pair_coding/__init__.py`, `topology.py` | 004, 006 |
| 171 | what-the-two-coders-are-asked | add | `drive.j2`, `navigate.j2` | 008, 170 |
| 172 | pair-coding-without-a-model | add | `ci_configuration.py` | 008, 014, 170, 171 |
| 173 | the-record-of-pair-coding | add | `records/ci_mode.record/` | 172 |
| 174 | pair-coding-is-a-command | add | `command_line.py`, `__main__.py` | 006, 010, 171, 172 |
| 175 | pair-coding-is-tested | add | `test_topology.py`; the old test removed | 008, 101, 170, 171 |
| 176 | pair-coding-with-a-model | add | `test_command_line.py`, `test_real_model.py` | 016, 101, 174 |
| 177 | recursive-decomposition-is-a-class | add | `recursive_decomposition/__init__.py`, `topology.py` | 004, 006 |
| 178 | what-the-solver-is-asked | add | `solve.j2` | 008, 177 |
| 179 | recursive-decomposition-without-a-model | add | `ci_configuration.py` | 008, 014, 177, 178 |
| 180 | the-record-of-recursive-decomposition | add | `records/ci_mode.record/` | 179 |
| 181 | recursive-decomposition-is-a-command | add | `command_line.py`, `__main__.py` | 006, 010, 178, 179 |
| 182 | recursive-decomposition-is-tested | add | `test_topology.py`; the old test removed | 008, 101, 177, 178 |
| 183 | the-command-of-recursive-decomposition-is-tested | add | `test_command_line.py`; the declared test removed | 101, 181, 182 |
| 184 | recursive-decomposition-with-a-model | add | `test_real_model.py` | 016, 101, 181 |
| 185 | what-a-program-costs | add | `code_evolution/__init__.py`, `cost.py` | 006 |
| 186 | the-cost-of-a-program-is-tested | add | `test_cost.py` | 185 |
| 187 | which-programs-breed-and-when-it-ends | add | `selection.py`, `test_selection.py` | 185 |
| 188 | code-evolution-is-a-class | add | `topology.py`, `__init__.py` | 004, 185, 187 |
| 189 | what-the-mutating-model-is-asked | add | `mutate.j2` | 008, 188 |
| 190 | code-evolution-without-a-model | add | `ci_configuration.py` | 008, 014, 188, 189 |
| 191 | the-record-of-code-evolution | add | `records/ci_mode.record/` | 190 |
| 192 | code-evolution-is-a-command | add | `command_line.py`, `__main__.py` | 006, 010, 187, 189, 190 |
| 193 | the-generations-of-code-evolution-are-tested | add | `test_topology.py`; the old test removed | 008, 101, 186–189 |
| 194 | the-command-of-code-evolution-is-tested | add | `test_command_line.py`; the declared test removed | 101, 192, 193 |
| 195 | code-evolution-with-a-model | add | `test_real_model.py`; the join test removed | 008, 010, 016, 101, 192, 193 |
| 196 | the-old-task-of-code-evolution-goes | remove | `tests/examples/code_evolution_task.py` | 194, 195 |
| 197 | the-tool-loop-example-is-a-class | add | `tool_loop/__init__.py`, `topology.py` | 006 |
| 198 | the-tool-loop-without-a-model | add | `ci_configuration.py` | 014, 197 |
| 199 | the-record-of-the-tool-loop | add | `records/ci_mode.record/` | 198 |
| 200 | the-tool-loop-is-a-command | add | `command_line.py`, `__main__.py` | 006, 010, 198 |
| 201 | the-tool-loop-example-is-tested | add | `test_topology.py` | 101, 197, 198 |
| 202 | the-tool-loop-with-a-model | add | `test_command_line.py`, `test_real_model.py` | 016, 101, 200 |
| 203 | the-tests-own-their-scripted-loop | retarget | `tests/support/tool_loop.py`, `test_tool_loop_declared.py` | 199, 201 |
| 204 | the-name-map-of-the-old-tool-loop-goes | remove | `tests/golden/name_map_tool_loop_387.json` | 203 |

A record is one folder that the script writes, and is counted as one thing.

## Gaps in the plan that were filled

| Gap | Filled with | Ground |
| --- | --- | --- |
| What `pair_coding` does with the driver's unused answer and the unused `task` | both are used: the driver's model writes each chunk from the task, the code so far and the suggestion. `chunks` is a number, where it was a list of given text | the plan, pass 4: "Code there that nothing calls is used or deleted (rule 11)"; "Each example is a real topology". This is the one prompt that changes, and the one example whose behavior does |
| What becomes of fields and events nothing reads | deleted: `Challenge.severity`, `ChunkBoundary`, `Suggestion.suggested_text`, `Exhausted.best_cost`, `Fitness.correct` | rules 11 and 16 |
| How a runaway recursion is shown without the flag `runaway` | two numbers, `depth` and `depth_budget` | rule 14, "Remove Flag Argument"; rule 16 |
| How `code_evolution` is cut | `cost.py`, `selection.py`, `topology.py` | the form: a `topology.py` with more than one decision is cut into modules the deck names |
| What "no cost" is | `None` | rule 16 |
| Which task and program the CI run of `code_evolution` uses | `kvstore_task()` and its `ci_good` | rule 12; it was the old default task |
| What the class of the tool loop is handed | a Responder, as in the other examples, and not a model step | `DECK-shared.md`: "the class is handed Responders in both cases"; rule 14 |
| The tool loop's stand-in | `EnsembleResponder` over three `DeterministicResponder`s of one reply each | rule 12 |
| `walkthrough_model_step` and its constants | `--model` and `--task` of the tool loop's command, and a real-model test | the plan names this choice |
| The flags of each example | `--max-attempts`; `--task`, `--chunks`, `--file`; `--task`, `--depth`, `--fanout`, `--depth-budget`; `--generations`, `--candidates`, `--elite-size`, `--patience`; `--task`, `--max-steps` | each is a parameter the example already had |
| Real-model tests for `code_evolution` and `tool_loop`, which had none | cards 195 and 202 | the plan's gate |
| Which numbers an example refuses | every value at which it did something other than what its flag says: fewer than 0 attempts; fewer than 1 chunk, depth, fan-out, generation, candidate, patience or step; a budget or an elite below 0. The class raises `ValueError`, and the command tells it through `parser.error`. 0 attempts, a budget of 0 and an elite of 0 do what they say and stay | rule 19; the form cards 246 and 299 give it |
| How a record says which model answered | the bodies of the adversarial pair, pair coding and recursive decomposition yield the `ModelUsage` of each call, as `code_evolution` did already | rule 12; a live test must fail when `--model` does nothing. The library's tool loop records none, so its live test asks a task the stand-in does not know |
| Where the scripted model step of the tests lives | `tests/support/tool_loop.py` | rule 7 |

Every module's place is fixed by the form. No card puts one elsewhere.

## What changes in the records

All five are made by design (C9). The inputs are Structs. Three records gain a `ModelUsage` for each model call. The cards name the Views, Slots, Producers and Trigger ids that changed. `code_evolution` gets its first record. The prompts render to the old text, but for the driver's in `pair_coding`.

## Cross-package

For the closing group:

- It removes the four old modules, `src/substrate/examples/tool_loop/` and four record folders. After card 203 no test of this group imports them. `ci_configurations.py`, `test_golden_master.py`, `test_examples_through_the_command_line.py`, `test_real_model_demos.py`, `test_topology_pressure.py` and `test_topology_replay.py` still do.
- The tests of pair coding and recursive decomposition in `test_topology_pressure.py` have their place in cards 175 and 182: one chunk, ten chunks, depth one, a budget of one, a fan-out of four, and the repeated run. Level 2 replay of each new record is a command of cards 166, 173, 180, 191 and 199, and not a test. `test_topology_replay.py` also asserts `decisions_verified > 0` and that Level 3b is not implemented. These need a place when the two files go.
- `test_real_model_demos.py`: `test_recursion_reaches_depth_bound` is card 184, `test_pair_coding_route_carries_suggestion` 176, `test_adversarial_pair_real_findings_and_bounded_loop` 169.
- `examples/__init__.py` does not list this group's five folders.
- Documents: `docs/tool-loop/tool-loop-futures.md:5`, `docs/application-catalogue.md:44,45,50`, `docs/design/substrate-as-a-tool.md:19,176` and `docs/tutorial.md:164` name these examples. The last is not in `CHUNKS.md`; it names `pair_coding` and no path.
- `process/WORKING_AGREEMENT.md:168,173,176,178` give the homes of the calculator, these examples, their records and their tests.
- `../substrate-ui/scripts/baselines/names.json:564,601` and `private_imports.json:28,29` name `code_evolution.py` and tests that cards 193 and 194 remove.

For the build order: card 203 changes files that eight tests outside the group use, one of them in `research/`. The card runs all eight.

Files outside the group that a card changes: `tests/golden/name_map_tool_loop_387.json`, removed in card 204.

`tests/support/recorded_events.py`, card 101 of the conversations group, reads the events of one type as that type. Cards 168, 169, 175, 176, 182–184, 193–195, 201 and 202 use it, so 101 is built before them; it has no prerequisite. Cards 168, 169, 175, 182, 193 and 201 read lifecycle events with it, which are recorded under `recorded_kind(event_type)` and not under the name of the type. The tests read the frames themselves only for a sequence number, the order of events of two kinds, the last event and the input of a Trigger's firing.

## Probes

Each in the scratchpad, outside any copy of the tree (K3).

- The library's tool loop and the old `code_evolution`, imported from this tree and run into temporary records. The three scripted replies gave `add` 5, `mul` 20 and "20". `qwen2.5:7b-instruct` gave 5, 20 and an answer that names 20, and in `code_evolution` four programs that passed. `llama3.2:1b` gave the tool a schema for a number and then a final answer of 126,066 bytes.
- Jinja2: a template of the shape of `mutate.j2`.
- The new files, read from the cards by a program into an empty folder with those of cards 006, 008, 010, 016 and 101: ruff under the project's settings, ruff's format, the three codes of the pass, mypy strict over `examples/`, and `strip_comments.py --check`. All pass. The program wrote no card.
- The templates, rendered there: each gives the text its card or test states.
- The three old blocks of card 203 each stand once in their files; the new text passes ruff.

After the review, on copies of the cards' files in the scratchpad, with the cards as they now stand:

- Tests without a model: 73 passed. Live tests: 6 passed, in 36 seconds.
- With `--model` made to do nothing in the five commands, the live tests as first written all passed. As they stand, one fails for each example. The sixth, which hands `code_evolution` a task of its own, does not go through the command and passes.
- Each number flag at 0 and at -1: refused, or does what it says.
- With `best` changed to ignore the cost, `test_the_best_is_the_cheapest` fails.
- The five records, written once and compared twice with fresh runs: 5 of 5 match both times. Each replays at Level 2.
- ruff, its format, the three codes of the pass, mypy strict over `examples/`, the import contracts and `strip_comments.py --check`: all pass. 163 commands of cards 161–202, as written: all exit 0.

Not run on these copies: `tests/test_structure.py`, which reads the repository, and card 203, which did not change and which the review ran.

## Files read

Every Python file of the group was read in full, and so were `tests/examples/test_real_model_demos.py`, `ci_configurations.py` and the tests that span the examples. Of the four old records, the first 14 frames of each were read, cut at 900 characters; no card quotes them. Of the documents and baselines under "Cross-package", only the lines a search gave were read. Of `tests/topologies/tool_loop/test_tool_loop.py`, the first 150 lines were read; of the other users of `tests/support/tool_loop.py`, the lines that call it.
