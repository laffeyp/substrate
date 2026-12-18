# PLAN: refactor direction from the source notes of 2026-12-16 — round 4

*2026-12-16, round 4. Supersedes round 3 (`superseded/PLAN-2026-12-16-refactor-direction-r3.md`). Corrected 2026-12-17: every part is a package; the root holds the parts and nothing else; the layout is the established Python library layout, fixed in this plan, not chosen by card writers.*

## The rule

The parts of substrate are Producer, Event, Bus, View, Predicate, Trigger, Route, TerminationPolicy and the run record. Topology is the arrangement of those parts, and it holds every one of them, the Bus included. Those are the only parts. A concept in the code that is not one of them is removed or folded into the part it belongs to.

## How the refactor runs

**By passes.** Each pass changes one concern across the whole codebase and finishes before the next begins. No pass leaves the code half in one state and half in another. A pass ends when its gate holds across everything it covers. Substrate is made right first; substrate-ui adapts at the end.

**Small steps inside a pass.** Per `process/planning/2026-12-14-core-architecture-refactor/NOTE-2026-12-16-attempt-closed-bottom-up-next.md`, a pass moves through the code one folder at a time from the leaves of the import graph. Each step touches at most two files, keeps the tests and run records green, and is committed before the next starts.

**Working throughout.** Three things keep substrate and substrate-ui working during every pass:

- **The safety net.** Three checks stay green at every step:
  - the test suite: 1,481 passed on 2026-12-16;
  - the 17 conformance checks;
  - the committed CI-mode run records.

  A behavior-preserving step must reproduce the records event for event. These are characterization tests in Feathers's sense (*Working Effectively with Legacy Code*).
- **Every path substrate-ui imports keeps working.** substrate-ui imports substrate through 47 distinct module paths, in 171 files (`git grep` of `from|import substrate.<module>` over its tracked Python files, excluding `_deprecated/`, `runs/`, `process/`); the most used is `substrate.models.deterministic_responder`. When a substrate module moves, its old path stays as a re-export until pass 5 moves substrate-ui to the new path; pass 6 removes the re-export.
- **Parallel change for public names that change.** Fowler's "ParallelChange", also called expand–contract, has three steps:
  1. Add the new form beside the old one.
  2. Move the callers to it.
  3. Remove the old form, last, in pass 6.

## Pass 1 — Organization to Python standards (substrate)

Comments 14, 15, 17, 19, 20. Behavior unchanged; public names unchanged. The whole library is organized, including modules that pass 3 later removes, so every file follows one layout and anything that later changes or goes is easy to see.

**No empty files.** The rule is that no file in either codebase is empty. An `__init__.py` that holds only a license header or a docstring holds nothing, so it counts as empty. Every package's `__init__.py` imports the package's public parts and lists them in `__all__`. Every part is a package, whatever its size.

- **The `__init__.py` files:** `src/substrate` tracks 29 (`git ls-files 'src/*__init__.py'`); 18 of them hold no import and no `__all__`. The repository tracks 42 in all.
- **The parts before pass 1:** six were packages with one or two modules each. `predicate/` holds `definition.py`; `view/` holds `definition.py` and `standard.py`; `trigger/` holds `context.py` and `definition.py`; `termination/` holds `policy.py` and `recipes.py`; `producer/` holds `definition.py`, `embedded.py` and `failure.py`; `topology/` holds `builder.py`, `definition.py`, `join.py` and `registration.py`. Meanwhile `bus.py`, `event.py` and `route.py` are single modules.
- **Other zero-byte files:** three tracked: `src/substrate/py.typed`, `examples/manifests/research_sweep.bundle/per-turn.md`, `examples/manifests/best_of_n_verified.bundle/per-turn.md`. `tests/test_installed_public_examples.py` requires every bundle's `per-turn.md` to exist, and changes with the card that removes them.

**Names that say what the thing is.**

| Name | What it holds | Change |
| --- | --- | --- |
| `models/` | language-model adapters: Ollama (`ollama/`), command-line agents (`command_line/`), `DeterministicResponder`, `EnsembleResponder`, token counting, rate limits; docstring says "substrate.agents" | Named for language models, organized by provider: Ollama and the rest |
| `evaluation/` | one module, `assay_format.py`, imported by 25 files under `research/`, by `pyproject.toml`, and in substrate-ui by `substrate_boundary.py` and `tests/test_assay_report_route.py`; nothing in `src/substrate` imports it | Stays until pass 5, then leaves the package with the research code that uses it |
| `conformance/` | the 17 release-gate checks behind `substrate conformance` | Each file says in one line which check it is |
| `producer/failure.py` | `on_failure`, a Producer-body wrapper; used by `topologies/coding_flow`, `examples/research_sweep.py`, `examples/best_of_n_verified.py` | Named for what it does, beside Producer |
| `_support/` | errors, encoding, kinds, limits, names, contracts: 25 classes | Each piece moves to the part it serves |
| exceptions | split across `_support/errors.py` (16 classes), `topology/registration.py`, `runtime/external_event.py`, `producer/embedded.py`, `models/` (5), `record/replay.py`, `tools/` | Each class in the part that raises it |

**Docstrings.** 54 module docstrings in `src/substrate` cite stages, sprints, rounds, section marks, decisions or amendments (each tracked module's `ast.get_docstring`, matched against `stage [0-9]|sprint [0-9]|§|round [0-9]|decision #|amendment|r[0-9]+:`). Among them:
- `conformance/performance.py`.
- `runtime/lifecycle_events.py`, whose 40 lines describe a stage plan that never completed.
- `producer/embedded.py`, with 40 lines restating the spec.

Each file opens with one plain sentence saying what it does.

**Tests that name the current layout.** `tests/kernel/test_typed_topology.py` asserts the paths `trigger/context.py` and `trigger/definition.py`; `tests/test_installed_public_examples.py` requires each bundle's `per-turn.md`. Each changes in the card that changes what it names.

**The NOTE comments** are ordinary comments. A card moves or removes them like any other line.

**The layout** is `standards/python-form.md` applied to substrate, written out in full in `FORM-substrate.md`; where this section and that file differ, `FORM-substrate.md` governs.

**The layout: the established Python library layout, applied, not invented.** Sources: PyPA's packaging guide (src layout), PEP 8 (internal names take a leading underscore), pytest's "Good Integration Practices" (test layout), package by feature (Brown's package by component; Evans's Modules), and the split of a core library from its integrations, CLI and examples used by `opentelemetry-api`/`-sdk`/`-exporter-*`, `langchain-core`/`-community`/`-openai`, httpx, trio and pip.

- **The package root** `src/substrate/` holds the public face and one package per part, nothing more:
  - `__init__.py`: the public API, re-exporting each part's public names and the library's errors.
  - `exceptions.py`: the library's error hierarchy, `SubstrateError` and the errors it raises, re-exported from `__init__.py` (requests `exceptions.py`, click `exceptions.py`, SQLAlchemy `exc.py`).
  - `utils.py`: helpers several parts call.
  - `py.typed`.
  - `producer/`, `event/`, `bus/`, `view/`, `predicate/`, `trigger/`, `route/`, `termination/`, `topology/`, `record/`.
- **Inside each part:** `__init__.py` states the part's public names in `__all__`; each module is named plainly for the concern it holds (PEP 8). A leading underscore marks only what no caller outside the package imports. A part's errors, limits, ids and helpers live in its own private modules; the canonical encoding is part of `record/`.
- **No catch-all module** — `limits`, `constants`, `names`, `utils`, `helpers`, `common`, `support`, `misc` — at the root or for several parts. Errors are the exception the established practice makes: one errors module for the library (`exceptions.py`), and one per subpackage that has its own errors (`record/exceptions.py`, as SQLAlchemy's `orm/exc.py`). That is the junk-drawer anti-pattern: coincidental cohesion (Stevens, Myers, Constantine, *Structured Design*, 1974), against the Common Closure Principle (Martin) and information hiding (Parnas, 1972). A constant lives at module level in the module it configures (PEP 8); a helper lives with its callers.
- **What is not the library leaves the package:**
  - Examples: a top-level `examples/` folder in the repository, not installed.
  - The command line: its own package with a console-script entry point; `__main__.py` goes with it.
  - The language-model adapters and the tools: separate integration packages.
  - The ready-made topologies: a separate package built on the library.
  - The testing support and the conformance suite: a separate testing package.
  - The installation helpers and the evaluation formats: with the command line and the research code that use them.
- **Tests** mirror the source: `tests/producer/`, `tests/bus/`, and so on.
- **When.** Pass 1 makes the parts packages and moves every piece of `exceptions.py`, `limits.py`, `names.py` and `encoding.py` into the part that uses it, emptying the root of modules named for kinds of code. `runtime/` and `embedded.py` stay where they are through pass 1 and 2: pass 3 dissolves `runtime/` into Trigger, Bus, Producer, TerminationPolicy and the private machinery under `Topology.run()`, and replaces `embedded.py` with the Topology run inside a Producer (pass 6 removes the old form). Moving them in pass 1 would move them twice. The non-library packages move out in pass 5, together with the substrate-ui imports that name them, because every path substrate-ui imports keeps working until then (direction: both keep working throughout); until pass 5 they stay where they are, and the old paths substrate-ui imports stay as re-exports. At the end of pass 5 the root is exactly the list above.
- **Built so far and wrong:** cards 125–128 folded `predicate/`, `producer/`, `view/`, `trigger/` into single files; cards 001–006 and 049 created `exceptions.py`, `limits.py`, `names.py`, `encoding.py`, `embedded.py` at the root. Pass 1 undoes both. Card 485 (`assay_format.py` to the root) and the cards that retarget to it (487–498, 621, 622) are withdrawn.
- **Zero-byte files:** each gets the content it stands for or goes. `py.typed` carries the text PEP 561 allows (`partial`), or is generated at build time.

**The established way.**
- **Moves and renames:** Fowler's *Move Function*, *Move Field* and *Rename*, (refactoring.com/catalog).
- **Packages:** an `__init__.py` that states the package's surface, as httpx re-exports its public names under one `__all__` and trio's `_core/__init__.py` states its namespace and re-exports from private submodules.
- **Exceptions:** the library's hierarchy in one errors module, re-exported from the package (httpx `_exceptions.py`, requests, click, SQLAlchemy `exc.py`); a subpackage with its own errors keeps them in its own errors module. PEP 8: "use the suffix 'Error' on your exception names".
- **Docstrings:** PEP 257, a one-line summary first.

**Gate.** Four conditions:
- `src/substrate/` holds the parts and nothing else, checked in the commit hook and CI against the list above.
- No zero-byte file exists, and every `__init__.py` has an `import` and an `__all__`. Both are checked in the commit hook and CI.
- Every module docstring opens with one plain sentence.
- The tests, the conformance checks and the run records are unchanged.

## Pass 2 — One representation of each thing (substrate)

Comments 2, 6, 9, 12. Internal; public names unchanged.

| Thing | First form | Second form |
| --- | --- | --- |
| Event | `Event` Struct | the envelope dict: `build_envelope`, `from_envelope`, `append_envelope`, in 7 files (`event.py`, `bus.py`, `record/read_model.py`, `record/projections/provenance.py`, `runtime/external_event.py`, `runtime/run_terminator.py`, `runtime/run_start.py`) |
| Lifecycle events | typed Structs in `lifecycle_events.py`, read by `record/read_model.py`, `record/projections/graph.py`, `record/projections/narration.py`, `runtime/run_manifest.py`, `conformance/run_checks.py` | dict literals built at the emit sites in `bus.py` |
| View | `View` declaration (`name`, `make`, `decode`) | the instance `make()` returns, which carries the subscription and `update` |
| Trigger context | `Ctx` | `TriggerContext` |
| Topology description in the record | `Topology` | `Fingerprint`, `ProducerKindManifest`, `TriggerManifest`, `RouteManifest`, `TopologyManifest` |

The changes:
- The Event encodes and decodes itself, and the envelope dict goes.
- The lifecycle kinds move beside Event, and their emitters use the Structs.
- The View is one object.
- One context type replaces `Ctx` and `TriggerContext`.
- The Topology encodes its own description into `RunStarted`.

`Registration` is the Topology's other copy; it goes in pass 3, where the Bus and Runtime stop reading it.

**The established way.**
- **Fowler's moves:** *Inline Class* for a type that duplicates another; *Combine Functions into Class* for the envelope helpers; *Replace Primitive with Object* for the dict payloads the lifecycle Structs already type.
- **The encoder:** msgspec, already the project's encoder, gives a Struct its own encoding and decoding: `msgspec.json.encode`, and `decode(type=Event)`.

**Gate.** No second form of any row above remains. The run records are reproduced byte for byte.

## Pass 3 — The concepts (substrate)

Comments 1, 2, 3, 4, 5, 7, 8, 10, 11, 13. Internal moves first, then the public forms by parallel change.

**Internal; nothing outside the core notices.**

| Concept | Where | Change |
| --- | --- | --- |
| `Firing` | `runtime/trigger_firing.py` | Into Trigger: firing is the Trigger's |
| `SubscriptionIndex` | `runtime/subscription_index.py` | Into the Bus, as its dispatch from an event to the Views, Triggers and Routes that receive it |
| `Emission`, `Lifecycle`, `resolve_pending` | `runtime/payload_resolution.py` | Into Event and the Bus's append |
| The Bus–Runtime coupling | `bus.py` reads or writes Runtime private fields 14 times (`rt._phase`, `rt._last_event`, `rt._final_event`, `rt._stats`, `rt._flush_scheduled`, `rt.terminator`); `execution.py:145` constructs the Bus | The Bus owns the run's phase and last event itself |
| `Registration`, `Registrable`, `ProducerKindReg`, `TriggerReg`, `RouteReg`, `InitialReg` | `topology/registration.py`; read in 11 files (`bus.py`, `topology/definition.py`, `runtime/execution.py`, `run_manifest.py`, `payload_resolution.py`, `producer_supervisor.py`, `trigger_firing.py`, `run_start.py`, `cli/validate.py`, `__init__.py`) | Removed; the Bus and the run read the Topology's parts directly |
| `Subscription` | `event.py`; 11 files | Removed; what a View, Trigger or Route listens to is its own `on` |
| `ProducerShape`, `ViewShape`, `EmbeddedShape` | the producer and view packages | Removed; the parts are the types |
| `TermContext` | `termination/policy.py` | Into TerminationPolicy |
| `Join` | `topology/join.py` | Into Topology |
| The rest of `runtime/` | `producer_input.py`, `producer_supervisor.py` (Producer); `run_terminator.py`, `run_finalisation.py` (TerminationPolicy); `run_manifest.py`, `run_start.py`, `run_result.py`, `execution.py` (the run) | Private machinery under `Topology.run()`: the writer loop, Producer tasks, fsync, locking |

**Public; added beside the old forms.**

| New form | Replaces (marked deprecated, removed in pass 6) |
| --- | --- |
| The Topology holds the Bus: `topology.bus` | the Bus built by the Runtime |
| `Topology.run()`, which creates each run's log, sequence counter and staged messages | `Runtime.run(topology)` |
| `Predicate` as a rule object with `and`, `or`, `not`; `completed` converted | `type Predicate = Callable[[Ctx], bool]` |
| An input Producer for outside events, validated like any other | `ExternalEvent`, `Runtime.inject_event`, the external event of `Runtime.resume`, `append_at_rest`, `Topology.external`, `RecordNotAtRestError`; used by 16 files across both repos |
| A Topology run inside a Producer, as a Producer | `EmbeddedSubstrate`, `Embedded`, `EmbeddedInput`, `InnerRootRequired`, `EmbeddedRunFailed` (`producer/embedded.py`, 261 lines) |
| Topologies composing with Topologies; `namespaced()` on Topology | `Fragment`, `Topology.as_fragment`; used in 9 files, among them the session topology's fragments in substrate-ui |

**The established way.**
- **Fowler's moves:** *Remove Middle Man* and *Inline Class* for Registration, Fragment and Subscription; *Move Function* and *Move Field* for Firing and the dispatch table; *Remove Dead Code* for the old paths once their callers have moved (refactoring.com/catalog).
- **The Topology holding its Bus and running itself.** This is the blueprint and its materialization:
  - Akka Streams: a `RunnableGraph` is "a blueprint, an execution plan", and "since a stream can be materialized multiple times, the materialized value will also be calculated anew" (doc.akka.io, stream flows and basics).
  - Beam: a `PCollection` "is owned by the specific `Pipeline` object for which it is created", and `pipeline.run()` returns a result (beam.apache.org §3.2).
  - Dask: `.compute()` hands the graph to a default scheduler (docs.dask.org).

  So `topology.bus` declares the Bus, and each `run()` builds that run's state.
- **The Predicate as a rule object:**
  - the Specification pattern (Evans and Fowler): `isSatisfiedBy`, with And, Or and Not specifications holding their children (martinfowler.com/apsupp/spec.pdf);
  - Flink CEP conditions, named and combined by `where` and `or` (nightlies.apache.org, Flink CEP);
  - polars and SQLAlchemy expression trees;
  - PyHamcrest matchers with `describe_to`.

  Each stores its operator, operands, inputs and name, so the rule can be recorded in the run record.
- **Input as a Producer:**
  - Akka `Source.queue`, which will "Materialize a `BoundedSourceQueue` … onto which elements can be pushed" (doc.akka.io);
  - an `asyncio.Queue` read by an async generator;
  - Temporal signals, recorded in workflow history like any other event (docs.temporal.io).
- **A Topology inside a Producer:** Akka `Source.fromGraph(g)`; Beam's composite `PTransform`. Airflow's SubDAG, which gave the inner graph its own scheduler, was deprecated: "SubDAG is deprecated hence TaskGroup is always the preferred choice" (airflow.apache.org).

**Gate.**
- The Bus and the run read only the parts.
- No class outside the parts remains in the core except the private machinery of `Topology.run()`.
- Every new public form exists and is covered by tests and conformance; every old form is marked deprecated.
- The run records still match, except where a step changes the record by design; each such record is regenerated and the change is recorded.

## Pass 4 — The examples (substrate)

Comments 16, 18, 29 (its substrate half).

**Where things stand.** `src/substrate/examples/` holds 14 modules:
- adversarial_pair, best_of_n_verified, code_evolution, debate, fanout_review, game_of_life
- intel_asymmetry, natural_conversation, pair_coding, prisoners_dilemma, recursive_decomposition, research_sweep
- plus `ci_configurations.py`, which holds every example's factory apart from the example, and the shared `conversation/` engine

Four conversation examples are configurations of one engine. No example has its own command line or flags. All but game_of_life call a model, and none lets the user choose which. No example uses `Predicate` or `TopologyBuilder`.

**The changes.**
- **The examples leave the library package** for a top-level `examples/` folder in the repository, not installed (pass-1 layout). Any `substrate.examples` path substrate-ui imports stays as a re-export until pass 5.
- **Each example is a real topology.** One folder per example with its own `__main__.py`, built on the pass-3 forms, runnable as `python -m examples.<name>` from the repository with its own flags: model, rounds, topic. Each is the reference layout for a topology.
- **Prompt and turn templates** are files beside the topology that uses them, shared where shared.
- **Examples that use no LLM are added.**
- **The CLI's place:** `python -m` runs an example, and the CLI's verbs (`run`, `replay`, `inspect`, `narrate`, `tail`) read the records it produces.

**The established way.**
- **`python -m`:** a package's `__main__.py` "will be executed when the package itself is invoked directly from the command line using the `-m` flag" (docs.python.org, `__main__`).
- **Shipped examples:** `python -m http.server`; `python -m rich.progress`; pytorch/examples, one directory per example with its own `main.py`.
- **Shared flags:** one parent parser, argparse `parents=`.
- **Templates:** Jinja2 with a `PackageLoader` and `StrictUndefined`, shared parts through `{% include %}` (jinja.palletsprojects.com). Microsoft promptflow's `.prompty` (vendor format) is the file-with-front-matter variant.
- **Examples with no LLM,** each a standard demonstration elsewhere:
  - iterated prisoner's dilemma tournaments (the Axelrod library);
  - Conway's Life and cellular automata;
  - dining philosophers (Akka samples);
  - word count (Beam, Flink, Kafka Streams);
  - gossip and consensus workloads (Jepsen's Maelstrom);
  - stock-tick and order-book streams (Esper);
  - agent-based simulation such as Schelling segregation (Mesa);
  - genetic algorithms (DEAP's OneMax);
  - ring and ping-pong benchmarks (Erlang, Akka).

**Gate.**
- Every example runs with `python -m` and its own flags, and has a committed CI-mode record and a real-model walkthrough.
- No example uses a deprecated form.

## Pass 5 — substrate-ui adapts

Comments 21–32. First substrate's non-library packages leave the `substrate` package as the pass-1 layout states (command line, language-model adapters, tools, ready-made topologies, testing support, conformance suite, installation helpers, evaluation formats), and substrate-ui's imports move with them. Then the session topology moves to the new forms, then substrate-ui gets the same organization substrate received in pass 1, then its own layout.

**The session topology onto the new forms.**
- **Predicates.** `topologies/session/predicates.py` holds `phase_is`, `answers_reply`, `turn_open` and `final_reply`, written as bare functions. No file under `topologies/` imports `Predicate`. They become Predicates.
- **Outside input.** The session's input reaches the log through the external path, in `session_inputs/interrupt.py`, `session_inputs/append.py`, `turn_execution/dispatcher.py` and `build_and_review_runs/run_table.py`. It becomes an input Producer.
- **Composition.** The session composes through Fragment: `build_and_review_runs/topology_fragment.py` and the prompt fragments. These become Topologies composed together.
- **The topology's form.** `session_topology(config)` is a function returning `Topology(...)` with 8 to 10 Producers, 8 Views, 17 to 20 Triggers and no Routes. It becomes `SessionTopology(Topology)`, settled under comment 31 below.

**Organization to the pass-1 standard.**
- **The `__init__.py` files:** 32 in source, with the `dist-electron*` bundle copies excluded. 22 are empty, 8 hold a header or docstring, 2 have code.
- **The session topology:** `topologies/session/` holds 23 of them across 28 folders, and 12 of those folders hold two modules or fewer.
- **The working-agreement rule:** the line requiring empty files, "`topologies/session/__init__.py` … Empty. Every importer names the module that owns the name it uses" (`WORKING_AGREEMENT.md:284`), is replaced.
- **Docstrings:** 14 files in `topologies/` cite stages, sprints or sections in theirs.
- **Zero-byte files:** `tools/globalthis_allowed.txt`, `launch/manifests/pair_coding.bundle/per-turn.md`, `scripts/baselines/entries/.gitkeep`, and `topologies/session/prompt_assembly/guidance_bundles/shipped/harness/per-turn.md` and `style.md`.

**Names.**

| Name | What it holds | Change |
| --- | --- | --- |
| `daemon/` | the Python HTTP backend Electron starts as a child process (`electron/main/daemon_process.ts`) | Named for what it is: backend, server or sidecar, the names in use (Tauri: "We call this binary a `sidecar`"; Electron: child process) |
| `daemon/drivers/` | HTTP routes for model-CLI login and status; no Driver type exists, a driver is a name string in `topologies/session/model_drivers/roster.py` and `cli_catalog.py` | A driver becomes a modeled thing; its routes sit with it |
| `launch/` | an application catalog (`catalog.py`, `manifests/`, `builders.py`, `pair_coding.py`, `one_shot_runs.py`), served at `/api/applications` and `/api/runs/*`, called by no window code | Leaves substrate-ui; its topologies are substrate examples from pass 4 |

**The Electron and React layout.** The app is an Electron main process (`electron/`), a React renderer (`web/`) and the Python backend beside them.
- **Entry points:** `electron/main.ts` is two lines that call `startApplication()` in `electron/main/application.ts`. The window starts at `web/reveal.html` → `web/window/boot.ts:91`, which mounts `App`.
- **The backend boundary:** it is drawn at what the window uses. The catalog and run routes are served and unused (comment 25).
- **Files over 500 lines, split by feature and responsibility:**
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

**Scripts and tests.**
- **Scripts:** `scripts/` holds 41 files, one folder per group:
  - commit-hook and CI gates: `check_*`, `baselines/`
  - code generation: `gen_*`
  - packaging and release: `release.sh`, `fetch-python-runtime.sh`, `install-local-substrate.sh`, `make_icon.py`, `sync-kernel.sh`
  - finished one-off studies, archived: `assay_length_drift*`, `language_*`, `add_spdx_headers.py`, `check_layer_plan_rows.py`, `check_shape.py`
  - developer helpers: `relaunch.sh`, `read_trace.py`, `run_*`

  One test imports a script, `test_parked_session_resumes.py`; it follows the script.
- **Tests:** `tests/` has 145 files at its top level beside `language/`, `fixtures/` and `orchestration/` (26 subfolders). It mirrors the source tree, with shared helpers such as `_damaged_record.py` in one support folder.

**The established way.**
- **Electron's process model:** one main process, "the application's entry point"; preload scripts; renderers with "no direct access to require or other Node.js APIs" (electronjs.org).
- **Two standard layouts:** electron-vite's `src/main/index.ts`, `src/preload/index.ts`, `src/renderer/` (electron-vite.org), and Electron Forge's Vite template.
- **React:** "a component should ideally only be concerned with one thing. If it ends up growing, it should be decomposed into smaller subcomponents" (react.dev, Thinking in React). Vite's React template mounts in `main.tsx`.
- **Fowler's moves:** *Extract Class* and *Extract Function* for the long files.
- **Scripts:** CPython's `Tools/`, one subfolder per purpose, and pip's `noxfile.py` with `tools/`.
- **Tests:** pytest's Good Integration Practices; with the default import mode "your test files must have unique names" (docs.pytest.org).

**Gate.**
- substrate-ui uses no deprecated substrate form.
- The pass-1 gate holds in substrate-ui too: no empty files, every `__init__.py` states its parts.
- `launch/` is gone.
- No source file is over 500 lines.
- The app builds, its tests pass, and its gates pass.

## Pass 6 — Remove the old forms; amend the specs

Remove every form deprecated in pass 3:
- `Runtime.run` as a public entry
- `Fragment` and `Topology.as_fragment`
- the external-event path and `Topology.external`
- the embedded inner/outer machinery
- the callable-alias `Predicate`
- `TopologyBuilder`
- any remaining compatibility re-export, so that `src/substrate/` holds exactly the pass-1 root list

Then amend the specs under `substrate/docs/specs/` to match:
- **technical §16:** `Subscription`, `Fragment`, `Topology.as_fragment`, `Topology.external`, `Runtime.run`
- **product F-API-1:** `Fragment`, `Runtime`
- **technical §6.5:** the subscription index as a separate structure
- **design §6.5:** external events without a Producer
- **technical §3.4:** the envelope as a separate form
- **product F-COMP-1 to F-COMP-3 and technical §20:** the inner/outer embedded machinery
- **kernel decision 5 and product F-PRED-1:** the Predicate as a bare callable

**Gate.**
- No deprecated name remains in either codebase.
- The specs describe the code as it is.
- Every earlier gate still holds.

## The comments and the pass that carries each one out

| # | File | Pass |
| --- | --- | --- |
| 1 | substrate `bus.py` | 3 |
| 2 | substrate `topology/registration.py` | 2, 3 |
| 3 | substrate `topology/definition.py` (Topology holds the Bus) | 3 |
| 4 | substrate `topology/definition.py` (Fragment) | 3, 6 |
| 5 | substrate `runtime/trigger_firing.py` | 3 |
| 6 | substrate `event.py` (envelope) | 2 |
| 7 | substrate `event.py` (Subscription) | 3 |
| 8 | substrate `runtime/subscription_index.py` | 3 |
| 9 | substrate `view/definition.py` | 2 |
| 10 | substrate `predicate/definition.py` | 3 |
| 11 | substrate `runtime/external_event.py` | 3, 6 |
| 12 | substrate `runtime/lifecycle_events.py` | 2 |
| 13 | substrate `producer/embedded.py` | 3, 6 |
| 14 | substrate `producer/failure.py` | 1 |
| 15 | substrate `conformance/performance.py` | 1 |
| 16 | substrate `cli/__init__.py` | 4 |
| 17 | substrate `evaluation/__init__.py` | 1 |
| 18 | substrate `examples/__init__.py` | 4 |
| 19 | substrate `runtime/__init__.py` | 1 |
| 20 | substrate `models/__init__.py` | 1 |
| 21 | substrate-ui `daemon/__init__.py` | 5 |
| 22 | substrate-ui `daemon/drivers/routes.py` | 5 |
| 23 | substrate-ui `electron/main.ts` | 5 |
| 24 | substrate-ui `launch/__init__.py` | 5 |
| 25 | substrate-ui `launch/catalog.py` | 5 |
| 26 | substrate-ui `scripts/add_spdx_headers.py` | 5 |
| 27 | substrate-ui `tests/_damaged_record.py` | 5 |
| 28 | substrate-ui `topologies/__init__.py` | 5 |
| 29 | substrate-ui `topologies/session/__init__.py` | 4, 5 |
| 30 | substrate-ui `topologies/session/predicates.py` | 3, 5 |
| 31 | substrate-ui `topologies/session/topology_definition.py` | 5 |
| 32 | substrate-ui `web/app/App.tsx` | 5 |

## Settled, not open

The plan leaves no question for the Architect. Every choice inside a pass is settled by the card-writing supervisor on the three grounds of `sdd-kit-3/AGENTS.md` "Resolve-and-record":
- the Architect's comments;
- the kit and SDD practice;
- engineering standards with a named source.

Each settlement is recorded in the pass's `DECK.md`. Module placement is not among them: where every module goes is fixed in this plan from the established layout, and a card writer carries it out without choosing. The writer settles only what the plan leaves to execution: exact names of private modules within a part, the order of cards, and the APIs of the new forms in pass 3.

**Comment 31, the form of a topology: settled.**
- **A topology is a named class.** `class SessionTopology(Topology)` takes typed constructor parameters and assembles its parts as fields. It holds every part, the Bus included, and runs itself: `SessionTopology(config).run()` (comments 3 and 5).
- **Parts are instances composed into the topology, never subclassed.** This is composition over inheritance, the Gang of Four rule. PyTorch's `nn.Module` works the same way: a subclass assigns layer instances in `__init__`, and it does not subclass the layers.
- **The class stays data.** The constructor only builds parts, so the Topology still describes itself into the run record. That keeps the property Keras credits to its functional form: "a data structure rather than a piece of code", and so "safely serializable" (keras.io, functional API guide).
- **`TopologyBuilder` is removed** (pass 3; contract in pass 6). It is a mutable third statement of the declaration, the indirection comment 2 removes.

The substrate examples (pass 4) and the session topology (pass 5) take this form.

The Architect's part is the approvals in the checklist (P1 before card-writing, P3 before dispatch) and any outward act, such as a push or a release.
