# The files of pass 4, and who cards them

Pass 4 starts from `6c026dc9` on branch `pass4`; substrate-ui from `c74168a0`. The pass is complete when every file below is carded and built, or shown by its writer to need no change.

| Group | Cards | Deck | Starts |
| --- | --- | --- | --- |
| shared: what every example calls, the tools' settings, `producer/failure.py` | 001–040 | `DECK-shared.md` | at once |
| command line: `src/substrate/cli/` and its tests | 041–080 | `DECK-command-line.md` | at once |
| conversations: the engine and its four examples | 101–160 | `DECK-conversations.md` | after shared |
| loops: five examples that call a model in a loop | 161–220 | `DECK-loops.md` | after shared |
| references: the three of the product spec, and the three substrate-ui also uses | 221–280 | `DECK-references.md` | after shared |
| no model: the Game of Life, and two new examples | 281–320 | `DECK-no-model.md` | after shared |
| closing: the old package, the scripts, the tests and documents that span the examples | 321–380 | `DECK-closing.md` | after the six above |

The four groups after shared touch no file in common, and start together (S3). `closing` quotes files as all the others leave them.

Every new example is written in `examples/` beside the old module, which stays and works until `closing` removes it. Old and new have different import names, `substrate.examples` and `examples`, so both run. A test moves with its example: the card that writes `tests/examples/<name>/` removes the old test file it replaces, and every behavior the old file checked is checked in the new one (C12).

The files were listed with `git ls-files src/substrate/examples src/substrate/cli src/substrate/__main__.py src/substrate/producer/failure.py tests/examples tests/cli`, 113 files, and `git grep -lE 'substrate[./]examples|producer[./]failure|on_failure'` over both repositories for their users.

## shared

```
src/substrate/producer/failure.py
src/substrate/__init__.py
src/substrate/topologies/coding_flow/topology.py
tests/producer/test_on_failure.py
docs/api.md
pyproject.toml
uv.lock
../substrate-ui/uv.lock                               records substrate's extras, so it changes with them
.githooks/pre-commit
scripts/ci_local.sh
scripts/gen_topology_records.py
scripts/diff_regenerated_records.py
.github/workflows/
```

New: `src/substrate/producer/error_to_event.py`, `examples/__init__.py`, `examples/command_line.py`, `examples/prompts.py`, `examples/responders.py` and their tests. `examples/__init__.py` lists only the modules that exist; `closing` adds the examples.

The two record scripts come first because every example writes its record with them. They read the CI configurations of the new examples beside the old ones, and they can write a run that pauses and is resumed, and a run that holds another's record. They find the new examples by their folders, `examples/*/ci_configuration.py`, so no later group edits them; old and new examples of one name are kept apart until `closing`. `DECK-shared.md` fixes the names every `ci_configuration.py` offers. `dev` gains Jinja2 with the extra `examples`. mypy, the import contracts, the commit hook's own checks and the source distribution take in `examples/`.

## command line

```
src/substrate/__main__.py
src/substrate/cli/__init__.py
src/substrate/cli/conformance.py
src/substrate/cli/inspect.py
src/substrate/cli/install.py
src/substrate/cli/interpreter.py
src/substrate/cli/narrate.py
src/substrate/cli/replay.py
src/substrate/cli/resume.py
src/substrate/cli/run.py
src/substrate/cli/stats.py
src/substrate/cli/tail.py
src/substrate/cli/utils.py
src/substrate/cli/validate.py
tests/cli/test_command_line.py
tests/cli/test_damaged_record.py
tests/cli/test_failure_surfacing.py
tests/cli/test_main_module.py
tests/cli/test_python_home.py
```

substrate-ui imports `own_interpreter_env` and `release_python_home` from `substrate.cli.interpreter`; that path stays.

## conversations

```
src/substrate/examples/conversation/__init__.py
src/substrate/examples/conversation/engine.py
src/substrate/examples/conversation/score.py
src/substrate/examples/conversation/instruments/__init__.py
src/substrate/examples/conversation/instruments/common_ground.py
src/substrate/examples/conversation/instruments/exceptions.py
src/substrate/examples/conversation/instruments/grader.py
src/substrate/examples/conversation/instruments/repair.py
src/substrate/examples/conversation/instruments/scoring.py
src/substrate/examples/debate.py
src/substrate/examples/intel_asymmetry.py
src/substrate/examples/natural_conversation.py
src/substrate/examples/prisoners_dilemma.py
src/substrate/examples/{debate,intel_asymmetry,natural_conversation,natural_conversation_bare,prisoners_dilemma}/records/
tests/examples/conversation/            seven files
```

## loops

```
src/substrate/examples/adversarial_pair.py
src/substrate/examples/pair_coding.py
src/substrate/examples/recursive_decomposition.py
src/substrate/examples/code_evolution.py
src/substrate/examples/tool_loop/__init__.py
src/substrate/examples/tool_loop/calculator.py
src/substrate/examples/{adversarial_pair,pair_coding,recursive_decomposition,tool_loop}/records/
tests/examples/test_adversarial_pair.py
tests/examples/test_pair_coding.py
tests/examples/test_recursive_decomposition.py
tests/examples/test_recursive_decomposition_declared.py
tests/examples/test_code_evolution.py
tests/examples/test_code_evolution_declared.py
tests/examples/code_evolution/test_code_evolution_join.py
tests/examples/code_evolution_task.py
tests/support/tool_loop.py
tests/topologies/tool_loop/test_tool_loop_declared.py
```

## references

```
src/substrate/examples/spec_references/__init__.py
src/substrate/examples/spec_references/ensemble.py
src/substrate/examples/spec_references/pipeline.py
src/substrate/examples/spec_references/codesynth.py
src/substrate/examples/spec_references/walkthrough.py
src/substrate/examples/best_of_n_verified.py          stays; its new form is written
src/substrate/examples/fanout_review.py               stays; its new form is written
src/substrate/examples/research_sweep.py              stays; its new form is written
tests/examples/spec_references/test_reference_topologies.py
docs/walkthroughs/README.md
docs/walkthroughs/records/
scripts/gen_walkthrough_records.py
```

`spec_references/codesynth.py` becomes `examples/code_synthesis/`. The records under `docs/walkthroughs/records/` move to `ensemble/`, `pipeline/` and `code_synthesis/`, and `scripts/gen_walkthrough_records.py` goes, because the record scripts write them.

## no model

```
src/substrate/examples/game_of_life.py
src/substrate/examples/{game_of_life,game_of_life_glider}/records/
tests/examples/test_game_of_life.py
tests/examples/test_game_of_life_declared.py
```

New: `examples/word_count/` and `examples/k_means/`.

## closing

```
src/substrate/examples/__init__.py
src/substrate/examples/ci_configurations.py
src/substrate/examples/README.md                      to examples/README.md
every old module and record the groups above replace, removed
pyproject.toml                                        the ignore of `cli/` goes, that of `examples/` narrows; the contracts
examples/__init__.py                                  lists every example
CONTRIBUTING.md                                       names `docs/walkthroughs/records/`
demo.sh                                               names `docs/walkthroughs/records/`
docs/design/substrate-as-a-tool.md                    names `docs/walkthroughs/records/`
tests/test_structure.py                               reads the tree of `examples/` too
tests/test_installed_public_examples.py
tests/examples/test_examples_are_declarations.py
tests/examples/test_examples_through_the_command_line.py
tests/examples/test_golden_master.py
tests/examples/test_real_model_demos.py
tests/examples/test_topology_pressure.py
tests/examples/test_topology_replay.py
scripts/gen_topology_records.py                       the old configurations leave it
README.md
RUNBOOK-2026-12-18-substrate-r6.md
docs/adding-a-topology.md
docs/application-catalogue.md
docs/architecture/public-api-migration.md
docs/architecture/topology-and-runtime.md
docs/demo.md
docs/design/ui-design-handoff.md
docs/research/topology-research-directions.md         names `game_of_life_glider`
docs/tool-loop/tool-loop-futures.md
docs/tutorial.md                                      names `pair_coding`
process/WORKING_AGREEMENT.md                          the rows of the homes that move
../substrate-ui/scripts/baselines/names.json
../substrate-ui/scripts/baselines/private_imports.json
```

No other group edits `pyproject.toml` once `shared` is done, and no other group edits `test_real_model_demos.py`: each group writes its real-model tests in its own folders, and `closing` removes the old file. The tests of `code_review` in `test_real_model_demos.py`, `test_topology_pressure.py` and `test_topology_replay.py` go to `tests/topologies/code_review/`. What `test_topology_replay.py` checks of replay itself, that decisions were verified and that Level 3b is refused, is already checked in `tests/record/test_replay.py`.

The 13 files of `src/substrate/examples/manifests/` and the 3 of `templates/` stay as they are until pass 5 and have no card. `process/BLACKBOARD.md` is in no group.

## T0: the plan's target, checked

The plan, pass 4, says what is built: the top-level `examples/` folder, a folder and a `__main__.py` for each example, `python -m examples.<name>` with the example's own flags, one parent parser, a named class, Jinja2 templates with `PackageLoader` and `StrictUndefined`, a CI record for each, and a real-model walkthrough for each that calls a model. The sources it names support it.

The plan leaves two names open. They are filled here:

| Open in the plan | Filled with | Ground |
| --- | --- | --- |
| "T0 of this pass fixes the name" of `producer/failure.py` | `producer/error_to_event.py`; the function is still `on_failure` | rule 17: the module turns an error into an event |
| "Examples that use no LLM are added" | `word_count` and `k_means` | standard dataflow programs: one counts over many files at once, the other repeats a round until it settles |

The models do not change. `--model` hands a name to the adapters in `src/substrate/models/`, which no card touches. Without the flag an example runs on `DeterministicResponder`, as it does today.

## What holds in every group

- **Form.** `class <Name>(Topology)` with an `__init__` that takes the example's own typed parameters, builds its parts and calls `super().__init__(...)`. It sets no attribute. `Essay` in `tests/topology/test_run.py` is the pattern. No new `@dataclass`; the ones in the examples today become classes with an `__init__`, or msgspec Structs where rule 16 says so.
- **New forms only.** `topology.run(root)` and `topology.resume(root, Initial(...))`; `kind_buffer` and its kin, not `KindBuffer` or `BufferView`; `Predicate`; `includes=` and `namespaced`, not `Fragment`; `input_producer`, not `external=` or `ExternalEvent`; `topology_producer`, not `Embedded`. A ready-made topology of `substrate.topologies` that is still a function is included as it is; pass 5 makes it a class. `includes=` takes over the Producers, Views, Triggers and Routes of the included Topology, not its `initial` or its `termination`: the example hands both on to `super().__init__`, and for `best_of_n_topology`, which has neither, it starts the first Producer and gives a termination. A test of the example asserts that the included part ran.
- **Types.** A Producer's input is a frozen Struct, not a dict read with `get`. The bodies handed to `best_of_n_topology` and `tool_loop_topology` still receive the dict those functions build, until pass 5. No `Any` in a signature (`ANN401`), no positional boolean (`FBT001`), and no flag that switches a function between a model and a stand-in (rule 14): the caller hands over the Responders.
- **Records.** A record whose frames change because an input became a Struct, a body was renamed or a View took its standard name is made again, by design. The card names the record and why (C9), and its test checks what the run did, not how the frames are written. The prompts render to the same text as today, unless the card says what changed and why.
- **Reproducible records.** Every example has a committed CI record that a fresh run matches event for event, under the comparison of `scripts/diff_regenerated_records.py`. Where the old form could not, because its order or its gate varied, the CI configuration is chosen so that it can: `code_evolution` runs one candidate at a time for two generations.
- **Real models.** Every example that calls a model has a test marked `realmodel` in `tests/examples/<name>/`, which reads its claim from the record. The tests of `test_real_model_demos.py` move there, one by one.
