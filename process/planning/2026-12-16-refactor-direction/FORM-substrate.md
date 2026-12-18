# Form of substrate

*Filled from `standards/python-form.md`. The rules there apply unchanged; this file holds only the facts of substrate as it must stand at the end of pass 1 of `PLAN-2026-12-16-refactor-direction-r4.md`. Facts taken from branch `pass1-run2`, the source as it stood before any refactor card. Every agent on substrate reads this file before writing a plan, a card or code. Each placement names the rule it follows; what the rules do not decide is listed at the end, with the facts, and not chosen.*

## The package

- Import name: `substrate`, at `src/substrate/`.
- Size: large — one subpackage per area (rule 4).
- The areas, one subpackage each, named for its domain (rule 4):
  - `producer/` — the Producer declaration, its body types, the embedded inner run, the `on_failure` wrapper.
  - `event/` — `Event`, `ProducerRef`, `BlobRef`, `Subscription` and the envelope functions.
  - `bus/` — `Bus`, the append cycle.
  - `view/` — the `View` declaration and the standard Views.
  - `predicate/` — `Predicate` and `completed`.
  - `trigger/` — Trigger declarations, firing policies, `Ctx` and the trigger context.
  - `route/` — `Slot` and `Route`.
  - `termination/` — `TerminationPolicy` and its recipes.
  - `topology/` — `Topology`, `Fragment`, `Initial`, `TopologyBuilder`, `Join`, the registration set.
  - `record/` — the run record: writer, reader, framing, canonical encoding, blobs, locking, live follower, sidecars, read model, replay, projections.
  - `runtime/` — unchanged in pass 1; pass 3 dissolves it into the parts and the private machinery under `Topology.run()` (plan, pass 1 "When", pass 3).
- The modules the whole library shares, at the top beside the areas (rule 4):
  - `exceptions.py` — the library's errors, base class `SubstrateError` (rule 6).
  - `utils.py` — helpers several areas call: `kebab`, `always`, `describe_error` (rules 4, 7; see "Not decided by the rules", item 1).
- Non-library packages that stay at the top until pass 5 moves them out (plan, pass 1 "When", pass 5): `cli/`, `examples/`, `models/`, `tools/`, `topologies/`, `testing_support/`, `conformance/`, `installation/`, `evaluation/`, and `__main__.py`, which goes with the command line.
- Nothing else sits at the top but `__init__.py`, `py.typed` and the entries above. `_support/` is gone (rule 7).

## The target tree

Every folder and module, by name. The structure test reads this block. The packages that stay until pass 5 are listed as folders only.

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
    failure.py
  event/
    __init__.py
    event.py
  bus/
    __init__.py
    bus.py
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
    exceptions.py
    encoding.py
    blobstore.py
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
  installation/
  models/
  testing_support/
  tools/
  topologies/
```

How the tree comes from today's files:

- `bus.py`, `event.py`, `route.py` become the packages `bus/`, `event/`, `route/`; each module keeps its file name inside its package (rule 4: every area a subpackage; see "Not decided", item 2). The import paths `substrate.bus`, `substrate.event`, `substrate.route` keep working, because each package's `__init__.py` re-exports the names (rule 5).
- Every `__init__.py` in the library parts imports the part's public names and lists them in `__all__` (rule 5). Today `predicate/`, `producer/`, `topology/`, `view/`, `termination/`, `trigger/` already do; `record/__init__.py`, `record/projections/__init__.py` and `runtime/__init__.py` hold a docstring only and gain imports and `__all__`.
- No module in the library parts carries a leading underscore (rule 2). `cli/_common.py` sits in a pass-5 package and is left there.
- `py.typed` is zero bytes today; it carries `partial` or is generated at build time (plan, pass 1, "Zero-byte files").

## Placement of today's `_support/`

`_support/` is a catch-all named for a kind of code; rule 7 bans it. Each piece goes as follows. "Callers" are the modules under `src/substrate` that import it on `pass1-run2`.

`_support/errors.py` (rule 6):

| Piece | Callers / raisers | Goes to | Rule |
| --- | --- | --- | --- |
| `SubstrateError` | base of all | `exceptions.py` | 6 |
| `ReentrantAppendError` | raised in `bus.py` | `exceptions.py` | 6 |
| `InputTypeError` | raised in `record/inputs.py` and `runtime/producer_input.py` | `exceptions.py` (raised by two areas, so not the record's own) | 6 |
| `FrameTooLargeError`, `TornFrameError`, `SegmentDamagedError` | raised in `record/framing.py` | `record/exceptions.py` | 6 |
| `CRCMismatchError` | raised in `record/framing.py`, `record/record_reader.py`, `record/blobstore.py` | `record/exceptions.py` | 6 |
| `RecordIncompleteError` | raised in `record/read_model.py`, `record/replay.py` | `record/exceptions.py` | 6 |
| `RecordGapError` | raised in `record/record_reader.py` | `record/exceptions.py` | 6 |
| `UnsupportedFrameVersion` | raised in `record/read_model.py` | `record/exceptions.py` | 6 |
| `FsyncError` | raised in `record/record_writer.py` | `record/exceptions.py` | 6 |
| `BusLockedError`, `UnsupportedPlatformError` | raised in `record/locking.py` | `record/exceptions.py` | 6 |
| `ProducerNotFound` | raised in `record/read_model.py`, `record/projections/provenance.py` | `record/exceptions.py` | 6 |
| `SequenceOutOfRange` | raised in `record/projections/provenance.py` | `record/exceptions.py` | 6 |
| `describe_error` | `__init__.py`, `bus.py`, `topology/definition.py`, five `runtime/` modules, `topologies/coding_flow`, `topologies/tool_loop/tool_runner.py` | `utils.py` (a helper, not an error; called by several areas) | 4, 7 |

Errors defined outside `_support/` today:

| Class | Defined in | Goes to | Rule |
| --- | --- | --- | --- |
| `NonCanonicalValueError` | `_support/encoding.py` | `record/exceptions.py` (raised only by the canonical encoding, which goes to `record/`) | 6 |
| `ReplayError` | `record/replay.py` | `record/exceptions.py` | 6 |
| `RegistrationError` | `topology/registration.py`; raised in `topology/definition.py`, `runtime/execution.py`, `runtime/external_event.py`, `examples/conversation/engine.py` | `exceptions.py` | 6 |
| `RecordNotAtRestError` | `runtime/external_event.py` | see "Not decided", item 4 | — |
| `EmbeddedRunFailed`, `InnerRootRequired` | `producer/embedded.py` | see "Not decided", item 4 | — |
| `IntrospectionUnavailable`, `ContextLengthUnknown`, `ProviderRateLimited`, `ProviderStatusError`, `HarnessStreamError` | `models/` | stay with `models/` until pass 5 | plan, pass 5 |
| `ToolCancelled` | `tools/tool.py` | stays with `tools/` until pass 5 | plan, pass 5 |
| `ScoringError` | `examples/conversation/instruments/scoring.py` | stays with `examples/` until pass 4 and 5 | plan, passes 4, 5 |

`_support/encoding.py`: the canonical encoding (`to_canonical_builtins`, `canonical_bytes`, `sha256_hex`, `content_hash`, `SafeCanonical`, `safe_raw`, `try_canonical`) goes to `record/encoding.py`. The plan places the canonical encoding in `record/` (pass 1, "Inside each part"); `encoding` names a concern, not a kind of code, so rule 7 does not ban it (rule 4: one module per concern). Its error goes to `record/exceptions.py` (rule 6).

`_support/limits.py` (rule 7, each constant in the module it configures):

| Constant | Callers | Goes to |
| --- | --- | --- |
| `SEGMENT_MAX_BYTES` | `record/record_writer.py` | `record/record_writer.py` |
| `FRAME_MAX_BYTES` | `record/framing.py` | `record/framing.py` |
| `BLOB_THRESHOLD_BYTES` | `__init__.py`, `runtime/external_event.py`, `runtime/payload_resolution.py`, `runtime/producer_input.py`; tests | `record/blobstore.py` (it sets when a payload goes to the blob store) |
| `POLL_INTERVAL_MS` | `record/live.py` | `record/live.py` |
| `BUDGET_US`, `HYSTERESIS_K` | `runtime/execution.py`; `testing_support/time_budget.py` | `runtime/execution.py` |
| `JSON_SAFE_INT_MAX`, `JSON_SAFE_INT_MIN` | `_support/encoding.py` | `record/encoding.py` |
| `INITIAL_TRIGGER_ID` | `record/read_model.py`, `record/projections/narration.py`, `runtime/run_start.py` | see "Not decided", item 5 |
| `ADMISSION_BOUND`, `FSYNC_INTERVAL_MS`, `SIDECAR_FLUSH_MS`, `WRITER_STATS_INTERVAL_MS` | none | see "Not decided", item 6 |

`_support/names.py`:

| Piece | Callers | Goes to | Rule |
| --- | --- | --- | --- |
| `ProducerKind` | `producer/definition.py`, `runtime/lifecycle_events.py` | `producer/definition.py` | 7 |
| `TriggerId` | `trigger/definition.py` | `trigger/definition.py` | 7 |
| `RouteId` | `route.py` | `route/route.py` | 7 |
| `ViewName` | `view/definition.py`, `view/standard.py`, `__init__.py`, `conformance/`, `examples/`, `topologies/` | `view/definition.py` | 7 |
| `InstanceId`, `ContentHash`, `CanonicalValue` | `runtime/lifecycle_events.py` only | `runtime/lifecycle_events.py` | 7 |
| `_wire_kind` | `topology/definition.py` only | `topology/definition.py` | 7 |
| `kebab` | `producer/definition.py`, `route.py`, `trigger/definition.py`, `view/standard.py`, `examples/spec_references/pipeline.py` | `utils.py` | 4, 7 |
| `always` | `trigger/definition.py`, `topology/definition.py` | `utils.py` | 4, 7 |

`_support/contracts.py` (rule 4, each type with the area whose concern it states):

| Piece | Callers | Goes to |
| --- | --- | --- |
| `ProducerShape`, `ProducerFactory`, `EmbeddedShape` | `topology/registration.py`, `topology/definition.py` | `producer/definition.py` |
| `ViewShape` | `topology/registration.py`, `runtime/run_start.py`, `record/projections/provenance.py`, `conformance/performance.py` | `view/definition.py` |
| `TriggerContext` | `bus.py`, `runtime/trigger_firing.py`, `topology/join.py`, `topology/registration.py` | `trigger/context.py` |

`_support/kinds.py`: `InvalidReason` names why a value failed canonical encoding (`SafeCanonical.reason`) and goes to `record/encoding.py` (rule 7). The rest — `VOCAB_VERSION`, `RESERVED_PREFIX`, the twelve lifecycle kind strings, `LIFECYCLE_SCHEMA_VERSION`, `LIFECYCLE_KINDS`, `is_reserved`, `RunStatus`, `RunFailureReason`, `FAILURE_KINDS`, `RunPhase` — see "Not decided", item 3.

## Errors

- Base class: `SubstrateError`, in `substrate/exceptions.py`, re-exported from `substrate/__init__.py` (rule 6). Also there: `ReentrantAppendError`, `InputTypeError`, `RegistrationError`.
- Areas with errors of their own, each in `{area}/exceptions.py`: `record/exceptions.py` — `FrameTooLargeError`, `TornFrameError`, `CRCMismatchError`, `SegmentDamagedError`, `RecordIncompleteError`, `RecordGapError`, `UnsupportedFrameVersion`, `FsyncError`, `BusLockedError`, `UnsupportedPlatformError`, `ProducerNotFound`, `SequenceOutOfRange`, `ReplayError`, `NonCanonicalValueError`. Each subclasses `SubstrateError` except `NonCanonicalValueError`, which subclasses `ValueError` today. All are re-exported from `substrate/__init__.py` where they are today.
- Names without the `Error` suffix: see "Not decided", item 7.

## Internal code

- Internal subpackages (rule 2): none.
- No public module in the library parts carries a leading underscore. `_support/` is removed, not renamed.

## Layers

From the `layers` contract in `pyproject.toml` ("building blocks: preserve the mapped dependency layers"), with each moved module renamed and `_support` replaced by the two shared modules as the bottom layer (rules 6, 9). `|` separates independent siblings, `:` siblings that may import each other, as today.

1. `substrate.cli`
2. `substrate.conformance | substrate.testing_support.assertions`
3. `substrate.record.projections | substrate.record.replay`
4. `substrate.producer.embedded | substrate.topology.join | substrate.termination.recipes | substrate.view.standard | substrate.producer.failure | substrate.installation.home | substrate.evaluation.assay_format`
5. `substrate.bus.bus : substrate.event.event : substrate.route.route : substrate.trigger.context : substrate.trigger.definition : substrate.predicate.definition : substrate.producer.definition : substrate.view.definition : substrate.termination.policy : substrate.topology.builder : substrate.topology.definition : substrate.topology.registration : substrate.record.encoding : substrate.record.exceptions : substrate.record.blobstore : substrate.record.framing : substrate.record.inputs : substrate.record.live : substrate.record.locking : substrate.record.read_model : substrate.record.record_reader : substrate.record.record_writer : substrate.record.sidecar : substrate.runtime`
6. `substrate.exceptions : substrate.utils`

The `forbidden` contracts keep their meaning; in each, `substrate._support` is replaced by `substrate.exceptions` and `substrate.utils`, and `substrate.bus`, `substrate.event`, `substrate.route` keep their names as packages.

## Paths consumers import that must keep working

`../substrate-ui` imports these 47 paths (`git grep` of `from|import substrate…` over tracked `.py`, excluding `_deprecated/`, `runs/`, `process/`; count of import lines in brackets). Each keeps working until pass 5 moves substrate-ui's imports; a moved module's old path stays as a re-export until then, and pass 6 removes the re-export (plan, "Working throughout").

- `substrate` (274) — the package face; it keeps every name it exports today, among them `read_record`, `describe_error`, `substrate_home`, `all_divergences`, `first_divergence`, `narrate`, `read_range`, `run_name`, `current_record_root`.
- Library parts: `substrate.event` (1; imports `Subscription`), `substrate.trigger` (1; imports `PerEvent`, `Ctx`), `substrate.topology.definition` (1), `substrate.termination.recipes` (5), `substrate.record.record_reader` (1), `substrate.record.replay` (4), `substrate.runtime.lifecycle_events` (1). None moves in pass 1 except that `substrate.event` becomes a package; its `__init__.py` re-exports `Subscription` (rule 5).
- Non-library packages, unchanged in pass 1:
  - `substrate.cli.interpreter` (3)
  - `substrate.evaluation.assay_format` (1)
  - `substrate.examples.best_of_n_verified` (6), `substrate.examples.fanout_review` (5), `substrate.examples.research_sweep` (7)
  - `substrate.installation.home` (16)
  - `substrate.models.command_line.responder` (7), `substrate.models.command_line.stream_parsers` (6), `substrate.models.deterministic_responder` (60), `substrate.models.model_call` (16), `substrate.models.model_capabilities` (7), `substrate.models.ollama.connection` (3), `substrate.models.ollama.responder` (24), `substrate.models.token_count` (8)
  - `substrate.testing_support` (4), `.assertions` (11), `.background_task_start` (1), `.calculator` (23), `.claude_harness_lines` (1), `.claude_token_texts` (1), `.exception_repr_sites` (1), `.harness_stream_replay` (1), `.responders` (22), `.time_budget` (2), `.tool_argument_tables` (2), `.tool_arguments` (23)
  - `substrate.tools` (2), `.background_tasks` (24), `.file_tools` (1), `.record_tools` (3), `.shell_tool` (5), `.suite` (18), `.tool` (28), `.tool_arguments` (10)
  - `substrate.topologies.best_of_n` (1), `substrate.topologies.code_review` (6), `substrate.topologies.tool_loop.events` (21), `.model_step` (1), `.tool_runner` (2), `.topology` (1)

substrate-ui imports nothing from `substrate._support`. substrate's own tests import `substrate._support` on 116 lines; they change with the cards that move what they name.

## What lives outside the package

At the end of pass 1, nothing has left the package. The non-library packages stay under `src/substrate/` until pass 5, which moves them as the plan states (pass 1 "What is not the library leaves the package"): examples to a top-level `examples/` folder, not installed; the command line and `__main__.py` to their own package with a console-script entry point; `models/` and `tools/` to integration packages; `topologies/` to a package built on the library; `testing_support/` and `conformance/` to a testing package; `installation/` and `evaluation/` with the command line and the research code that use them.

## Tooling, as installed

- ruff `extend-select` includes `N`, `D`, `INP`, `E402`, `PLC0415`, `TID`: no. On `pass1-run2`, `[tool.ruff.lint] extend-select = ["BLE", "S", "W505"]`.
- import-linter contracts: one `layers` contract ("building blocks: preserve the mapped dependency layers") and seven `forbidden` contracts ("core implementations remain closed to helpers and higher layers"; "general computation imports no adapters, concrete topologies, examples or research"; "production code imports no test support"; "adapters import no product topology, examples or CLI"; "reusable topologies import no examples, research or CLI"; "public package does not import private UI or research"; "examples do not import CLI").
- Structure test: `tests/test_structure.py`, reading the target tree above: no; the file does not exist on `pass1-run2`.
- All three run in the commit hook and CI: no. CI (`.github/workflows/ci.yml`) runs `ruff check`, `ruff format --check` and `lint-imports`; the repository has no `.pre-commit-config.yaml`.

## Not decided by the rules

1. **`utils.py` at the top against the Architect's direction.** Rules 4 and 7 place a helper that several areas call in a top-level `utils.py`; `kebab` (4 areas), `always` (2), `describe_error` (bus, topology, runtime, topologies, the package face) qualify. DIRECTIONS item 26 says no module named `utils` exists at the root. The rules and the direction disagree; the form lists `utils.py` by the rules.
2. **Module names inside `bus/`, `event/`, `route/`.** Rule 4 makes each a subpackage; no rule names the module inside. The tree keeps today's file names (`bus/bus.py`, `event/event.py`, `route/route.py`). The plan leaves "exact names of private modules within a part" to the card writer.
3. **The lifecycle vocabulary in `_support/kinds.py`.** Rule 7 puts a constant in the module it configures. The kind strings name the Structs in `runtime/lifecycle_events.py`; `RunStatus`, `RunPhase`, `RunFailureReason` describe the run, today in `runtime/`. Their callers span `bus.py`, `predicate/definition.py`, `view/standard.py`, `producer/embedded.py`, eight `record/` modules, nine `runtime/` modules, `topology/definition.py`, `cli/`, `conformance/`, `examples/`. Pass 2 moves the lifecycle kinds beside `Event` (plan, pass 2). Placing them in `runtime/` in pass 1 and moving them again in pass 2 moves them twice, which the plan avoids for `runtime/` (pass 1 "When"); placing them in `event/` in pass 1 does part of pass 2's work. The rules do not choose between these.
4. **Errors inside `runtime/` and `producer/embedded.py`.** Rule 6 puts `RecordNotAtRestError` (`runtime/external_event.py`), `EmbeddedRunFailed` and `InnerRootRequired` (`producer/embedded.py`) in an errors module. The plan says `runtime/` and `embedded.py` stay where they are through passes 1 and 2, and pass 3 replaces the external-event path and the embedded machinery (pass 6 removes them). Moving the three classes is within rule 6; whether "stays where it is" forbids moving classes out of those files is not decided by the rules. `RecordNotAtRestError` subclasses `RuntimeError`, `InnerRootRequired` subclasses `ValueError`, not `SubstrateError`.
5. **`INITIAL_TRIGGER_ID`.** It is the trigger id of the `Initial` declaration (`topology/definition.py`); its callers are `record/read_model.py`, `record/projections/narration.py`, `runtime/run_start.py`. Rule 7 says the module it configures; that module is `topology/definition.py` or `trigger/definition.py`, and the rules do not say which.
6. **The four unused constants.** `ADMISSION_BOUND`, `FSYNC_INTERVAL_MS`, `SIDECAR_FLUSH_MS`, `WRITER_STATS_INTERVAL_MS` have no caller in `src/substrate`. Rule 7 has no module that they configure today. Pass 1 changes no behavior; the rules do not say whether a constant with no caller goes or moves to the module it names (record writer, sidecar).
7. **Error names without `Error`.** Rule 6 requires the suffix; `ProducerNotFound`, `SequenceOutOfRange`, `UnsupportedFrameVersion`, `EmbeddedRunFailed`, `InnerRootRequired`, and in `models/` `IntrospectionUnavailable`, `ContextLengthUnknown`, `ProviderRateLimited` lack it. Pass 1 keeps public names unchanged (plan, pass 1), and the plan's parallel change adds new names beside old ones. Whether pass 1 adds the `Error` names with the old ones as aliases, or a later pass renames them, is not decided by the rules.
8. **`producer/failure.py`.** Comment 14 asks it be "named for what it does, beside Producer". It holds `on_failure`; rule 1 accepts `failure.py`, and the rules give no other name.

## Settled (2026-12-17), for each item above

1. `utils.py` at the top stands (rules 4 and 7; Django, SQLAlchemy). It holds `kebab`. `describe_error` goes to `exceptions.py`, since it formats errors. `always`, the trigger's default predicate, goes to `trigger/`. DIRECTIONS item 26's ban on `utils` came from the first run's error and is superseded by the rules.
2. `bus/bus.py`, `event/event.py`, `route/route.py` stand: a module named for its central type, as `email/message.py`.
3. The lifecycle vocabulary goes to `event/kinds.py` in pass 1: it belongs beside Event, and pass 2 then changes its emitters without moving it.
4. `RecordNotAtRestError`, `EmbeddedRunFailed`, `InnerRootRequired` go to the top `exceptions.py` in pass 1 (rule 6); pass 3 removes them with the forms that raise them.
5. `INITIAL_TRIGGER_ID` goes to `topology/definition.py`, beside `Initial`, which it names.
6. `ADMISSION_BOUND`, `FSYNC_INTERVAL_MS`, `SIDECAR_FLUSH_MS`, `WRITER_STATS_INTERVAL_MS` are deleted once a search of tests, research and substrate-ui finds no user.
7. Error names without `Error` keep their names in pass 1; pass 3 adds the `Error` names and keeps the old ones as deprecated aliases until pass 6.
8. `producer/failure.py` stands: named for what it holds, `on_failure`.
