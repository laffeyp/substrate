# Deck: core-and-models, cards 001–028

The group is the 49 files `CHUNKS.md` lists under "core-and-models", all in substrate, and the core modules that `append_input` and `start_producer` change. The cards are written against substrate `de6c351f` and substrate-ui `d2914853`. Cards 029–060 are unused.

All cards are committed in substrate. The old module paths stay as re-exports until `closing`, because substrate-ui imports them; the list of what `closing` removes is below.

## Concerns

From the plan, pass 5, the form, "What pass 5 changes", and `CHUNKS.md`:

1. `append_input(record_root, initial) -> int` in `topology/at_rest.py`, and `RecordNotAtRestError` in `record/exceptions.py`.
2. `Runtime.start_producer` returns the instance it starts. An input that cannot be recorded raises `RegistrationError` to the caller.
3. `substrate_home` in `substrate/utils.py`.
4. `evaluation/` to `substrate_assays` (comment 17), `models/` to `substrate_language_models` (comment 20), with every setting that names them.
5. Rules 11 to 21 for the packages that leave, as each one moves, and rule 21 for their tests. Every code on, and no ignore by tree left.
6. The settings every later move uses.

## Searches

Run from the root of each repository. `git grep -E` on this machine does not know `\b`; every pattern is written without it.

### S1. The error, the old function and the start

`git grep -nE "start_producer|initial_start|append_at_rest|RecordNotAtRestError" -- ':!process'`. In `src/`: `substrate/__init__.py:46,47,230,255`, `runtime/__init__.py:5,6,12,16`, `runtime/exceptions.py:3,10`, `runtime/external_event.py:37,43,87,90,127,132`, `topology/run_start.py:30`, `topology/runtime.py:45,147–150,275,365`, `conformance/run_checks.py:163`. In the tests: `test_append_at_rest.py`, `test_external_event.py`, `test_damage_inside_a_record.py`, `test_runs_on_a_record.py`, `test_run_finalised_is_terminal.py`, `test_input_producer.py`, `test_runtime.py`, `test_run_start.py`. In `docs/api.md`: lines 123, 125, 135–141, 335, 745, 761, 807–809. `CHANGELOG.md:13` is history.

The tests of `append_at_rest` name the old form and stay until pass 6.

### S2. `substrate_home`

`git grep -nE 'substrate[./]installation' -- ':(exclude)process'`: five lines of `pyproject.toml` (169, 226, 284, 334, 341) and eleven test modules, which card 010 lists. `substrate/__init__.py:15` imports it by a relative path.

### S3. `substrate.evaluation`

`git grep -lE 'substrate[./]evaluation' -- ':(exclude)process'`: 25 files under `research/`, 30 lines in all, and `pyproject.toml` (168, 226, 285, 334, 341).

### S4. `substrate.models`

`git grep -lE 'substrate\.models' -- ':(exclude)process'`: 143 files. By folder: `examples/` 44, `tests/examples/` 24, `tests/models/` 24, `research/` 24, `tests/` elsewhere 14, `src/substrate/` 5, `docs/` 5, `scripts/` 2, and `pyproject.toml`. Five relative imports stand in `src/substrate/topologies/` (`best_of_n/topology.py:11`, `code_review/topology.py:14`, `coding_flow/topology.py:15–17`). `docs/research/topology-research-directions.md:455` gives a path. `tests/models/ollama/test_ollama_context_truncation_real_model.py` imports nothing of the package.

### S5. What substrate-ui imports

`git grep -hoE '^ *(from|import) substrate\.(models|evaluation|installation)[A-Za-z_.]*' -- '*.py'`, without `_deprecated/`, `runs/` and `process/`:

| Path | Imports |
| --- | --- |
| `substrate.installation.home` | 20 |
| `substrate.evaluation.assay_format` | 1 |
| `substrate.models.command_line.responder` | 7 |
| `substrate.models.command_line.stream_parsers` | 6 |
| `substrate.models.deterministic_responder` | 54 |
| `substrate.models.exceptions` | 2 |
| `substrate.models.model_call` | 12 |
| `substrate.models.model_capabilities` | 6 |
| `substrate.models.ollama.connection` | 3 |
| `substrate.models.ollama.responder` | 25 |
| `substrate.models.token_count` | 9 |

Every name imported is in the `__all__` of the old path the cards write.

### S6. The codes

`ruff check --isolated` with the 30 codes of the standard, over `models/`, `evaluation/`, `installation/`, `utils.py`, `__main__.py` and `tests/models/`: 66 findings. In the source, seven:

```
command_line/responder.py:146        ANN401    card 016
command_line/stream_parsers.py:60    ANN401    card 015
ollama/connection.py:40              FBT001    card 018
ollama/connection.py:65,91,120       PLC0415   stays: httpx is an optional extra
ollama/responder.py:23               FBT001    card 019
```

In the tests, 25 of `INP001`, which does not apply to them, and 34 of `ANN401`, `FBT001`, `PLC0415` and `SLF001`, in ten files: cards 019 and 022 to 028.

### Found by reading

- `responder.py` starts the program, ends it and checks its exit code twice each, in `astream` and `arespond`; `_reply_from_stream` has no caller. Card 016.
- A call whose program writes without end hangs at its time limit today: after the kill, `process.wait()` never returns while the paused pipe holds output. Found when the review's finding on card 016 was tested; card 016 mends it with `communicate()` and tests it.
- The failure of a `result` event is written twice in `stream_parsers.py`, and `_event` of Claude's parser reads three kinds of event. Card 015.
- `StreamingResponder.astream` yields `Any`, and the type exists. Card 017.
- `conftest.py:22` clears bytecode in `src/substrate/` alone, and `tests/test_structure.py` and two scripts read that folder alone. Cards 011 and 012.
- No test asks where `substrate_home` points. Card 009.
- `test_ollama_stream_tools.py`, `test_ollama_context_tokens.py` and one test of `test_rate_limit.py` replace the project's own pieces or a whole library. Cards 022, 024 and 026.

## Cards

| Card | Slug | Kind | Files | Prerequisites |
| --- | --- | --- | --- | --- |
| 001 | the-error-of-a-record-not-at-rest-has-its-home | move | `record/exceptions.py`, `runtime/exceptions.py` | none |
| 002 | the-record-names-its-error | retarget | `record/__init__.py`, `substrate/__init__.py` | 001 |
| 003 | an-input-from-outside-is-refused-to-its-caller | add | `topology/run_start.py`, its test | none |
| 004 | start-producer-returns-the-instance | finish | `topology/runtime.py`, its test | 003 |
| 005 | an-event-from-outside-is-appended-at-rest | add | `topology/at_rest.py`, its test; a line of the form's tree | 001, 003 |
| 006 | append-input-stands-with-the-topology | finish | `pyproject.toml`, `topology/__init__.py` | 005 |
| 007 | append-input-is-public | finish | `substrate/__init__.py`, `docs/api.md` | 002, 004, 006 |
| 008 | the-home-of-substrate-is-found-in-utils | move | `utils.py`, `installation/home.py` | none |
| 009 | the-public-name-comes-from-utils | retarget | `substrate/__init__.py`, `tests/test_utils.py` | 007, 008 |
| 010 | nothing-in-substrate-reads-the-old-home | retarget | `pyproject.toml`, eleven tests by one command | 006, 008, 009 |
| 011 | two-gates-read-every-package-in-src | finish | two scripts | none |
| 012 | the-tests-read-every-package-in-src | finish | `tests/test_structure.py`, `conftest.py` | none |
| 013 | the-assay-formats-are-a-package | move | the folder, its importers, `pyproject.toml` | 010, 011, 012 |
| 014 | the-language-models-are-a-package | move | the folder, its tests, its importers, `pyproject.toml`; two lines of the form's tree | 007, 011, 012, 013 |
| 015 | each-stream-parser-names-its-steps | finish | `stream_parsers.py` | 014 |
| 016 | one-place-runs-a-models-program | finish | `command_line/responder.py`, `test_stream_parsers.py` | 014, 015 |
| 017 | a-streaming-responder-yields-stream-items | finish | `model_capabilities.py` | 016 |
| 018 | a-retry-says-what-it-is-told | finish | `ollama/connection.py` | 014 |
| 019 | the-think-field-is-asked-for-by-name | finish | `ollama/responder.py`, its test | 014 |
| 020 | the-codes-are-on-for-the-language-models | finish | `pyproject.toml` | 015–019 |
| 021 | the-ollama-tests-share-one-stand-in-server | add | `served_ollama.py`, `test_ollama_connection.py` | 014, 018 |
| 022 | the-context-length-is-read-from-a-reply | finish | `test_ollama_context_tokens.py` | 014 |
| 023 | each-adapter-tests-its-own-requests | finish | two tests | 016, 021 |
| 024 | a-streamed-tool-turn-comes-from-the-server | finish | `test_ollama_stream_tools.py` | 021 |
| 025 | the-usage-of-a-reply-is-read-from-the-reply | finish | `test_metering.py` | 014 |
| 026 | the-rate-limit-is-tested-from-outside | finish | `test_rate_limit.py` | 014 |
| 027 | two-tests-import-at-their-top | finish | two tests | 014, 016 |
| 028 | the-system-text-is-read-where-it-arrives | finish | `test_system_channel_requests.py` | 014, 016, 019, 021–027 |
| 029 | a-producers-body-is-closed-before-its-end-is-recorded | finish | `producer/supervisor.py`, a new test | none; before 388. Found by the review |

`substrate/__init__.py` is changed by 002, 007 and 009, and `pyproject.toml` by 006, 010, 013, 014 and 020, each in that order.

## Coverage of the 49 files

| Files | Card |
| --- | --- |
| `substrate/__init__.py` | 002, 007, 009 |
| `substrate/__main__.py` | no change here. Its import changes in the card of `testing-and-commands` that moves `cli/` |
| `substrate/utils.py`, `installation/home.py` | 008 |
| `installation/__init__.py` | no change. It reads `home.py`, and goes with it in `closing` |
| `evaluation/`, two files | 013 |
| `models/`, seventeen files | 014, and 015 to 019 |
| `tests/models/`, 25 files | 014, and 016, 019 and 021 to 028 |

These move in 014 and change nothing but the name of the package, because they were read and break no code: in the source `deterministic_responder.py`, `ensemble_responder.py`, `exceptions.py`, `model_call.py`, `rate_limit.py`, `token_count.py`, `command_line/__init__.py`, `command_line/exceptions.py`, `ollama/__init__.py`, `ollama/exceptions.py` and `ollama/introspection.py`; in the tests `test_capability_protocols.py`, `test_ensemble.py`, `test_exceptions.py`, `test_metadata_probes.py`, `test_model_request.py`, `test_respond_seam.py`, `test_token_count.py`, `test_command_line_prompt_on_standard_input.py`, `test_command_line_responder_errors.py`, `test_command_line_responder_working_folder.py`, `test_stream_parsers_reasoning.py`, `test_ollama_context_truncation_real_model.py` and `test_ollama_stream.py`. `assay_format.py` also moves without a change.

## What `closing` removes

Once the group `app-imports` has moved substrate-ui:

- `src/substrate/installation/`: `__init__.py`, `home.py`
- `src/substrate/evaluation/`: `__init__.py`, `assay_format.py`
- `src/substrate/models/`: `__init__.py`, `deterministic_responder.py`, `exceptions.py`, `model_call.py`, `model_capabilities.py`, `token_count.py`, `command_line/__init__.py`, `command_line/responder.py`, `command_line/stream_parsers.py`, `ollama/__init__.py`, `ollama/connection.py`, `ollama/responder.py`
- in `pyproject.toml`, `"substrate.models"` from the `forbidden_modules` of two contracts, and from the contract "the packages beside the core …" the lines `substrate.evaluation.* -> substrate_assays.*` and `substrate.models.** -> substrate_language_models.**`
- in the form's tree, the lines `evaluation/`, `installation/` and `models/` with its `exceptions.py`, and in `tests/test_structure.py` the same three names of `OUTSIDE_LIBRARY`

`src/substrate/runtime/`, with `append_at_rest` and the old path of `RecordNotAtRestError`, goes in pass 6.

## Cross-package

Files outside the group that a card changes:

- 001, 003 to 006: `record/exceptions.py`, `record/__init__.py`, `runtime/exceptions.py`, `topology/run_start.py`, `topology/runtime.py`, `topology/__init__.py`, and the tests of `topology/`.
- 010: eleven tests of the groups `tools` and `example-topologies`, one import in each.
- 011, 012: `scripts/check_package_names.py`, `scripts/check_string_loads.sh` and `tests/test_structure.py` (`substrate-tests-and-scripts`), and `conftest.py` (`closing`).
- 013, 014: every importer in `examples/`, `research/`, `scripts/`, `docs/`, `tests/` and `src/substrate/{tools,testing_support,topologies}`, by the commands the cards give. The later groups find the new imports in their files and quote them so.

For the groups that follow:

- A group that moves a package adds it to `packages`, the sdist list, `mypy`'s `files`, `root_packages` and the layers of the contract "the packages beside the core …", and takes its own line out of `ignore_imports`: `substrate.tools.*` (`tools`), `substrate.testing_support.*` (`testing-and-commands`), `substrate.topologies.**` (`example-topologies`). `lint-imports` fails on a line that matches nothing.
- `testing-and-commands` changes the folder that `check_string_loads.sh` leaves out, from `src/substrate/cli` to `src/substrate_command_line`.
- Each new import package needs its own empty `py.typed`, which its tree lists. From the commit that makes the package, `test_tree_beside_the_core_is_the_target_tree` fails unless it holds exactly the files of its tree: `runner.py` with `substrate_tools`, and `conformance/` and no `calculator.py` with `substrate_testing`. A group that makes a package in more than one commit changes its tree in each, as checklist F4 says.
- `session-forms` uses `append_input` and the instance `start_producer` returns. Through `call_soon_threadsafe` that instance is lost, so the call is made in a function that keeps it.
- In substrate-ui, `scripts/fetch-python-runtime.sh:211` and `scripts/sync-kernel.sh:279` import `substrate.models.token_count` in text a shell runs. `app-imports` reads `*.py` files and would miss them.
- `tests/orchestration/drivers/test_harness_driver_profiles.py:114` and `test_harness_driver_streams.py:34` of substrate-ui call the private `CommandLineResponder._call`. Card 016 keeps it for them.
- `closing` brings up to date what describes the layout in words: `README.md:134`, `docs/architecture/topology-and-runtime.md:111`, the table of `docs/architecture/public-api-migration.md`, `docs/tool-loop/tool-loop-agent.md:242`, and the rows of `process/WORKING_AGREEMENT.md` for `RecordNotAtRestError`, `start_producer`, `run_start.py`, `substrate_home`, the assay format and the model adapters.

## Gaps in the plan that were filled

| Gap | Filled so | Ground |
| --- | --- | --- |
| Which events "start" and "end" are | `TriggerFired` and `ProducerStarted` before the event, `ProducerCompleted` after it | what a live run writes for the same Producer, `producer/supervisor.py` |
| An event the input Producer does not declare | recorded as `ProducerEmittedInvalidEvent`, and its `seq` returned | `docs/api.md`, "`input_producer`", and `tests/producer/test_input_producer.py` |
| The body of the Producer handed to `append_input` | not run; its event is what it is started with | the form: "an `Initial` of an input Producer"; `input_producer.py`. The signature cannot refuse another Producer, and `docs/api.md` says which is meant |
| Two copies of the checks, in `at_rest.py` and `external_event.py` | both stay until pass 6 | the form: `external_event.py` does not import the new module; the plan keeps the deprecated forms until then |
| The name of the function that refuses | `prepare_outside_start` | a name inside a part is left to the writer |
| Types of the new packages | an empty `py.typed` in each | PEP 561: the marker speaks for its own import package; `standards/python-form-template.md` lists `py.typed` at the top of a package; the plan allows the file to be empty |
| Faces of the old paths | each lists its modules and imports none | rule 5; substrate-ui imports no name from them |
| Old paths for modules nobody imports | none is written | S5; the plan keeps the paths substrate-ui imports |
| The contract for the layers of the new packages | one `layers` contract, filled as each package moves | the form, "What each may import, from the top" |
| Which packages the structure test reads | every package it finds in `src/` | the standard, "The structure test" |

## The trees of the new packages

Since `060077d1` the form holds the tree of each of the five packages, under "The packages that leave". Card 012 makes `tests/test_structure.py` compare each package it finds in `src/` beside `substrate/` with its tree. The test fails for a file the tree does not list and for one it lists that is not there, and a package the form has no tree for fails too. A package that does not exist yet has no case. Card 013 makes the first one and shows both failures; card 014 makes the second. The folders of data, `tokenizers/` and `harness_streams/`, are left out, as `records/` and `templates/` are.

## How it was read, and the probes

Every file of the group, and every core module, script and setting a card changes by hand, was read whole: with Read, or with `cat -n` for the modules of `models/`, `evaluation/` and `installation/`, the files of `tests/models/`, and the scripts. Cited at single lines only: `README.md`, `CHANGELOG.md`, the pages of `docs/` but `api.md`, `process/WORKING_AGREEMENT.md`, `record/record_reader.py`, and the files of substrate-ui.

Probes, each on a few lines typed by the writer in the scratch folder: import-linter takes the pattern `core.old.* -> side.**` and reports an import it does not name; msgspec raises `ValidationError` and `TypeError` for the two Structs card 003 names; the process handling of card 016 kills the group on an early close, a time limit and a cancel; httpx skips nothing when a stream holds empty lines; the functions of card 012 read the five trees of the form, and those of `substrate_assays` and `substrate_language_models` list exactly the modules that `evaluation/` and `models/` hold today, with `py.typed`. One script read the cards' code blocks, checked their format with ruff, and looked each old block up in the tree. It wrote to the scratch folder alone and changed no card. No card was applied to any copy of the tree.

After the review, the module of card 016 was put together in the scratch folder, alone, and the tests of `command_line/` with the card's new one were run on it against today's library: 28 passed, and the 3 that call a logged-in program were skipped. Cards 007 and 016 were corrected then. The reviewer ran the tests of the other cards the same way; the report says which.
