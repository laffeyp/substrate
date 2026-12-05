# What `session` is, where it goes, and why sprint 524 got it wrong

2026-12-05. Research triggered by the Architect's 2026-12-05 paste and the direction "we need to recenter on this information. update any incorrect documents, and proceed," followed by "do the real research on the code the real research on the split the real research on the refactor process And do this correctly."

Sprint 524 has been reverted on both repos (substrate: `55eaaa15 → 5be9ab8b`; substrate-ui: `f5aa03b → 5096af1`). The tree sits at the pre-524 structural state. Nothing from sprint 526 landed. This file is the research; a sprint card is not written yet.

## Part 1 — the code as it is

### Session's shape in the package

`src/substrate/topologies/session/` holds 35 entries (23 `.py` files and 5 subdirectories):

```
__init__.py  application_registry.py  bundles/  bundles.py  ci.py  config.py
context_slice.py  context_windows.py  delegate.py  environment.py  handoff.py
interrupt_fragment_producer.py  language_lines.py  language_producer.py
language_view.py  mcp_channel.py  model_class.py  naming.py
pair_coding_composite.py  prompts/  record.py  records/  registry.py  roles.py
run.py  runs/  session_prompt_producer.py  skills/  skills.py  structs.py
templates/  transcript.py  turn.py  views.py  vocabulary.py  workspace.py
```

The topology constructor sits in `__init__.py`:

- `src/substrate/topologies/session/__init__.py:1014` — `def session_topology(config: SessionConfig) -> Topology:` — the function signature returns a `Topology`.
- `src/substrate/topologies/session/__init__.py:1832` — `return Topology(...)` — the literal construction site.

The bundled-topology registry at `src/substrate/topologies/__init__.py` registers `"session"` beside `fanout_review`, `best_of_n_verified`, `research_sweep` and `daily`. The CI factory `ci_session_topology` is imported at `src/substrate/topologies/__init__.py:47` from `.session.ci` and placed in the `BUNDLED` dict.

### The cross-topology import edges

Session reaches UP to `tool_loop` at module-import time in 23 places (grep captured in `greps.txt` in this folder):

| In session file | Pulled from tool_loop | For |
|---|---|---|
| `__init__.py:42` | `_tool_factory` | the tool Fragment |
| `__init__.py:43` | `.background.TaskStatus` | background-task view |
| `__init__.py:44` | `.kinds.ToolCallOrigin` | TurnState payload |
| `__init__.py:45-46` | `.tools.*` | tool suite + constants |
| `__init__.py:738` | `.tools._named_to_positional` | function-local, legacy arg shape |
| `__init__.py:1852` | `FinalAnswer, ToolCall, ToolResult` | after-definition re-import |
| `config.py:33-34` (TYPE_CHECKING) | `TaskTable`, `Tool` | type-only |
| `context_slice.py:19` | `FinalAnswer` | record projection |
| `ci.py:35` | `.tools.CALCULATOR` | CI tool pin |
| `delegate.py:35` | `TOOL_NAME_DELEGATE, Tool, ToolContext` | delegate tool |
| `handoff.py:12` | `ToolCall` | handoff event |
| `mcp_channel.py:29` | `.tools.Tool, ollama_tools` | MCP-side tool list |
| `record.py:32` | `FinalAnswer` | record read model |
| `session_prompt_producer.py:28` | `.tools.Tool, suite_describe` | prompt builder |
| `skills.py:30` | `.tools.Tool, ToolContext` | skills producer |
| `transcript.py:32` | `FinalAnswer, ToolCall, ToolResult` | transcript renderer |
| `turn.py:40` | `ToolResult` | turn phase enum |
| `views.py:19` | `ToolResult` | tool-result view |
| `vocabulary.py:31` | `.tools.TOOL_NAME_BUILD, TOOL_NAME_DELEGATE, TOOL_NAME_REVIEW` | name pins |
| `vocabulary.py:190` | `FinalAnswer` | after-definition re-import |

Tool_loop reaches INTO session once, function-local, at `src/substrate/topologies/tool_loop/substrate_tools.py:839`: `from ..session.registry import SessionStatus`. That is a service-side reach, not a topology-side one.

Topologies' `__init__.py` reaches into `session.ci` at `topologies/__init__.py:47` to register the bundled topology.

The types session pulls from tool_loop divide cleanly into two kinds:

1. **The Tool abstraction and its suite.** `Tool`, `ToolContext`, `_tool_factory`, `TaskTable`, `TaskStatus`, `ollama_tools`, `suite_describe`, `CALCULATOR`, `TOOL_NAME_*`, `_named_to_positional`. These are not tied to the tool-loop topology; any topology that uses tools would use them. r4:931 names their home: `substrate/tools/`.
2. **The tool-loop wire structs.** `ToolCall`, `ToolResult`, `FinalAnswer`, `ToolCallOrigin`. These are events the tool-loop Topology emits and consumes; the session reads them because its Record and transcript read tool activity. They are not tool-abstraction types — they are wire types of the specific loop topology.

The second group matters for the layering question (Part 3).

## Part 2 — what `session` is, by the project's own definition

### Vocabulary v0.7

`process/signals/current.json:93-94` carries the ratified definition:

> "name": "Topology",
> "definition": "A frozen, validated declaration built from the nine typed pieces (Producer, Event, Bus, View, Predicate, Trigger, Route, TerminationPolicy, run record), not itself one of the nine but the arrangement MADE from them (v0.5; was 'the frozen registered set ... one of the eight named primitives'). It is constructed directly from typed parts and validated in its constructor... A Fragment plus its initial Producers plus a termination is a Topology."

`session_topology(config) -> Topology` at `topologies/session/__init__.py:1014` constructs and returns one. Session is a Topology by vocabulary.

### r4

r4 is `process/planning/substrate-boundary-and-runbook-2026-11-09/RESEARCH-2026-11-09-substrate-design-and-boundary-r4.md`, 947 lines, fourth version 2026-11-28.

**r4 names the session topology, line 645:**
> "The recorded rule that new session-like topologies start as a literal copy of `session/` is a separate, standing decision about how those are authored. The BLACKBOARD also records that the driven end of a turn is composed onto the one session topology."

**r4 names the session service, lines 581 and 798:**
> "The session service takes end-of-session callbacks in place of importing their owners." (line 581)
> "The session service owns the tables that are about sessions and hands them to what needs them." (line 798)

r4 treats *the session topology* and *the session service* as two linked but distinct things. Both are named directly in r4's prose.

**r4's target package layout, lines 902-940, in full:**

```
src/substrate/
  __init__.py      Producer Event Bus View Predicate Trigger Route TerminationPolicy
                   Record Topology Fragment Initial Runtime
  kernel/          passes the minimality test; imports nothing above itself
    event.py …     (nine files)
  views.py         standard Views, typed, holding decoded Structs
  termination.py   recipes
  predicates.py    completed, count_at_least, the common forms and the combinators
  joins.py         Join and the fan-in helpers
  composition.py   namespacing, embedded_substrate
  record.py        Record, the typed read model; inspection queries as methods; attach
  replay.py        replay levels
  testing.py       assert_event and friends, shared stand-ins
  models/          Responder and capability Protocols, Ollama, CLI, deterministic, Decorators
  tools/           Tool[Args], ToolContext, the tool suite, one Struct per tool
  session/         events, TurnState reducer View, topology, prompts, SessionRecord, SessionConfig,
                   service (now session_registry), delegate, runs/, bundles, workspace
  topologies/      one package per topology; _shared/ for the conversation engine,
                   instruments and the best-of-N fragment
  language/        as now
  assay/           as now, with swebench under it and a generic Case[P]
  conformance/
  cli/             one module per command group; imports public modules only
```

The `session/` entry at line 932-933 holds **both** the topology ("events, TurnState reducer View, topology, prompts, SessionRecord, SessionConfig") **and** the service ("service (now session_registry), delegate, runs/, bundles, workspace"). r4 does not split them into two packages. One package, `substrate/session/`, carries both roles.

**r4's dependency order, line 942:**

> "Dependencies run one way, enforced by import contracts inside `session`, `tools` and `topologies` as well as across the top level: `kernel`, then the standard modules, then `models`, `tools`, `session`, `topologies`, `assay`, `cli`. Function-local imports for cycle-breaking do not exist."

The build-up reads left-to-right: lower names are imported by later ones. **Session is listed BEFORE `topologies`.** In this layer order, `topologies/tool_loop`, `topologies/applications`, `topologies/_shared` can import `session` — not the other way. Session imports only `tools`, `models`, the standard modules, and `kernel`.

That direction of dependency is the opposite of what sprint 524 landed (session above topologies, with upward exceptions in both directions).

### What does not exist in r4

A verbatim grep of r4 for "session is not a topology" returns zero hits. The phrase was in sprint 524's card only. Nothing in r4 says session is not a topology; r4 names "the session topology" at line 645.

A verbatim grep of r4 for a "Contents of `topologies/`" table also returns no such table. r4 names `topologies/` once (line 934) as "one package per topology; _shared/ for the conversation engine, instruments and the best-of-N fragment". r4 does not enumerate seven non-topology entries.

The seven-entries table in the Architect's 2026-12-05 paste is a reading of other r4 passages; r4 itself does not render it as a table.

### SDD-kit-3

`sdd-kit-3/AGENTS.md`'s hard rule 4 — resolve-and-record — requires every decision to name grounds (project — path or Decision; SDD — file/rule/technique; practice — source). Sprint 524's card cited r4 for a phrase r4 does not contain. The decision to reclassify session was not grounded in any source that exists.

AGENTS.md's hard rule 6 — sprint sweet spot ≤2 files / one concept — the card described 250+ importers across two repos in one move. The card logged this as a Hard Rule 6 exception in the Hand-author log; ten cards have logged the same exception over the stage-12 arc (495, 500, 512, 513, 516, 519, 520, 521, 522, 524). An exception that is the routine form is no longer an exception.

AGENTS.md does not contain a "BOOTSTRAP Step 7" clause on dual classification. The Architect's paste referenced one; it is not in sdd-kit-3's AGENTS.md. The paste may refer to `sdd-kit-3/grammar/BOOTSTRAP.md`, which I have not read in this research turn; it is not confirmed.

## Part 3 — the design question and its options

### The dependency pre-condition

Session's 23 upward edges to `topologies/tool_loop/` fall into two types (Part 1). After the tools carve-out (sprint 525's intent — currently deferred), the 19 edges that pull `Tool`, `ToolContext`, `TaskTable`, `TaskStatus`, the suite functions and the tool-name constants resolve DOWN to `substrate/tools/`, not up to `tool_loop`. The remaining 4 edges pull wire structs: `ToolCall`, `ToolResult`, `FinalAnswer`, `ToolCallOrigin`. These are the loop topology's events.

**Those four wire structs are the layering pivot.** As long as they live in `topologies/tool_loop/`, a package that imports them must sit above `topologies/tool_loop/` in the layer order. r4:942 places `session` below `topologies`, so under r4 the four wire structs must move too — or `session.transcript`, `session.turn`, `session.views`, `session.record`, `session.context_slice`, `session.vocabulary`, `session.handoff` must stop importing them, or they become permanent exceptions.

Two shapes solve the layering:

**Shape A.** Move the four wire structs out of `tool_loop/` to a shared location that sits below session. Candidate homes: `substrate/tools/` (if ToolCall/ToolResult/FinalAnswer are viewed as part of the tool abstraction), or a new top-level `substrate/tool_events.py`. r4 does not explicitly place these.

**Shape B.** Keep the four structs in `tool_loop/`. Accept that `session` cannot sit below `topologies` in a layer contract. Either keep session under `topologies/session/` (status quo), or document the exceptions.

### Three readings of the layout

**Option A — r4 as written.** One package at `substrate/session/`, holds both the topology and the service. Layered BELOW `substrate/topologies/`. `topologies/tool_loop/` imports from `session`, not the other way.

Pre-conditions:
- Tool abstraction carved out (sprint 525's intent, re-sized).
- The four tool-loop wire structs placed below session, or imported only function-local.
- Bundled registry at `topologies/__init__.py:47` re-wired: `ci_session_topology` cannot come from `.session.ci` because session is now outside `topologies/`. The import becomes `from substrate.session.ci import ci_session_topology`.

Consequences:
- Clean one-way import chain. No `ignore_imports`.
- `substrate.session` is a public peer package alongside `models`, `tools`, `topologies`. It is both the one bundled session topology and the service.
- The vocabulary name "topology" names an object; `substrate.session` is a package whose contents include that object. The package name is not required to match the ontological class.

**Option B — the Architect's paste split.** Session topology under `topologies/session/`; session service at `substrate/session/`. Two packages, one word, dual classification.

Pre-conditions:
- Tool abstraction carved out (same as A).
- The four wire structs handled (same as A).
- A proposal under `grammar/PRINCIPLES.md`'s eight evolution types records the dual classification in the vocabulary.

Consequences:
- Session the topology lives with the other topologies, matching the vocabulary definition at the directory level.
- Session the service lives at top level, named for its role in session running.
- Two packages share a word. Callers read `substrate.topologies.session` for Structs/config/topology; `substrate.session` for registry/delegate/bundles.
- Doesn't match r4's "one `session/` package" directive on line 932-933.

**Option C — leave session where it is.** `topologies/session/` stays. Tools carve-out happens on its own (sprint 525 reworked). No session lift at all for now.

Pre-conditions: none.

Consequences:
- The r4 goal "lift session to top level" is deferred indefinitely.
- The one-way dependency chain r4 wants is only partially realized (after tools carve-out, the intra-topologies contract gets simpler but session stays in the layer).
- No new vocabulary proposal needed; no new package naming decision.

### What separates the options

The vocabulary (Part 2) establishes session IS a topology. That does not by itself decide the package directory — directory layout reflects dependency grouping, not ontological classification. A Topology is "the arrangement made from" the nine pieces; a package is a filesystem home.

r4's position (option A) treats session as structurally privileged: it is the one bundled topology that every other topology composes onto (r4:645). r4 pulls it out of `topologies/` because other topologies depend on it, and the layer order needs it below them.

The Architect's position (option B) takes the vocabulary literally at the directory level: a Topology belongs in `topologies/`. The service piece gets its own home.

Option C defers the question.

### Dependency ordering shows what is unavoidable

Both A and B require the tools carve-out first. Without it, `substrate.session` cannot sit below `substrate.topologies.tool_loop`, because 19 of session's 23 upward edges go through tool_loop's tool surface. Sprint 524 lifted session without the carve-out and had to pay for it in two upward-exception entries plus a layer-direction reversal. The ordering lesson is independent of A vs B: **tools carve-out is the gate.**

## Part 4 — what sprint 524 and the stage-12 arc got wrong, mechanically

### Sprint 524's specific failures

1. **Invented citation.** The card at `process/sprints/sprint-524-session-to-top-level.md:10` cited `design r4 §"Contents of topologies/" ("session is not a topology")`. Both the section name and the quoted phrase are absent from r4. The ground named for the decision was not a real source.

2. **Direction reversed.** r4:942 places `session` BELOW `topologies` in the layer order. Sprint 524 placed `substrate.session` ABOVE `substrate.topologies`. The card never examined the dependency order r4 names and defaulted to session-above-topologies to keep the contract parseable.

3. **Upward exceptions in both directions.** The card required two `ignore_imports` entries: `topologies -> session.ci` (for the bundled registry) and `tool_loop.substrate_tools -> session.registry` (for SessionStatus). A module placed outside the layer that needs exceptions in both directions is misplaced. This was visible in the card's own pyproject.toml diff.

4. **No vocabulary proposal.** The move changed where a Topology-class artifact lives relative to the `topologies/` package. If this is a reclassification (as the Architect argues it was), rule 2 requires a typed proposal. The card dispatched without one. BLACKBOARD now carries the 2026-12-05 agent-resolved entry recording the dual classification — written after the sprint landed, not before.

### The stage-12 arc's pattern

Cards 495, 500, 512, 513, 516, 519, 520, 521, 522, 524 — ten Hard Rule 6 exceptions logged in `process/WORKING_AGREEMENT.md`'s Hand-author log over the stage-12 arc. The rule's purpose (hazard-of-bypass visibility) is defeated when the bypass is routine. Each card renames the rule-6 exception as "atomic one-concept rename/carve-out," but the atomicity is a package-level claim; the file count per card is 20-250.

The grounds field in cards 519-524 cites r4 and SEQUENCE, but the phrases cited are not always literal matches. Spot-checks against r4's text have never been a dispatch gate.

### Process control, if the Architect decides to adopt one

Three mechanical checks could run before every card dispatches. Each is cheap and catches a specific failure type:

1. **Citation grep gate.** For every `plan:` phrase in a card's frontmatter that quotes an existing document, grep that document for the phrase. If it is not there, the card does not dispatch. Catches sprint 524's invented citation directly.

2. **Layer-order check.** Before any package move, read r4:942's layer order line, and name explicitly which existing imports would cross the proposed layering. If any cross against the layer direction, the card names them and either moves them, exempts them with grounds, or declares the move out of order.

3. **Vocabulary-class move flag.** When a move crosses a package that names a vocabulary class (`topologies/` for Topology, `producers/` if one existed for Producer, etc.), the card names what classification is changing and either cites an existing decision or adds a new proposal. Catches silent reclassifications.

These controls are mechanical. They do not replace the research; they catch the gap between what a card claims and what the sources say.

## Part 5 — what this research does NOT settle

- **Which option (A, B, C) the Architect picks.** The evidence names what each option costs and what each requires. The pick is the Architect's.
- **Where the four tool-loop wire structs (`ToolCall`, `ToolResult`, `FinalAnswer`, `ToolCallOrigin`) go.** r4 does not place them. Both A and B need a placement decision; C does not.
- **Whether dual classification requires a vocabulary proposal.** AGENTS.md hard rule 2 says vocabulary is the contract. Whether moving a Topology-class artifact between directories counts as a vocabulary change is itself a resolve-and-record question. `sdd-kit-3/grammar/PRINCIPLES.md` and `sdd-kit-3/grammar/BOOTSTRAP.md` have not been read in this research turn; one of them likely has the answer.
- **The sprint ordering.** If the Architect picks A or B, the tools carve-out happens first. If C, nothing moves. The ordering follows from the pick.

## Sources read, this turn

- `process/signals/current.json`, lines 2 (version note) and 85-110 (Quiescence/Topology/Runtime/Writer/Run/RunResult definitions).
- `process/planning/substrate-boundary-and-runbook-2026-11-09/RESEARCH-2026-11-09-substrate-design-and-boundary-r4.md` — targeted sections at lines 1-50, 275-295, 475-480, 580-650, 785-800, 900-947. Not yet read in full.
- `process/sprints/sprint-524-session-to-top-level.md` in full.
- `process/sprints/sprint-525-tools-package-carve-out.md` in full (marked deferred).
- `src/substrate/topologies/__init__.py` lines 1-30, 190-220.
- `src/substrate/topologies/session/__init__.py` greps for `session_topology`, `Topology(`.
- `src/substrate/api.py` lines 1-293 (the lazy `__getattr__` surface, intact).
- `sdd-kit-3/AGENTS.md` in full (session-start load).
- Live greps across `src/substrate/topologies/session/` for upward imports (23 edges mapped).
- `src/substrate/topologies/tool_loop/substrate_tools.py:839` — the one function-local reach into session.registry.
- git log: substrate main at `5be9ab8b` (revert of sprint 524 landed); substrate-ui main at `5096af1` (revert of sprint 524 follow-on landed).

## Still to read before writing any sprint card

- r4 in full, not just the targeted sections. 947 lines total.
- `sdd-kit-3/grammar/PRINCIPLES.md` and `sdd-kit-3/grammar/BOOTSTRAP.md` — for the vocabulary-proposal rule and anything on dual classification.
- `process/planning/substrate-boundary-and-runbook-2026-11-09/SEQUENCE-2026-11-09-substrate-refactor.md` in full (currently only line 247 was cited by prior cards).
- The stage-12 breakdown document at `process/planning/2026-12-03-refactor-stage12-module-org/` (whatever it contains).
- `src/substrate/topologies/session/__init__.py` in full — 1800+ lines. The topology constructor and its wiring govern what moves and what doesn't.
