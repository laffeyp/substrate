# Form of substrate

*Where every module of substrate goes, under the rules of `standards/python-form.md`, as the code stands after pass 4. `tests/test_structure.py` reads the tree below. The supervisor of each pass brings this file up to that pass's target before its cards are written (checklist F4). How pass 1 reached this layout, name by name, is its record: `pass-1/FORM-pass-1.md`.*

## The package

- Import name `substrate`, at `src/substrate/`: one subpackage for each area (rule 4).
- The areas are the parts and what arranges them: `producer/`, `event/`, `bus/`, `view/`, `predicate/`, `trigger/`, `route/`, `termination/`, `record/` (the run record) and `topology/` (with the run).
- `runtime/` holds only deprecated forms and old paths. Pass 6 removes it.
- Three modules the whole library shares, at the top: `exceptions.py`, `encoding.py`, `utils.py`.
- A part's central module is named for what it holds: `bus/bus.py`, `view/view.py`. The `definition.py` beside it, where there is one, is the old path, and goes in pass 6.
- Not the library, and leaving in pass 5: `cli/`, `conformance/`, `evaluation/`, `installation/`, `models/`, `testing_support/`, `tools/`, `topologies/`, `__main__.py`, and what is left of `examples/`. Where each goes is under "What pass 5 changes".

## The target tree

Every folder and module of the library, by name. The structure test reads this block. The packages that leave in pass 5 are listed as folders, with only the modules the structure test asks for.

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
  cli/
    utils.py
  conformance/
  evaluation/
  examples/
  installation/
  models/
    exceptions.py
    command_line/exceptions.py
    ollama/exceptions.py
  testing_support/
  tools/
    exceptions.py
    utils.py
  topologies/
    best_of_n/topology.py
    code_review/topology.py
    coding_flow/topology.py
```

The tree above changes only in the commit that changes the code.

## What pass 5 changes

Each line of the trees is changed by the card that makes the change. After the pass `src/substrate/` holds the core pieces and nothing else: from `cli/` to `topologies/` every folder of the tree above is gone, and `__main__.py` with them.

### The packages that leave

The repository becomes a uv workspace (uv documentation, "Using workspaces"): its root is still the distribution `substrate-kernel`, and each other package is a member in `packages/`, with its own `pyproject.toml`, `src/` and `tests/`. Their import names share a prefix, `substrate_`, and not the namespace `substrate`, which has an `__init__.py` and so cannot be shared (Python Packaging User Guide, "Packaging namespace packages").

```
packages/
  language-models/
    src/substrate_language_models/      from models/
  tools/
    src/substrate_tools/                from tools/, with runner.py from topologies/tool_loop/tool_runner.py
  testing/
    src/substrate_testing/              from testing_support/, with conformance/ as a subpackage
  command-line/
    src/substrate_command_line/         from cli/ and __main__.py, with home.py from installation/
```

| Leaves | To | Note |
| --- | --- | --- |
| `models/` | `substrate_language_models` | the name says what it holds (comment 20); `tokenizers` goes with it from the dependencies of the core |
| `tools/` | `substrate_tools` | `runner.py` runs a tool and returns a plain result; it imports no topology |
| `testing_support/`, `conformance/` | `substrate_testing` | `testing_support/calculator.py` only re-exports the calculator of the tools, and goes |
| `cli/`, `__main__.py`, `installation/` | `substrate_command_line` | the console script `substrate` is its entry point; `click` and `rich` go with it; `substrate_home` leaves the face of `substrate` |
| `evaluation/assay_format.py` | `research/assay/` | with the research code that uses it |
| `topologies/`, `examples/` | `example_topologies/` | below |

What each may import, from the top; none imports one above it, and the core imports none of them:

1. `substrate_command_line`, `example_topologies`, `research`
2. `substrate_testing`
3. `substrate_tools`
4. `substrate_language_models`
5. `substrate`

### The example topologies

`examples/` becomes `example_topologies/`, and the four of `src/substrate/topologies/` come into it. The tree under "The examples" keeps its shape. These folders change:

| Folder | Holds | From |
| --- | --- | --- |
| `best_of_n/` | the loop, its events and the two ways to verify | `topologies/best_of_n/`, `examples/best_of_n_verified/` |
| `code_review/` | the reviewers and the judge, and the changes of a repository as their subject | `topologies/code_review/`, `examples/fanout_review/` |
| `coding_flow/` | the flow, its `gate.py` and its `task.py` | `topologies/coding_flow/` |
| `tool_loop/` | the loop, its `events.py` and its `model_step.py`, and the calculator as its tools | `topologies/tool_loop/`, `examples/tool_loop/` |

That is 19 example topologies, each a named class with a command. `code_evolution/` imports the gate and the task of `coding_flow/`, as it does today; it and the four that configure `conversation/` are the only ones that import another.

`ToolProgress`, `ToolCallOrigin`, the field `origin` and `emit_tool_progress` leave the tool loop for substrate-ui's session, which alone uses them.

## The examples

The top-level `examples/` folder of the repository: a package that is not installed, run as `python -m examples.<name>` from the repository's root. One folder for each example, and the modules several of them call beside them. The structure test reads this block; `records/` and `templates/` are listed without their files.

```
examples/
  README.md
  __init__.py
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
- An example imports `substrate` and the modules above. It imports no other example, but for `conversation/`, and no `substrate.cli`.
- Files, programs and the choice of a model stay at the edge (rule 18): in `command_line.py`, `ci_configuration.py`, `responders.py`, `prompts.py`, `conversation/responders.py` and `conversation/score.py`. A `topology.py` is handed what it needs. One Producer runs a program, because that is its work: the evaluator of `code_evolution/`, which runs the gate.
- Jinja2 is in the optional extra `examples`, as the plan says, and in `dev`, which every check installs.
- `examples/` is checked as the library is: ruff, mypy, the import contracts, the structure test and the commit hook all read it, and the source distribution holds it.
- The tests are `tests/examples/<name>/test_<what>.py`.

## Package faces (rule 5)

- Every `__init__.py` imports its package's public names and lists them in `__all__`. It names what code outside the package imports, the types those names take or return, and the package's own errors. What only the package or its tests use is left out (rule 11).
- `examples/`, in the package and at the top level, and `testing_support/` are collections of independent modules: `__all__` lists the modules, and none is imported.
- A face leaves out a name that one of its own modules bears: `replay` in `record/`, `model_step` and `tool_runner` in `topologies/tool_loop/`.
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

The `layers` contract in `pyproject.toml` is the statement of them, and `lint-imports` checks it. From the top: the command line; the conformance suite; the record's projections and replay; the helpers built on the parts (`embedded`, `topology_producer`, `error_to_event`, `join`, `recipes`, `standard`) with `installation.home` and `evaluation.assay_format`; the parts, the record and the run; and the three shared modules. The `forbidden` contracts beside it keep adapters, topologies, examples and tests out of the library, and files, networks and clocks out of the parts that only declare.

## Paths substrate-ui imports

Each keeps working until pass 5 moves substrate-ui to the new one; pass 6 removes it. The list is the output of this command, run in substrate-ui:

```
git grep -hoP '^\s*(from|import) \Ksubstrate\b[\w.]*' -- '*.py' ':(exclude)_deprecated' ':(exclude)runs' ':(exclude)process' | sort | uniq -c
```

Three places reach `substrate.examples` by a string instead: `launch/catalog.py`, `command_line/bundle.py` and `topologies/session/prompt_assembly/guidance_bundles/bundles.py`.

## Tests (rule 10)

`tests/<area>/` mirrors the package, `tests/support/` holds helpers that several folders share, `tests/scripts/` tests the repository's `scripts/`, and `fixtures/` and `golden/` hold data. `pyproject.toml` sets aside, for `tests/`, the codes that pass 5 turns on there.

## Tooling, as installed

- The codes of the standard are in `pyproject.toml` and run in the commit hook and CI. `[tool.ruff.lint.per-file-ignores]` names each folder where a code is still off. The pass that mends a folder takes its ignore out: `cli/` in pass 4, every other in pass 5, with what is left of `examples/`.
- `tests/test_structure.py` runs in the commit hook. Until pass 5 it does not ask the packages that leave for an error base, nor for a top level that holds only the library.
- `src/substrate/py.typed` is empty by PEP 561, and is the one file allowed to be.
- `PLC0415` has one lasting ignore, `models/ollama/connection.py`: `httpx` is an optional extra.
