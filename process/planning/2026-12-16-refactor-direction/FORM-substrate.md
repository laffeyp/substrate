# Form of substrate

*Filled from `standards/python-form.md`. The rules there apply unchanged; this file holds only the facts of substrate as it must stand at the end of pass 1 of `PLAN-2026-12-16-refactor-direction-r4.md`. Facts are taken from branch `pass1-run2`, the source before any refactor card. Each placement rests on a rule's text, a fact in the code, or the Architect's answers of 2026-12-17, and names which. Every agent on substrate reads this file before writing a plan, a card or code.*

"Callers" below means the modules under `src/substrate` that import or name the piece (`git grep -lw <name> -- src/substrate`), not counting `_support/` itself and not counting `__init__.py`, which only re-exports. Tests, `research/`, `scripts/` and `../substrate-ui` are named where they are the only users.

## The package

- Import name: `substrate`, at `src/substrate/`.
- Size: large, one subpackage per area (rule 4).
- The areas, one subpackage each (rule 4):
  - `producer/`: the Producer declaration and its shapes, the embedded inner run, the `on_failure` wrapper.
  - `event/`: `Event`, `ProducerRef`, `BlobRef`, `Subscription`, the envelope functions, and the lifecycle kind strings.
  - `bus/`: `Bus`, the append cycle.
  - `view/`: the `View` declaration, its shape, and the standard Views.
  - `predicate/`: `Predicate` and `completed`.
  - `trigger/`: Trigger declarations, firing policies, `Ctx`, `TriggerContext`.
  - `route/`: `Slot` and `Route`.
  - `termination/`: `TerminationPolicy` and its recipes.
  - `topology/`: `Topology`, `Fragment`, `Initial`, `TopologyBuilder`, `Join`, the registration set.
  - `record/`: the run record: writer, reader, framing, blobs, locking, live follower, sidecars, read model, replay, projections.
  - `runtime/`: stays a package in pass 1; pass 3 dissolves it (plan, pass 1 "When").
- The modules the whole library shares, at the top (rule 4):
  - `exceptions.py`: `SubstrateError` and every error used by more than one area (rule 6).
  - `encoding.py`: the canonical encoding. Five areas call it: bus, record, runtime, trigger, topologies (rule 4; Architect, answer 3).
  - `utils.py`: the helpers called from more than one area, `describe_error` and `kebab` (rule 7).
- Non-library packages that stay at the top until pass 5 moves them out (plan, pass 1 "When"): `cli/`, `conformance/`, `evaluation/`, `examples/`, `installation/`, `models/`, `testing_support/`, `tools/`, `topologies/`, and `__main__.py`.
- `_support/` is gone: it is a catch-all named for a kind of code (rule 7).
- The untracked `src/substrate/language_models/` holds only `__pycache__` and is not part of the tree; the structure test ignores any directory that holds only `__pycache__`.

## The target tree

Every folder and module of the library, by name. The structure test reads this block. The pass-5 packages are listed as folders, with only the modules this form adds or renames in them.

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
    exceptions.py
    failure.py
    producer.py
    start.py
    supervisor.py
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
    registration.py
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
    payload_resolution.py
    producer_input.py
    producer_supervisor.py
    run_finalisation.py
    run_result.py
    run_start.py
    run_terminator.py
    subscription_index.py
    trigger_firing.py
  cli/
    utils.py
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
    utils.py
  topologies/
    best_of_n/topology.py
    code_review/topology.py
    coding_flow/topology.py
```

How the tree comes from today's files:

- `bus.py`, `event.py`, `route.py` become the packages `bus/`, `event/`, `route/` (rule 4; plan, pass 1 "Every part is a package"). The module inside each is named for the central type it holds: `bus/bus.py`, `event/event.py`, `route/route.py`, as `email/message.py` (Architect, answer 4). Each package's `__init__.py` re-exports the names the old module exported, so `substrate.bus`, `substrate.event`, `substrate.route` keep working (rule 5).
- `_support/encoding.py` becomes the top `encoding.py` (Architect, answer 3).
- `cli/_common.py` becomes `cli/utils.py`. Rule 7 bans a module named `common` at any level, and several `cli/` modules call its helpers, which rule 7 places in the package's `utils.py`. Four of its helpers have one caller and go to it instead (rule 7): `_resolve_version` to `cli/__init__.py`, `_failure_summary` and `_run_maybe_tailing` to `cli/run.py`, `_resume_maybe_tailing` to `cli/resume.py`.
- `tools/tool.py` mixes what a tool is with helpers for reading arguments. `positive_integer`, `as_boolean`, `resolve_path` and `require_argument` go to `tools/utils.py` (rules 7, 11); `tool.py` re-exports them until pass 5, because substrate-ui imports two of them there.
- No library module carries a leading underscore (rule 2).

## Package faces (rule 5)

Every `__init__.py` imports its package's public names and lists them in `__all__`, with no exception for the pass-5 packages. `examples/__init__.py` and `testing_support/__init__.py` are the collections of independent modules. `examples/__init__.py`: its `__all__` lists its modules and subpackages by name, and it imports none, so importing one example loads no other.

- Library: `predicate/`, `producer/`, `topology/`, `view/`, `termination/` do so today.
- `trigger/__init__.py` does not. It imports its names only under `TYPE_CHECKING` and loads them through a module `__getattr__` (lines 41–49), which breaks rule 5 and puts imports inside a function (PLC0415). That indirection prevents the cycle `predicate/definition.py` → `trigger.context` → `trigger/__init__.py` → `trigger/definition.py` → `predicate.definition.Predicate`. `predicate/definition.py` uses `Ctx` only inside the `type Predicate[E] = Callable[[Ctx[E]], bool]` alias (line 27), whose value Python evaluates lazily, and the module has `from __future__ import annotations` (line 10); no code under `src` reads `Predicate.__value__` or calls `get_type_hints`. So the fix is that `predicate/definition.py` imports `Ctx` under its existing `if TYPE_CHECKING:` block (line 18), not at line 16. That removes the cycle, and `trigger/__init__.py` then imports its names at module top and drops `__getattr__`. It keeps the eleven names it lists today, `Predicate` among them, and gains `TriggerId`, the type of `Trigger.id`, and `TriggerContext`, which `bus`, `runtime/trigger_firing.py`, `topology/join.py` and `topology/registration.py` import (the rule on what a face names, below); the list in `tests/kernel/test_typed_topology.py:87` gains both. One effect shows at run time: reading `Predicate.__value__` raises `NameError`, because `Ctx` is no longer a global of `predicate/definition.py`. Only `tests/kernel/test_typed_topology.py:93-95` reads it. That test puts `context.Ctx` into the module's namespace before it reads the alias, so it still checks that a Predicate takes a `Ctx` and returns a `bool`.
- `producer/__init__.py` imports only from `producer/exceptions.py` (`EmbeddedRunFailed`, `InnerRootRequired`) and `producer/definition.py` (`Producer`, `Body`, `ContextBody`, and in the target tree `ProducerShape`, `EmbeddedShape`, `ProducerKind`). `ProducerFactory` stays at its module path, where only a test imports it. It does not name `embedded`, as today: `producer/embedded.py` imports `record.live`, so the face would load `record/` and, through `record/read_model.py`, `runtime/`, for every module that needs only `producer.definition`. The public names of `producer/embedded.py` (`Embedded`, `EmbeddedSubstrate`, `EmbeddedInput`) and of `producer/failure.py` (`on_failure`) stay reachable by their module paths and from `substrate/__init__.py`, as today.
- `record/`, `record/projections/` and `runtime/` hold a docstring only and gain imports and `__all__`. `bus/`, `event/`, `route/` are new and re-export their module.
- `examples/tool_loop/` holds `calculator.py` and has no `__init__.py` (ruff `INP001`). It gains one that states its names.
- A face names at least every name that code outside the package imports (tests aside), the types those names take or return, and the package's own errors. A name that only the package itself or its tests use is left out: an interface is smaller than what it hides (rule 11). Every module path that works today keeps working.
- A face leaves out a name that one of its own modules bears (rule 5): `replay` in `record/`, `model_step` and `tool_runner` in `topologies/tool_loop/`. Each stays at its module path; `docs/api.md` gives `substrate.record.replay` as the module.
- An `__init__.py` holds no topology of its own (rule 5). `topologies/best_of_n/`, `code_review/` and `coding_flow/` each define theirs in `__init__.py` today; each moves to a `topology.py` beside it, as `tool_loop/` has, and the face imports it. `code_review/ci_configuration.py` then imports from `.topology`, so the face can name `RECORD`.
- `testing_support/__init__.py` and `examples/tool_loop/__init__.py`, like `examples/`, are collections of independent modules (rule 5): each lists its modules in `__all__` and imports none. `examples/tool_loop/` holds one, `calculator`.
- `examples/__init__.py` gains a docstring and `__all__`, no imports.
- A module that is only run with `python -m` is a command, and the face does not name it: `examples/conversation/score.py`, `examples/spec_references/walkthrough.py`.
- Pass-5 packages, 14 `__init__.py` files that gain imports and `__all__`: `cli/`, `conformance/`, `evaluation/`, `examples/conversation/`, `examples/conversation/instruments/`, `examples/spec_references/`, `installation/`, `models/`, `models/command_line/`, `models/ollama/`, `tools/`, `topologies/`, `topologies/code_review/`, `topologies/tool_loop/`.

**`runtime/__init__.py` and import cycles (rule 9).** Python runs a package's `__init__.py` before any of its submodules. `bus.py` imports `runtime.trigger_firing`, `runtime.payload_resolution` and `runtime.subscription_index` at module top (lines 55–57), and `record/read_model.py` imports `runtime.lifecycle_events` at module top (lines 44–45). So `runtime/__init__.py` re-exports only from modules whose top-level imports reach neither `bus` nor `record.read_model`: `exceptions`, `external_event`, `lifecycle_events`, `payload_resolution`, `producer_input`, `run_finalisation`, `run_manifest`, `run_result`, `run_terminator`, `subscription_index`, `trigger_firing`. It does not import `execution` (imports `bus` at line 44 and reaches `read_model`), `producer_supervisor` (reaches `bus`) or `run_start` (imports `record.read_model` at line 26). `Runtime` stays exported from `substrate/__init__.py`, as today. No `record/` module reaches `bus` or `runtime.execution` at module top, so `record/__init__.py` may re-export from every `record/` module; the chain `record.read_model` → `runtime.lifecycle_events` → `runtime/__init__.py` closes because `runtime/__init__.py` does not import `run_start`.

## Errors (rule 6)

Rule 6, by its text: the library's errors live in the top `exceptions.py` under the base `SubstrateError`; an error used only within one part lives in that part's own errors module. Every `Exception` subclass under `src/substrate` is placed below; there are 30. "Used in" counts every module that raises, catches or imports the class. The common base covers the library's errors: every library class gains `SubstrateError`, `_EventCapExceeded` (runtime's) included. Where a library class subclasses a builtin today, it keeps that base and gains `SubstrateError` beside it, so `except ValueError` and `except RuntimeError` callers still catch it: for example `class InnerRootRequired(SubstrateError, ValueError)`. Every class is re-exported from `substrate/__init__.py` where it is today, and from its old module path while pass 1 runs.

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
| `NonCanonicalValueError` | `ValueError` | raised by the canonical encoding, which five areas share (Architect, answer 3) |

**`record/exceptions.py`** (used only within `record/`):

| Class | Base today | Used in |
| --- | --- | --- |
| `FrameTooLargeError` | `SubstrateError` | `record/framing.py` |
| `TornFrameError` | `SubstrateError` | `record/framing.py`, `record/record_reader.py` |
| `SegmentDamagedError` | `CRCMismatchError` | `record/framing.py`, `record/live.py` |
| `RecordIncompleteError` | `SubstrateError` | `record/read_model.py`, `record/replay.py` |
| `UnsupportedFrameVersion` | `SubstrateError` | `record/read_model.py` |
| `ReplayError` | `SubstrateError` | `record/replay.py` |

**`bus/exceptions.py`**: `ReentrantAppendError` (base `SubstrateError`), used in `bus.py` only.

**`producer/exceptions.py`**: `EmbeddedRunFailed` (base `SubstrateError`) and `InnerRootRequired` (base `ValueError`), both used in `producer/embedded.py` only.

**`runtime/exceptions.py`**: `RecordNotAtRestError` (base `RuntimeError`), used in `runtime/external_event.py` only; `_EventCapExceeded` (base `Exception`, `runtime/producer_supervisor.py:46`), used there only; it gains `SubstrateError` as its base.

**Errors of the pass-5 packages**, each in the errors module of the smallest package that holds every use. These classes keep their bases today; they are not the library's errors once their packages leave the library in pass 5, so rule 6's common base does not reach them:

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

substrate-ui imports `IntrospectionUnavailable` and `ContextLengthUnknown` from `substrate.models.model_capabilities` (`topologies/session/model_drivers/context_window.py`; `IntrospectionUnavailable` also in `tests/orchestration/drivers/test_context_tokens_cache.py:20`); that module imports both from `models/exceptions.py`, so the path keeps working.

**The `Error` suffix.** Ten classes lack it: `UnsupportedFrameVersion`, `ProducerNotFound`, `SequenceOutOfRange`, `EmbeddedRunFailed`, `InnerRootRequired`, `IntrospectionUnavailable`, `ContextLengthUnknown`, `ProviderRateLimited`, `ToolCancelled`, `_EventCapExceeded`. `_EventCapExceeded` is private (rule 2), so renaming it changes no public name; it becomes `_EventCapExceededError` in pass 1. The other nine are public, and pass 1 keeps public names (plan, pass 1). They are renamed in pass 3 by parallel change: the `Error` name is added beside the old one, callers move, and pass 6 removes the old name (Architect, answer 1).

## Placement of the rest of `_support/` (rule 7)

Rule 7, by its text: a constant lives in the module it configures; a helper called by one module lives in that module; a helper called from several areas lives in `utils.py`. A `NewType`, a type alias and a `StrEnum` are module-level constants and are placed by the constant clause. Where a placement would make two modules import each other at module top, rule 9 picks between the candidates.

`_support/errors.py`: the classes are placed above. `describe_error` (callers `bus.py`, `topology/definition.py`, `runtime/execution.py`, `runtime/producer_supervisor.py`, `runtime/run_finalisation.py`, `runtime/run_start.py`, `runtime/trigger_firing.py`, `topologies/coding_flow/__init__.py`, `topologies/tool_loop/tool_runner.py`; re-exported from `__init__.py`) goes to `utils.py`: a helper called from several areas.

`_support/names.py`:

| Piece | Callers | Goes to | Ground |
| --- | --- | --- | --- |
| `kebab` | `producer/definition.py`, `route.py`, `trigger/definition.py`, `view/standard.py`, `examples/spec_references/pipeline.py` | `utils.py` | helper, several areas |
| `always` | `trigger/definition.py` (default of `Trigger.when`, line 117); `topology/definition.py:33` binds it as `_always_pred` and nothing reads that name | `trigger/definition.py`; the unused import in `topology/definition.py` is dropped | helper, one caller |
| `_wire_kind` | `topology/definition.py` | `topology/definition.py` | helper, one caller |
| `TriggerId` | `trigger/definition.py` | `trigger/definition.py` | constant, one module |
| `RouteId` | `route.py` | `route/route.py` | constant, one module |
| `InstanceId`, `ContentHash`, `CanonicalValue` | none in `src`, `tests`, `research`, `scripts`, or substrate-ui; only the docstring of `runtime/lifecycle_events.py` names them | deleted | no code reads them, so deleting them changes no behavior |
| `ProducerKind` | `producer/definition.py` | `producer/definition.py` | constant, the module it configures: the kind a Producer declaration carries |
| `ViewName` | `view/definition.py`, `view/standard.py`, `conformance/performance.py`, `examples/` (6 modules, `research_sweep.py` among them), `topologies/` (3 modules); re-exported from `__init__.py` | `view/definition.py` | constant, the module it configures: the name a View declaration carries |

`_support/limits.py`:

| Constant | Callers | Goes to | Ground |
| --- | --- | --- | --- |
| `SEGMENT_MAX_BYTES` | `record/record_writer.py` | `record/record_writer.py` | one module |
| `FRAME_MAX_BYTES` | `record/framing.py` | `record/framing.py` | one module |
| `POLL_INTERVAL_MS` | `record/live.py` | `record/live.py` | one module |
| `BUDGET_US`, `HYSTERESIS_K` | `runtime/execution.py` (defaults of `Runtime.__init__`, lines 64–65); `BUDGET_US` also `testing_support/time_budget.py` | `runtime/execution.py` | the module it configures |
| `JSON_SAFE_INT_MAX`, `JSON_SAFE_INT_MIN` | `_support/encoding.py` | `encoding.py` | the module it configures (Architect, answer 3) |
| `BLOB_THRESHOLD_BYTES` | `runtime/external_event.py`, `runtime/payload_resolution.py`, `runtime/producer_input.py`, each comparing a payload's size with it (`payload_resolution.py:118` in `offload_payload`, `external_event.py:139`, `producer_input.py:31`); re-exported from `__init__.py` | `runtime/payload_resolution.py` | the module it configures: `offload_payload` decides there whether a payload goes to the blob store; the other two runtime modules import it from there, and neither is imported by `payload_resolution.py`, so no cycle forms. `record/blobstore.py`'s docstring names the constant (line 5) and changes with the move |
| `INITIAL_TRIGGER_ID` | written into `TriggerFired` by `runtime/run_start.py` (lines 67–77); read by `record/read_model.py`, `record/projections/narration.py`; test `tests/record/test_topology_manifest.py` | `runtime/lifecycle_events.py` | the module it configures: it is a value of `TriggerFired.trigger_id`, which that module defines (rules 7, 11). It imports only `encoding` and `event`, and `record/read_model.py` already imports it, so no cycle closes |
| `ADMISSION_BOUND`, `FSYNC_INTERVAL_MS`, `SIDECAR_FLUSH_MS`, `WRITER_STATS_INTERVAL_MS` | none in `src`, `tests`, `research`, `scripts`, or substrate-ui's Python | deleted | no code reads them, so deleting them changes no behavior |

`_support/kinds.py`:

| Piece | Callers | Goes to | Ground |
| --- | --- | --- | --- |
| The twelve kind strings (`RUN_STARTED` … `RUN_FINALISED`), `VOCAB_VERSION`, `LIFECYCLE_SCHEMA_VERSION`, `LIFECYCLE_KINDS` | `bus.py`, `predicate/definition.py`, `producer/embedded.py`, `view/standard.py`, six `record/` modules (`live.py`, `read_model.py`, `replay.py`, `projections/graph.py`, `projections/narration.py`, `projections/summary.py`), nine `runtime/` modules (`execution.py`, `external_event.py`, `lifecycle_events.py`, `payload_resolution.py`, `producer_supervisor.py`, `run_manifest.py`, `run_start.py`, `run_terminator.py`, `trigger_firing.py`), `cli/tail.py`, three `conformance/` modules, two `examples/spec_references/` modules; re-exported from `__init__.py` | `event/kinds.py` | rule 9: `predicate/definition.py` imports `PRODUCER_COMPLETED` at module top (line 15). With the kinds in `runtime/lifecycle_events.py`, that import would run `runtime/__init__.py` and its re-exports, which reach `trigger` and so `predicate.definition` again, closing a cycle through `trigger`. `event/kinds.py` imports nothing from `runtime` or `trigger` |
| `is_reserved` | `runtime/external_event.py`, `runtime/payload_resolution.py`, `topology/definition.py` | `event/kinds.py` | rule 11: which kinds are reserved is knowledge about event kinds, and one module holds it. `event/kinds.py` imports nothing, so no cycle closes |
| `RESERVED_PREFIX` | `is_reserved`; test `tests/kernel/test_vocabulary_parity.py` | `event/kinds.py` | beside the kinds it begins and `is_reserved`, which reads it (rules 7, 11) |
| `InvalidReason` | `runtime/lifecycle_events.py`, `runtime/payload_resolution.py`, `conformance/run_checks.py`; type of `SafeCanonical.reason` | `encoding.py` | the module it configures (Architect, answer 3) |
| `RunStatus` | `runtime/run_result.py` (`RunResult.status`, line 23), `runtime/execution.py` (`_status`, computing it), `record/projections/graph.py`, `producer/embedded.py`, `conformance/run_checks.py`; re-exported from `__init__.py` | `runtime/run_result.py` | the module it configures |
| `RunPhase` | `bus.py` (imported at module top, line 54; reads and sets `rt._phase`, lines 128–273), `runtime/execution.py` (`Runtime._phase`, line 82), `runtime/run_terminator.py`; its members are built from `RunStatus` (`_support/kinds.py:88-91`) | `runtime/run_result.py`, beside `RunStatus` | rule 9: `run_result.py` imports only `event`, so `bus.py`, `execution.py` and `run_terminator.py` import it without a cycle. In `bus/bus.py` it would close one: `substrate.bus` → `bus/bus.py` → `record.sidecar` → `record/__init__.py` → `read_model` → `runtime.lifecycle_events` → `runtime/__init__.py` → `run_terminator` → `substrate.bus.bus` (partly loaded) |
| `RunFailureReason` | `runtime/lifecycle_events.py` (`RunFinalised.reason`, line 210), `runtime/run_finalisation.py`, `bus.py`, `record/projections/graph.py` | `runtime/lifecycle_events.py` | the module it configures |
| `fsync_dir` (in `record/blobstore.py` today) | `record/blobstore.py`, `record/record_reader.py`, `record/record_writer.py` | `record/utils.py` | helper, several modules of one package |
| `_read_all` (defined twice today, in `record/blobstore.py:75` and `record/live.py:131`, with one body) | those two modules | `record/utils.py`, as `read_all` | helper, several modules of one package; one definition (rule 12) |
| `FAILURE_KINDS` | `cli/_common.py`; `cli/narrate.py`, through the alias `_FAILURE_KINDS`, which goes | `cli/utils.py` | several modules of one package |

`_support/encoding.py`: `to_canonical_builtins`, `canonical_bytes`, `sha256_hex`, `content_hash`, `SafeCanonical`, `safe_raw`, `try_canonical` go to the top `encoding.py` (Architect, answer 3). Callers: `content_hash` in `bus.py`, `record/replay.py`, `record/projections/divergence.py`, `runtime/producer_input.py`; `canonical_bytes` in `trigger/definition.py`, `runtime/lifecycle_events.py`, `topologies/tool_loop/tool_runner.py`; `to_canonical_builtins` in `record/framing.py`; `sha256_hex` in `record/replay.py`; `SafeCanonical`, `safe_raw`, `try_canonical` in four `runtime/` modules. Its error goes to `exceptions.py`.

`_support/contracts.py`: each type lives with the part it describes (Architect, answer 2); passes 2 and 3 remove or merge them from there.

| Piece | Callers in `src/substrate` | Other users | Goes to |
| --- | --- | --- | --- |
| `ProducerShape` | `topology/registration.py` | none | `producer/definition.py` |
| `ProducerFactory` (`= Callable[[], ProducerShape]`) | none | `tests/kernel/test_producer_runs_from_declaration.py` | `producer/definition.py`, beside `ProducerShape` |
| `EmbeddedShape` | `topology/definition.py` | none | `producer/definition.py`. Not `producer/embedded.py`: `topology/definition.py` imports it, and `producer.embedded` sits in layer 4, above `topology.definition` in layer 5 (rule 9) |
| `ViewShape` | `topology/registration.py`, `runtime/run_start.py`, `record/projections/provenance.py`, `conformance/performance.py` | none | `view/definition.py` |
| `TriggerContext` | `bus.py`, `runtime/trigger_firing.py`, `topology/join.py`, `topology/registration.py` | none | `trigger/context.py`, beside `Ctx`, which pass 2 merges it with |

## Imports of `_support` outside the library

61 tracked files outside the library import `substrate._support`: 22 in `scripts/` and the pass-5 packages, 39 in `tests/`; `research/` imports none. Each is retargeted to the new home of every name it imports. Homes: errors as in "Errors" above; `describe_error`, `kebab` in `substrate.utils`; kind strings, `RESERVED_PREFIX`, `is_reserved`, `VOCAB_VERSION`, `LIFECYCLE_SCHEMA_VERSION`, `LIFECYCLE_KINDS` in `substrate.event.kinds`; encoding functions and `InvalidReason` in `substrate.encoding`; `RunStatus` and `RunPhase` in `substrate.runtime.run_result`; `RunFailureReason` and `INITIAL_TRIGGER_ID` in `substrate.runtime.lifecycle_events`; `BUDGET_US` in `substrate.runtime.execution`; `BLOB_THRESHOLD_BYTES` in `substrate.runtime.payload_resolution`; `ViewName`, `ViewShape` in `substrate.view.definition`; `ProducerFactory` in `substrate.producer.definition`; `FAILURE_KINDS` in `substrate.cli.utils`.

| File | Names imported from `_support` |
| --- | --- |
| `scripts/run_tool_agent.py` | `RunStatus` |
| `src/substrate/cli/__init__.py` | `CRCMismatchError`, `RecordGapError` |
| `src/substrate/cli/_common.py` (becomes `cli/utils.py`) | `FAILURE_KINDS` (moves into it) |
| `src/substrate/cli/inspect.py` | `ProducerNotFound`, `SequenceOutOfRange` |
| `src/substrate/cli/resume.py` | `BusLockedError`, `UnsupportedPlatformError` |
| `src/substrate/cli/run.py` | `BusLockedError`, `UnsupportedPlatformError` |
| `src/substrate/cli/tail.py` | `RUN_FINALISED` |
| `src/substrate/conformance/performance.py` | `PRODUCER_COMPLETED`, `ViewShape`, `ViewName` |
| `src/substrate/conformance/record_checks.py` | `INPUT_BUILD_FAILED`, `PRODUCER_COMPLETED`, `PRODUCER_STARTED`, `BusLockedError`, `ProducerNotFound` |
| `src/substrate/conformance/run_checks.py` | `PREDICATE_QUARANTINED`, `PRODUCER_COMPLETED`, `PRODUCER_EMITTED_INVALID`, `PRODUCER_FAILED`, `RUN_FINALISED`, `TERMINATION_MATCHED`, `TRIGGER_FIRED`, `InvalidReason`, `RunStatus` |
| `src/substrate/examples/conversation/engine.py` | `ViewName` |
| `src/substrate/examples/game_of_life.py` | `ViewName` |
| `src/substrate/examples/pair_coding.py` | `ViewName` |
| `src/substrate/examples/spec_references/codesynth.py` | `ViewName` |
| `src/substrate/examples/spec_references/pipeline.py` | `PRODUCER_EMITTED_INVALID`, `ViewName`, `kebab` |
| `src/substrate/examples/spec_references/walkthrough.py` | `INPUT_BUILD_FAILED`, `PRODUCER_CANCELLED`, `PRODUCER_EMITTED_INVALID`, `TERMINATION_MATCHED` |
| `src/substrate/testing_support/time_budget.py` | `BUDGET_US` |
| `src/substrate/topologies/best_of_n/__init__.py` | `ViewName` |
| `src/substrate/topologies/code_review/__init__.py` | `ViewName` |
| `src/substrate/topologies/coding_flow/__init__.py` | `describe_error` |
| `src/substrate/topologies/tool_loop/tool_runner.py` | `canonical_bytes`, `describe_error` |
| `src/substrate/topologies/tool_loop/topology.py` | `ViewName` |
| `tests/agents/models/test_command_line_responder_errors.py` | `describe_error` |
| `tests/command_line/test_command_line.py:14` | `substrate.cli._common` → `substrate.cli.utils` |
| `tests/command_line/test_failure_surfacing.py:20` | `substrate.cli._common` (`EXIT_FAILED`, `EXIT_OK`) → `substrate.cli.utils` |
| `tests/examples/test_topology_pressure.py:22` | `substrate.cli._common` (`EXIT_OK`) → `substrate.cli.utils` |
| `tests/agents/tool_loop/test_tool_output_caps.py` | `canonical_bytes` |
| `tests/kernel/robustness_topologies.py` | `BLOB_THRESHOLD_BYTES`, `ViewName` |
| `tests/kernel/test_append_at_rest.py` | `BLOB_THRESHOLD_BYTES`, `RUN_FINALISED`, `RUN_STARTED`, `TERMINATION_MATCHED`, `VOCAB_VERSION`, `BusLockedError` |
| `tests/kernel/test_cancel_before_start.py` | `PRODUCER_CANCELLED`, `PRODUCER_STARTED`, `RUN_FINALISED` |
| `tests/kernel/test_cancel_producer.py` | `PRODUCER_CANCELLED`, `RUN_FINALISED` |
| `tests/kernel/test_error_hierarchy.py` | `BusLockedError`, `FsyncError`, `InputTypeError`, `ProducerNotFound`, `RecordIncompleteError`, `SequenceOutOfRange`, `SubstrateError`, `UnsupportedPlatformError` |
| `tests/kernel/test_errors_name_the_value.py` | `PRODUCER_FAILED`, `describe_error` |
| `tests/kernel/test_failure_frames.py` | `ViewName` |
| `tests/kernel/test_input_check.py` | `InputTypeError` |
| `tests/kernel/test_input_isolation.py` | `ViewName` |
| `tests/kernel/test_lifecycle_structs.py` | twelve kind strings (below), `LIFECYCLE_KINDS`, `InvalidReason`, `RunFailureReason`, `canonical_bytes` |
| `tests/kernel/test_locking.py` | `BusLockedError` |
| `tests/kernel/test_producer_runs_from_declaration.py` | `ProducerFactory` |
| `tests/kernel/test_producer_timeout_error.py` | `PRODUCER_FAILED` |
| `tests/kernel/test_robustness_failures.py` | `ViewName` |
| `tests/kernel/test_robustness_ingestion.py` | `BLOB_THRESHOLD_BYTES`, `safe_raw`, `try_canonical` |
| `tests/kernel/test_robustness_storage_and_cooldown.py` | `BLOB_THRESHOLD_BYTES`, `BusLockedError` |
| `tests/kernel/test_run_finalised_is_terminal.py` | `RUN_FINALISED`, `RUN_STARTED` |
| `tests/kernel/test_runtime_liveness.py` | `PRODUCER_FAILED`, `PRODUCER_STARTED`, `RunFailureReason`, `RunStatus`, `RunPhase` |
| `tests/kernel/test_vocabulary_parity.py` | `RESERVED_PREFIX` |
| `tests/library/test_composition.py` | `ViewName` |
| `tests/library/test_joins.py` | `ViewName` |
| `tests/record/support.py` | `ViewName` |
| `tests/record/test_blob_claim_check.py` | `BLOB_THRESHOLD_BYTES`, `ViewName` |
| `tests/record/test_damage_inside_a_record.py` | `CRCMismatchError`, `SegmentDamagedError` |
| `tests/record/test_encoding.py` | `NonCanonicalValueError`, `canonical_bytes`, `content_hash`, `sha256_hex` |
| `tests/record/test_framing.py` | `CRCMismatchError`, `FrameTooLargeError`, `TornFrameError`, `to_canonical_builtins` |
| `tests/record/test_graph.py` | `RecordIncompleteError`, `SubstrateError` |
| `tests/record/test_inspect.py` | `ProducerNotFound`, `SequenceOutOfRange` |
| `tests/record/test_read_first_envelope.py` | `RUN_STARTED` |
| `tests/record/test_read_range.py` | `RecordGapError` |
| `tests/record/test_record_integrity.py` | `PRODUCER_COMPLETED`, `PRODUCER_STARTED`, `RUN_STARTED`, `RunStatus`, `TERMINATION_MATCHED`, `FrameTooLargeError`, `BLOB_THRESHOLD_BYTES` |
| `tests/record/test_record_read_model.py` | `BLOB_THRESHOLD_BYTES`, `LIFECYCLE_KINDS`, `ViewName`, `ProducerNotFound` |
| `tests/record/test_record_writer.py` | `RecordGapError` |
| `tests/record/test_replay.py` | `BLOB_THRESHOLD_BYTES` |
| `tests/record/test_runs_on_a_record.py` | `RUN_FINALISED`, `RUN_STARTED`, `RunStatus` |
| `tests/record/test_topology_manifest.py` | `INITIAL_TRIGGER_ID`, `RUN_STARTED`, `TRIGGER_FIRED`, `VOCAB_VERSION`, `RecordIncompleteError` |
| `tests/record/test_unsupported_frame_version.py` | `UnsupportedFrameVersion`, `LIFECYCLE_SCHEMA_VERSION`, `RUN_STARTED`, `SubstrateError` |

`tests/kernel/test_lifecycle_structs.py` imports `INJECTION_APPLIED`, `INPUT_BUILD_FAILED`, `PREDICATE_QUARANTINED`, `PRODUCER_CANCELLED`, `PRODUCER_COMPLETED`, `PRODUCER_EMITTED_INVALID`, `PRODUCER_FAILED`, `PRODUCER_STARTED`, `RUN_FINALISED`, `RUN_STARTED`, `TERMINATION_MATCHED`, `TRIGGER_FIRED` from `event.kinds`.

## Internal code

- Internal subpackages (rule 2): none.
- No library module carries a leading underscore. `_support/` is removed, not renamed; `cli/_common.py` becomes `cli/utils.py`.

## Layers

From the `layers` contract in `pyproject.toml` ("building blocks: preserve the mapped dependency layers"), with each moved module renamed and `_support` replaced by the three shared top modules as the bottom layer (rules 6, 7, 9; Architect, answer 3). `|` separates independent siblings; `:` separates siblings that may import each other, as today.

1. `substrate.cli`
2. `substrate.conformance | substrate.testing_support.assertions`
3. `substrate.record.projections | substrate.record.replay`
4. `substrate.producer.embedded | substrate.topology.join | substrate.termination.recipes | substrate.view.standard | substrate.producer.failure | substrate.installation.home | substrate.evaluation.assay_format`
5. `substrate.bus : substrate.event : substrate.route : substrate.trigger.context : substrate.trigger.definition : substrate.predicate.definition : substrate.producer.definition : substrate.producer.exceptions : substrate.view.definition : substrate.termination.policy : substrate.topology.builder : substrate.topology.definition : substrate.topology.registration : substrate.record.exceptions : substrate.record.blobstore : substrate.record.framing : substrate.record.inputs : substrate.record.live : substrate.record.locking : substrate.record.read_model : substrate.record.record_reader : substrate.record.record_writer : substrate.record.sidecar : substrate.record.utils : substrate.runtime`
6. `substrate.exceptions : substrate.encoding : substrate.utils`

The `forbidden` contracts keep their meaning; in each, `substrate._support` is replaced by `substrate.exceptions`, `substrate.encoding` and `substrate.utils`.

## Paths consumers import that must keep working

`../substrate-ui` imports 48 module paths (`git grep` of `^[[:space:]]*(from|import) substrate…` over tracked `.py`, indented imports included, excluding `_deprecated/`, `runs/`, `process/`; import lines in brackets). Each keeps working until pass 5 moves substrate-ui's imports; a moved module's old path stays as a re-export until then, and pass 6 removes it (plan, "Working throughout").

- `substrate` (206; the stated grep, matching `from substrate import` and `import substrate` only, prints 206): the package face keeps every name it exports today.
- Library: `substrate.event` (1), `substrate.trigger` (1), `substrate.topology.definition` (1), `substrate.termination.recipes` (5), `substrate.record.record_reader` (1), `substrate.record.replay` (4), `substrate.runtime.lifecycle_events` (1). Only `substrate.event` changes form in pass 1; it becomes a package whose `__init__.py` re-exports `Subscription` and the rest (rule 5).
- `substrate.cli.interpreter` (3)
- `substrate.evaluation.assay_format` (1)
- `substrate.examples.best_of_n_verified` (7), `.fanout_review` (6), `.research_sweep` (8)
- `substrate.installation.home` (20)
- `substrate.models.command_line.responder` (7), `.command_line.stream_parsers` (6), `.deterministic_responder` (61), `.model_call` (17), `.model_capabilities` (7), `.ollama.connection` (3), `.ollama.responder` (24), `.token_count` (8)
- `substrate.testing_support` (4), `.assertions` (13), `.background_task_start` (1), `.calculator` (23), `.claude_harness_lines` (1), `.claude_token_texts` (1), `.exception_repr_sites` (1), `.harness_stream_replay` (1), `.responders` (22), `.time_budget` (2), `.tool_argument_tables` (2), `.tool_arguments` (23)
- `substrate.tools` (2), `.background_tasks` (25), `.file_tools` (1), `.record_tools` (4), `.shell_tool` (5), `.suite` (18), `.tool` (29), `.tool_arguments` (11)
- `substrate.topologies.best_of_n` (1), `.code_review` (7), `.tool_loop.events` (21), `.tool_loop.model_step` (1), `.tool_loop.tool_runner` (2), `.tool_loop.topology` (1)

substrate-ui imports nothing from `substrate._support`. The error classes it imports come from `substrate` (`RegistrationError`, `CRCMismatchError`, `RecordGapError`, `SegmentDamagedError`, `RecordNotAtRestError`, `FsyncError`, `ProducerNotFound`, `SequenceOutOfRange`; `FsyncError` in `substrate_boundary.py:109` and `topologies/session/session_records/record_tail.py:9`, `ProducerNotFound` and `SequenceOutOfRange` in `substrate_boundary.py` and `daemon/runs/routes_records.py`) and from `substrate.models.model_capabilities` (`IntrospectionUnavailable`, `ContextLengthUnknown`).

## Tests (rule 10)

Test folders mirror the packages (`tests/<part>/`); existing test files move into them unmerged. pytest's "Good Integration Practices" asks for the mirrored layout, not one file per module (rule 10; Architect, answer 5). `tests/` holds 181 tracked files outside `fixtures/`. Target:

```
tests/
  conftest.py
  test_public_api.py                package face
  test_exceptions.py                from kernel/test_error_hierarchy.py
  test_encoding.py                  from record/test_encoding.py
  test_structure.py                 new: the structure test
  test_installed_public_examples.py
  test_guides_import.py             from library/
  producer/      kernel/test_on_failure.py, test_producer_runs_from_declaration.py; library/test_composition.py
  event/         kernel/test_event_types.py, test_vocabulary_parity.py
  route/         kernel/test_routes.py
  topology/      topology/test_builder_equivalence.py; kernel/test_declaration_state_shared.py, test_to_registration.py, test_typed_topology.py, typed_topology_negatives.py; library/test_joins.py
  record/        record/* except the three below, with `support.py` named `record_topologies.py` for what it holds (rule 7); kernel/test_attach.py, test_input_check.py, test_locking.py, test_record_runs.py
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
  support/       unchanged but for `tool_bytes.py`, which becomes `tool_schemas.py`; `manifest_field.py`, which nothing imports, is deleted
  fixtures/  golden/   unchanged
```

`bus/`, `view/`, `predicate/`, `trigger/`, `termination/` have no test file that targets them alone today; each test folder is created with its first test. The pass-5 folders (`cli/`, `models/`, `tools/`, `topologies/`, `conformance/`) move with their packages. `tests/kernel/test_typed_topology.py` asserts the paths `trigger/context.py` and `trigger/definition.py`, which do not change; its lines 93-95 change right after the card that moves the `Ctx` import (see "Package faces"). `tests/kernel/test_errors_name_the_value.py:95` reads `bus.py` from disk and changes right after the card that makes `bus/` a package.

## Docstrings (rule 8)

121 of the 157 tracked modules under `src/substrate` outside `_support/` need a new opening: no docstring ("none"), a first line that is not one whole sentence ("first line"), or history ("history"). History is matched on each module's `ast.get_docstring` by `stage [0-9]|sprint [0-9]|§|round [0-9]|decision #|amendment|r[0-9]+:|card [A-Z]?[0-9]`, by ticket and decision ids `K\d+`, `[A-Z]-[A-Z]+-\d+`, `D-\d+`, and by an empty `()` left where an id was cut out (`cli/interpreter.py`: "The app's own Python interpreter and the processes it starts ()."). The structure test's history grep uses the same patterns.

- Top: `__main__.py` (first line); `bus.py` (history); `event.py`, `route.py` (first line, history).
- `predicate/`: `__init__.py` (none); `definition.py` (history).
- `producer/`: `__init__.py` (none); `definition.py`, `embedded.py` (first line, history); `failure.py` (history).
- `record/`: `__init__.py` (first line); `blobstore.py`, `framing.py`, `inputs.py` (K261, K267), `live.py`, `locking.py`, `read_model.py`, `replay.py` (D-5), `sidecar.py` (history); `record_reader.py`, `record_writer.py` (first line, history).
- `record/projections/`: `__init__.py`, `divergence.py` (first line, history: D-8); `graph.py`, `narration.py`, `provenance.py`, `summary.py` (first line).
- `runtime/`: `__init__.py`, `run_finalisation.py`, `run_start.py` (first line); `execution.py`, `producer_supervisor.py`, `subscription_index.py`, `trigger_firing.py` (history); `lifecycle_events.py`, `payload_resolution.py`, `run_terminator.py` (first line, history).
- `termination/`: `__init__.py` (none); `policy.py`, `recipes.py` (history).
- `topology/`: `__init__.py`, `definition.py` (none); `join.py`, `registration.py` (history).
- `trigger/`: `definition.py` (history).
- `view/`: `__init__.py` (none); `definition.py`, `standard.py` (history; `standard.py`: F-VIEW-2, N-DET-1).
- `cli/`: `_common.py`, becoming `utils.py` (first line); `inspect.py` (history); `install.py` (K343), `conformance.py` (F-CLI-4), `replay.py` (F-CLI-2), `run.py` (F-CLI-1), `tail.py` (F-CLI-5), `validate.py` (F-CLI-3), `interpreter.py` (empty `()`) (history).
- `conformance/`: `__init__.py` (first line, history); `performance.py`, `report.py` (history); `record_checks.py`, `result.py`, `run_checks.py` (none).
- `evaluation/`: `__init__.py`, `assay_format.py` (none).
- `examples/`: `__init__.py`, `spec_references/__init__.py` (none); `ci_configurations.py`, `conversation/__init__.py`, `conversation/instruments/__init__.py` (first line); `intel_asymmetry.py`, `spec_references/pipeline.py` (first line, history); `adversarial_pair.py`, `code_evolution.py`, `game_of_life.py`, `pair_coding.py`, `prisoners_dilemma.py` (F-BUS-6, F-OBS-2), `recursive_decomposition.py`, `conversation/engine.py`, `spec_references/codesynth.py`, `spec_references/ensemble.py`, `spec_references/walkthrough.py` (history).
- `installation/`: `__init__.py`, `home.py` (none).
- `models/`: `deterministic_responder.py`, `model_call.py`, `model_capabilities.py`, `command_line/__init__.py`, `command_line/responder.py`, `ollama/__init__.py`, `ollama/connection.py`, `ollama/introspection.py`, `ollama/responder.py` (none); `ensemble_responder.py` (first line); `token_count.py` (K352), `command_line/stream_parsers.py` (history).
- `testing_support/`: `__init__.py`, `background_task_start.py`, `claude_harness_lines.py`, `claude_token_texts.py`, `exception_repr_sites.py`, `harness_stream_replay.py`, `runtime_faults.py`, `time_budget.py`, `tool_argument_tables.py` (none); `assertions.py`, `tool_arguments.py` (history); `responders.py` (first line, history).
- `tools/`: `file_tools.py`, `image_tools.py`, `shell_tool.py`, `suite.py`, `tool.py`, `tool_arguments.py`, `web_tools.py` (none); `record_tools.py` (first line); `background_tasks.py` (history).
- `topologies/`: `__init__.py` (none); `code_review/__init__.py` (history); `coding_flow/gate.py`, `coding_flow/task.py` (first line); `coding_flow/__init__.py` (a label, and history the pattern does not catch).

The 178 modules of `tests/`, the 115 of `research/`, the 15 of `scripts/` and `conftest.py` meet the same rule: one plain sentence, no history. An `__init__.py` there that holds only a header or a docstring states nothing and is removed; those folders are not packages of the library.

Each module this form adds (`exceptions.py`, `encoding.py`, `utils.py`, `cli/utils.py`, `event/kinds.py`, each errors module, the `bus/`, `event/`, `route/` faces) opens with one plain sentence.

## `py.typed`

`src/substrate/py.typed` stays empty. PEP 561 makes an empty `py.typed` the marker of a package that ships inline types, and defines the text `partial\n` only for stub-only packages that cover part of a library; substrate ships inline types. It is the one exception to the no-empty-files rule, its content fixed by a standard (Architect, answer 6). The structure test's empty-file check exempts this one path.

The two zero-byte `per-turn.md` files, in `examples/manifests/research_sweep.bundle/` and `examples/manifests/best_of_n_verified.bundle/`, are removed (plan, "No empty files"); `tests/test_installed_public_examples.py`, which requires them, changes in the same card.

## What lives outside the package

At the end of pass 1 nothing has left the package. Pass 5 moves the non-library packages out as the plan states (pass 1, "What is not the library leaves the package"), each with its errors module and its `__init__.py`.

## Tooling, as installed

- ruff: the codes the rules name (`N999`, `N818`, `INP001`, `D100`, `D104`, `D400`, `E402`, `PLC0415`) are in `ruff-form.toml`, which extends `pyproject.toml`, since 2026-12-17. A card runs it on the files it finishes. The card that closes pass 1 moves the codes into `pyproject.toml` and deletes `ruff-form.toml`.
- import-linter contracts: one `layers` contract and seven `forbidden` contracts ("core implementations remain closed to helpers and higher layers"; "general computation imports no adapters, concrete topologies, examples or research"; "production code imports no test support"; "adapters import no product topology, examples or CLI"; "reusable topologies import no examples, research or CLI"; "public package does not import private UI or research"; "examples do not import CLI").
- Structure test `tests/test_structure.py`: installed 2026-12-17. While pass 1 is open its tests are expected failures, so they do not stop a commit; a card runs the file with `--runxfail` on the modules it finishes. The card that closes pass 1 empties `OPEN_REASON`, and every test in it must pass.

At the end of pass 1, so the commit hook passes every card, the tooling carries these exceptions for what this form defers, and no others:

- ruff `[tool.ruff.lint.per-file-ignores]`, `N818` (error name without `Error`), until pass 3 renames the classes by parallel change: `src/substrate/exceptions.py` (`ProducerNotFound`, `SequenceOutOfRange`), `src/substrate/record/exceptions.py` (`UnsupportedFrameVersion`), `src/substrate/producer/exceptions.py` (`EmbeddedRunFailed`, `InnerRootRequired`), `src/substrate/models/exceptions.py` (`IntrospectionUnavailable`, `ContextLengthUnknown`, `ProviderRateLimited`), `src/substrate/tools/exceptions.py` (`ToolCancelled`).
- Structure test, until pass 5 moves the packages out: the pass-5 packages (`cli`, `conformance`, `evaluation`, `examples`, `installation`, `models`, `testing_support`, `tools`, `topologies`) are excluded from the check that every error subclasses `SubstrateError` and from the check that the top level holds only the library; their errors modules still count for "every `Exception` subclass is defined in an errors module".
- Structure test, permanent: `src/substrate/py.typed` is exempt from the empty-file check; directories holding only `__pycache__` are ignored.
- `PLC0415` (import inside a function): one ignore, permanent, for `src/substrate/models/ollama/connection.py`. It imports `httpx` in `post_chat`, `stream_chat` and `show_model`; `pyproject.toml` declares `httpx` only in the `openai-compat` and `dev` extras, so the package must load without it (rule 9's exception). Every other case moves to the module top in pass 1, and none closes a cycle, by the imports of each target:
  - `trigger/context.py:43` `from ..route import Slot`: `route` imports only `utils`, nothing from `trigger`.
  - `trigger/__init__.py:41–49`: removed with the `__getattr__`, as in "Package faces".
  - `conformance/record_checks.py:30` `from ..record import locking` and `:143` `from .performance import measure_append_rate`: neither `record.locking` nor `conformance/performance.py` imports `record_checks`.
  - `models/command_line/responder.py` lines 38, 101, 116, 205 (`.stream_parsers`) and 75–76, 113–114, 202, 211 (stdlib `errno`, `shutil`, `asyncio`, `signal`): `stream_parsers.py` does not import `responder`.
  - `topologies/coding_flow/gate.py:104–106` (three stdlib imports).
  - `cli/_common.py:137–138`, `cli/install.py:19`, `cli/tail.py:48`, `tools/file_tools.py:91, 92, 109`, `tools/shell_tool.py:42, 43, 64` (ten stdlib imports).
  - `record/locking.py:29, 55` and `record/record_writer.py:59, 152` (`fcntl`, which Windows lacks): at the module top inside `try`/`except ImportError`, as the standard library's `mailbox.py` does.
  - `tools/image_tools.py:24` `from substrate.record.blobstore import BlobStore`, and lines 26–27, 91–92 (stdlib `subprocess`, `tempfile`): `record` imports nothing from `tools`, and no import-linter contract forbids `tools` → `record`.
  - `examples/adversarial_pair.py:114–115` (`models.deterministic_responder`, `models.ollama.responder`): neither imports `examples`; the "adapters import no product topology, examples or CLI" contract forbids only the reverse direction; `models/ollama/` imports only the stdlib at module top.
- `E402` (import not at the top): one `noqa`, until pass 4 reorders the entry points: the foot of `cli/__init__.py`, which imports the command modules after `main` because each registers on it. Outside the package, a script or test that puts a folder on `sys.path` before it imports from there keeps its `noqa` (`research/scripts/`, `scripts/gen_fixture_records.py`, `tests/scripts/test_wrap_typescript.py`). The three in `tests/record/test_inspect.py` (lines 241, 242, 277) have no such reason and move to the top.
- The codes of rules 11 to 21, since 2026-12-18. `src/substrate` passes all but three today, so the rest are in `ruff-form.toml` and every card is checked by them.
  - The three `src/substrate` breaks, and the pass that mends and turns on each: `ANN401` (188 findings), pass 2; `SLF001` (37, of which 15 in `bus.py` and 14 in `runtime/`) and `FBT001` (40, of which 21 in `cli/` and 17 in `examples/`), pass 3 for the library and pass 4 for `cli/` and `examples/`.
  - Outside the package, 35 findings in 21 files are ignored by tree until pass 5: `N801`, `N802`, `N806`, `RUF012`, `PT011` in `tests/`; `N802`, `N806`, `PLW0603`, `ASYNC230`, `PT011` in `research/`; `ASYNC230` in `scripts/`.
- `ruff-form.toml` does not apply `INP001`, `PLC0415` or `N818` to `tests/`, `research/`, `scripts/` and `conftest.py`: they are not the package, and they import inside functions on purpose (import-order tests, optional dependencies such as `swebench`).
- Commit hook and CI: the commit hook is `.githooks/pre-commit` (it runs `scripts/format_staged.sh` and `scripts/strip_comments.py --check`, among others); the repository has no `.pre-commit-config.yaml`. CI (`.github/workflows/ci.yml`) runs `ruff check`, `ruff format --check` and `lint-imports`.
