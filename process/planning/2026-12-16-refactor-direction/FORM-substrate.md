# Form of substrate

*Filled from `standards/python-form.md`. The rules there apply unchanged; this file holds only the facts of substrate as it must stand at the end of pass 1 of `PLAN-2026-12-16-refactor-direction-r4.md`. Facts are taken from branch `pass1-run2`, the source before any refactor card. Each placement names the rule text or the code fact that decides it. What neither decides is listed in the last section, with the facts. Every agent on substrate reads this file before writing a plan, a card or code.*

"Callers" below means the modules under `src/substrate` that import or name the piece (`git grep -lw <name> -- src/substrate`), not counting `_support/` itself and not counting `__init__.py`, which only re-exports. Tests, `research/`, `scripts/` and `../substrate-ui` are named where they are the only users.

## The package

- Import name: `substrate`, at `src/substrate/`.
- Size: large, one subpackage per area (rule 4).
- The areas, one subpackage each (rule 4):
  - `producer/`: the Producer declaration, the embedded inner run, the `on_failure` wrapper.
  - `event/`: `Event`, `ProducerRef`, `BlobRef`, `Subscription`, the envelope functions, and the lifecycle kind strings.
  - `bus/`: `Bus`, the append cycle.
  - `view/`: the `View` declaration and the standard Views.
  - `predicate/`: `Predicate` and `completed`.
  - `trigger/`: Trigger declarations, firing policies, `Ctx`.
  - `route/`: `Slot` and `Route`.
  - `termination/`: `TerminationPolicy` and its recipes.
  - `topology/`: `Topology`, `Fragment`, `Initial`, `TopologyBuilder`, `Join`, the registration set.
  - `record/`: the run record: writer, reader, framing, canonical encoding, blobs, locking, live follower, sidecars, read model, replay, projections.
  - `runtime/`: stays a package in pass 1; pass 3 dissolves it (plan, pass 1 "When").
- The modules the whole library shares, at the top (rule 4):
  - `exceptions.py`: `SubstrateError` and every error used by more than one area (rule 6).
  - `utils.py`: the helpers called from more than one area: `describe_error`, `kebab`, `is_reserved` (rule 7).
- Non-library packages that stay at the top until pass 5 moves them out (plan, pass 1 "When"): `cli/`, `conformance/`, `evaluation/`, `examples/`, `installation/`, `models/`, `testing_support/`, `tools/`, `topologies/`, and `__main__.py`.
- `_support/` is gone: it is a catch-all named for a kind of code (rule 7).

## The target tree

Every folder and module, by name. The structure test reads this block. The pass-5 packages are listed as folders, with only the errors modules rule 6 adds to them.

```
src/substrate/
  __init__.py
  __main__.py
  py.typed
  exceptions.py
  utils.py
  producer/
    __init__.py
    definition.py
    embedded.py
    exceptions.py
    failure.py
  event/
    __init__.py
    event.py
    kinds.py
  bus/
    __init__.py
    bus.py
    exceptions.py
  view/
    __init__.py
    definition.py
    standard.py
  predicate/
    __init__.py
    definition.py
  trigger/
    __init__.py
    context.py
    definition.py
  route/
    __init__.py
    route.py
  termination/
    __init__.py
    policy.py
    recipes.py
  topology/
    __init__.py
    builder.py
    definition.py
    join.py
    registration.py
  record/
    __init__.py
    blobstore.py
    encoding.py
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
    payload_resolution.py
    producer_input.py
    producer_supervisor.py
    run_finalisation.py
    run_manifest.py
    run_result.py
    run_start.py
    run_terminator.py
    subscription_index.py
    trigger_firing.py
  cli/
  conformance/
  evaluation/
  examples/
    conversation/instruments/exceptions.py
  installation/
  models/
    exceptions.py
    command_line/exceptions.py
    ollama/exceptions.py
  testing_support/
  tools/
    exceptions.py
  topologies/
```

How the tree comes from today's files:

- `bus.py`, `event.py`, `route.py` become the packages `bus/`, `event/`, `route/` (rule 4; plan, pass 1 "Every part is a package"). Each package's `__init__.py` re-exports the names the old module exported, so `substrate.bus`, `substrate.event`, `substrate.route` keep working (rule 5). The module names inside are in "For the Architect".
- Every `__init__.py` in the library imports its package's public names and lists them in `__all__` (rule 5). `predicate/`, `producer/`, `topology/`, `view/`, `termination/`, `trigger/` do so today; `record/__init__.py`, `record/projections/__init__.py` and `runtime/__init__.py` hold a docstring only.
- No library module carries a leading underscore (rule 2). `cli/_common.py` is in a pass-5 package and stays.
- `record/encoding.py` is the plan's placement (pass 1, "Inside each part": "the canonical encoding is part of `record/`"); the rules give another reading, in "For the Architect".

## Errors (rule 6)

Rule 6, by its text: the library's errors live in the top `exceptions.py` under the base `SubstrateError`; an error used only within one part lives in that part's own errors module. Every `Exception` subclass under `src/substrate` is placed below; there are 30. "Used in" counts every module that raises, catches or imports the class. Where a class subclasses a builtin today, it keeps that base and gains `SubstrateError` beside it, so `except ValueError` and `except RuntimeError` callers still catch it: for example `class InnerRootRequired(SubstrateError, ValueError)`. Every class is re-exported from `substrate/__init__.py` where it is today, and from its old module path while pass 1 runs.

**Top `exceptions.py`** (used by more than one area):

| Class | Base today | Used in |
| --- | --- | --- |
| `SubstrateError` | `Exception` | base of all; `producer/embedded.py`, `record/replay.py`, `topology/registration.py` |
| `CRCMismatchError` | `SubstrateError` | `record/blobstore.py`, `record/framing.py`, `record/record_reader.py`, `record/replay.py`, `cli/__init__.py` |
| `RecordGapError` | `SubstrateError` | `record/record_reader.py`, `cli/__init__.py` |
| `SequenceOutOfRange` | `SubstrateError` | `record/projections/provenance.py`, `cli/inspect.py` |
| `ProducerNotFound` | `SubstrateError` | `record/read_model.py`, `record/projections/provenance.py`, `cli/inspect.py`, `conformance/record_checks.py` |
| `BusLockedError` | `SubstrateError` | `record/locking.py`, `cli/resume.py`, `cli/run.py`, `conformance/record_checks.py` |
| `UnsupportedPlatformError` | `SubstrateError` | `record/locking.py`, `cli/resume.py`, `cli/run.py` |
| `FsyncError` | `SubstrateError` | `record/record_writer.py`, `runtime/execution.py` |
| `InputTypeError` | `SubstrateError` | `record/inputs.py`, `runtime/producer_input.py` |
| `RegistrationError` | `SubstrateError` | defined in `topology/registration.py`; `topology/definition.py`, `runtime/execution.py`, `runtime/external_event.py`, `cli/resume.py`, `cli/run.py`, `examples/conversation/engine.py` |

**`record/exceptions.py`** (used only within `record/`):

| Class | Base today | Used in |
| --- | --- | --- |
| `FrameTooLargeError` | `SubstrateError` | `record/framing.py` |
| `TornFrameError` | `SubstrateError` | `record/framing.py`, `record/record_reader.py` |
| `SegmentDamagedError` | `CRCMismatchError` | `record/framing.py`, `record/live.py` |
| `RecordIncompleteError` | `SubstrateError` | `record/read_model.py`, `record/replay.py` |
| `UnsupportedFrameVersion` | `SubstrateError` | `record/read_model.py` |
| `ReplayError` | `SubstrateError` | `record/replay.py` |
| `NonCanonicalValueError` | `ValueError` | `_support/encoding.py` only; goes with the canonical encoding |

**`bus/exceptions.py`**: `ReentrantAppendError` (base `SubstrateError`), used in `bus.py` only.

**`producer/exceptions.py`**: `EmbeddedRunFailed` (base `SubstrateError`) and `InnerRootRequired` (base `ValueError`), both used in `producer/embedded.py` only.

**`runtime/exceptions.py`**: `RecordNotAtRestError` (base `RuntimeError`), used in `runtime/external_event.py` only; `_EventCapExceeded` (base `Exception`, `runtime/producer_supervisor.py:46`), used there only.

**Errors of the pass-5 packages**, each in the errors module of the smallest package that holds every use:

| Class | Defined in | Base today | Used in | Goes to |
| --- | --- | --- | --- | --- |
| `IntrospectionUnavailable` | `models/model_capabilities.py` | `Exception` | `models/model_capabilities.py`, `models/ollama/connection.py` | `models/exceptions.py` |
| `ContextLengthUnknown` | `models/model_capabilities.py` | `Exception` | `models/model_capabilities.py`, `models/ollama/introspection.py` | `models/exceptions.py` |
| `ProviderStatusError` | `models/model_call.py` | `RuntimeError` | `models/model_call.py`, `models/ollama/connection.py`, `models/rate_limit.py` | `models/exceptions.py` |
| `ProviderRateLimited` | `models/rate_limit.py` | `RuntimeError` | `models/rate_limit.py` | `models/exceptions.py` |
| `HarnessStreamError` | `models/command_line/stream_parsers.py` | `RuntimeError` | that module | `models/command_line/exceptions.py` |
| `_ServerError` | `models/ollama/connection.py:28` | `Exception` | that module | `models/ollama/exceptions.py` |
| `ToolCancelled` | `tools/tool.py` | `Exception` | `tools/tool.py`, `tools/file_tools.py` | `tools/exceptions.py` |
| `ScoringError` | `examples/conversation/instruments/scoring.py` | `Exception` | that module | `examples/conversation/instruments/exceptions.py` |

substrate-ui imports `IntrospectionUnavailable` from `substrate.models.model_capabilities`; that module imports it from `models/exceptions.py`, so the path keeps working.

**The `Error` suffix.** Ten classes lack it: `UnsupportedFrameVersion`, `ProducerNotFound`, `SequenceOutOfRange`, `EmbeddedRunFailed`, `InnerRootRequired`, `IntrospectionUnavailable`, `ContextLengthUnknown`, `ProviderRateLimited`, `ToolCancelled`, `_EventCapExceeded`. `_EventCapExceeded` is private (rule 2), so renaming it changes no public name; it becomes `_EventCapExceededError` in pass 1. The other nine are public, and pass 1 keeps public names (plan, pass 1). Their renaming is in "For the Architect".

## Placement of the rest of `_support/` (rule 7)

Rule 7, by its text: a constant lives in the module it configures; a helper called by one module lives in that module; a helper called from several areas lives in `utils.py`. A `NewType`, a type alias and a `StrEnum` are module-level constants and are placed by the constant clause. Constants with no caller in `src`, `tests`, `research`, `scripts` or `../substrate-ui` are deleted.

`_support/errors.py`: the classes are placed above. `describe_error` (callers `bus.py`, `topology/definition.py`, `runtime/execution.py`, `runtime/producer_supervisor.py`, `runtime/run_finalisation.py`, `runtime/run_start.py`, `runtime/trigger_firing.py`, `topologies/coding_flow/__init__.py`, `topologies/tool_loop/tool_runner.py`; re-exported from `__init__.py`) goes to `utils.py`: a helper called from several areas.

`_support/names.py`:

| Piece | Callers | Goes to | Ground |
| --- | --- | --- | --- |
| `kebab` | `producer/definition.py`, `route.py`, `trigger/definition.py`, `view/standard.py`, `examples/spec_references/pipeline.py` | `utils.py` | helper, several areas |
| `always` | `trigger/definition.py` (default of `Trigger.when`, line 117); `topology/definition.py:33` binds it as `_always_pred` and nothing reads that name | `trigger/definition.py`; the unused import in `topology/definition.py` is dropped | helper, one caller |
| `_wire_kind` | `topology/definition.py` | `topology/definition.py` | helper, one caller |
| `TriggerId` | `trigger/definition.py` | `trigger/definition.py` | constant, one module |
| `RouteId` | `route.py` | `route/route.py` | constant, one module |
| `InstanceId`, `ContentHash`, `CanonicalValue` | `runtime/lifecycle_events.py` | `runtime/lifecycle_events.py` | constant, one module |
| `ProducerKind` | `producer/definition.py`, `runtime/lifecycle_events.py` | `producer/definition.py` | names the kind a Producer declaration carries |
| `ViewName` | `view/definition.py`, `view/standard.py`, `conformance/performance.py`, `examples/` (5 modules), `topologies/` (3 modules); re-exported from `__init__.py` | `view/definition.py` | names the View a declaration carries |

`_support/limits.py`:

| Constant | Callers | Goes to |
| --- | --- | --- |
| `SEGMENT_MAX_BYTES` | `record/record_writer.py` | `record/record_writer.py` |
| `FRAME_MAX_BYTES` | `record/framing.py` | `record/framing.py` |
| `POLL_INTERVAL_MS` | `record/live.py` | `record/live.py` |
| `BUDGET_US`, `HYSTERESIS_K` | `runtime/execution.py` (defaults of `Runtime.__init__`, lines 64–65); `BUDGET_US` also `testing_support/time_budget.py` | `runtime/execution.py` |
| `JSON_SAFE_INT_MAX`, `JSON_SAFE_INT_MIN` | `_support/encoding.py` | `record/encoding.py` |
| `BLOB_THRESHOLD_BYTES` | `runtime/external_event.py`, `runtime/payload_resolution.py`, `runtime/producer_input.py`; re-exported from `__init__.py`; `record/blobstore.py` names it in its docstring as the size over which a payload is stored there | `record/blobstore.py` |
| `INITIAL_TRIGGER_ID` | written into `TriggerFired` by `runtime/run_start.py` (lines 67–77); read by `record/read_model.py`, `record/projections/narration.py`; test `tests/record/test_topology_manifest.py` | `runtime/run_start.py`, the one module that sets the value |
| `ADMISSION_BOUND`, `FSYNC_INTERVAL_MS`, `SIDECAR_FLUSH_MS`, `WRITER_STATS_INTERVAL_MS` | none in `src`, `tests`, `research`, `scripts`, or substrate-ui's Python | deleted |

`_support/kinds.py`:

| Piece | Callers | Goes to |
| --- | --- | --- |
| The twelve kind strings (`RUN_STARTED` … `RUN_FINALISED`), `VOCAB_VERSION`, `LIFECYCLE_SCHEMA_VERSION`, `LIFECYCLE_KINDS` | `bus.py`, `predicate/definition.py`, `producer/embedded.py`, `topology/definition.py`, `view/standard.py`, six `record/` modules (`live.py`, `read_model.py`, `replay.py`, `projections/graph.py`, `projections/narration.py`, `projections/summary.py`), eleven `runtime/` modules (`execution.py`, `external_event.py`, `lifecycle_events.py`, `payload_resolution.py`, `producer_supervisor.py`, `run_finalisation.py`, `run_manifest.py`, `run_result.py`, `run_start.py`, `run_terminator.py`, `trigger_firing.py`), `cli/_common.py`, `cli/tail.py`, three `conformance/` modules, two `examples/spec_references/` modules; re-exported from `__init__.py` | `event/kinds.py`, beside Event |
| `is_reserved` | `runtime/external_event.py`, `runtime/payload_resolution.py`, `topology/definition.py` | `utils.py` (helper, several areas) |
| `RESERVED_PREFIX` | `is_reserved`; test `tests/kernel/test_vocabulary_parity.py` | `utils.py`, beside `is_reserved`, which it configures |
| `InvalidReason` | `runtime/lifecycle_events.py`, `runtime/payload_resolution.py`, `conformance/run_checks.py`; type of `SafeCanonical.reason` | `record/encoding.py`, beside `SafeCanonical` |
| `RunStatus` | `runtime/run_result.py` (`RunResult.status`, line 23), `runtime/execution.py` (`_status`, computing it), `record/projections/graph.py`, `producer/embedded.py`, `conformance/run_checks.py`; re-exported from `__init__.py` | `runtime/run_result.py` |
| `RunPhase` | `runtime/execution.py` (`Runtime._phase`, line 82), `runtime/run_terminator.py`, `bus.py` | `runtime/execution.py` |
| `RunFailureReason` | `runtime/lifecycle_events.py` (`RunFinalised.reason`, line 210), `runtime/run_finalisation.py`, `bus.py`, `record/projections/graph.py` | `runtime/lifecycle_events.py` |
| `FAILURE_KINDS` | `cli/_common.py` only | `cli/_common.py` |

`_support/encoding.py`: `to_canonical_builtins`, `canonical_bytes`, `sha256_hex`, `content_hash`, `SafeCanonical`, `safe_raw`, `try_canonical` and `NonCanonicalValueError` go to `record/encoding.py` (plan, pass 1). Their callers and the rules' other reading are in "For the Architect".

`_support/contracts.py`: four classes and one alias. Per-name callers:

| Piece | Callers in `src/substrate` | Other users |
| --- | --- | --- |
| `ProducerShape` | `topology/registration.py` | none |
| `ProducerFactory` (`= Callable[[], ProducerShape]`) | none | `tests/kernel/test_producer_runs_from_declaration.py` |
| `EmbeddedShape` | `topology/definition.py` | none |
| `ViewShape` | `topology/registration.py`, `runtime/run_start.py`, `record/projections/provenance.py`, `conformance/performance.py` | none |
| `TriggerContext` | `bus.py`, `runtime/trigger_firing.py`, `topology/join.py`, `topology/registration.py` | none |

`ProducerFactory` goes beside `ProducerShape`, the type it is defined from. Where the four classes go is in "For the Architect".

## Internal code

- Internal subpackages (rule 2): none.
- No library module carries a leading underscore. `_support/` is removed, not renamed.

## Layers

From the `layers` contract in `pyproject.toml` ("building blocks: preserve the mapped dependency layers"), with each moved module renamed and `_support` replaced by the two shared top modules as the bottom layer (rules 6, 9). `|` separates independent siblings; `:` separates siblings that may import each other, as today.

1. `substrate.cli`
2. `substrate.conformance | substrate.testing_support.assertions`
3. `substrate.record.projections | substrate.record.replay`
4. `substrate.producer.embedded | substrate.topology.join | substrate.termination.recipes | substrate.view.standard | substrate.producer.failure | substrate.installation.home | substrate.evaluation.assay_format`
5. `substrate.bus : substrate.event : substrate.route : substrate.trigger.context : substrate.trigger.definition : substrate.predicate.definition : substrate.producer.definition : substrate.producer.exceptions : substrate.view.definition : substrate.termination.policy : substrate.topology.builder : substrate.topology.definition : substrate.topology.registration : substrate.record.encoding : substrate.record.exceptions : substrate.record.blobstore : substrate.record.framing : substrate.record.inputs : substrate.record.live : substrate.record.locking : substrate.record.read_model : substrate.record.record_reader : substrate.record.record_writer : substrate.record.sidecar : substrate.runtime`
6. `substrate.exceptions : substrate.utils`

The `forbidden` contracts keep their meaning; in each, `substrate._support` is replaced by `substrate.exceptions` and `substrate.utils`.

## Paths consumers import that must keep working

`../substrate-ui` imports 48 module paths (`git grep` of `^\s*(from|import) substrate…` over tracked `.py`, excluding `_deprecated/`, `runs/`, `process/`; import lines in brackets). Each keeps working until pass 5 moves substrate-ui's imports; a moved module's old path stays as a re-export until then, and pass 6 removes it (plan, "Working throughout").

- `substrate` (274): the package face keeps every name it exports today.
- Library: `substrate.event` (1), `substrate.trigger` (1), `substrate.topology.definition` (1), `substrate.termination.recipes` (5), `substrate.record.record_reader` (1), `substrate.record.replay` (4), `substrate.runtime.lifecycle_events` (1). Only `substrate.event` changes form in pass 1; it becomes a package whose `__init__.py` re-exports `Subscription` and the rest (rule 5).
- `substrate.cli.interpreter` (3)
- `substrate.evaluation.assay_format` (1)
- `substrate.examples.best_of_n_verified` (6), `.fanout_review` (5), `.research_sweep` (7)
- `substrate.installation.home` (16)
- `substrate.models.command_line.responder` (7), `.command_line.stream_parsers` (6), `.deterministic_responder` (60), `.model_call` (16), `.model_capabilities` (7), `.ollama.connection` (3), `.ollama.responder` (24), `.token_count` (8)
- `substrate.testing_support` (4), `.assertions` (11), `.background_task_start` (1), `.calculator` (23), `.claude_harness_lines` (1), `.claude_token_texts` (1), `.exception_repr_sites` (1), `.harness_stream_replay` (1), `.responders` (22), `.time_budget` (2), `.tool_argument_tables` (2), `.tool_arguments` (23)
- `substrate.tools` (2), `.background_tasks` (24), `.file_tools` (1), `.record_tools` (3), `.shell_tool` (5), `.suite` (18), `.tool` (28), `.tool_arguments` (10)
- `substrate.topologies.best_of_n` (1), `.code_review` (6), `.tool_loop.events` (21), `.tool_loop.model_step` (1), `.tool_loop.tool_runner` (2), `.tool_loop.topology` (1)

substrate-ui imports nothing from `substrate._support`. The error classes it imports come from `substrate` (`RegistrationError`, `CRCMismatchError`, `RecordGapError`, `SegmentDamagedError`, `RecordNotAtRestError`) and from `substrate.models.model_capabilities` (`IntrospectionUnavailable`).

## Tests (rule 10)

Rule 10: `tests/<area>/test_<module>.py`. `tests/` holds 181 tracked files outside `fixtures/`, in `agents/` (58), `kernel/` (38), `examples/` (28), `record/` (22), `support/` (14), `command_line/` (5), `library/` (3), `golden/` (3), `scripts/` (4), `conformance/` (2), `topology/` (1) and 3 at the top. Target:

```
tests/
  conftest.py
  test_public_api.py                package face
  test_exceptions.py                from kernel/test_error_hierarchy.py
  test_structure.py                 new: the structure test
  test_installed_public_examples.py
  test_guides_import.py             from library/
  producer/      kernel/test_on_failure.py, test_producer_runs_from_declaration.py; library/test_composition.py
  event/         kernel/test_event_types.py, test_vocabulary_parity.py
  route/         kernel/test_routes.py
  topology/      topology/test_builder_equivalence.py; kernel/test_declaration_state_shared.py, test_to_registration.py, test_typed_topology.py, typed_topology_negatives.py; library/test_joins.py
  record/        record/* except the two below; kernel/test_attach.py, test_input_check.py, test_locking.py, test_record_runs.py
    projections/ record/test_graph.py, test_narrate.py
  runtime/       kernel/test_append_at_rest.py, test_budget.py, test_budget_wall_seconds.py, test_cancel_before_start.py, test_cancel_others.py, test_cancel_producer.py, test_errors_name_the_value.py, test_external_event.py, test_failure_frames.py, test_hold_resumed_run_start.py, test_inject_event.py, test_input_isolation.py, test_lifecycle_structs.py, test_liveness.py, test_producer_timeout_error.py, test_resume.py, test_robustness_failures.py, test_robustness_ingestion.py, test_robustness_storage_and_cooldown.py, robustness_topologies.py, test_run_finalised_is_terminal.py, test_runtime.py, test_runtime_liveness.py, test_subscription_index.py
  cli/           command_line/*
  conformance/   conformance/*
  examples/      examples/*, unchanged
  models/        agents/models/* not named below; agents/test_token_count.py
    command_line/  agents/models/test_command_line_*.py, test_stream_parsers*.py
    ollama/        agents/models/test_ollama_*.py
  tools/         agents/tools/*
  topologies/
    tool_loop/   agents/tool_loop/*
    best_of_n/   agents/patterns/test_best_of_n*.py
    code_review/ agents/patterns/test_code_review*.py
    coding_flow/ agents/patterns/test_coding_*.py
  scripts/       scripts/*, unchanged (tests the repository's scripts/)
  support/  fixtures/  golden/   unchanged
```

`bus/`, `view/`, `predicate/`, `trigger/`, `termination/` have no test file that targets them alone today; each test folder is created with its first test, so no folder is empty. The pass-5 folders (`cli/`, `models/`, `tools/`, `topologies/`, `conformance/`) move with their packages. `tests/kernel/test_typed_topology.py` asserts the paths `trigger/context.py` and `trigger/definition.py` and changes with the card that changes them.

## Docstrings (rule 8)

117 of the 164 tracked modules under `src/substrate` need a new opening: no docstring ("none"), a first line that is not one whole sentence ("first line"), or a stage, sprint, round, section mark, decision, amendment or card number ("history"; `ast.get_docstring` matched against `stage [0-9]|sprint [0-9]|§|round [0-9]|decision #|amendment|r[0-9]+:|card [A-Z]?[0-9]`). The `_support/` modules are not listed; they go.

- Top: `__main__.py` (first line); `bus.py`, `event.py`, `route.py` (history; `event.py` and `route.py` also first line).
- `predicate/`: `__init__.py` (none), `definition.py` (history).
- `producer/`: `__init__.py` (none); `definition.py`, `embedded.py` (first line, history); `failure.py` (history).
- `record/`: `__init__.py` (first line); `blobstore.py`, `framing.py`, `inputs.py`, `live.py`, `locking.py`, `read_model.py`, `replay.py`, `sidecar.py` (history); `record_reader.py`, `record_writer.py` (first line, history).
- `record/projections/`: `__init__.py`, `divergence.py`, `graph.py`, `narration.py`, `provenance.py`, `summary.py` (first line).
- `runtime/`: `__init__.py`, `run_finalisation.py`, `run_start.py` (first line); `execution.py`, `producer_supervisor.py`, `subscription_index.py`, `trigger_firing.py` (history); `lifecycle_events.py`, `payload_resolution.py`, `run_terminator.py` (first line, history).
- `termination/`: `__init__.py` (none); `policy.py`, `recipes.py` (history).
- `topology/`: `__init__.py`, `definition.py` (none); `join.py`, `registration.py` (history).
- `trigger/`: `definition.py` (history).
- `view/`: `__init__.py` (none); `definition.py` (history).
- `cli/`: `_common.py` (first line); `inspect.py` (history).
- `conformance/`: `__init__.py` (first line, history); `performance.py`, `report.py` (history); `record_checks.py`, `result.py`, `run_checks.py` (none).
- `evaluation/`: `__init__.py`, `assay_format.py` (none).
- `examples/`: `__init__.py`, `spec_references/__init__.py` (none); `ci_configurations.py`, `intel_asymmetry.py`, `conversation/__init__.py`, `conversation/instruments/__init__.py` (first line); `adversarial_pair.py`, `code_evolution.py`, `game_of_life.py`, `pair_coding.py`, `recursive_decomposition.py`, `conversation/engine.py`, `spec_references/codesynth.py`, `spec_references/ensemble.py`, `spec_references/walkthrough.py` (history); `spec_references/pipeline.py` (first line, history).
- `installation/`: `__init__.py`, `home.py` (none).
- `models/`: `deterministic_responder.py`, `model_call.py`, `model_capabilities.py`, `command_line/__init__.py`, `command_line/responder.py`, `ollama/__init__.py`, `ollama/connection.py`, `ollama/introspection.py`, `ollama/responder.py` (none); `ensemble_responder.py` (first line); `token_count.py`, `command_line/stream_parsers.py` (history).
- `testing_support/`: `__init__.py`, `background_task_start.py`, `claude_harness_lines.py`, `claude_token_texts.py`, `exception_repr_sites.py`, `harness_stream_replay.py`, `runtime_faults.py`, `time_budget.py`, `tool_argument_tables.py` (none); `assertions.py`, `tool_arguments.py` (history); `responders.py` (first line, history).
- `tools/`: `file_tools.py`, `image_tools.py`, `shell_tool.py`, `suite.py`, `tool.py`, `tool_arguments.py`, `web_tools.py` (none); `record_tools.py` (first line).
- `topologies/`: `__init__.py` (none); `code_review/__init__.py` (history); `coding_flow/gate.py`, `coding_flow/task.py` (first line).

Each new module this form adds (`exceptions.py`, `utils.py`, `event/kinds.py`, each errors module) opens with one plain sentence.

## `py.typed`

`src/substrate/py.typed` is zero bytes. PEP 561 makes an empty `py.typed` the marker of a package that ships inline types, and defines the text `partial\n` only for stub-only packages that cover part of a library. substrate ships inline types and no stub package, so `partial` does not describe it. The build backend is `hatchling`. The plan says `py.typed` "carries the text PEP 561 allows (`partial`), or is generated at build time" (pass 1, "Zero-byte files"), and its gate forbids any zero-byte file. The conflict is in "For the Architect".

## What lives outside the package

At the end of pass 1 nothing has left the package. Pass 5 moves the non-library packages out as the plan states (pass 1, "What is not the library leaves the package"), each with its errors module.

## Tooling, as installed

- ruff `extend-select` includes `N`, `D`, `INP`, `E402`, `PLC0415`, `TID`: no. `pyproject.toml:138` reads `extend-select = ["BLE", "S", "W505"]`.
- import-linter contracts: one `layers` contract and seven `forbidden` contracts ("core implementations remain closed to helpers and higher layers"; "general computation imports no adapters, concrete topologies, examples or research"; "production code imports no test support"; "adapters import no product topology, examples or CLI"; "reusable topologies import no examples, research or CLI"; "public package does not import private UI or research"; "examples do not import CLI").
- Structure test `tests/test_structure.py`: does not exist.
- Commit hook and CI: CI (`.github/workflows/ci.yml`) runs `ruff check`, `ruff format --check` and `lint-imports`; the repository has no `.pre-commit-config.yaml`.

## For the Architect

1. **Renaming the nine public errors that lack `Error`.** Rule 6 requires the suffix on `UnsupportedFrameVersion`, `ProducerNotFound`, `SequenceOutOfRange`, `EmbeddedRunFailed`, `InnerRootRequired`, `IntrospectionUnavailable`, `ContextLengthUnknown`, `ProviderRateLimited`, `ToolCancelled`. Pass 1 keeps public names (plan, pass 1). The plan has no step that renames them in any pass. `EmbeddedRunFailed` and `InnerRootRequired` are removed with the embedded machinery (plan, pass 3 and 6). substrate-ui imports `IntrospectionUnavailable`; it imports none of the other eight.

2. **Where the four classes of `_support/contracts.py` go.** Rule 7 places constants and helpers; it does not name classes. Per-name callers: `ProducerShape` only `topology/registration.py`; `EmbeddedShape` only `topology/definition.py`; `ViewShape` `topology/registration.py`, `runtime/run_start.py`, `record/projections/provenance.py`, `conformance/performance.py`; `TriggerContext` `bus.py`, `runtime/trigger_firing.py`, `topology/join.py`, `topology/registration.py`. The plan's pass 3 table says `ProducerShape`, `ViewShape`, `EmbeddedShape` are by then in "the producer and view packages", which is not where their callers are. Pass 2 replaces `TriggerContext` and `Ctx` (`trigger/context.py`) with one type. `ProducerFactory` follows `ProducerShape`.

3. **The canonical encoding: `record/encoding.py`, top `encoding.py`, or `utils.py`.** The plan puts it in `record/` (pass 1, "Inside each part"). Its callers span four areas: `content_hash` in `bus.py`, `record/replay.py`, `record/projections/divergence.py`, `runtime/producer_input.py`; `canonical_bytes` in `trigger/definition.py`, `runtime/lifecycle_events.py`, `topologies/tool_loop/tool_runner.py`; `to_canonical_builtins` in `record/framing.py`; `sha256_hex` in `record/replay.py`; `SafeCanonical`, `safe_raw`, `try_canonical` only in `runtime/` (four modules). Rule 7 read per function sends the multi-area functions to `utils.py` and the runtime-only ones to a `runtime/utils.py`; rule 4 allows a module that the whole library shares at the top beside `exceptions.py`. Where it goes also decides `NonCanonicalValueError` (`record/exceptions.py` or the top `exceptions.py`), `InvalidReason` and `JSON_SAFE_INT_*`.

4. **Module names inside `bus/`, `event/`, `route/`.** Rule 4 makes each a package; no rule names the module inside. The tree keeps today's file names (`bus/bus.py`, `event/event.py`, `route/route.py`). The plan leaves to card writers only the names of private modules; these are public. substrate-ui imports `substrate.event` as a package path, never a module inside it.

5. **One test file per module.** Rule 10 names `test_<module>.py`. Several test files cover one module today: `runtime/execution.py` alone is the subject of about twenty files in `kernel/`, and `record/` has 22 files for 13 modules. Moving them into the folders above keeps their names; merging them into one file per module is a larger change the plan does not list.

6. **`py.typed`.** PEP 561 gives substrate, an inline-typed package, an empty `py.typed`; `partial` is for partial stub packages only. The plan's no-empty-files rule and its gate forbid a zero-byte file, and the plan names `partial` as the allowed text. Writing `partial` would declare substrate a partial stub package, which it is not; generating the file at build time with `hatchling` leaves it absent from the source tree, and a type checker run on the source checkout would not see it.

## Answers to "For the Architect" (2026-12-17)

1. **Renaming the nine public errors** is not pass 1: pass 1 keeps public names. It is a public change, done by parallel change in pass 3 (new name beside the old, callers moved, old removed in pass 6).
2. **The four types in `_support/contracts.py`** live with the part each describes: `ProducerShape` and `EmbeddedShape` in `producer/`, `ViewShape` in `view/`, `TriggerContext` in `trigger/`. Passes 2 and 3 remove or merge them from there.
3. **The canonical encoding** is `encoding.py` at the top: five areas share it, and rule 4 allows the few modules the whole library shares (SQLAlchemy `types.py`). `NonCanonicalValueError` goes to `exceptions.py` with the other errors used by more than one area; `InvalidReason` and `JSON_SAFE_INT_*` stay in `encoding.py`, the module they configure.
4. **Module names inside `bus/`, `event/`, `route/`:** `bus/bus.py`, `event/event.py`, `route/route.py`, a module named for the central type it holds, as `email/message.py`.
5. **Tests:** folders mirror the packages (`tests/<part>/`); existing test files move into them unmerged. pytest asks for the mirrored layout, not one file per module.
6. **`py.typed`** stays empty, as PEP 561 specifies for an inline-typed package; it is the one exception to the no-empty-files rule, its content fixed by a standard.
