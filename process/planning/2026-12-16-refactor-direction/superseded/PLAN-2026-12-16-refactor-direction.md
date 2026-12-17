# PLAN: refactor direction from the source notes of 2026-12-16

*2026-12-16. The direction of the next refactor of substrate and substrate-ui. Source: the 32 NOTE comments the Architect left in the code on 2026-12-16 (20 in `substrate/src/substrate/`, 12 in `substrate-ui/`), and scans of both codebases for every instance of each pattern those comments name. The comments are the requirements. The code and the specs are what change.*

## The rule

The parts of substrate are Producer, Event, Bus, View, Predicate, Trigger, Route, TerminationPolicy and the run record. Topology is the arrangement of those parts, and it holds every one of them, the Bus included. Those are the only parts. A concept in the code that is not one of them is removed or folded into the part it belongs to.

## The patterns, every instance, and the fix

### 1. Concepts that are not parts

Named by comments 2, 4, 7, 8, 11, 13 (registration, Fragment, Subscription, subscription index, external event, embedded inner/outer).

The substrate library outside the examples defines 211 classes. By package: `models` 34, `runtime` 32, `record` 26, `_support` 25, `tools` 21, `topologies` 18, `topology` 14, `producer` 8, `trigger` 8, root modules 7, `view` 6, `conformance` 5, `evaluation` 3, `termination` 3, `cli` 1. These are the ones in the core packages that are not a part:

| Concept | Where | Fix |
| --- | --- | --- |
| `Registration`, `Registrable`, `ProducerKindReg`, `TriggerReg`, `RouteReg`, `InitialReg`, `RegistrationError` | `topology/registration.py`; read in 11 files (`bus.py`, `topology/definition.py`, `runtime/execution.py`, `run_manifest.py`, `payload_resolution.py`, `producer_supervisor.py`, `trigger_firing.py`, `run_start.py`, `cli/validate.py`, `__init__.py`) | Remove. The Topology is what runs; its parts are read directly. |
| `Fragment`, `Topology.as_fragment`, `Fragment.namespaced` | `topology/definition.py`; used in 9 files (substrate: `topologies/best_of_n`, `examples/natural_conversation.py`, `examples/fanout_review.py`, `examples/conversation/engine.py`, `_support/kinds.py`; substrate-ui: `build_and_review_runs/topology_fragment.py` and the session prompt fragments) | Remove. Topologies compose with Topologies. |
| `Subscription` | `event.py`; 11 files | Remove. What a View, Trigger or Route listens to is its own `on`. |
| `SubscriptionIndex` | `runtime/subscription_index.py` | Fold into the Bus as its dispatch from an event to the Views, Triggers and Routes that receive it. |
| `ExternalEvent`, `RecordNotAtRestError`, `append_at_rest`, `Runtime.inject_event`, `Runtime.resume`'s external event, `Topology.external` | `runtime/external_event.py`, `runtime/execution.py`; used by 16 files across both repos, among them substrate-ui `session_inputs/interrupt.py`, `session_inputs/append.py`, `turn_execution/dispatcher.py`, `build_and_review_runs/run_table.py` | Remove. Outside input is a Producer, and its events are validated like any other. |
| `EmbeddedSubstrate`, `Embedded`, `EmbeddedInput`, `InnerRootRequired`, `EmbeddedRunFailed`, `EmbeddedShape` | `producer/embedded.py` (261 lines), `_support/contracts.py`; used by `examples/spec_references/codesynth.py`, `conformance/run_checks.py` | Remove the inner/outer machinery. A Topology run inside a Producer is a Producer. |
| `Firing` | `runtime/trigger_firing.py` | Fold into Trigger: firing is the Trigger's. |
| `Emission`, `Lifecycle`, `resolve_pending` | `runtime/payload_resolution.py` | Fold into Event and the Bus's append. |
| `Join` | `topology/join.py` | Fold into Topology. |
| `TopologyBuilder` | `topology/builder.py` | Open question, comment 31. |
| `Ctx`, `TriggerContext` | `trigger/context.py`, `_support/contracts.py` | Two context types for one thing. One. |
| `ProducerShape`, `ViewShape`, `EmbeddedShape` | `_support/contracts.py` | Protocols standing in for the parts. Remove; the parts are the types. |
| `TermContext` | `termination/policy.py` | Fold into TerminationPolicy. |
| `Fingerprint`, `ProducerKindManifest`, `TriggerManifest`, `RouteManifest`, `TopologyManifest` | `runtime/lifecycle_events.py` | A second description of the Topology, written into `RunStarted`. One description: the Topology encodes itself. |
| `RunTerminator`, `ProducerSupervisor`, `OpeningFrame`, `RestoredRun`, `Finalisation`, `FailureTerminal`, `RunResult` | `runtime/` | Machinery of `Topology.run()`; see pattern 2. |

**The established way.** These are middle men and lazy classes: types that only pass the real part's data along. Fowler's catalog names the moves: *Remove Middle Man* and *Inline Class* for `Registration` and the `*Reg` types, `Fragment`, `Subscription`; *Move Function* and *Move Field* for `SubscriptionIndex` into the Bus and `Firing` into the Trigger; *Remove Dead Code* for the external-event and embedded paths once their callers move (refactoring.com/catalog). For outside input as a Producer, the precedent is a push source whose handle exists per run: Akka Streams `Source.queue`, which will "Materialize a `BoundedSourceQueue` … onto which elements can be pushed" (doc.akka.io, Source.queue); an `asyncio.Queue` read by an async generator; Temporal signals, each recorded in workflow history like any other event (docs.temporal.io, workflow message passing). For a Topology run inside a Producer, the precedent is the composite that becomes indistinguishable from an atomic stage once wrapped: Akka `Source.fromGraph(g)` (doc.akka.io, stream composition), Beam's composite `PTransform` with one `expand` method. Airflow is the cautionary case: SubDAG gave the inner graph its own scheduler and job and was deprecated — "SubDAG is deprecated hence TaskGroup is always the preferred choice" (airflow.apache.org, DAGs, TaskGroups vs SubDAGs) — which is the inner/outer machinery comment 13 removes.

### 2. Parts of the Topology placed in the runtime

Named by comments 1, 5, 12 (Bus confused through the runtime; firing is the Trigger's; lifecycle events in the runtime).

`runtime/` holds 14 files and 32 classes. By the part each belongs to:

| File | Belongs to |
| --- | --- |
| `trigger_firing.py` | Trigger |
| `subscription_index.py` | Bus |
| `payload_resolution.py` | Event and Bus |
| `lifecycle_events.py` | Event: the lifecycle kinds are events of the run |
| `external_event.py` | Producer (input) |
| `producer_input.py`, `producer_supervisor.py` | Producer |
| `run_terminator.py`, `run_finalisation.py` | TerminationPolicy |
| `run_manifest.py`, `run_start.py`, `run_result.py`, `execution.py` | Topology and its run |

The Bus reaches into the Runtime's private fields 14 times (`rt._phase`, `rt._last_event`, `rt._final_event`, `rt._stats`, `rt._flush_scheduled`, `rt.terminator`), and the Runtime constructs the Bus (`execution.py:145`). Fix:
- The Bus is a part held by the Topology (comments 2, 3).
- The Bus owns the run's phase and last event itself.
- The Topology runs itself, `Topology.run()` (comment 5).
- What is left of `runtime/` is private machinery under `Topology.run()`: the writer loop, Producer tasks, fsync, locking.

**The established way.** *Move Function* and *Move Field* bring each behavior to the part whose data it uses (refactoring.com/catalog). For the Topology that holds its Bus and runs itself, the precedent is the blueprint and its materialization. Akka Streams: a `RunnableGraph` is "a blueprint, an execution plan"; `graph.run()` allocates new stages and buffers on every call, and "since a stream can be materialized multiple times, the materialized value will also be calculated anew" (doc.akka.io, stream flows and basics). Beam: a `PCollection` "is owned by the specific `Pipeline` object for which it is created", and `pipeline.run()` returns a `PipelineResult` (beam.apache.org programming guide §3.2). Dask: `collection.compute(scheduler=...)` hands the graph to a scheduler chosen by default (docs.dask.org). So `topology.bus` declares the Bus; `topology.run()` materializes a fresh log, sequence counter and staged messages for that run and returns a result; the machinery underneath is private. That answers the open part of comment 3.

### 3. One thing represented twice

Named by comments 2, 6, 12 (registration copy, envelope, lifecycle in runtime).

| Thing | First form | Second form |
| --- | --- | --- |
| Topology | `Topology` | `Registration` and the four `*Reg` types; and again the `*Manifest` types in `RunStarted` |
| Event | `Event` Struct | the envelope dict: `build_envelope`, `from_envelope`, `append_envelope`, in 7 files (`event.py`, `bus.py`, `record/read_model.py`, `record/projections/provenance.py`, `runtime/external_event.py`, `runtime/run_terminator.py`, `runtime/run_start.py`) |
| Lifecycle events | typed Structs in `lifecycle_events.py`, read by `record/read_model.py`, `record/projections/graph.py`, `record/projections/narration.py`, `runtime/run_manifest.py`, `conformance/run_checks.py` | dict literals built at the emit sites in `bus.py` |
| View | `View` declaration (`name`, `make`, `decode`) | the instance `make()` returns, which carries the subscription and `update` |
| Trigger context | `Ctx` | `TriggerContext` |
| Trigger | `Trigger` | `TriggerReg` plus `Firing`'s per-index state |

Fix: one form each. The Event encodes and decodes itself. The emitters use the lifecycle Structs. The View is one object. The Trigger carries its own firing.

**The established way.** One concept, one representation. Fowler names *Inline Class* for a type that duplicates another, *Combine Functions into Class* for the dict helpers around `Event` (`build_envelope`, `from_envelope`, `append_envelope`), and *Replace Primitive with Object* for the dict payloads that the lifecycle Structs already type (refactoring.com/catalog). msgspec, already the project's encoder, gives a Struct its own encoding and decoding (`msgspec.json.encode` / `decode(type=Event)`), so the Event is its own record form.

### 4. Empty files

Named by comments 17, 19, 28, 29. **The rule: no empty file in either codebase.** An `__init__.py` that holds only a license header or a docstring holds nothing, and counts as empty. A folder is a package only if its `__init__.py` states what the package offers: it imports the package's public parts and lists them in `__all__`. A folder that has nothing to state is not a package; its module moves up a level.

**substrate.**
- **The `__init__.py` files:** 34 in all. 23 hold only a license header or a docstring; 11 have code.
- **The folders:** the library has 43, and 26 of them hold two modules or fewer.
- **The parts:** six are packages with one or two modules each. `predicate/` holds `definition.py`; `view/` holds `definition.py` and `standard.py`; `trigger/` holds `context.py` and `definition.py`; `termination/` holds `policy.py` and `recipes.py`; `producer/` holds `definition.py`, `embedded.py` and `failure.py`; `topology/` holds `builder.py`, `definition.py`, `join.py` and `registration.py`. Meanwhile `bus.py`, `event.py` and `route.py` are single modules.

**substrate-ui.**
- **The `__init__.py` files:** 32 in its source, with the copies inside the `dist-electron*` bundles excluded. 22 are empty, 8 hold a header or docstring, and 2 have code.
- **The session topology:** `topologies/session/` holds 23 of them across 28 folders, and 12 of those folders hold two modules or fewer.
- **The working agreement requires the emptiness:** "`topologies/session/__init__.py` … Empty. Every importer names the module that owns the name it uses" (`WORKING_AGREEMENT.md:284`).

**Other empty files.** Ten more, all zero bytes:
- **substrate:** `src/substrate/py.typed`; `examples/manifests/research_sweep.bundle/per-turn.md` and `best_of_n_verified.bundle/per-turn.md`; two archived logs under `process/archive/root-debris-20260722/`.
- **substrate-ui:** `tools/globalthis_allowed.txt`; `launch/manifests/pair_coding.bundle/per-turn.md`; `scripts/baselines/entries/.gitkeep`; `topologies/session/prompt_assembly/guidance_bundles/shipped/harness/per-turn.md` and `style.md`.

**Fix.**
- **substrate layout:** one module per part at the package root: `producer.py`, `event.py`, `bus.py`, `view.py`, `predicate.py`, `trigger.py`, `route.py`, `termination.py`, `topology.py`, and `record/` for the run record.
- **Packages:** kept only where a folder holds several modules. Each one's `__init__.py` imports and lists its public parts in `__all__`, as httpx and trio do.
- **substrate-ui session folders:** collapse the ones that hold one or two modules. Every remaining `__init__.py` states its package's parts. Replace the working-agreement rule at line 284.
- **Empty bundle files and the empty allow-list:** each either gets the content it stands for or goes, with whatever reads it changed to match.
- **`.gitkeep`:** goes once the folder holds a real file.
- **`py.typed`:** PEP 561's marker file. It takes content (PEP 561 allows the text `partial`), or it is generated at build time.
- **Enforcement:** a commit-hook and CI gate fails on any zero-byte file, and on any `__init__.py` that has no `import` and no `__all__`. That keeps the rule held.

### 5. Names that do not say what the thing is

Named by comments 14, 16, 17, 20, 21, 22, 24.

| Name | What it holds |
| --- | --- |
| substrate `models/` | language-model adapters: Ollama (`ollama/`), command-line agents (`command_line/`), `DeterministicResponder`, `EnsembleResponder`, token counting, rate limits. Docstring says "substrate.agents". |
| substrate `evaluation/` | one module, `assay_format.py`, used by `trigger/`, `record/sidecar.py`, `conformance/performance.py` |
| substrate `conformance/` | the 17 release-gate checks behind `substrate conformance` |
| substrate `producer/failure.py` | `on_failure`, a Producer-body wrapper; used by `topologies/coding_flow`, `examples/research_sweep.py`, `examples/best_of_n_verified.py` |
| substrate `_support/` | errors, encoding, kinds, limits, names, contracts: 25 classes |
| substrate `testing_support/`, `installation/`, `topologies/` beside `topology/` and `examples/` | test helpers, the `install` command, four reusable topologies |
| substrate exceptions | split across `_support/errors.py` (16 classes), `topology/registration.py`, `runtime/external_event.py`, `producer/embedded.py`, `models/` (5), `record/replay.py`, `tools/` |
| substrate-ui `daemon/` | the Python HTTP backend that Electron starts as a child process (`electron/main/daemon_process.ts`) |
| substrate-ui `daemon/drivers/` | HTTP routes for model-CLI login and status. No Driver type exists; a driver is a name string in `topologies/session/model_drivers/roster.py` and `cli_catalog.py`. |
| substrate-ui `launch/` | an application catalog (`catalog.py`, `manifests/`, `builders.py`, `pair_coding.py`, `one_shot_runs.py`), exposed at `/api/applications` and `/api/runs/*` and called by no window code |

Fix:
- **`models/`:** name for language models, organized by provider (comment 20: Ollama and the rest).
- **`evaluation/`:** fold into the package that uses the format.
- **Exceptions:** one exceptions module per package (comment 14).
- **`daemon/`:** named for what it is (comment 21).
- **Drivers:** a driver becomes a modeled thing (comment 22).
- **`launch/`:** leaves substrate-ui (comment 24).

**The established way.** *Rename* (Fowler: *Rename Variable*, *Change Function Declaration*, and by extension modules) so a name says what the thing is. For exceptions, Python practice is one module per package — requests `exceptions.py`, pydantic `errors.py`, httpx `_exceptions.py` re-exported at the top — and PEP 8's one rule: "use the suffix 'Error' on your exception names" (peps.python.org/pep-0008). For an app-owned Python process under Electron, the names in use are backend, server and sidecar: Tauri, "We call this binary a `sidecar`" (v2.tauri.app, sidecar); Electron itself calls it a child process (electronjs.org, process model).

### 6. Entry points away from the thing they start

Named by comments 18, 23.

- **`examples/ci_configurations.py`** holds the zero-argument factory of each substrate example, apart from the example's own module. Each example becomes runnable from its own module: `python -m substrate.examples.<name>`.
- **`electron/main.ts`** is two lines that call `startApplication()` in `electron/main/application.ts`.
- **The window** starts at `web/reveal.html` → `web/window/boot.ts:91`, which mounts `App`.
- **`launch/builders.py`** maps application names to builders in other packages.

**The established way.** Python's `-m` convention: a module run with `python -m package.module` executes its `if __name__ == "__main__":` block, and a package's `__main__.py` "will be executed when the package itself is invoked directly from the command line using the `-m` flag"; such files "are kept short and import functions to execute from other modules" (docs.python.org, `__main__`). Shipped examples: `python -m http.server`; `python -m rich.progress`, `python -m rich.table`, each module its own demo; pytorch/examples, one directory per example with its own `main.py`. Shared flags such as `--model` live once in a parent parser — argparse `parents=` (docs.python.org, argparse) or a stacked Click option decorator. For the Electron entry, see pattern 10.

### 7. Docstrings that restate history

Named by comment 15.

52 files in `substrate/src/` and 14 in `substrate-ui/topologies/` open with docstrings that cite stages, sprints, rounds, section numbers, decisions or amendments. Examples:
- `conformance/performance.py`.
- `runtime/lifecycle_events.py`, whose 40 lines describe a stage plan that never completed.
- `producer/embedded.py`, with 40 lines restating the spec.

Fix: each file opens with one plain sentence saying what it does. History goes to the changelog and the planning record.

**The established way.** PEP 257: "The docstring for a module should generally list the classes, exceptions and functions … that are exported by the module, with a one-line summary of each" and a one-line summary comes first (peps.python.org/pep-0257). History lives in version control and the changelog. The project's own rule already says a file opens with one description.

### 8. substrate-ui built beside the parts instead of from them

Named by comments 29, 30, 31.

- **`topologies/session/predicates.py`:** `phase_is`, `answers_reply`, `turn_open` and `final_reply` are bare functions. No file under `topologies/` imports `Predicate`, and no substrate example does either. With Predicate as a real rule object (comment 10), these become Predicates, as does `completed` in substrate.
- **The session topology:** it is built by `session_topology(config)`, a function returning `Topology(...)` with 8 to 10 Producers, 8 Views, 17 to 20 Triggers and no Routes. Whether a topology is a class, a function or a builder is open, comment 31.
- **The session's input:** it reaches the log through the external path, pattern 1.
- **Composition:** the session composes through Fragment, pattern 1.

**The established way.** For the Predicate as a rule object: the Specification pattern (Evans and Fowler) — `isSatisfiedBy(candidate)`, with `AndSpecification`, `OrSpecification`, `NotSpecification` holding their children (martinfowler.com/apsupp/spec.pdf); Flink CEP conditions, where "multiple consecutive where() clauses lead to their conditions being ANDed" and patterns are named (nightlies.apache.org, Flink CEP); polars and SQLAlchemy expression objects that build an inspectable tree (`pl.col("x") > 3`, `and_()`, `or_()`); PyHamcrest matchers with `matches` and `describe_to`. Each stores its operator, its operands, the inputs it reads and a name, so the rule can be inspected and written into the run record — which a bare function cannot. For comment 31, the class form has a direct precedent and stated trade-off: Keras compares its three styles, "the functional API is higher-level, easier and safer", while "model subclassing provides greater flexibility", and a functional model "is a data structure rather than a piece of code" and so "safely serializable" (keras.io, functional API guide); PyTorch `nn.Module` registers parts assigned in `__init__` so they can be discovered (pytorch.org, `nn.Module`); a frozen dataclass subclass validates in `__post_init__` (docs.python.org, dataclasses). LangGraph keeps a mutable builder and a separate compiled runnable. The choice stays open; these are the implementations to choose from.

### 9. Toy examples

Named by comments 18, 29.

`src/substrate/examples/` holds 14 modules:
- adversarial_pair, best_of_n_verified, code_evolution, debate, fanout_review, game_of_life
- intel_asymmetry, natural_conversation, pair_coding, prisoners_dilemma, recursive_decomposition, research_sweep
- plus `ci_configurations.py` and the shared `conversation/` engine

Four conversation examples are configurations of one engine. No example has its own command line or flags. All but game_of_life call a model, and none lets the user pick one at the command line.

Fix: each example becomes a real topology, its own module with its own command line: choose the model, the rounds, the topic. Add examples that use no LLM, and prompt and turn templating shared by every model-calling topology. Each one is the reference for how a topology is organized (comment 29). These examples are what a person sees on pulling substrate, with substrate-ui private.

**The established way.** Runnable examples per the pattern-6 convention: one module or folder per example, each with `python -m` and its own flags, shared flags from one parent parser. Prompt and turn templating: template files beside the code with a loader — Jinja2 `Environment(loader=PackageLoader("pkg", "templates"))`, `get_template(...).render(...)`, `StrictUndefined` so a missing variable is an error, shared fragments through `{% include %}` (jinja.palletsprojects.com, API); or Microsoft promptflow's `.prompty` file, YAML front matter with typed inputs over a Jinja body (vendor format). Examples with no LLM, each a standard demonstration elsewhere: iterated prisoner's dilemma tournaments (the Axelrod library), Conway's Life and cellular automata, dining philosophers (Akka samples), word count (the first example in Beam, Flink and Kafka Streams), gossip and consensus workloads (Jepsen's Maelstrom), stock-tick and order-book streams (Esper examples), agent-based simulations such as Schelling segregation (Mesa examples), genetic algorithms (DEAP's OneMax), ring and ping-pong benchmarks (Erlang, Akka).

### 10. substrate-ui as an Electron app

Named by comments 21, 23, 25, 32.

The app is an Electron main process (`electron/`), a React renderer (`web/`), and a Python backend (`server.py`, `daemon/`) beside them. Comment 25 asks whether the server side is correctly bounded: the catalog and run routes are served and unused by the window.

Files over 500 lines:
- `web/app/App.tsx` 2,317, one class component
- `electron/service_host/files.ts` 1,198
- `electron/window_host/main.ts` 1,110
- `electron/service_host/search.ts` 895
- `web/editor/EditorArea.tsx` 809
- `web/editor/WorkspaceSearch.tsx` 756
- `web/window/pages/StudioPage.tsx` 719
- `web/window/Dialogs.tsx` 686
- `electron/window_host/requests.ts` 662
- `web/editor/FileTree.tsx` 557

Fix: the standard Electron and React layout, a main/preload/renderer split as in electron-vite or Electron Forge, with `App.tsx` split by feature. Draw the backend boundary at what the window uses.

**The established way.** Electron's process model: one main process, "the application's entry point", preload scripts, and renderers with "no direct access to require or other Node.js APIs" (electronjs.org, process model). electron-vite recommends `src/main/index.ts`, `src/preload/index.ts`, `src/renderer/` (electron-vite.org, project structure); Electron Forge's Vite template uses `main.ts`, `preload.ts`, `renderer.ts` with one Vite config per process. In both, the entry file holds the main-process start and the React renderer sits beside main, not inside it. React: "a component should ideally only be concerned with one thing. If it ends up growing, it should be decomposed into smaller subcomponents" (react.dev, Thinking in React); Vite's React template mounts in `main.tsx` and keeps the UI in `App.tsx`. Fowler's *Extract Class* and *Extract Function* are the moves for `App.tsx` and the other files over 500 lines.

### 11. Scripts and tests

Named by comments 26, 27.

**Scripts.** substrate-ui `scripts/` holds 41 files in one folder. By their own docstrings they fall into five groups:
- commit-hook and CI gates: `check_*`, `baselines/`
- code generation: `gen_*`
- packaging and release: `release.sh`, `fetch-python-runtime.sh`, `install-local-substrate.sh`, `make_icon.py`, `sync-kernel.sh`
- finished one-off studies: `assay_length_drift*`, `language_*`, `add_spdx_headers.py`, `check_layer_plan_rows.py`, `check_shape.py`
- developer helpers: `relaunch.sh`, `read_trace.py`, `run_*`

One test imports a script: `test_parked_session_resumes.py` imports `scripts.gen_parked_session_record`.

**Tests.** substrate-ui `tests/` has 145 files at its top level beside `language/`, `fixtures/` and `orchestration/` (26 subfolders).

Fix: scripts in one folder per group, finished one-offs archived. Tests mirror the source tree. Shared test helpers such as `_damaged_record.py` sit in one support folder.

**The established way.** Scripts: CPython keeps `Tools/` with one subfolder per purpose (`clinic`, `peg_generator`, `scripts`, `wasm`, `buildbot`; CPython `Tools/README`); pip keeps a `noxfile.py` of named sessions (`test`, `lint`, `docs`, `prepare-release`) calling helpers in `tools/`. `[project.scripts]` is for commands shipped to installers, not developer tooling (packaging.python.org). Tests: pytest's Good Integration Practices allow tests outside the package and "strongly" suggest the `src` layout; with the default import mode "your test files must have unique names" (docs.pytest.org, goodpractices). A tree that mirrors the source keeps the names unique and shows which code each test covers.

### 12. The CLI

Named by comment 16.

The substrate CLI has `run`, `validate`, `inspect`, `narrate`, `tail`, `replay`, `resume`, `stats`, `conformance` and `install`. The substrate-ui backend does not run it as a command. The fix ties to pattern 9: the CLI becomes how a person runs and explores substrate, starting with the examples.

**The established way.** A library's command line as the way to try it: `python -m http.server`, `python -m rich`. The examples' `python -m` entries (pattern 6) are that surface; the CLI's own verbs read the run records they produce.

## The comments and the pattern each one names

| # | File | Pattern |
| --- | --- | --- |
| 1 | substrate `bus.py` | 1, 2 |
| 2 | substrate `topology/registration.py` | 1, 3 |
| 3 | substrate `topology/definition.py` (Topology holds the Bus) | 2 |
| 4 | substrate `topology/definition.py` (Fragment) | 1 |
| 5 | substrate `runtime/trigger_firing.py` | 2 |
| 6 | substrate `event.py` (envelope) | 3 |
| 7 | substrate `event.py` (Subscription) | 1 |
| 8 | substrate `runtime/subscription_index.py` | 1 |
| 9 | substrate `view/definition.py` | 2, 3 |
| 10 | substrate `predicate/definition.py` | 8 |
| 11 | substrate `runtime/external_event.py` | 1 |
| 12 | substrate `runtime/lifecycle_events.py` | 2, 3 |
| 13 | substrate `producer/embedded.py` | 1, 7 |
| 14 | substrate `producer/failure.py` | 5 |
| 15 | substrate `conformance/performance.py` | 5, 7 |
| 16 | substrate `cli/__init__.py` | 12 |
| 17 | substrate `evaluation/__init__.py` | 4, 5 |
| 18 | substrate `examples/__init__.py` | 6, 9 |
| 19 | substrate `runtime/__init__.py` | 4 |
| 20 | substrate `models/__init__.py` | 5 |
| 21 | substrate-ui `daemon/__init__.py` | 5, 10 |
| 22 | substrate-ui `daemon/drivers/routes.py` | 5 |
| 23 | substrate-ui `electron/main.ts` | 6, 10 |
| 24 | substrate-ui `launch/__init__.py` | 5 |
| 25 | substrate-ui `launch/catalog.py` | 10 |
| 26 | substrate-ui `scripts/add_spdx_headers.py` | 11 |
| 27 | substrate-ui `tests/_damaged_record.py` | 11 |
| 28 | substrate-ui `topologies/__init__.py` | 4 |
| 29 | substrate-ui `topologies/session/__init__.py` | 4, 8, 9 |
| 30 | substrate-ui `topologies/session/predicates.py` | 8 |
| 31 | substrate-ui `topologies/session/topology_definition.py` | 8 |
| 32 | substrate-ui `web/app/App.tsx` | 10 |

## Open questions in the comments

These the comments ask rather than settle:
- **Comment 31:** is a topology a class (`SessionTopology(Topology)`), a function returning a Topology, or built with the builder?
- **Comment 3:** answered in pattern 2 by the blueprint-and-materialization precedent: the Topology declares the Bus, and each `run()` creates that run's log, sequence counter and staged messages.
- **Comment 18:** refactor first, or build the examples first?

## Order of work

Per `process/planning/2026-12-14-core-architecture-refactor/NOTE-2026-12-16-attempt-closed-bottom-up-next.md`: one folder at a time from the leaves of the import graph. Each sprint touches at most two files, its tests pass, and it is committed before the next starts. In the order the import graph allows:

1. **Event** (pattern 3: the envelope goes; the lifecycle kinds move beside Event and their emitters use the Structs).
2. **Predicate** (pattern 8: a rule object; `completed` converted).
3. **View** (pattern 3: one object), **Route**, **Trigger** (pattern 2: firing moves in; `Ctx` and `TriggerContext` become one).
4. **Producer** (pattern 1: input as a Producer; embedded machinery removed).
5. **Bus** (patterns 1 and 2: the dispatch table folds in; the Runtime back-reference goes).
6. **Topology** (patterns 1, 2, 3: holds the Bus; Registration, Fragment, Join, Subscription and the manifests go; `Topology.run()`).
7. **The runtime remainder** becomes private machinery; the package layout and `__init__.py` files follow pattern 4.
8. **Names, docstrings and exceptions** (patterns 5 and 7), folder by folder.
9. **substrate-ui:** the session topology (pattern 8), then the layout (patterns 4, 10, 11), `launch/` and `daemon/` (pattern 5).

The examples (pattern 9) are rebuilt alongside, against each part as it lands.

## Spec text this direction changes

The specs under `substrate/docs/specs/` describe the current shape in places this direction removes, and are amended to match:
- **technical §16:** `Subscription`, `Fragment`, `Topology.as_fragment`, `Topology.external`, `Runtime.run`
- **product F-API-1:** `Fragment`, `Runtime`
- **technical §6.5:** the subscription index as a separate structure
- **design §6.5:** external events without a Producer
- **technical §3.4:** the envelope as a separate form
- **product F-COMP-1 to F-COMP-3 and technical §20:** the inner/outer embedded machinery
- **kernel decision 5 and product F-PRED-1:** the Predicate as a bare callable
