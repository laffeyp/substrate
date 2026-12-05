# Session topology / session service split — a design paper

First version, 2026-12-05. The subject is where the session's Topology-class artifact and the session service live in the package tree after stage 12 of `SEQUENCE-2026-11-09-substrate-refactor.md:243-251`. The project's recorded decision on 2026-12-05 chose the split layout as "the intellectually correct approach". This paper puts that choice through the same evidence discipline the Topology-as-declaration thesis took in `RESEARCH-2026-11-09-substrate-design-and-boundary-r4.md`, and names what is proven, what is designed on paper and what remains to the Architect.

## Main finding

The project vocabulary (v0.7) defines a Topology. The code at `src/substrate/topologies/session/__init__.py:1014` constructs one and names it `session_topology(config: SessionConfig) -> Topology`. The code at line 1832 of that file returns a `Topology(...)`. The session is a Topology by the project's own ontology. One word, `session`, also names a service: a `SessionRegistry`, a `delegate` tool, `bundles`, `naming`, `templates`, `workspace`, `mcp_channel`, `application_registry`, a `pair_coding_composite` opener and a `runs/` package of build/review/hold operations. That service orchestrates runs of the session topology, is called by the daemon and the CLI, and holds state about sessions that no topology holds.

`sdd-kit-3/grammar/BOOTSTRAP.md:189` names the case: "Recognize dual classification: an entity at Layer 0 may also be an operator at Layer 6 (Katybird's `Bird` is both). Declare both classifications." The session is a Layer-0 entity (a Topology) and a Layer-6 operator (a service that drives runs). The kit's rule is to declare both, not to collapse them.

`RESEARCH-2026-11-09-substrate-design-and-boundary-r4.md:932-933` places all of this — the topology side and the service side — in one top-level `session/` package. r4 reads the dual classification as a packaging matter solved by one package holding two kinds of thing. The paper here reads the same facts and arrives at the opposite conclusion: the dual classification is a design claim, and the tree should state it the way the vocabulary states it. The topology sits with the other topologies, under `topologies/session/`. The service sits above the topologies layer, at `substrate/session/`, as the operator that drives them. Two directories, one word, two classifications — the kit's form, made legible.

The claim is a modest extension of r4, not a reversal. r4's seven non-topology items at lines 548-562 (session_registry, workspace, bundled, conversation, instruments, runs, the applications opener and TOML parser) already move out of `topologies/`. Layout B keeps those moves, lands them at the same destination (`substrate/session/`), and holds back the session TOPOLOGY itself — the thing the vocabulary classes as a Topology — in `topologies/`. The fifteen topology packages at r4:550 are already enumerated; the session is one of them.

## Sources and scope

Read in full for this paper: `AGENTS.md`, `foundations/01-04`, `grammar/README.md`, `grammar/PRINCIPLES.md`, `grammar/BOOTSTRAP.md`, `TECHNIQUES.md` (sdd-kit-3); `RESEARCH-2026-11-09-substrate-design-and-boundary-r4.md`, `SEQUENCE-2026-11-09-substrate-refactor.md`, `RESEARCH-2026-11-09-refactor-breakdown-workflow.md`, `REVIEW-2026-11-26-stages-0-5.md`, `PLAN-2026-11-09-substrate-refactor.md`, the three review documents of r3 and the superseded refactor plan review, and the Python in `evidence-topology-value/` (`tv.py`, `r1_value.py`, `compare.py`, `twice.py`, `negative.py`, `pinned_name.py`); `process/planning/2026-12-03-refactor-stage12-module-org/BREAKDOWN-2026-12-03-stage12-module-organization.md` and `BREAKDOWN-2026-12-03-stage12-cycle-break.md`; `process/signals/current.json` targeted sections (Topology, Trigger, Run definitions and the version note); `src/substrate/api.py` in full; `src/substrate/topologies/__init__.py` lines 1-30 and 190-220; targeted greps across `src/substrate/topologies/session/` (23 module-level upward edges to tool_loop), `src/substrate/topologies/tool_loop/substrate_tools.py` (one function-local edge at :839 to `session.registry`), and `src/substrate/topologies/__init__.py:47` (the bundled-registry edge).

Not read for this paper: `RUNBOOK-2026-11-20-substrate-r3.md`, the retired RUNBOOK rounds r1 and r2, the retired research rounds r1 r2 r3 of r4 (confirmed structurally identical to r4 per r4:3), `src/substrate/topologies/session/__init__.py` in its full 1832 lines. Code claims that rest on specific line ranges in the session constructor are flagged as such.

Counts come from the working tree on 2026-12-05 after both sprint-524 reverts landed and pushed (substrate `5be9ab8b`, substrate-ui `5096af1`). `lint-imports` prints 3 kept, 0 broken.

## Refactoring method

The techniques are the same ones r4 names and the plan document ratifies. Move Function from Fowler's catalog carries each file to its new home. Mikado Method orders the moves: attempt a move, note what breaks, revert, do the prerequisite first. Characterization tests pin session-registry and delegate behaviour before the move. The Golden Master records (the 18 committed records + the parked-session fixture) check that the move preserves behaviour; the comparator takes a committed old-to-new path map (the names on the record do not change under this move, only the paths external callers reach). Branch by Abstraction stages the layer-order change: the intra-topologies contract loosens to permit the session package's absence, the new top-level `session/` package appears, callers move over, and the old contract tightens into the new three-tier arrangement.

One rule carries over from r4:43: changes a reader sees get their own change. The split is not visible on the record — no event's name, no payload field, no Trigger id, no View name moves. It is visible to any Python reader through import paths. The paths change in one commit per package, each with the contract test gating substrate-ui.

## Model-to-code correspondence

### The two things one word names

`process/signals/current.json:93-94` defines a Topology. `session_topology(config: SessionConfig) -> Topology` at `topologies/session/__init__.py:1014` constructs one. The bundled registry at `topologies/__init__.py:47` registers `"session"` alongside `fanout_review`, `best_of_n_verified`, `research_sweep` and `daily`. r4:645 names the artifact: "the driven end of a turn is composed onto the one session topology." That is one classification.

r4:581 names the service: "The session service takes end-of-session callbacks in place of importing their owners." r4:798: "The session service owns the tables that are about sessions and hands them to what needs them." That is a second classification — a Layer-6 Operator in the kit's grammar stack, a named subsystem with responsibilities, inputs and outputs. The code at `topologies/session/registry.py` holds `SessionRegistry`, `SessionManifest`, `SessionStatus`. It manages manifest persistence, a name index, locks, turn dispatch, queues, and a boot scan. r4:554's table row names its destination as `session/service.py`.

### Why the tree should state both

The project's own rule (`r4:47`, citing Evans's ubiquitous language and Fowler's summary): "Take a word from the model and find the thing in the code that carries that name and has that shape." The test is mechanical. Under r4's target of one top-level `session/` holding both, the test for `session_topology → Topology` resolves to `session/__init__.py`, outside `topologies/`, because r4 pulled the whole package out of `topologies/` for layering reasons. A reader looking for topologies in `topologies/` finds fourteen and would miss the fifteenth unless they knew the design's layering history. Layout B's directory structure states what the vocabulary states: the session Topology lives with its siblings; the service that drives it lives beside the other operators.

`sdd-kit-3/TECHNIQUES.md` entry 22 gives the canonical-home registry's purpose: "Without this registry, multi-sprint sequences thrash by silently re-declaring types across files." Under Layout B, the registry carries one row for each classification. Under r4-as-written, the registry carries one `session/` row with two meanings fused together, and a reader of the registry must consult a different source to learn which meaning is in scope. The ubiquitous-language rule is a correctness rule, not an aesthetic one.

### What this does not say

The paper does not say r4 is wrong. r4's one-package choice is a defensible layering move that avoids a second top-level name and keeps session_topology below the other topologies in the dependency order. The paper's claim is narrow: given the dual classification the kit recognizes and the vocabulary states, the split that mirrors the two classifications is the clearer tree, and the cost is modest and bounded (one extra package name, one paper, one agent-resolved decision).

## Topology construction after the split

### What stays in `topologies/session/`

The topology-class pieces:

- `__init__.py` holds `session_topology(config: SessionConfig) -> Topology` and the construction of the `Topology` value at :1832. It wires every Producer, every Trigger, every View, every initial, the termination policy. It constructs a Topology in the sense `current.json:94` defines.
- `structs.py` holds the 23 session event Structs the Topology emits and consumes — `UserMessage`, `ModelReply`, `ToolCall` (if session-local), `FileWritten`, `SessionStarted`, `SessionEnded`, `TopologyRunStarted`, `TopologyRunEnded`, etc. Vocabulary v0.7 ratifies their names.
- `vocabulary.py` holds the pinned `SessionProducerKind` and `SessionTriggerId` closed enums (`r4:280-287`), plus the Attachment, LanguagePairing, LanguageStream, RunOutcome and RunSession value objects.
- `views.py`, `turn.py`, `handoff.py`, `record.py`, `transcript.py` — the reducer View, the Phase enum, the turn reader, the record read model, the transcript projection.
- `ci.py` — the CI session topology (`ci_session_topology`) that the bundled registry reaches.
- `config.py` — `SessionConfig`, the frozen record `r4:401-416` describes.
- `prompts/`, `skills.py` + `skills/`, `roles.py`, `model_class.py`, `session_prompt_producer.py`, `language_lines.py`, `language_producer.py`, `language_view.py`, `interrupt_fragment_producer.py`, `environment.py`, `context_slice.py`, `context_windows.py` — the Producer factories, the prompt texts, the skills producer, role prompts.
- `run.py` holds `RunSpec`, `compose_run`, `first_message`, `write_report`. `compose_run` is called from inside `session_topology`'s run branch; it is topology-adjacent. r4:576 names RunSpec as "a plain record" that moves to the top-level session. Under Layout B, RunSpec travels with the service (the runs/ operations use it) while `compose_run` and `first_message` stay with the topology construction. See §6 below for the split within `run.py`.

The bundled registry at `topologies/__init__.py:47` continues to read `from .session.ci import ci_session_topology`. No change. The record_path case at `topologies/__init__.py:256` introduced by sprint 524 goes away with the revert, which has already landed (`5be9ab8b`).

### What the topology constructor needs from outside

Seven classes of dependency, grouped by r4's intended destination:

| Need | Destination | Source line in session |
|---|---|---|
| `Tool`, `ToolContext` (in SessionConfig and skills producer) | `substrate.tools` (after sprint 525) | `config.py:33-34`, `skills.py:30`, `mcp_channel.py:29`, `session_prompt_producer.py:28` |
| `TaskTable`, `TaskStatus` | `substrate.tools.background` | `__init__.py:43`, `config.py:33` |
| `TOOL_NAME_BUILD`, `TOOL_NAME_DELEGATE`, `TOOL_NAME_REVIEW`, `TOOL_NAME_DELEGATE` constants | `substrate.tools` | `vocabulary.py:31`, `delegate.py:35` |
| `_tool_factory` | `topologies.tool_loop` (the tool-loop topology; same layer) | `__init__.py:42` |
| `ollama_tools`, `suite_describe`, `CALCULATOR`, `_named_to_positional` | `substrate.tools` | `mcp_channel.py:29`, `session_prompt_producer.py:28`, `ci.py:35`, `__init__.py:738` |
| `ToolCall`, `ToolResult`, `FinalAnswer` (wire structs of the tool-loop topology) | `topologies.tool_loop` | `handoff.py:12`, `transcript.py:32`, `turn.py:40`, `views.py:19`, `record.py:32`, `context_slice.py:19`, `vocabulary.py:190`, `__init__.py:1852` |
| `ToolCallOrigin` | `topologies.tool_loop.kinds` | `__init__.py:44` |

After the tools carve-out, the first three rows resolve to `substrate.tools`, two layers below the topologies layer. The fourth, fifth and sixth rows cross into `topologies.tool_loop`, a peer under the same `topologies/` package; the intra-topologies `layers` contract permits the direction. The seventh row (`ToolCallOrigin`) is a kind-code from tool_loop, same peer.

Under Layout B, the topology side has no edge that crosses outside `topologies/` other than the ones every topology has (to `substrate.tools`, `substrate.models`, `substrate.kernel` and the standard modules). The intra-topologies contract stays in use with layers `applications, session, tool_loop` (applications on top, session in the middle, tool_loop at the bottom).

## Session service after the split

### What moves to `substrate/session/`

| File today | r4:554-560 destination | Classification |
|---|---|---|
| `topologies/session/registry.py` | `session/service.py` (r4 names it; Layout B may keep `registry.py` or rename to `service.py` — see §7) | Daemon service |
| `topologies/session/delegate.py` | `session/` | Tool implementation that starts a child session |
| `topologies/session/bundles.py` + `bundles/` | `session/` | Bundle loader + fixture data |
| `topologies/session/naming.py` | `session/` | Name validation |
| `topologies/session/templates/` | `session/` | Template interpolator + template files |
| `topologies/session/workspace.py` | `session/` | Git utility |
| `topologies/session/mcp_channel.py` | `session/` | MCP channel manager |
| `topologies/session/application_registry.py` | `session/` | TOML parser for applications |
| `topologies/session/pair_coding_composite.py` | `session/` | The session opener |
| `topologies/session/runs/` | `session/runs/` | Build, review, hold operations |

Each of the ten movers has a current home under `topologies/session/`. r4:554-560 already assigns each a destination; the only deviation Layout B makes is that these destinations form the complete `substrate/session/` package (no topology files join them), and the topology files stay in place.

### What the service imports

The service drives the session topology. Its imports land on `substrate.topologies.session.*` (the topology side, below it in the layer order). Reading the current session code:

- `registry.py` constructs `SessionManifest` and reads `SessionStatus` (same file). It imports `SessionConfig` from `substrate.topologies.session.config`. `SessionConfig` is topology-side (it is the single parameter of `session_topology`). Under Layout B that becomes `from substrate.topologies.session.config import SessionConfig` — a downward edge from service to topology, the direction the layer order wants.
- `runs/build.py`, `runs/review.py`, `runs/hold.py` import `session_topology`, `SessionConfig`, `RunSpec`, `compose_run`, `first_message`, and several event Structs. All but `RunSpec` and the runs-table interaction are topology-side. Under Layout B: `from substrate.topologies.session import session_topology, SessionConfig; from substrate.topologies.session.run import compose_run, first_message; from substrate.topologies.session.structs import UserMessage, ...`. Downward.
- `delegate.py` imports `Tool`, `ToolContext`, `TOOL_NAME_DELEGATE` (destined for `substrate.tools` after the carve-out), `extract_context_slice` from `topologies.session.context_slice`, `turn_replies` and `DELEGATE_SLASH_SOURCE` from `topologies.session.vocabulary`, and `SessionEndedMidTurn`, `SessionManifest`, `SessionRegistry` from `registry.py` (same service package after the move). Downward to tools, downward to topologies.session, intra-package for registry.
- `bundles.py` imports `SessionConfig` from `topologies.session.config`. Downward.
- `templates/interpolate.py` is largely self-contained. No session imports today; stays that way.
- `workspace.py` is a git utility; no session imports.
- `mcp_channel.py` imports `Tool`, `ollama_tools` from tools (after carve-out), and some session-side types for channel schemas. Downward to tools, downward to topologies.session for schemas.
- `application_registry.py` parses TOML; no session code imports needed at top level.
- `pair_coding_composite.py` is the opener; imports `SessionConfig` and `session_topology` to construct composed sessions. Downward.

Every service → topology edge is downward in the layer order. Every service → tools edge is downward past the topologies layer. No upward edges remain. No `ignore_imports` entries are needed for the service's reach into topology.

### The one preserved upward edge

`topologies.tool_loop.substrate_tools.py:839` holds a function-local import `from ..session.registry import SessionStatus`. Under Layout B, the service's registry lives at `substrate.session.registry`. `substrate.session` is above `substrate.topologies` in the layer order. tool_loop is inside topologies. The edge is upward by one layer. r4:577's cure for this cause reads: "The service takes a list of end-of-session callbacks, registered by whoever owns the table." Under that cure, `substrate_tools` stops reaching into the service; it receives the callbacks it needs through the `ToolContext` or a constructor parameter. The upward edge goes to zero. This is r4's own stated cure (cause #4 at r4:572).

Until the cure lands, one documented `ignore_imports` entry on the main `layers` contract reads `"substrate.topologies.tool_loop.substrate_tools -> substrate.session.registry"`. The same entry existed on the pre-524 contract (with `topologies.session.registry` on the right-hand side) and has been in place since sprint 497. Layout B reuses it with the path updated. The cure lands in a later card, in the same chain as the tools carve-out, and removes the entry.

## Names and references

### The record is unchanged

Every name on the record is derived from the code (r4:260-282) or pinned by a closed `StrEnum` (r4:274). The session's 12 Producer-kind and 21 Trigger-id constants are pinned (session-vocabulary.md ratifies them, and they live in `topologies/session/vocabulary.py`). Layout B does not move `vocabulary.py`; it stays topology-side. The pinned names stay pinned. The record format does not change. The parked-session fixture resumes without renaming.

### No vocabulary tag moves

Vocabulary v0.7 holds no "session service" tag and no "session topology" tag. The Topology class is defined at the ontology layer. The service is an Operator at Layer 6. Both classifications are declared in the rationale doc as a dual-classification entry; no tag enters or leaves the vocabulary. This is the `BOOTSTRAP.md:189` form — declare both classifications, do not split or merge a tag.

The eight-type evolution taxonomy at `PRINCIPLES.md:77-85` does not have a canonical entry for "split a package into two along its dual classification". The closest nearby kinds are `ENTITY_MERGE_PROPOSED` ("same conceptual entity appears under different surface forms across documents") and `TAG_SPLIT_PROPOSED` ("same surface term denotes different events in different contexts"). Neither matches exactly: the entities already have different surface forms (one is `session_topology`, the other is `SessionRegistry`), and no tag splits. The split is a packaging decision, recorded under BOOTSTRAP's Step-7 dual classification, not under the proposal taxonomy. That is the kit-canonical form.

### Paths change; names do not

Import-path changes repoint 60+ importers in substrate and the lines in substrate-ui's `substrate_boundary.py`. The names in those importers do not change. Every `SessionRegistry`, `SessionManifest`, `make_delegate`, `load_bundle`, `pair_coding_application`, `make_worktree`, `McpChannels`, `load_manifests` reaches the same symbol, just at a new path. The contract test at `tests/test_substrate_ui_boundary_contract.py` moves 103 names from 31 paths; under Layout B, the name count stays 103, and the path count stays 31 (the new `substrate.session.*` paths replace the removed `substrate.topologies.session.*` service paths; the `substrate.topologies.session.*` topology paths stay).

## Types at boundaries

### The delegate's tool identity

`delegate.py:35` imports `TOOL_NAME_DELEGATE`, `Tool`, `ToolContext`. These names come from `tool_loop.tools` today and are r4's sprint-525 carve-out targets (`substrate.tools`). Under Layout B, delegate lives at `substrate.session.delegate`, above the topologies layer. Its import of `Tool` and `ToolContext` reaches two layers down to `substrate.tools`, a clean downward edge. Nothing upward.

### End-of-session callbacks

r4:577's cure for cause #4 inverts the dependency between the session service and the tables it must clean up when a session ends. Under Layout B, the service is at top level and `tool_loop.background.TaskTable` and `runs/hold.py:TABLE` live elsewhere. The callback inversion is the same as r4 describes: the service exposes a `SessionRegistry.add_end_of_session_callback(callback: Callable[[SessionId], None])` surface, and whichever owner holds `TaskTable` (or `HoldTable`) registers its cleanup function at startup. The service calls each registered callback on session end. No function-local imports of `runs.hold` or `tool_loop.background` remain in the registry. The upward edges in the session_registry's function-locals go to zero.

### The layer-preservation statement

Under Layout B, the complete `layers` contract reads, top to bottom:

```
substrate.cli
substrate.app                       # if not yet removed per Architect-gated step
substrate.assay | substrate.conformance
substrate.session                   # the SERVICE (new top-level)
substrate.topologies | substrate.reference
substrate.tools                     # after sprint 525's carve-out
substrate.models
substrate.projections | substrate.testing
substrate.api                       # if not yet removed per Architect-gated step
substrate.kernel
```

Plus the intra-topologies contract inside `substrate.topologies/`:

```
applications
session                             # the TOPOLOGY, stays in topologies/
tool_loop
```

`ignore_imports`:
- `substrate.api -> substrate.session.bundles` (lazy `__getattr__` already in place since sprint 522).
- `substrate.topologies.tool_loop.substrate_tools -> substrate.session.registry` (the one preserved upward edge; removed when r4:577's callback cure lands).

No other exceptions. Compare the pre-revert sprint 524 contract: two upward exceptions in BOTH directions (the bundled registry up-edge + the substrate_tools up-edge). Layout B eliminates one of them (bundled stays legal because session.ci is in topologies, same package).

## Module organization and dependency direction

### r4's Mikado order under Layout B

r4:581 names the Mikado Method as the ordering technique: attempt a move, note what breaks, revert, do the prerequisite first. Layout B's cards, in Mikado order:

1. **Tools carve-out** (sprint 525's intent, re-sized as a chain). `Tool`, `ToolContext`, the per-tool arg Structs, the suite functions, the tool-name constants move from `topologies/tool_loop/tools.py` and `topologies/tool_loop/background.py` to `substrate/tools/` and `substrate/tools/background.py`. Session's 19 upward edges that pull these drop to downward edges. r4:572 (cause #1) resolves. No Layout-specific decision yet.

2. **Delegate-to-service move**. `delegate.py` moves from `topologies/session/delegate.py` to the new `substrate/session/delegate.py` (the new top-level package first appears here; `substrate/session/__init__.py` is created to re-export). r4:574 (cause #2) resolves. The move pulls `substrate_tools`'s function-local session imports with it: either they fold into module-level downward edges (tool_loop → session is upward now that session is at top level, so they stay function-local), or `substrate_tools` stops reaching into the service via the callback cure in step 4.

3. **Non-delegate service pieces move**. `registry.py`, `bundles.py`+`bundles/`, `naming.py`, `templates/`, `workspace.py`, `mcp_channel.py`, `application_registry.py`, `pair_coding_composite.py`, `runs/` each move from `topologies/session/` to `substrate/session/`. Mikado order matters: `registry.py` moves first because the daemon's and CLI's primary imports reach it, then `bundles.py` (sprint 519 already moved it once; the move here is up one layer), then the leaf utilities, then `runs/`.

4. **End-of-session callback cure**. The registry gains `add_end_of_session_callback`. `runs/hold.py` and `tool_loop/background.py` register their cleanup at construction. The two function-local imports in `registry.py` (`from ..runs import hold`, `from ..tool_loop.background import ...`) go. r4:577 (cause #4) resolves. The `substrate_tools -> session.registry` `ignore_imports` entry is removed because `substrate_tools` stops reaching into the service.

5. **RunSpec move**. `run.py`'s `RunSpec` moves to `substrate/session/run.py` (service-side). `compose_run`, `first_message`, `write_report` stay at `topologies/session/run.py` (topology-side, used by `session_topology`). `session_topology` accepts a finished Fragment per r4:576's cure, which eliminates the function-local `from ..runs.run import first_message` at `__init__.py:1258` and the `from ..runs import hold` at `:669`. r4:576 (cause #3) resolves.

6. **Contract simplification**. The `layers` contract gains `substrate.session` as a top-level layer above `substrate.topologies`. The intra-topologies contract stays at `applications, session, tool_loop`. The two `ignore_imports` entries described in §5 above are the only exceptions; after step 4 lands, one of them goes.

Each card is ≤2 files or logged as a Hard Rule 6 exception with grounds (TECHNIQUES entry 17: "Chain-of-small-sprints over one-big-sprint"). The movers are atomic: `git mv` carries file history; the move itself touches one file at the source and its importers. The `layers` contract is edited in one card.

### The behaviour contract

Every card in the chain is behaviour-preserving. The Golden Master records on `tests/golden/*/events-*.jsonl` do not move or regenerate. The parked-session fixture resumes under the same topology at every stage. The conformance suite stays at 15 pass / 0 fail / 1 skip / 1 timeout. `lint-imports` prints 3 kept, 0 broken at the end of each card. `scripts/ci_local.sh` returns zero at the end of each card.

### The cross-repo cadence

Six cards change paths substrate-ui imports (steps 2, 3's sub-cards for registry + bundles, step 4, step 5). Each lands as a paired commit: substrate first with its card, substrate-ui second with the `substrate_boundary.py` repoint, tested together in the worktree pair, merged together. SEQUENCE:92 names the pattern. Build commands 1-7 run on substrate-ui at every paired merge; commands 8-16 (the packaged-app harnesses) run at the end of the chain.

## Standard implementation

The full target layout under Layout B:

```
src/substrate/
  __init__.py      Producer Event Bus View Predicate Trigger Route TerminationPolicy
                   Record Topology Fragment Initial Runtime
  kernel/          passes the minimality test; imports nothing above itself
    event.py …     (nine files per r4:906-921)
  views.py         standard Views
  termination.py   recipes
  predicates.py    combinators
  joins.py         Join + fan-in helpers
  composition.py   namespacing, embedded_substrate
  record.py        Record, the typed read model
  replay.py        replay levels
  testing.py       assert_event and friends
  models/          Responder + capability Protocols + adapters
  tools/           Tool[Args], ToolContext, the tool suite, one Struct per tool
                   (sprint 525's target; shared by tool_loop, session's delegate, and other
                    tool-using topologies)
  topologies/      one package per topology; _shared/ for the conversation engine + instruments
    session/       the SESSION TOPOLOGY: events, TurnState reducer View, prompts, SessionRecord,
                   SessionConfig, session_topology() construction, ci_session_topology, Producers,
                   run.py's compose_run and first_message
    tool_loop/     the tool-loop topology + its wire Structs (ToolCall, ToolResult, FinalAnswer,
                   ToolProgress, ToolCallOrigin) + agency.py
    applications/  three application topologies + their state
    _shared/       conversation.py, instruments/, best_of_n Fragment
    code_review/   …
    (and the other topology packages)
  session/         the SESSION SERVICE: SessionRegistry, delegate, bundles, naming, templates,
                   workspace, mcp_channel, application_registry, pair_coding_composite, runs/,
                   run.py's RunSpec
                   — the Layer-6 operator that drives the session topology
  language/        as now
  assay/           as now
  conformance/
  cli/             one module per command group
```

Dependencies run one way, enforced by import contracts inside `tools`, `topologies` and `session` as well as across the top level: `kernel`, then the standard modules, then `models`, `tools`, `topologies`, `session`, `assay`, `cli`. Function-local imports for cycle-breaking do not exist after r4:572-577's four cures land.

Compare r4:942's order: `kernel, standard modules, models, tools, session, topologies, assay, cli`. r4 places session BELOW topologies so topologies/tool_loop can import session. Layout B places session ABOVE topologies so the service, which drives the topologies, sits at a layer that reflects its role as the operator. The intra-topologies contract still forbids session-topology → tool_loop at module level after the tools carve-out resolves the 19 downward edges that currently cross through tool_loop. Where today's wire structs force a session-topology → tool_loop edge (seven files: `turn.py`, `handoff.py`, `transcript.py`, `record.py`, `context_slice.py`, `vocabulary.py`, `__init__.py`, plus views.py), the intra-topologies contract permits the direction because both sit under `topologies/`.

## Proof — what is verified and what is unproven

### What is verified

The vocabulary classification. `session_topology` constructs a `Topology`. Confirmed at `topologies/session/__init__.py:1014` and :1832. Vocabulary v0.7 at `current.json:94` defines a Topology; the code's artifact fits the definition.

The dual classification. r4:581 and r4:798 name the session service as a distinct concept from the session topology. BOOTSTRAP:189 declares the pattern.

The seven-entry non-topology table. r4:548-562 lists seven non-topology items in `topologies/`, with destinations in `session/` or `topologies/_shared/`. Under Layout B, the seven items land at `substrate/session/` (six of them) and `topologies/_shared/` (two of them), matching r4's stated destinations.

The import-edge count. 23 module-level upward edges from session → tool_loop today, categorized: 19 that resolve to `substrate.tools` after the carve-out, 4 to `substrate.topologies.tool_loop` (wire structs) that stay intra-topologies. 1 function-local upward edge from tool_loop.substrate_tools → session.registry that becomes a documented `ignore_imports` entry and is removed by r4:577's cure. 1 downward edge from `topologies/__init__.py:47` → `topologies.session.ci.ci_session_topology` that stays as-is.

The contract after the moves. Three contracts, each named above; two `ignore_imports` entries pre-cure, one post-cure.

### What is unproven

The split has not been built. The research has not written `tv.py`-equivalent throwaway code in which the service is at `substrate/session/` and the topology is at `topologies/session/` and the pair runs the ensemble topology or a stand-in session topology to a terminal with Golden Master equivalence. Without that, the "the move preserves behaviour" claim rests on the mechanical argument that every move is a `git mv` with import repoints — same contract as r4's design proofs for ensemble's rewrite. The empirical gap is smaller than r4 faced (r4 rewrote the topology's shape; Layout B relocates files without changing shapes), but it is still a gap.

The session topology has not been rewritten as a reducer View (`TurnState` + pure `advance(state, event)`). `REVIEW-2026-11-23-substrate-refactor-plan.md:21` names this as the one largest unproven claim of the refactor. Layout B does not depend on the reducer View (the current session implementation is the one that moves), but the stage-7 session work and Layout B's step-6 (RunSpec split + compose_run staying topology-side) interact: the reducer View, when written, must still satisfy the layer direction Layout B states.

The parked-session fixture has not been resumed under the moved service. `REVIEW-2026-11-26-stages-0-5.md` finding B records that no test resumes the parked-session fixture under the converted session topology today. Layout B's chain inherits this gap; each card in the chain runs the fixture, which does not currently exist as a test. The fixture lives at `tests/golden/parked_session.record` (generated by `scripts/gen_parked_session_record.py`, committed at card 362). A test consuming it is itself prerequisite work.

### What the paper proposes to prove before dispatching

- **One empirical pass**, equivalent to r4:234's test rewrite of the ensemble topology: build the split in a throwaway tree, move three representative files (`registry.py`, `delegate.py`, `bundles.py`), repoint a minimal set of importers, run the session CI test suite, confirm byte-equivalence on the committed records and parked-session resume. If it holds, the chain's first card lands. If it does not, the failure is named and the chain is rescoped before any `git mv` runs on `main`.

- **A parked-session fixture consumer test** (resolution of `REVIEW-2026-11-26-stages-0-5.md` finding B), landed before the chain's first card. Without it the behaviour contract has no test behind it for the specific case Layout B must preserve.

- **The dual-classification record on BLACKBOARD** as an `agent-resolved` entry recording what the vocabulary and the kit's BOOTSTRAP Step 7 say, with the grounds. This is bookkeeping, not code, and is a one-paragraph append.

## What this does NOT settle

- Whether `RunSpec` goes service-side (as r4:576 reads) or stays topology-side and the runs/ operations import it downward. Layout B's §4's option 5 recommends the split: `RunSpec` with the service (service-side callers), `compose_run` and `first_message` with the topology (topology-side wiring). An alternative keeps all of `run.py` together service-side and returns a Fragment as r4:576 says. The empirical pass above decides; neither choice breaks the layer direction.

- Whether to rename `registry.py` to `service.py` per r4:554's destination. Pro: r4 names it `session/service.py`. Con: the current file is `registry.py`, and callers reach `SessionRegistry` at `session.registry.SessionRegistry` today. The rename is a public-path change beyond what Layout B's split needs, and belongs with the Architect-gated public-module names per `BREAKDOWN-2026-12-03-stage12-module-organization.md:30-36`. Kept separate; noted here.

- The four tool-loop wire Structs (`ToolCall`, `ToolResult`, `FinalAnswer`, `ToolCallOrigin`). Layout B places them under `topologies/tool_loop/` where they live today, and the intra-topologies contract permits the topology side's imports of them. An alternative moves them to `substrate.tools` as part of the Tool abstraction. The alternative broadens the tools carve-out's scope. Layout B does not require it; the decision folds into sprint 525's chain and is settled there.

- The order of step 1 (tools carve-out) against step 2 (delegate move). Step 2 depends on step 1 for `Tool`/`ToolContext`/`ToolName_DELEGATE` to land at `substrate.tools`. The chain runs tools first, then delegate.

- Whether the chain runs during a substrate-ui halt window. `REVIEW-2026-11-23-substrate-refactor-plan.md:35` notes substrate-ui's halt-window plans are two weeks stale. The Architect confirms current substrate-ui activity before the chain's first paired card dispatches.

## Sources and attributions

Fowler's catalog — Move Function, Branch by Abstraction, Strangler Fig, Parallel Change — <https://refactoring.com/catalog/>. Feathers — characterization testing — <https://michaelfeathers.silvrback.com/characterization-testing>. The Mikado Method — <https://mikadomethod.info/>. Evans's ubiquitous language — Fowler's summary, <https://martinfowler.com/bliki/UbiquitousLanguage.html>. `sdd-kit-3/grammar/BOOTSTRAP.md:189` for the dual-classification rule. `sdd-kit-3/grammar/PRINCIPLES.md:77-85` for the eight-type evolution taxonomy. `RESEARCH-2026-11-09-substrate-design-and-boundary-r4.md` lines 548-581 (non-topology table + cycle causes and cures), 645 (one session topology), 798 (session service), 902-942 (standard implementation + layer order). `SEQUENCE-2026-11-09-substrate-refactor.md:92` (paired commits), :243-251 (stage 12). `BREAKDOWN-2026-12-03-stage12-module-organization.md:30-36` (Architect-gated public-module names). `process/signals/current.json:93-94` (Topology definition). `REVIEW-2026-11-23-substrate-refactor-plan.md:21-35` (session as the unproven case; substrate-ui staleness). `REVIEW-2026-11-26-stages-0-5.md` finding B (parked-session fixture consumer test).

## Still not read

- `RUNBOOK-2026-11-20-substrate-r3.md` (operational runbook; not design-philosophy source, held back).
- `src/substrate/topologies/session/__init__.py` in full (1832 lines); specific-line claims above are flagged.
- The three retired research-paper versions in `superseded/` (r1 r2 r3); r4 line 3 states r4 is structurally identical to r3.
- `BREAKDOWN-2026-12-03-stage12-cycle-break.md` was read (34 lines); it confirms the four-cause chain Layout B inherits.

A follow-on round reads the session constructor in full before the first chain card dispatches, so the move's internal-import rewrite is grounded in the real file, not in inference from greps.
