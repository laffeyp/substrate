# Deck: shared, cards 001–018

The group is what every example calls, the tools' settings, and `producer/failure.py`. The cards are written against `9e291616` of substrate and `c74168a0` of substrate-ui. Cards 017 and 018 were added after the review and quote `27931d79`. Cards 019–040 are unused.

No earlier card of pass 4 changes a file of this group. Where one card of the group changes a file after another, it quotes the file as the earlier card leaves it.

## What the examples call

The four groups of examples quote these as the cards leave them.

### `examples/command_line.py` (card 006)

```python
def run_flags() -> ArgumentParser                              # --root
def model_flags() -> ArgumentParser                            # --root and --model
def run_example(run: Coroutine[Any, Any, RunResult]) -> int
```

- Both parsers are parents: `ArgumentParser(prog="python -m examples.debate", parents=[model_flags()])`. An example that calls a model takes `model_flags()`. One that calls none takes `run_flags()`. No example takes both, because `model_flags()` holds `--root` already.
- The parsed values are `root: Path`, a new folder `runs/<uuid>` when the flag is left out, and `model: str | None`.
- `run_example` takes the coroutine of a run: `run_example(Debate(...).run(arguments.root))`. For an example that pauses, it takes a coroutine of the example's own that runs the Topology, resumes it and returns the last `RunResult`. It prints the record's place on standard output, the status and the count of failed Producers on standard error, and returns 0 for finalised, 1 for failed, 2 for paused. `InputBuildFailed`, `PredicateQuarantined` and `ProducerEmittedInvalidEvent` are named on the same line when they occurred; without them the line is `finalised in 0.1 s, 0 of 3 Producers failed`.
- A `--root` that is a file, or lies under one, is refused by the flag itself, as a usage error with exit code 2. No `main()` checks it.

An example's `command_line.py` holds `def main(argv: Sequence[str] | None = None) -> int`, which returns what `run_example` returns. Its `__main__.py` is the docstring, the two imports and `sys.exit(main())`.

### `examples/prompts.py` (card 008)

```python
def prompt_environment(*packages: str) -> Environment          # jinja2.Environment
```

- Each name is a package with a `templates/` folder. A template is looked for in the first package, then in the next: `prompt_environment("examples.debate", "examples.conversation")`. A package without the folder raises `ValueError`.
- `command_line.py` and `ci_configuration.py` call it and hand the result to the class, whose parameter is `prompts: Environment`. A `topology.py` does not call it (rule 18).
- A body renders with `prompts.get_template("open.j2").render(speaker=1)`, which returns `str`.
- A value the template names and the caller leaves out raises `jinja2.UndefinedError`. Nothing is escaped in a `.j2` file.
- The last newline of a file is dropped. The whole line of a block tag is dropped, with its newline. So text on the line after `{% include 'rules.j2' %}` joins the last line of the included text; `{% include 'rules.j2' +%}` keeps the newline between them.

### `examples/responders.py` (card 010)

```python
def model_responder(
    model: str,
    *,
    system: str | None = None,
    temperature: float = 0.0,
    max_tokens: int = 0,
    seed: int | None = None,
) -> Responder
```

It is called only when `--model` was given. The stand-ins, the `DeterministicResponder`s, are made in the example's `ci_configuration.py`. `command_line.py` takes them from there when `model` is `None`, and the class is handed Responders in both cases.

### What every `ci_configuration.py` offers (card 014)

Two names:

```python
RECORDS: Path                                   # Path(__file__).parent / "records"
RUNS: dict[str, <a function of the record root>]
```

A key of `RUNS` is the name of a configuration, and its record is `records/<key>.record`. The first key is `ci_mode`. A value is called with the record's place, and returns the awaitable of a `RunResult`:

```python
async def ci_mode(record_root: Path, **options: Unpack[RunOptions]) -> RunResult: ...
```

The options are those of `Topology.run`, from `substrate.topology.runtime`. The scripts pass none. The closing group's comparison passes `budget_us`, so every function takes them and hands them on to every `run` and `resume` it calls.

An ordinary run:

```python
RECORDS = Path(__file__).parent / "records"


async def ci_mode(record_root: Path, **options: Unpack[RunOptions]) -> RunResult:
    return await Debate(...).run(record_root, **options)


RUNS = {"ci_mode": ci_mode}
```

A run that pauses and is resumed, in one function and one record:

```python
async def ci_mode(record_root: Path, **options: Unpack[RunOptions]) -> RunResult:
    pipeline = Pipeline(...)
    await pipeline.run(record_root, persistent=True, **options)
    return await pipeline.resume(record_root, Initial(OPERATOR, OperatorOverride(...)), **options)
```

`OPERATOR` is the `input_producer` the Topology declares, at module level in `topology.py`.

A run that holds another's record writes the inner one beside its own, as `<key>_inner.record`. `RUNS` does not list the inner record; the scripts find it in the folder. The class is handed `record_root.with_name`, which is the `record_root` of `topology_producer`, and the input of that Producer is the name `"ci_mode_inner.record"`. The input is written into the outer record, so a path there would make a fresh run differ from the committed one.

```python
async def ci_mode(record_root: Path, **options: Unpack[RunOptions]) -> RunResult:
    return await CodeSynthesis(..., inner_record=record_root.with_name).run(record_root, **options)
```

The parameter's name, `inner_record` here, is the references group's to give.

### `tests/support/ollama_models.py` (card 016)

```python
def require_models(*models: str) -> None
```

A test marked `realmodel` calls it first, with every model it uses: `require_models("llama3.2:1b", "qwen2.5:7b-instruct")`. It skips the test when Ollama cannot be reached or one of them is absent. It asks the server that `OllamaResponder` asks, `OLLAMA_BASE_URL` or the local one. The import is `from tests.support.ollama_models import require_models`.

### `Remembers`, in `tests/support/model_call_stubs.py` (card 018)

```python
class Remembers(Says):
    def __init__(self, text: str) -> None
    requests: list[ModelRequest]
```

A stand-in Responder that answers `text` every time and keeps each request, in order. A test that checks a prompt reads `model.requests[0].prompt`. `Says(text)`, beside it, answers and keeps nothing.

### Writing a record, and proving it, in a card

The scripts name a new example `examples.<name>`. `U` is `uv run --locked --extra dev --python 3.12`.

```
U python scripts/gen_topology_records.py examples.debate
git add examples/debate
sh -c 'U python scripts/diff_regenerated_records.py --base "$(git write-tree)" examples.debate'
```

The last command compares a fresh run with the records that are staged, and exits 0 when they match. So no test of an example compares its own frames.

## Concerns

From the plan, pass 4, and `CHUNKS.md`:

1. `producer/failure.py` gets a name that says what it does; the old path stays until pass 6; the comment goes (comment 14).
2. Shared flags: one parent parser, argparse `parents=`.
3. Templates: Jinja2 in a new optional extra `examples` with its lock, `PackageLoader`, `StrictUndefined`, shared parts through `{% include %}`.
4. `--model` hands a name to the adapters; the models do not change.
5. The record scripts find the new examples by their folders, keep old and new of one name apart, and write a run that pauses and is resumed and a run that holds another's record.
6. mypy, the import contracts, the commit hook's own checks and the source distribution take in `examples/`.

From direction 29, by the review: the fault that the last line of `pass-3/CLOSE.md` names in `try_canonical` is mended in this pass.

## Searches

Run from the root of substrate at `9e291616`. `UI` is `../substrate-ui` at `c74168a0`.

### S1. `producer/failure.py` and `on_failure`

`git grep -nE 'producer[./]failure|on_failure|error_to_event'`, outside `process/`, and `docs/specs/`, whose two lines are `b.alias("on_failure_of", ...)`:

```
docs/api.md:381,384                                   the name, no module path
pyproject.toml:225,282,334,341                        the contracts
src/substrate/__init__.py:12,189                      the import, and the name in __all__
src/substrate/examples/best_of_n_verified.py          from `substrate`
src/substrate/examples/research_sweep.py              from `substrate`
src/substrate/producer/failure.py                     the definition
src/substrate/topologies/coding_flow/topology.py:14,51
tests/cli/test_failure_surfacing.py:75                a test's name, another matter
tests/producer/test_on_failure.py:14 and its tests
```

In `process/`, the current files that name it are `WORKING_AGREEMENT.md:88`, the form, the plan and `CHUNKS.md`. In UI, outside `process/`, `_deprecated/` and `runs/`, the pattern matches `scripts/check_code_unchanged.py` and `tests/orchestration/drivers/test_context_tokens_cache.py`; neither imports the module, which is not among the paths substrate-ui imports.

### S2. Jinja2 and the extras

`grep -niE 'name = "(jinja2|markupsafe)"' uv.lock ../substrate-ui/uv.lock`: nothing. `grep -n provides-extras` over both: `["dev", "openai-compat", "swebench"]` in each.

### S3. Who names the folders the checks read

`git grep -nE 'src/substrate|examples|\bsrc/' -- pyproject.toml .githooks 'scripts/*.sh' .github`, and `.githooks/pre-commit` read in full for lines 26 and 69, which the pattern does not find. The checks that name a folder and are to read `examples/`:

```
pyproject.toml:74       the source distribution
pyproject.toml:190      mypy
pyproject.toml:215      the import contracts' root
pyproject.toml:360,367  two contracts
.githooks/pre-commit:26 noqa: BLE001
.githooks/pre-commit:43 mypy
.githooks/pre-commit:69 status literals
```

`scripts/ci_local.sh:31`, `scripts/ci_local_ubuntu.sh:31–36` and `.github/workflows/ci.yml:35,38,41,61,66` call the tools without a folder and install `dev`.

### S4. The record scripts

`git grep -nE 'gen_topology_records|diff_regenerated_records|record_sources' -- ':!process'`: the two scripts, and text in `docs/adding-a-topology.md:174`, `src/substrate/examples/README.md:42–43`, two tests of the old examples and one of `research/`. Only `diff_regenerated_records.py` imports the other.

### S5. The check for a model of Ollama

`git grep -nE 'httpx\.get' -- tests research/tests src scripts`:

```
research/tests/assay/test_assay_realmodel.py:37
tests/examples/test_real_model_demos.py:37
tests/models/ollama/test_ollama_context_truncation_real_model.py:22
tests/topologies/coding_flow/test_coding_flow.py:152
```

Each writes out `http://localhost:11434/v1`, which `ollama_base_url` gives.

### S6. Text that is not valid Unicode

`git grep -nE 'try_canonical|_stringify_non_canonical|CanonicalizationError|SafeCanonical' -- src tests research`, at `27931d79`. What is recorded passes through `try_canonical` in `bus/resolution.py`, `producer/start.py`, `runtime/external_event.py` and `termination/terminator.py`, and `_check` in `encoding.py` is the one place under them all. `record/framing.py:66` already turns the failure into a `TornFrameError` when a record is read, and does not change.

### Found by reading

- Both scripts hold a source as one factory and one path, so neither can run `resume`, nor find a record a run writes beside its own. Card 014.
- Neither takes a name, so a card for one example would write every record again. Card 014.
- `diff_regenerated_records.py` reads the committed form with `git ls-tree` and `git show`, which take a tree's id as well as a revision. So `git write-tree` lets it read what is staged. Card 014 says so in the docstring.
- The comment over mypy in the hook describes the command it stands on. It goes with that command. Card 013.
- A run whose model cannot be reached finalises with a failed Producer. `substrate run` warns of it (`cli/run.py:121`); `run_example` tells the count. Card 006.
- Two faults in card 006, found when the examples without a model were run: a `--root` that is a file ended in a traceback, and an input that could not be built was not told. Both are corrected in cards 006 and 007.

## Instances and order

Leaves first: the function, then what imports it; the dependency, then the modules, then the checks that read them.

| # | Instance | Card |
| --- | --- | --- |
| 1 | `producer/failure.py` holds `on_failure` under a name that misleads, with comment 14 | 001, 002 |
| 2 | four lines of the import contracts name it | 001 |
| 3 | `src/substrate/__init__.py:12` imports it | 002 |
| 4 | `topologies/coding_flow/topology.py:14` imports it | 003 |
| 5 | `tests/producer/test_on_failure.py:14` imports it | 003 |
| 6 | `pyproject.toml` has no extra `examples`; `uv.lock` neither | 004 |
| 7 | `../substrate-ui/uv.lock` records substrate's extras | 005 |
| 8 | no shared flags and no shared run | 006, 007 |
| 9 | no template environment | 008, 009 |
| 10 | no one place that turns a model's name into a Responder | 010, 011 |
| 11 | mypy does not read `examples/` | 012 |
| 12 | the import contracts do not read it, and hold it to nothing | 012 |
| 13 | the source distribution leaves it out | 012 |
| 14 | three checks of the hook do not read it | 013 |
| 15 | `gen_topology_records.py` knows only the old examples, one run and one record each | 014, 015 |
| 16 | `diff_regenerated_records.py` likewise | 014 |
| 17 | no one place where a real-model test asks for its models; three groups of examples need it | 016 |
| 18 | a lone surrogate in an event ends the run: as a dict key `try_canonical` raises, and as a value its `raw` cannot be recorded | 017 |
| 19 | no shared stand-in model keeps what it was asked; cards 113, 114 and 250 each wrote one | 018 |

Files of the group that need no change: `docs/api.md`, which names `on_failure` and no module path; `scripts/ci_local.sh` and `.github/workflows/ci.yml`, which read their folders from `pyproject.toml`.

## Cards

| Card | Slug | Kind | Files | Prerequisites |
| --- | --- | --- | --- | --- |
| 001 | error-to-event-has-its-module | move | `producer/error_to_event.py`, `pyproject.toml` | none |
| 002 | failure-is-the-old-path | move | `producer/failure.py`, `src/substrate/__init__.py` | 001 |
| 003 | the-last-importers-use-error-to-event | retarget | `topologies/coding_flow/topology.py`, `tests/producer/test_on_failure.py` | 001 |
| 004 | jinja2-is-in-the-extra-examples | add | `pyproject.toml`, `uv.lock` | 001 |
| 005 | the-apps-lock-records-the-extra | finish | `../substrate-ui/uv.lock`, committed in substrate-ui | 004 |
| 006 | the-examples-share-their-command-line | add | `examples/__init__.py`, `examples/command_line.py` | none |
| 007 | the-shared-command-line-is-tested | add | `tests/examples/test_command_line.py` | 006 |
| 008 | the-examples-read-prompts-from-templates | add | `examples/prompts.py`, `examples/__init__.py` | 004, 006 |
| 009 | the-prompt-environment-is-tested | add | `tests/examples/test_prompts.py` | 008 |
| 010 | a-model-name-becomes-a-responder | add | `examples/responders.py`, `examples/__init__.py` | 008 |
| 011 | the-named-model-is-tested | add | `tests/examples/test_responders.py` | 010 |
| 012 | the-tool-checks-read-the-examples | finish | `pyproject.toml` | 001, 004, 006, 008, 010 |
| 013 | the-commit-hook-reads-the-examples | finish | `.githooks/pre-commit` | 006, 012 |
| 014 | the-record-scripts-find-the-examples | finish | `scripts/gen_topology_records.py`, `scripts/diff_regenerated_records.py` | none |
| 015 | the-record-script-is-tested | add | `tests/scripts/test_gen_topology_records.py` | 014 |
| 016 | a-real-model-test-asks-for-its-models | add | `tests/support/ollama_models.py` | none |
| 017 | text-that-is-not-unicode-is-refused | finish | `src/substrate/encoding.py`, `tests/runtime/test_robustness_ingestion.py` | none |
| 018 | a-stand-in-model-keeps-what-it-was-asked | add | `tests/support/model_call_stubs.py` | none |

Card 001 also changes one line of the tree in `FORM-substrate.md` (checklist F4). A module and its test are two cards where the module's card also changes `examples/__init__.py`, so that no card has three files.

## Gaps in the plan that were filled

| Gap | Filled with | Ground |
| --- | --- | --- |
| Which flags every example shares. The plan says one parent parser, and names `model`, which the Game of Life, the word count and k-means have no use for | `run_flags()` with `--root`, and `model_flags()`, whose own parent is `run_flags()` | rule 14: no flag an example ignores; argparse documentation, `parents` |
| What the run of an example prints and returns | the record's place on standard output, the outcome on standard error, exit codes 0, 1 and 2 | what `substrate run` does (`cli/run.py`, `cli/utils.py`); sdd-kit-3 `TECHNIQUES.md`, CLI class: "Stdout for data, stderr for narration", "Exit codes as the contract" |
| Where a record goes without `--root` | `runs/<uuid>` | the default of `substrate run` |
| Which adapter a name goes to | Ollama's | every example with a real model uses it; `CommandLineResponder` needs a whole command, which no name gives |
| Who makes the template environment | the edge, which hands it to the class | rule 18; the form, "A `topology.py` is handed what it needs" |
| Whitespace and escaping of templates | `trim_blocks`, `lstrip_blocks`, `select_autoescape()` | Jinja2 documentation, "Whitespace Control" and "Autoescaping"; ruff `S701` |
| The lowest Jinja2 | `jinja2>=3.1` | the line its current documentation describes |
| What a `ci_configuration.py` offers the scripts | `RECORDS` and `RUNS`, a run being a function of its record's place | rule 11: the script knows neither the class nor how many times it runs; the form gives the file the place of the record |
| How an inner record is named to the scripts | it is not; the folder is compared whole | rule 16: what is in the folder is read there, not listed beside it |
| How old and new examples of one name are kept apart | `examples.debate` beside `debate` | the name of the package, as `python -m` takes it |
| How a card writes one example's record | both scripts take names | direction 25: a change is checked by what it touches |
| How the contracts hold examples that are not written yet | an independence contract over `examples.*` | no other group edits `pyproject.toml`; import-linter documentation, wildcards |

Every module's place is fixed by the form. No card puts one elsewhere.

**What stands in two groups on purpose.** The exit codes of a status and the default folder `runs/<uuid>` are written in card 006, for the examples, and in cards 043 and 045, for `substrate run`. An example imports no `substrate.cli`: the form says so, and the contract "examples do not import CLI" checks it. The command line imports no example. So neither can take them from the other, and the examples follow the command's values.

`_records`, the sorted names of the records in a folder, is one line in the tests of cards 015 and 325, and stays in both. Cards 015 and 046 each write a small Topology that pauses; the notes of card 015 say why `tests/support/pause_resume.py` does not serve.

## Cross-package

For the closing group:

- `process/WORKING_AGREEMENT.md:88` gives `substrate/producer/failure.py` as the home of `on_failure`; it is `substrate/producer/error_to_event.py` after card 001. Lines 176 and 177 describe what the record scripts read. The shared modules `examples/command_line.py`, `examples/prompts.py` and `examples/responders.py` need rows, and Jinja2 is a new dependency to record (kit, "What you should never do").
- The test that takes the place of `tests/examples/test_golden_master.py` can read every new example through `example_sources` or through each `RUNS`, and call each run with `budget_us=NO_BUDGET_US` of `substrate.testing_support.time_budget`. `run_as_recorded` there takes a factory of a Topology and not a run; it restores the recorded budget in the first frame only, which is enough for a run that pauses, because a resumed run writes no second `RunStarted` unless the first one finalised.
- `gen_topology_records.py` loses `substrate.examples.ci_configurations` and, with it, `_topology_source`'s use for the old examples; `code_review` and `swebench_repair` keep it.
- `examples/__init__.py` lists the three shared modules after card 010. The closing group adds the examples.
- In `pyproject.toml`, the contracts name `substrate.examples` in lines 293, 335, 349, 356 and 369 of the file at `9e291616`. Card 012 leaves them, because part of that package stays until pass 5.

For pass 5, which the plan gives `tests/` and `research/`: the copies of the check that card 016 writes once.

- `research/tests/assay/test_assay_realmodel.py:33`, `_require`. Its skip texts say "real-model assay".
- `tests/models/ollama/test_ollama_context_truncation_real_model.py:20`, `_require_model`. Its skip texts say "num_ctx test". Line 17 also writes out the address of `/api/chat`.
- `tests/topologies/coding_flow/test_coding_flow.py:148`, `_ensemble`. It picks the first models present from a list and skips only when none is, so `require_models` does not take its place as it stands; the address and the listing are the part they share.
- `tests/examples/test_real_model_demos.py:33`, `_require`, the fourth, goes in this pass: the closing group removes the file.

For the build order: card 005 is committed in substrate-ui, on its branch `pass4`. Cards 004 and 005 need the network, card 004 for two new packages and card 012 for the build of the source distribution if `hatchling` is not in uv's cache.

Files outside the group that a card changes: none but the line of `FORM-substrate.md`.

## Probes

Each on files typed for it in the scratchpad, outside any copy of the tree (K3).

- ruff 0.15.17, `S701`: fires on `Environment(loader=...)`, and not with `autoescape=select_autoescape()`.
- Jinja2 3.1.6: what `trim_blocks`, `lstrip_blocks`, `{% include %}`, `+%}`, `select_autoescape()` and `StrictUndefined` do to a `.j2` text.
- import-linter 2.11: the independence contract of card 012 over a package of five small modules. It reported the two imports that are not allowed and passed the others.
- A Topology of one Producer under a policy that always continues: `RunStatus.FAILED`.
- ruff's format and lint, the latter under the project's settings, and mypy on `command_line.py`, `prompts.py` and `responders.py`: the new text of cards 006–011, 014 and 015 as typed. The tests in those cards were not run; the build is their test.
- httpx 0.28.1, for card 016: a refused connection raises `ConnectError`, which, like a timeout, is an `HTTPError`; a reply of `{"data": null}` reads as `None`. ruff's format and lint pass the card's text as typed; its two assertions that run the function were not run.
- The corrected text of cards 006 and 007 was run in the scratchpad: 13 cases passed, and ruff and mypy pass it.
- What a run does today with a lone surrogate, as a key and as a value: it ends `failed`, `kernel_error`, in both. Then the text of card 017 with an import hook in the place of `substrate.encoding`: 540 tests passed, the two new cases among them, which fail on today's module. ruff and mypy pass it. Card 018's class answered and kept the request.
- `scripts/diff_regenerated_records.py` as it stands at `9e291616`: 12 of 12 records match, in 0.6 seconds.

The old blocks of the fifteen cards were searched for in the files, each as the earlier cards leave it. Every one stands there once, but for the two lines of card 001 that the card says are two.

## Files read

Every file a card changes was read in full, but for the two locks. Of `uv.lock` and `../substrate-ui/uv.lock` the entry of `substrate-kernel` was read, because `uv lock` writes them and no card quotes them.
