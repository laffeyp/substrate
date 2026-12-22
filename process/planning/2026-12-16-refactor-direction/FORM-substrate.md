# Form of substrate

*Where every module of substrate goes, under the rules of `standards/python-form.md`, as the code stands at the start of pass 6 (substrate `36196eba`). `tests/test_structure.py` reads the tree below. The supervisor of each pass brings this file up to that pass's target before its cards are written (checklist F4). How pass 1 reached this layout, name by name, is its record: `pass-1/FORM-pass-1.md`.*

## The package

- Import name `substrate`, at `src/substrate/`: one subpackage for each area (rule 4).
- The areas are the parts and what arranges them: `producer/`, `event/`, `bus/`, `view/`, `predicate/`, `trigger/`, `route/`, `termination/`, `record/` (the run record) and `topology/` (with the run).
- `runtime/` holds only deprecated forms and old paths. Pass 6 removes it.
- Three modules the whole library shares, at the top: `exceptions.py`, `encoding.py`, `utils.py`.
- A part's central module is named for what it holds: `bus/bus.py`, `view/view.py`. The `definition.py` beside it, where there is one, is the old path, and goes in pass 6.
- Not the library: the five packages beside it in `src/`, whose trees are under "The packages that leave", and `example_topologies/` at the root of the repository.

## The target tree

Every folder and module of the library, by name. The structure test reads this block.

```
src/substrate/
  __init__.py
  __main__.py
  py.typed
  encoding.py
  exceptions.py
  utils.py
  producer/
    __init__.py
    definition.py
    embedded.py
    error_to_event.py
    exceptions.py
    failure.py
    input_producer.py
    producer.py
    start.py
    supervisor.py
    topology_producer.py
  event/
    __init__.py
    event.py
    kinds.py
    lifecycle.py
  bus/
    __init__.py
    bus.py
    dispatch.py
    exceptions.py
    open_bus.py
    phase.py
    resolution.py
  view/
    __init__.py
    definition.py
    standard.py
    view.py
  predicate/
    __init__.py
    definition.py
    predicate.py
  trigger/
    __init__.py
    context.py
    definition.py
    firing.py
    trigger.py
  route/
    __init__.py
    route.py
  termination/
    __init__.py
    policy.py
    recipes.py
    terminator.py
  topology/
    __init__.py
    at_rest.py
    builder.py
    definition.py
    join.py
    run_result.py
    run_start.py
    runtime.py
    topology.py
  record/
    __init__.py
    blobstore.py
    exceptions.py
    framing.py
    inputs.py
    live.py
    locking.py
    read_model.py
    record_reader.py
    record_writer.py
    replay.py
    sidecar.py
    utils.py
    projections/
      __init__.py
      divergence.py
      graph.py
      narration.py
      provenance.py
      summary.py
  runtime/
    __init__.py
    exceptions.py
    execution.py
    external_event.py
    lifecycle_events.py
    run_result.py
```

The tree above changes only in the commit that changes the code.

## What pass 6 changes

Each line of the tree is changed by the card that makes the change. Pass 6 removes the forms pass 3 marked deprecated. After the pass, `src/substrate/` holds the parts, `encoding.py`, `exceptions.py`, `utils.py`, `__init__.py`, `py.typed` and `__main__.py`, and nothing else (direction 26; rule 5; PEP 561). No module is added. `topology/runtime.py`, `topology/at_rest.py` and `producer/topology_producer.py` stay: they are the new forms.

### Modules that leave the tree

```
producer/definition.py
producer/embedded.py
producer/failure.py
view/definition.py
predicate/definition.py
trigger/definition.py
topology/builder.py
topology/definition.py
runtime/__init__.py
runtime/exceptions.py
runtime/execution.py
runtime/external_event.py
runtime/lifecycle_events.py
runtime/run_result.py
```

### Names that leave modules that stay

From the plan's pass-6 list, and from the code at `36196eba`:

- `Fragment`, `Topology.as_fragment`
- `Topology.external`
- `Topology.baseline`, and `RunStarted.baseline`; the committed records are regenerated for it, and a record that still holds the field reads
- `ExternalEvent`, `append_at_rest`, `Runtime.inject_event`, `Runtime.resume(..., resume_event=)`
- `Embedded`, `EmbeddedInput`, `embedded_substrate`
- `TopologyBuilder`
- the nine names without `Error`: `ProducerNotFound`, `SequenceOutOfRange`, `UnsupportedFrameVersion`, `EmbeddedRunFailed`, `InnerRootRequired`, `ToolCancelled`, `IntrospectionUnavailable`, `ContextLengthUnknown`, `ProviderRateLimited`
- every remaining import of the modules above

`type Predicate = Callable[[Ctx], bool]` is already gone from `src/` (pass 3, card 074). The specs still describe it.

`Runtime.run` as the way to run a topology is already `Topology.run`. A caller that constructs a Runtime to reach a live first run still calls `Runtime.run` on that instance (`docs/api.md`; `dispatcher.py`, `run_table.py`, `one_shot_runs.py`). Parallel Change contracts a method only after every usage has a new form (Sato, [Parallel Change](https://martinfowler.com/bliki/ParallelChange.html)). That method stays.

### Specs

The current drafts, not `history/`:

- technical draft6 §16, §6.5, §3.4, §20; `Topology.run` is the way to run a topology, and `Runtime.run` is the start of a Runtime constructed to reach a live run
- product draft8 F-API-1, F-COMP-1 to F-COMP-3, F-PRED-1
- design draft2 §6.5
- kernel v17 decision 5
- the vocabulary's Body / `ContextBody` in those drafts
- `docs/api.md`

## What pass 5 changes

Each line of the trees is changed by the card that makes the change. After the pass the packages below have left `src/substrate/`. The tree above is that core: `runtime/` and the old `definition.py` paths still in it, until pass 6.

### The packages that leave

They leave the import package `substrate` and stay in the distribution `substrate-kernel`, side by side in `src/`. One distribution may install several import packages (Python Packaging User Guide, "Distribution package vs. import package"). So `pip install substrate-kernel` gives what it gives today: the command `substrate`, `python -m substrate`, and the extras. The app still bundles one wheel.

```
src/
  substrate/                    the core
  substrate_language_models/    from substrate/models/, with its folders and modules unchanged
  substrate_tools/              from substrate/tools/, with runner.py from topologies/tool_loop/tool_runner.py
  substrate_testing/            from substrate/testing_support/, with conformance/ as a subpackage
  substrate_command_line/       from substrate/cli/, with its modules unchanged
  substrate_assays/             assay_format.py, from substrate/evaluation/
```

| Leaves | To | Note |
| --- | --- | --- |
| `models/` | `substrate_language_models` | the name says what it holds (comment 20) |
| `tools/` | `substrate_tools` | `runner.py` holds class `ToolRunner(tools)`, one for each run, as `tool_runner` makes one state for each today. Its `run(tool, arguments, call_id)` yields a `ToolOutput(chunk, offset, eof)` for each piece a running tool reports, and last one `ToolOutcome(output, ok, error)`. `runner.py` imports `substrate.topology.run_result`; `tool.py` imports `substrate.topology.runtime` |
| `testing_support/`, `conformance/` | `substrate_testing` | its face lists its modules and imports none, so nothing loads pytest; `calculator.py` only re-exports the calculator of the tools, and goes |
| `cli/` | `substrate_command_line` | the console script `substrate` is its entry point |
| `evaluation/assay_format.py` | `substrate_assays` | the app's assay page and `research/` both read it, so it stays installed |
| `installation/home.py` | `substrate/utils.py` | `substrate_home` has users in the app, the tools, the command line and `research/`; it stays a public name of `substrate` |
| `__main__.py` | stays | `python -m substrate` is a documented command; the file calls the command line and holds nothing else, and is the one line of the core that imports a package above it |
| `topologies/`, `examples/` | `example_topologies/` | below |

Their modules. The structure test compares each package with its tree from the card that makes it on; `tokenizers/`, `harness_streams/` and other folders of data are not listed:

```
substrate_assays/
  __init__.py
  py.typed
  assay_format.py
substrate_command_line/
  __init__.py
  py.typed
  conformance.py
  inspect.py
  install.py
  interpreter.py
  narrate.py
  replay.py
  resume.py
  run.py
  stats.py
  tail.py
  utils.py
  validate.py
substrate_language_models/
  __init__.py
  py.typed
  deterministic_responder.py
  ensemble_responder.py
  exceptions.py
  model_call.py
  model_capabilities.py
  rate_limit.py
  token_count.py
  command_line/
    __init__.py
    exceptions.py
    responder.py
    stream_parsers.py
  ollama/
    __init__.py
    connection.py
    exceptions.py
    introspection.py
    responder.py
substrate_testing/
  __init__.py
  py.typed
  assertions.py
  background_task_start.py
  claude_harness_lines.py
  claude_token_texts.py
  exception_repr_sites.py
  harness_stream_replay.py
  responders.py
  runtime_faults.py
  time_budget.py
  tool_argument_tables.py
  tool_arguments.py
  conformance/
    __init__.py
    performance.py
    record_checks.py
    report.py
    result.py
    run_checks.py
substrate_tools/
  __init__.py
  py.typed
  background_tasks.py
  calculator.py
  exceptions.py
  file_tools.py
  image_tools.py
  record_tools.py
  runner.py
  shell_tool.py
  suite.py
  tool.py
  tool_arguments.py
  utils.py
  web_tools.py
```

What each may import, from the top; none imports one above it, and the core imports none of them, but for `__main__.py`:

1. `substrate_command_line`, `example_topologies`, `research`
2. `substrate_testing`
3. `substrate_tools`
4. `substrate_language_models`, `substrate_assays`
5. `substrate`

In the first row, `research` may import the other two.

A card that moves a package changes, in the same commit, every setting that names it: `packages` and the sdist list in `pyproject.toml`, `mypy`'s `files`, `root_packages` and the contracts, the ruff ignores, `check_package_names.py`, `check_string_loads.sh`, the commit hook and CI. The old module path stays as a re-export until the last importer has moved, and goes before the pass closes. Its tests move from `tests/<area>/` to `tests/<new package>/`; `tests/support/` stays shared.

### The core

Three things change in it. Two are for events from outside a run, and one is for the body of a Producer:

- **`append_input(record_root, initial) -> int`**, in `topology/at_rest.py`, is the new form of `append_at_rest`, which pass 3 replaced by no function. It takes an `Initial` of an input Producer in place of a bare event, and writes the Producer's start, its event and its end. Everything else is `append_at_rest`'s: it takes the lock, refuses with `RecordNotAtRestError` a folder with no record and a record that ends with neither a pause nor `RunFinalised`, opens the next run of a finalised record with the `RunStarted` it had, states the pause again, and returns the seq of the event. `RecordNotAtRestError` goes to `record/exceptions.py` and stays.
- **`Runtime.start_producer`** returns the instance it starts, so that a caller can find its event on the record. An input that cannot be recorded raises `RegistrationError` to the caller, as `inject_event` and `append_at_rest` do, and so it does from `append_input`.
- **The supervisor closes a Producer's body** when it stops reading it, before it records the Producer's end. A body cancelled while its event waits for admission ran its `finally` when the garbage collector came to it. The tools of the session yield their output through the Producer now, and must stop with its cancel, as they do today.

The module `topology/at_rest.py` stands with the others of `topology/` in the contracts, and `runtime/external_event.py` does not import it. `append_at_rest` is deprecated beside them, and goes in pass 6 with the other old forms.

### The example topologies

`examples/` becomes `example_topologies/`, and the four of `src/substrate/topologies/` come into it. The wheel installs it. The tree under "The examples" keeps its shape and its names, and these folders are added or change:

| Folder | Holds | From |
| --- | --- | --- |
| `best_of_n/` | the engine of `best_of_n_verified/` and `coding_flow/`: class `BestOfN`, with every parameter of `best_of_n_topology`, and its `events.py` | `topologies/best_of_n/` |
| `code_review/` | the reviewers and the judge over any text: class `CodeReview`, with every parameter of `code_review_topology`; the engine of `fanout_review/`, and run by itself on a file | `topologies/code_review/` |
| `coding_flow/` | class `CodingFlow`, its `gate.py` and its `task.py` | `topologies/coding_flow/` |
| `tool_loop/` | class `ToolLoop`, which takes a model step and any tools; its `events.py`, `model_step.py` and `script.py`; its command gives it the calculator | `topologies/tool_loop/`, `examples/tool_loop/` |

Their modules:

```
example_topologies/
  best_of_n/
    __init__.py
    events.py                 from contracts.py
    topology.py
  code_review/
    __init__.py
    __main__.py
    ci_configuration.py
    command_line.py
    topology.py
    records/
  coding_flow/
    __init__.py
    __main__.py
    ci_configuration.py       with ci_responders and walkthrough_responders
    command_line.py
    gate.py
    task.py
    topology.py
    records/
  tool_loop/
    __init__.py
    __main__.py
    ci_configuration.py
    command_line.py
    events.py
    model_step.py
    script.py
    topology.py
    records/
```

`best_of_n/` is an engine, as `conversation/` is: it is configured and not run, and has no command, configuration or record of its own.

Each of the four functions becomes the named class (comment 31) and takes everything the function takes today. There is one version of each.

These import another example topology, and the import contract names them: the four that configure `conversation/`; `best_of_n_verified/` and `coding_flow/`, which configure `best_of_n/`; `fanout_review/`, which configures `code_review/`; `code_evolution/`, which uses the gate and the task of `coding_flow/`.

`ToolCallOrigin` and the field `origin` leave the tool loop for the session, which alone sets them, and the committed records of the tool loop are written again for it. The loop keeps `ToolProgress`, because it records the output of a tool as it comes; the session declares its own. In both, the `tool` Producer declares `ToolProgress` among its events and yields one for each `ToolOutput`, before its `ToolResult`, so the order on the record is the order in which they came. `emit_tool_progress` and `INJECTED_EVENT_KINDS` go: nothing is sent into the run from outside it any more.

The tests go from `tests/topologies/<name>/` and `tests/examples/` to `tests/example_topologies/<name>/`. `tests/test_structure.py` reads the new names in the commit that makes them.

## The examples

The top-level `example_topologies/` folder of the repository: a package that the wheel installs beside `substrate`, run as `python -m example_topologies.<name>` from the repository's root. One folder for each example, and the modules several of them call beside them. The structure test reads this block; `records/` and `templates/` are listed without their files.

```
example_topologies/
  README.md
  __init__.py
  py.typed
  ci_configurations.py
  command_line.py
  prompts.py
  recorded_events.py
  responders.py
  adversarial_pair/
    __init__.py
    __main__.py
    ci_configuration.py
    command_line.py
    topology.py
    records/
    templates/
  best_of_n/
    __init__.py
    events.py
    topology.py
  best_of_n_verified/
    __init__.py
    __main__.py
    ci_configuration.py
    command_line.py
    topology.py
    verification.py
    records/
    templates/
  code_evolution/
    __init__.py
    __main__.py
    ci_configuration.py
    command_line.py
    cost.py
    selection.py
    topology.py
    records/
    templates/
  code_review/
    __init__.py
    __main__.py
    ci_configuration.py
    command_line.py
    topology.py
    records/
  code_synthesis/
    __init__.py
    __main__.py
    ci_configuration.py
    command_line.py
    report.py
    topology.py
    writing.py
    records/
    templates/
  coding_flow/
    __init__.py
    __main__.py
    ci_configuration.py
    command_line.py
    gate.py
    task.py
    topology.py
    records/
  conversation/
    __init__.py
    events.py
    responders.py
    score.py
    topology.py
    instruments/
      __init__.py
      common_ground.py
      exceptions.py
      grader.py
      instrument.py
      repair.py
      scoring.py
    templates/
  debate/
    __init__.py
    __main__.py
    ci_configuration.py
    command_line.py
    topology.py
    records/
    templates/
  ensemble/
    __init__.py
    __main__.py
    ci_configuration.py
    command_line.py
    report.py
    topology.py
    records/
    templates/
  fanout_review/
    __init__.py
    __main__.py
    ci_configuration.py
    command_line.py
    topology.py
    records/
  game_of_life/
    __init__.py
    __main__.py
    ci_configuration.py
    command_line.py
    grid.py
    topology.py
    records/
  intel_asymmetry/
    __init__.py
    __main__.py
    ci_configuration.py
    command_line.py
    topology.py
    records/
    templates/
  k_means/
    __init__.py
    __main__.py
    ci_configuration.py
    command_line.py
    lloyd.py
    topology.py
    records/
  natural_conversation/
    __init__.py
    __main__.py
    ci_configuration.py
    command_line.py
    topology.py
    records/
    templates/
  pair_coding/
    __init__.py
    __main__.py
    ci_configuration.py
    command_line.py
    topology.py
    records/
    templates/
  pipeline/
    __init__.py
    __main__.py
    ci_configuration.py
    command_line.py
    report.py
    topology.py
    records/
    templates/
  prisoners_dilemma/
    __init__.py
    __main__.py
    ci_configuration.py
    command_line.py
    topology.py
    records/
    templates/
  recursive_decomposition/
    __init__.py
    __main__.py
    ci_configuration.py
    command_line.py
    topology.py
    records/
    templates/
  research_sweep/
    __init__.py
    __main__.py
    ci_configuration.py
    command_line.py
    topology.py
    records/
    templates/
  tool_loop/
    __init__.py
    __main__.py
    ci_configuration.py
    command_line.py
    events.py
    model_step.py
    script.py
    topology.py
    records/
  word_count/
    __init__.py
    __main__.py
    ci_configuration.py
    command_line.py
    topology.py
    records/
```

Every folder but `conversation/` is one example and holds:

```
<name>/
  __init__.py            imports the topology's class and its public events, and lists them
  __main__.py            calls main() of command_line.py, and nothing else
  command_line.py        the example's own flags, and main()
  topology.py            the named class, its events and its Producers' bodies
  ci_configuration.py    the example with deterministic models, and the place of its record
  templates/             the prompts, one .j2 file each; only where a model is called
  records/               one <configuration>.record for each CI configuration; the first is ci_mode.record
```

A `topology.py` that holds more than one decision is cut into modules named for what each holds (rule 11): `verification.py`, `cost.py` and `selection.py`, `writing.py`, `grid.py`, `lloyd.py`, `script.py`. A `report.py` tells in words what a run left in its record. `game_of_life/records/` has `ci_mode.record` (the blinker) and `glider.record`; `natural_conversation/records/` has `ci_mode.record` (with its instruments) and `bare.record` (without); `code_synthesis/records/` has `ci_mode.record` and `ci_mode_inner.record`, the record of the Topology it runs inside; `pair_coding/records/` has `ci_mode.record` and `given_code.record`, whose code the caller gave; `tool_loop/records/` has `ci_mode.record` and `scripted.record`, whose tool calls a script made.

`conversation/` is the engine that `debate/`, `intel_asymmetry/`, `natural_conversation/` and `prisoners_dilemma/` configure. It is not run, but for the score of a record, `score.py`. Its `events.py` holds `Turn`, `Converged` and the View of every Turn, which the instruments also read, its `responders.py` the two sides' Responders, the stand-ins or one model for both, and its `templates/` the turn templates the four share.

- `command_line.py`, at the top, holds the parent parser of the flags every example shares and the run of a Topology into a record. `responders.py` turns the name given to `--model` into a Responder. `prompts.py` makes the Jinja2 environment of one example's `templates/`; for the four conversation examples it reads `conversation/templates/` as well. `ci_configurations.py` names the runs that `substrate run --topology-module` takes. `recorded_events.py` reads the events of one type back for a report.
- An example imports `substrate` and the modules above. It imports no other example, but for `conversation/`, and no `substrate_command_line`.
- Files, programs and the choice of a model stay at the edge (rule 18): in `command_line.py`, `ci_configuration.py`, `responders.py`, `prompts.py`, `conversation/responders.py` and `conversation/score.py`. A `topology.py` is handed what it needs. One Producer runs a program, because that is its work: the evaluator of `code_evolution/`, which runs the gate.
- Jinja2 is in the optional extra `examples`, as the plan says, and in `dev`, which every check installs.
- `example_topologies/` is checked as the library is: ruff, mypy, the import contracts, the structure test and the commit hook all read it, and the source distribution holds it.
- The tests are `tests/example_topologies/<name>/test_<what>.py`.

## Package faces (rule 5)

- Every `__init__.py` imports its package's public names and lists them in `__all__`. It names what code outside the package imports, the types those names take or return, and the package's own errors. What only the package or its tests use is left out (rule 11).
- `example_topologies/` and `substrate_testing/` are collections of independent modules: `__all__` lists the modules, and none is imported.
- A face leaves out a name that one of its own modules bears: `replay` in `record/`; `example_topologies/tool_loop/` imports `ModelStep` from `model_step.py` and does not export the name `model_step`.
- `producer/__init__.py` does not name `embedded`, `topology_producer`, `error_to_event` or `input_producer`. The first three stand above the parts in the layers, and the first two would load the record for every module that needs only `Producer`. All four are reached by their module paths, and the public names among them from `substrate`.
- A module that is only run with `python -m` is a command, and no face names it.
- No `__init__.py` defines a topology.

## Errors (rule 6)

- The base is `SubstrateError`. An error that more than one area uses is in the top `exceptions.py`; one that a single area uses is in that area's `exceptions.py`.
- An error that also subclasses a builtin, such as `ValueError`, keeps it, so callers that catch the builtin still do.
- The errors of the packages that leave in pass 5 are in those packages' own `exceptions.py` and do not subclass `SubstrateError`.
- Every name ends in `Error`. Nine old names without it stand beside the new ones until pass 6.

## Homes (rules 7 and 11)

- A constant is in the module it configures. The kinds of event and the reserved prefix are in `event/kinds.py`; the lifecycle events and the types of their fields, `InvalidReason` and `RunFailureReason` among them, are in `event/lifecycle.py`; `RunStatus` and `RunPhase` are in `bus/phase.py`.
- A helper called from more than one area is in `utils.py`; from several modules of one package, in that package's `utils.py`; from one module, in that module.

## Layers

The two `layers` contracts in `pyproject.toml` are the statement of them, and `lint-imports` checks them. Building blocks, from the top: `record.projections` | `record.replay`; then `producer.embedded` | `producer.topology_producer` | `topology.join` | `termination.recipes` | `view.standard` | `producer.error_to_event`; then the parts, the record and `substrate.runtime`; then `exceptions` : `encoding` : `utils`. The packages beside the core, from the top: `example_topologies` | `substrate_command_line`; then `substrate_testing`; then `substrate_tools`; then `substrate_assays` | `substrate_language_models`; then `substrate`, with `substrate.__main__` → `substrate_command_line` ignored. The `forbidden` contracts beside them keep adapters, topologies, examples and tests out of the library, and files, networks and clocks out of the parts that only declare.

## Paths substrate-ui imports

Each keeps working until pass 5 moves substrate-ui to the new one; pass 6 removes it. The paths of the packages that leave go before pass 5 closes. The list is the output of this command, run in substrate-ui:

```
git grep -hoP '^\s*(from|import) \Ksubstrate\b[\w.]*' -- '*.py' ':(exclude)_deprecated' ':(exclude)runs' ':(exclude)process' | sort | uniq -c
```

## Tests (rule 10)

`tests/<area>/` mirrors the package, `tests/support/` holds helpers that several folders share, `tests/scripts/` tests the repository's `scripts/`, and `fixtures/` and `golden/` hold data. `pyproject.toml` sets aside, for `tests/`, `S101`, `S102`, `S108`, `S310` and `INP001`.

## Tooling, as installed

- The codes of the standard are in `pyproject.toml` and run in the commit hook and CI. `[tool.ruff.lint.per-file-ignores]` names each folder where a code is still off. The pass that mends a folder takes its ignore out: `cli/` in pass 4, every other in pass 5.
- `tests/test_structure.py` runs in the commit hook.
- `py.typed` is empty by PEP 561, in each import package the distribution installs, and is the one file allowed to be.
- `PLC0415` is ignored on `src/substrate_language_models/ollama/connection.py` (`httpx` is an optional extra) and on `research/swebench/confirmatory.py`, `harness.py`, `predictions.py` and `solver/docker_test_runner.py`.
