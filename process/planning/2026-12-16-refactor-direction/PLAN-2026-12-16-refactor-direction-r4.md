# PLAN: refactor direction from the source notes of 2026-12-16 — round 4

*2026-12-16, round 4. Supersedes round 3 (`superseded/PLAN-2026-12-16-refactor-direction-r3.md`). Corrected 2026-12-17: every part is a package; the root holds the parts and nothing else; the layout is the established Python library layout, fixed in this plan, not chosen by card writers. Corrected 2026-12-18, before pass 2: the View becomes one object in pass 3, where public forms change; the Topology's recorded description keeps its types, and the Topology builds it; `InvalidReason` goes to `event/`; run records are compared event for event. Corrected 2026-12-19, after pass 3: the ready-made topologies become classes in pass 5; `Topology.baseline` goes; the annotations come out after pass 6. Corrected 2026-12-19, at the end of pass 4: pass 5 puts every example topology in one folder and takes the tools and the session's code out of the tool loop.*

## The rule

The parts of substrate are Producer, Event, Bus, View, Predicate, Trigger, Route, TerminationPolicy and the run record. Topology is the arrangement of those parts, and it holds every one of them, the Bus included. Those are the only parts. A concept in the code that is not one of them is removed or folded into the part it belongs to.

## How the refactor runs

**By passes.** Each pass changes one concern across the whole codebase and finishes before the next begins. No pass leaves the code half in one state and half in another. A pass ends when its gate holds across everything it covers. Substrate is made right first; substrate-ui adapts at the end.

**Small steps inside a pass.** Per `process/planning/2026-12-14-core-architecture-refactor/NOTE-2026-12-16-attempt-closed-bottom-up-next.md`, a pass moves through the code one folder at a time from the leaves of the import graph. Each step touches at most two files, keeps the tests and run records green, and is committed before the next starts.

**Working throughout.** Four things keep substrate and substrate-ui working during every pass:

- **The safety net.** Three checks stay green at every step:
  - the test suite: 1,481 passed on 2026-12-16;
  - the 17 conformance checks;
  - the committed CI-mode run records.

  A behavior-preserving step must reproduce the records event for event. These are characterization tests in Feathers's sense (*Working Effectively with Legacy Code*).
- **The app works.** Every test of substrate-ui, its gates and the built app among them, passes at the end of each pass (checklist G1).
- **Every path substrate-ui imports keeps working.** substrate-ui imports substrate through 47 distinct module paths, in 171 files (`git grep` of `from|import substrate.<module>` over its tracked Python files, excluding `_deprecated/`, `runs/`, `process/`); the most used is `substrate.models.deterministic_responder`. When a substrate module moves, its old path stays as a re-export until pass 5 moves substrate-ui to the new path; pass 6 removes the re-export.
- **Parallel change for public names that change.** Fowler's "ParallelChange", also called expand–contract, has three steps:
  1. Add the new form beside the old one.
  2. Move the callers to it.
  3. Remove the old form, last, in pass 6.

## The code inside the files (rules 11 to 21)

Since 2026-12-18 `standards/python-form.md` also says how the code inside a file is written. Each rule lands in the pass that already rewrites the code it speaks to:

- **Pass 1** moves code and changes no body, so the old bodies stay as they are. Every line it adds meets the rules, and no line it moves is made worse.
- **Pass 2** gives each fact one home and a real type (rule 16): the dict payloads and envelopes become Structs. The reserved prefix, written out in 14 lines of 10 files besides `event/kinds.py`, is read from there. `SafeCanonical` carries its own reason, and `InvalidReason`, the type of a field of `ProducerEmittedInvalidEvent`, leaves `encoding.py` for `event/lifecycle.py`, beside that event (rule 11); in `runtime/` it would make `event` and `runtime` import each other. `ANN401` is on at its gate for the library (79 of the 188 findings).
- **Pass 3** gives each piece its own decision and state (rules 11, 13, 14, 15, 18, 19, 20): the Bus stops reading the Runtime's private fields, and `runtime/` dissolves into the parts. The choice between an inline and a blob payload, written three times (`payload_resolution.py:117-121`, `producer_input.py:31-35`, `external_event.py:139-143`), is written once (rule 12), and so is the rule for the kind an event type is recorded under (`_wire_kind` in `topology/definition.py`, `_inner_kind` in `producer/embedded.py:84`), and the loop that reads a file to its end (`read_all` in `record/utils.py`, again inside `_read_bytes_nofollow` in `record/record_reader.py`). `Budget` and `Cap` move to the Producer, which declares them. `verify_line` in `record/framing.py` raises `TornFrameError` for a line it cannot encode, such as one holding a lone surrogate; today `read_record` and recovery raise a bare `CanonicalizationError` that names no segment or line (rule 19). The nine error names without `Error` gain it by parallel change. A part's central module takes the name of what it holds, as `bus/bus.py` does, by parallel change (rule 17). An import-linter contract keeps file, network and clock modules out of the parts that only declare (rule 18). `SLF001` and `FBT001` are on at its gate for the library.
- **Pass 4** does the same for the examples and the command line. Code there that nothing calls is used or deleted (rule 11; from pass 5 on, what a person or a caller could do is never dropped on this ground): `walkthrough_model_step` and its two constants in `examples/tool_loop/calculator.py` become that example's real-model walkthrough, which the gate asks for, or go.
- **Pass 5** does the same for the packages that leave the library (`models/`, `tools/`, `topologies/`, `conformance/`, `testing_support/`, `installation/`, `evaluation/`) as each one moves, and for `tests/`, `research/`, `scripts/` and substrate-ui (rule 21 for the tests). Every code is on everywhere, and the ignores by tree are gone.
- **From pass 2 on**, every function and class a card writes or rewrites meets rules 11 to 21, rule 12 (use what exists) and rule 17 (names) in every pass, and a reviewer reads it against the rule and its example. A rule's number of findings is never the goal; the code the example shows is.

## Pass 1 — Organization to Python standards (substrate)

Comments 14, 15, 17, 19, 20. Behavior unchanged; public names unchanged. The whole library is organized, including modules that pass 3 later removes, so every file follows one layout and anything that later changes or goes is easy to see.

**No empty files.** The rule is that no file in either codebase is empty. An `__init__.py` that holds only a license header or a docstring holds nothing, so it counts as empty. Every package's `__init__.py` imports the package's public parts and lists them in `__all__`. Every part is a package, whatever its size.

- **The `__init__.py` files:** `src/substrate` tracks 29 (`git ls-files 'src/*__init__.py'`); 18 of them hold no import and no `__all__`. The repository tracks 42 in all.
- **The parts before pass 1:** six were packages with one or two modules each. `predicate/` holds `definition.py`; `view/` holds `definition.py` and `standard.py`; `trigger/` holds `context.py` and `definition.py`; `termination/` holds `policy.py` and `recipes.py`; `producer/` holds `definition.py`, `embedded.py` and `failure.py`; `topology/` holds `builder.py`, `definition.py`, `join.py` and `registration.py`. Meanwhile `bus.py`, `event.py` and `route.py` are single modules.
- **Other zero-byte files:** three tracked: `src/substrate/py.typed`, `examples/manifests/research_sweep.bundle/per-turn.md`, `examples/manifests/best_of_n_verified.bundle/per-turn.md`. `tests/test_installed_public_examples.py` requires every bundle's `per-turn.md` to exist, and changes with the card that removes them.

**Names that say what the thing is.**

| Name | What it holds | Change |
| --- | --- | --- |
| `models/` | language-model adapters: Ollama (`ollama/`), command-line agents (`command_line/`), `DeterministicResponder`, `EnsembleResponder`, token counting, rate limits; docstring says "substrate.agents" | Named for language models when it leaves the package in pass 5 |
| `evaluation/` | one module, `assay_format.py`, imported by 25 files under `research/`, by `pyproject.toml`, and in substrate-ui by `substrate_boundary.py` and `tests/test_assay_report_route.py`; nothing in `src/substrate` imports it | Stays until pass 5, then leaves the package with the research code that uses it |
| `conformance/` | the 17 release-gate checks behind `substrate conformance` | Each file says in one line which check it is |
| `producer/failure.py` | `on_failure`, a Producer-body wrapper; used by `topologies/coding_flow`, `examples/research_sweep.py`, `examples/best_of_n_verified.py` | Named for what it does, beside Producer |
| `_support/` | errors, encoding, kinds, limits, names, contracts: 25 classes | Gone; each piece goes to the home the form gives it |
| exceptions | split across `_support/errors.py` (16 classes), `topology/registration.py`, `runtime/external_event.py`, `producer/embedded.py`, `models/` (5), `record/replay.py`, `tools/` | The library's in `exceptions.py`; one part's own in that part's `exceptions.py` (form, Errors) |

**Docstrings.** 54 module docstrings in `src/substrate` cite stages, sprints, rounds, section marks, decisions or amendments (each tracked module's `ast.get_docstring`, matched against `stage [0-9]|sprint [0-9]|§|round [0-9]|decision #|amendment|r[0-9]+:`). Among them:
- `conformance/performance.py`.
- `runtime/lifecycle_events.py`, whose 40 lines describe a stage plan that never completed.
- `producer/embedded.py`, with 40 lines restating the spec.

Each file opens with one plain sentence saying what it does.

**Tests that name the current layout.** `tests/kernel/test_typed_topology.py` asserts the paths `trigger/context.py` and `trigger/definition.py`; `tests/test_installed_public_examples.py` requires each bundle's `per-turn.md`. Each changes in the card that changes what it names.

**The NOTE comments** are ordinary comments. A card moves or removes them like any other line.

**The layout** is `standards/python-form.md` applied to substrate, written out for this pass in `pass-1/FORM-pass-1.md`, name by name, and kept current in `FORM-substrate.md`. Card writers carry it out and choose nothing.

- **What waits for a later pass.** Pass 3 dissolves `runtime/` into the parts and replaces `producer/embedded.py`, so pass 1 leaves both where they are. The non-library packages (`cli/`, `conformance/`, `evaluation/`, `examples/`, `installation/`, `models/`, `testing_support/`, `tools/`, `topologies/`) and `__main__.py` leave the package in pass 5 (`examples/` in pass 4, but for what substrate-ui imports), together with the substrate-ui imports that name them. `models/` takes its new name, for language models, when it moves there, so it moves once (comment 20).
- **Where each goes.** Examples, in pass 4: a top-level `examples/` folder, not installed. The rest, in pass 5. The command line: its own package with a console-script entry point. The language-model adapters and the tools: integration packages. The ready-made topologies: they are example topologies, and go to `example_topologies/` with the examples. The testing support and the conformance suite: a testing package. The installation helpers and the evaluation formats: with the command line and the research code that use them.

**Gate.** Four conditions:
- `src/substrate/` holds exactly the form's target tree: `tests/test_structure.py` passes with `OPEN_REASON` empty, in the commit hook and CI.
- No zero-byte file exists except `py.typed` (PEP 561), and every `__init__.py` has an `import` and an `__all__`. Both are checked in the commit hook and CI.
- Every module docstring opens with one plain sentence.
- The tests, the conformance checks and the run records are unchanged.

## Pass 2 — One representation of each thing (substrate)

Comments 2, 6, 12. Internal; public names unchanged.

| Thing | First form | Second form |
| --- | --- | --- |
| Event | `Event` Struct | the envelope dict: `build_envelope`, `from_envelope`, `append_envelope`, in 7 files (`event.py`, `bus.py`, `record/read_model.py`, `record/projections/provenance.py`, `runtime/external_event.py`, `runtime/run_terminator.py`, `runtime/run_start.py`) |
| Lifecycle events | typed Structs in `lifecycle_events.py`, read by `record/read_model.py`, `record/projections/graph.py`, `record/projections/narration.py`, `runtime/run_manifest.py`, `conformance/run_checks.py` | dict literals built at the emit sites in `bus.py` |
| Trigger context | `Ctx` | `TriggerContext` |
| Topology description in the record | `Topology`, which knows its parts | `runtime/run_manifest.py`, which assembles the description from a `Registration` outside the Topology |

The changes:
- The Event encodes and decodes itself, and the envelope dict goes.
- The lifecycle kinds move beside Event, and their emitters use the Structs.
- One context type replaces `Ctx` and `TriggerContext`.
- The Topology builds its own description, `TopologyManifest`, and `RunStarted` carries it. `TopologyManifest` and the Structs inside it stay: a Topology holds functions and cannot be read back from a record, so `Record.topology()` and `topology_graph` need the typed description.

`Registration` is the Topology's other copy; it goes in pass 3, where the Bus and Runtime stop reading it.

**The established way.**
- **Fowler's moves:** *Inline Class* for a type that duplicates another; *Combine Functions into Class* for the envelope helpers; *Replace Primitive with Object* for the dict payloads the lifecycle Structs already type.
- **The encoder:** msgspec, already the project's encoder, gives a Struct its own encoding and decoding: `msgspec.json.encode`, and `decode(type=Event)`.

**Gate.** No second form of any row above remains. The run records match event for event (`scripts/diff_regenerated_records.py`; each run mints its own ids and times). `ANN401` is on for the library and finds nothing.

## Pass 3 — The concepts (substrate)

Comments 1, 2, 3, 4, 5, 7, 8, 9, 10, 11, 13. Internal moves first, then the public forms by parallel change.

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
| `View` as one class, as technical spec §16 defines it | the `View(name, make, decode)` declaration and the separate instance `make()` returns; declared in both repositories, eight of them in the session topology, with five View classes of its own |
| `Predicate` as a rule object with `and`, `or`, `not`; `completed` converted | `type Predicate = Callable[[Ctx], bool]` |
| An input Producer for outside events, validated like any other | `ExternalEvent`, `Runtime.inject_event`, the external event of `Runtime.resume`, `append_at_rest`, `Topology.external`, `RecordNotAtRestError`; used by 16 files across both repos |
| A Topology run inside a Producer, as a Producer | `EmbeddedSubstrate`, `Embedded`, `EmbeddedInput`, `InnerRootRequired`, `EmbeddedRunFailed` (`producer/embedded.py`, 261 lines) |
| Topologies composing with Topologies; `namespaced()` on Topology | `Fragment`, `Topology.as_fragment`; used in 9 files, among them the session topology's fragments in substrate-ui |

**The established way.**
- **Fowler's moves:** *Remove Middle Man* and *Inline Class* for Registration, Fragment and Subscription; *Move Function* and *Move Field* for Firing and the dispatch table; *Remove Dead Code* for the old paths once their callers have moved (refactoring.com/catalog).

**What defines each form.** The Architect's comments and substrate's own specs, and nothing else. No other product is a source for what a part is.

| Form | Defined by |
| --- | --- |
| The Topology holds the Bus | comments 1, 2, 3 |
| `Topology.run()` | comment 5 |
| The View | comment 9; technical spec §16: one class with its subscription, `update(event)` and `value()` |
| The Predicate | comment 10; kernel spec, "Predicate": "A cheap deterministic gate over Views and events", its composite form a "boolean combination" |
| Outside events from a Producer | comment 11 |
| A Topology run inside a Producer | comment 13; kernel spec, "Substrate composes with itself" |
| Topologies composed without Fragment | comment 4 |
| Firing in the Trigger | comment 5; kernel spec, "Trigger" |
| Dispatch in the Bus | comment 8; technical spec §6.5 |

**Gate.**
- The Bus and the run read only the parts.
- `SLF001`, `FBT001` and `N818` are on for the library and find nothing; the contract that keeps input and output out of the declaring parts holds.
- No class outside the parts remains in the core except the private machinery of `Topology.run()`.
- Every new public form exists and is covered by tests and conformance; every old form is marked deprecated.
- The run records still match, except where a step changes the record by design; each such record is regenerated and the change is recorded.

## Pass 4 — The examples (substrate)

Comments 16, 18, 29 (its substrate half).

**Where things stand.** `src/substrate/examples/` holds 14 modules:
- adversarial_pair, best_of_n_verified, code_evolution, debate, fanout_review, game_of_life
- intel_asymmetry, natural_conversation, pair_coding, prisoners_dilemma, recursive_decomposition, research_sweep
- plus `ci_configurations.py`, which holds every example's factory apart from the example, and the shared `conversation/` engine

Two packages stand beside them: `spec_references/`, the product spec's ensemble, pipeline and code-synthesis topologies with a walkthrough, and `tool_loop/`, the calculator. The changes below cover them like the rest.

Four conversation examples are configurations of one engine. No example has its own command line or flags. All but game_of_life call a model, and none lets the user choose which. No example uses `Predicate` or `TopologyBuilder`.

**The changes.**
- **The examples leave the library package** for a top-level `examples/` folder in the repository, not installed (pass-1 layout). A folder that is not installed cannot be re-exported from the library, so what substrate-ui uses of `substrate.examples` stays where it is, unchanged, as the deprecated old form: the modules `best_of_n_verified`, `fanout_review` and `research_sweep`, and the folders `manifests/` and `templates/`. The new form of those three is written in the top-level folder like every other example. Everything else leaves. Pass 5 moves the app off what stayed, and deletes it. This pass's gate does not judge it, and `pyproject.toml` keeps an ignore for `src/substrate/examples/` until then.
- **Each example is a real topology.** One folder per example with its own `__main__.py`, built on the pass-3 forms, runnable as `python -m examples.<name>` from the repository with its own flags: model, rounds, topic. Each is the reference layout for a topology.
- **Prompt and turn templates** are files beside the topology that uses them, shared where shared.
- **Each topology is a named class** (comment 31): `class Debate(Topology)`, with an `__init__` that takes the example's own parameters, builds its parts and hands them to `super().__init__(producers=..., views=..., triggers=..., ...)`. It needs no attribute of its own. `Essay` in `tests/topology/test_run.py` is written so.
- **`producer/failure.py` gets a name that says what it does** (comment 14, left over from pass 1): `on_failure` turns an exception in a Producer's body into an event, and its users are two examples and `coding_flow`. T0 of this pass fixes the name; the old path stays until pass 6, and the comment goes.
- **Examples that use no LLM are added.**
- **The CLI's place:** `python -m` runs an example, and the CLI's verbs (`run`, `replay`, `inspect`, `narrate`, `tail`) read the records it produces.

**The established way.**
- **`python -m`:** a package's `__main__.py` "will be executed when the package itself is invoked directly from the command line using the `-m` flag" (docs.python.org, `__main__`).
- **Shipped examples:** `python -m http.server`.
- **Shared flags:** one parent parser, argparse `parents=`.
- **Templates:** Jinja2, in a new optional extra `examples` of `pyproject.toml` with its lock, with a `PackageLoader` and `StrictUndefined`, shared parts through `{% include %}` (jinja.palletsprojects.com).

**Gate.**
- Every example runs with `python -m` and its own flags, and has a committed CI-mode record; every example that calls a model also has a real-model walkthrough.
- No example uses a deprecated form.
- `ANN401`, `SLF001` and `FBT001` are on for the examples and the command line and find nothing.

## Pass 5 — substrate-ui adapts

Comments 21–32. First substrate's non-library packages leave the `substrate` package as the pass-1 layout states (command line, language-model adapters, tools, testing support, conformance suite, installation helpers, evaluation formats), and substrate-ui's imports move with them. Then the session topology moves to the new forms, then substrate-ui gets the same organization substrate received in pass 1, then its own layout. Nothing the app does today is lost: every route, command, tool and application works after the pass as before it.

**What pass 4 dropped comes back.** This comes before everything else in the pass. A refactor keeps what the code can do. Pass 4 left these out, most of them as code that nothing called. The old code is at `6c026dc9`, in `src/substrate/examples/`.

| Example | Comes back |
| --- | --- |
| the conversation engine | the early end: `converge_at` and the event `Converged` |
| its instruments | the Responder each was given and asked; the repair's `ci_status` and `alternate`; `Grade.claim`; the `epsilon` of the log loss; exit code 64 of the score command for a record it cannot score |
| `adversarial_pair` | `Challenge.severity` |
| `pair_coding` | the event `ChunkBoundary`, and `Suggestion.suggested_text` |
| `code_evolution` | a cost function, a time limit and an environment of the caller's own; several models at once, with their temperature and token limit; `Fitness.correct` and `Exhausted.best_cost` |
| `fanout_review` | `slow_roles` and `linger_seconds`; the choice of the roles; `ReviewSubject.chars` |
| `ensemble` | the adjudicator's system prompt |

Each has a test of what it does. The tests pass 4 removed are read again at `6c026dc9`, one by one, for any behavior this list misses.

**The example topologies, and the tool loop.** This comes next. substrate holds the core pieces for building topologies, and example topologies. It holds no other topology. Today the example topologies are in three folders, and one of them, the tool loop, holds code of the tools and of the session.
- **The tools come out of the tool loop.** `src/substrate/topologies/tool_loop/tool_runner.py` runs a tool: it checks the arguments, calls the tool, catches its errors and caps its output. It moves to the tools, and imports no topology.
- **The session takes what is its own.** `ToolProgress`, `emit_tool_progress` and `ToolCallOrigin`, with the `origin` field, serve the session alone. They move to `topologies/session/` in substrate-ui and leave the tool loop. The session also declares its own `ToolCall`, `ToolResult` and `FinalAnswer` in `topologies/session/events.py`, with the same names and fields, so that old records still read. It then imports nothing from the tool loop.
- **The tool loop goes on doing what it does,** as an example topology that uses the tools.
- **One folder.** `examples/` becomes `example_topologies/`, at the root of the repository, run as `python -m example_topologies.<name>`. `best_of_n`, `code_review`, `coding_flow` and `tool_loop` move into it from `src/substrate/topologies/`, and no example topology stands there twice. Their users in `research/`, `scripts/` and the tests follow.
- **The two folders in the library go:** `src/substrate/topologies/`, and `src/substrate/examples/` when substrate-ui has left it (below).

**The session topology onto the new forms.**
- **Predicates.** `topologies/session/predicates.py` holds `phase_is`, `answers_reply`, `turn_open` and `final_reply`, written as bare functions. No file under `topologies/` imports `Predicate`. They become Predicates.
- **Outside input.** The session's input reaches the log through the external path, in `session_inputs/interrupt.py`, `session_inputs/append.py`, `turn_execution/dispatcher.py` and `build_and_review_runs/run_table.py`. It becomes an input Producer.
- **Interrupts.** `session_inputs/interrupt.py` and `turn_execution/threads.py` cancel a Producer of a live run by calling the `Runtime`. An interrupt is an event from outside, so it comes from a Producer (comment 11), and what it stops is the TerminationPolicy's to decide: it "interprets termination signals (Producer-emitted events of a designated kind)" into cancel-others or finalise-run (kernel spec, "TerminationPolicy"). The session's input Producer stays running, reads what the daemon gives it and emits `InterruptRequested`; the policy answers cancel-others, and for a quit finalise-run. Nothing outside a run calls into it. The session can keep a Producer running because its policy ends on `Returned`, `ReportWritten` and `SessionEnded`, never on quiescence.
- **Composition.** The session composes through Fragment: `build_and_review_runs/topology_fragment.py` and the prompt fragments. These become Topologies composed together.
- **The form of the four from `src/substrate/topologies/`.** `best_of_n_topology`, `code_review_topology`, `coding_flow_topology` and `tool_loop_topology` are functions that return a `Topology`. Each becomes a named class that holds its parts, as comment 31 settles for every topology, in the step that moves it to `example_topologies/`. Its callers move in the same pass, and the function goes.
- **`Topology.baseline`.** It is not a part. Only the session passes it, and the session already records the same value in its own `SessionStarted` event (`producers/lifecycle.py`). The session stops passing it; `SessionStarted.baseline` is its one home (rule 16).
- **The topology's form.** `session_topology(config)` is a function returning `Topology(...)` with 8 to 10 Producers, 8 Views, 17 to 20 Triggers and no Routes. It becomes `SessionTopology(Topology)`, settled under comment 31 below.

**Organization to the pass-1 standard.**
- **The `__init__.py` files:** 32 in source, with the `dist-electron*` bundle copies excluded. 22 are empty, 8 hold a header or docstring, 2 have code.
- **What is left of `substrate.examples`.** `launch/` runs its three modules as applications; `command_line/bundle.py` reads its `templates/`, `topologies/session/prompt_assembly/guidance_bundles/bundles.py` its bundles, and three `scripts/run_*.py` its modules. The modules, templates and bundles the app uses move into the app, and then `src/substrate/examples/` is deleted.
- **The session topology:** `topologies/session/` holds 23 of them across 28 folders, and 12 of those folders hold two modules or fewer.
- **The working-agreement rule:** the line requiring empty files, "`topologies/session/__init__.py` … Empty. Every importer names the module that owns the name it uses" (`WORKING_AGREEMENT.md:284`), is replaced.
- **Docstrings:** 14 files in `topologies/` cite stages, sprints or sections in theirs.
- **Zero-byte files:** `tools/globalthis_allowed.txt`, `launch/manifests/pair_coding.bundle/per-turn.md`, `scripts/baselines/entries/.gitkeep`, and `topologies/session/prompt_assembly/guidance_bundles/shipped/harness/per-turn.md` and `style.md`.

**Names.**

| Name | What it holds | Change |
| --- | --- | --- |
| `daemon/` | the Python HTTP backend Electron starts as a child process (`electron/main/daemon_process.ts`) | Named for what it is: backend, server or sidecar |
| `daemon/drivers/` | HTTP routes for model-CLI login and status; no Driver type exists, a driver is a name string in `topologies/session/model_drivers/roster.py` and `cli_catalog.py` | A driver becomes a modeled thing; its routes sit with it |
| `launch/` | an application catalog (`catalog.py`, `manifests/`, `builders.py`, `pair_coding.py`, `one_shot_runs.py`), served at `/api/applications` and `/api/runs/*`, called by no window code, and started by four tools of the session | Named for what it holds, the applications, and placed in the backend; everything it does is kept |

**The Electron and React layout.** The app is an Electron main process (`electron/`), a React renderer (`web/`) and the Python backend beside them.
- **Entry points:** `electron/main.ts` is two lines that call `startApplication()` in `electron/main/application.ts`. The window starts at `web/reveal.html` → `web/window/boot.ts:91`, which mounts `App`.
- **The backend boundary:** it is drawn at what the window uses. The window does not call the catalog and run routes; the session's tools use what stands behind them, and they stay (comment 25).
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
- **The layout:** `src/main/index.ts`, `src/preload/index.ts`, `src/renderer/`.
- **React:** "a component should ideally only be concerned with one thing. If it ends up growing, it should be decomposed into smaller subcomponents" (react.dev, Thinking in React). Vite's React template mounts in `main.tsx`.
- **Fowler's moves:** *Extract Class* and *Extract Function* for the long files.
- **Scripts:** CPython's `Tools/`, one subfolder per purpose, and pip's `noxfile.py` with `tools/`.
- **Tests:** pytest's Good Integration Practices; with the default import mode "your test files must have unique names" (docs.pytest.org).

**Gate.**
- Nothing is lost, from `pass1-before-build` and `main` to the end of this pass: a comparison of the public names, the commands and their options, the routes, the tools of a session, and the parameters, events and fields of every example topology finds nothing gone but what the comments and this plan name for removal. `CLOSE.md` holds its output.
- `src/substrate/topologies/`, `src/substrate/examples/` and `examples/` are gone. Every example topology is in `example_topologies/`, once.
- Nothing in substrate-ui imports an example topology, and the tools import no topology. An import contract or a check in the commit hook holds each.
- substrate-ui uses no deprecated substrate form.
- The pass-1 gate holds in substrate-ui too: no empty files, every `__init__.py` states its parts.
- No folder is named `launch/`, and every application, route and tool it served still works.
- No source file is over 500 lines.
- Every ruff code of the standard is on in both repositories, with no ignore by tree left for rules 11 to 21.
- The app builds, its tests pass, and its gates pass.

## Pass 6 — Remove the old forms; amend the specs

Remove every form deprecated in pass 3:
- `Runtime.run` as a public entry
- `Fragment` and `Topology.as_fragment`
- the external-event path and `Topology.external`
- `Topology.baseline`, and the `baseline` field of `RunStarted` that repeats it; the committed records are regenerated for it, and a record that holds the field still reads
- the embedded inner/outer machinery
- the callable-alias `Predicate`
- `TopologyBuilder`
- the nine error names without `Error`, and the old module paths of the parts' central modules
- any remaining compatibility re-export, so that `src/substrate/` holds exactly the pass-1 root list

Then amend the specs under `substrate/docs/specs/` to match:
- **technical §16:** `Subscription`, `Fragment`, `Topology.as_fragment`, `Topology.external`, `Runtime.run`
- **product F-API-1:** `Fragment`, `Runtime`
- **technical §6.5:** the subscription index as a separate structure
- **design §6.5:** external events without a Producer
- **technical §3.4:** the envelope as a separate form
- **product F-COMP-1 to F-COMP-3 and technical §20:** the inner/outer embedded machinery
- **kernel decision 5 and product F-PRED-1:** the Predicate as a bare callable
- **technical §16 and the vocabulary's definition of Body:** `ContextBody`

**Gate.**
- No deprecated name remains in either codebase.
- The specs describe the code as it is.
- Every earlier gate still holds.

## After pass 6 — The annotations come out (substrate and substrate-ui)

Direction 27. Every class shows its own constructor, and no `@dataclass` is left in either repository. On 2026-12-19 there were 71 in the code that ships: 39 in `src/substrate` (24 files) and 32 in substrate-ui's `topologies/`, `launch/` and `daemon/` (21 files); 27 more stand in tests, research, docs and the harness.

- **First:** `Topology` and `View`, whose list of fields is not their constructor: `bus` is never passed in, and `includes` is never kept.
- **Each class** gets an `__init__` that sets its attributes. What the annotation wrote besides, and the code uses, is written out: the comparison (`Topology` asks whether a Trigger's Producer is among its own), the copy with a change (`namespaced`), and the refusal to be changed after it is built.
- **msgspec Structs stay.** They carry no annotation, and they are how an event is written to the record and read back.

**Gate.** `git grep` finds no `dataclass` in the Python of either repository; every check of G1 passes; the run records do not change.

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
| 9 | substrate `view/definition.py` | 3, 6 |
| 10 | substrate `predicate/definition.py` | 3 |
| 11 | substrate `runtime/external_event.py` | 3, 6 |
| 12 | substrate `runtime/lifecycle_events.py` | 2 |
| 13 | substrate `producer/embedded.py` | 3, 6 |
| 14 | substrate `producer/failure.py` | 4 (left over from 1) |
| 15 | substrate `conformance/performance.py` | 1 |
| 16 | substrate `cli/__init__.py` | 4 |
| 17 | substrate `evaluation/__init__.py` | 1 (its face), 5 (its place) |
| 18 | substrate `examples/__init__.py` | 4 |
| 19 | substrate `runtime/__init__.py` | 1 |
| 20 | substrate `models/__init__.py` | 1 (its face), 5 (its name) |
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

The plan leaves no question for the Architect. The plan fixes the work. Where it leaves a gap, the card-writing supervisor fills it on the three grounds of `sdd-kit-3/AGENTS.md` "Resolve-and-record":
- the Architect's comments;
- the kit and SDD practice;
- engineering standards with a named source.

Each gap filled is recorded in the pass's deck files, `pass-N/DECK-<group>.md`. Module placement is not among them: where every module goes is fixed in this plan from the established layout, and a card writer carries it out without choosing. The writer fills only the gaps the plan leaves to execution: exact names of private modules within a part, the order of cards, and the APIs of the new forms in pass 3.

**Comment 31, the form of a topology: settled.**
- **A topology is a named class.** `class SessionTopology(Topology)` takes typed constructor parameters and assembles its parts as fields. It holds every part, the Bus included, and runs itself: `SessionTopology(config).run()` (comments 3 and 5).
- **Parts are instances composed into the topology, never subclassed.** This is composition over inheritance, the Gang of Four rule.
- **The class stays data.** The constructor only builds parts, so the Topology still describes itself into the run record.
- **`TopologyBuilder` is removed** (pass 3; contract in pass 6). It is a mutable third statement of the declaration, the indirection comment 2 removes.

The substrate examples (pass 4) and the session topology (pass 5) take this form.

The Architect's part is the approvals in the checklist (P1 before card-writing, P2 before the build) and any outward act, such as a push or a release.
