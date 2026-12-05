# What `session` is, where it goes, and why sprint 524 got it wrong — round 2

2026-12-05. Round 2 of the research. Round 1 (`RESEARCH-2026-12-05-what-session-is-and-where-it-goes.md`, 267 lines) stays on disk as the first pass; it read r4 and SEQUENCE in parts and missed the "Contents of `topologies/`" section at r4:548-562. Round 2 reads r4 in full, SEQUENCE in full, the stage-12 breakdown, the stages-0-5 review, the refactor-breakdown workflow, and sdd-kit-3's `AGENTS.md`, `foundations/` (01-04), `grammar/PRINCIPLES.md` and `grammar/BOOTSTRAP.md`.

Context: substrate main is at `5be9ab8b` (revert of sprint 524 landed and pushed). substrate-ui main is at `5096af1` (revert of sprint 524 follow-on landed and pushed). No sprint 525 or 526 code lands. `topologies/session/` holds its pre-524 contents (35 entries). `lint-imports` reports 3 kept, 0 broken with the intra-topologies contract named `topologies: session > tool_loop (applications on top)`.

## Part 1 — what `session` is, by the project's three authoritative surfaces

### Vocabulary v0.7

`process/signals/current.json:93-94` carries the ratified definition:

> name: Topology
> definition: "A frozen, validated declaration built from the nine typed pieces (Producer, Event, Bus, View, Predicate, Trigger, Route, TerminationPolicy, run record), not itself one of the nine but the arrangement MADE from them. ... A Fragment plus its initial Producers plus a termination is a Topology."

`src/substrate/topologies/session/__init__.py:1014` reads `def session_topology(config: SessionConfig) -> Topology:`. The function constructs a `Topology` at line 1832 (`return Topology(...)`). The vocabulary admits only one classification: session_topology returns a Topology, therefore session IS a topology by the project's locked ontology.

### r4 (the design document)

r4 §"Contents of `topologies/`" at lines 548-562 is a real section. It opens: "`topologies/` has 29 entries. Fifteen are topology packages. Seven more are directories that hold only committed records and no code." Then the table of seven non-topology entries:

| Entry | What it is | Where it belongs (r4) |
|---|---|---|
| `session_registry.py`, 1,799 lines | A daemon service | `session/service.py` |
| `workspace.py` | A git utility | `session/` |
| `bundled.py` | The registry of named topologies | `topologies/__init__.py` |
| `conversation.py` | An engine several topologies share | `topologies/_shared/` |
| `instruments/` | Side Producers shared by conversation topologies | `topologies/_shared/` |
| `runs/` | Build, review and hold operations on sessions | `session/runs/` |
| `applications/` | Three topologies, a session opener and a TOML parser | The folder stays and holds the three topologies; the opener and the parser move to `session/` |

The session TOPOLOGY itself is NOT on the non-topology list. It is one of the fifteen topology packages r4 counts in the same sentence (line 550).

r4 names "the session service" and "the session topology" as distinct things at lines 581, 798, 645. Line 645: "The BLACKBOARD also records that the driven end of a turn is composed onto the one session topology." Line 581: "The session service takes end-of-session callbacks in place of importing their owners." Line 798: "The session service owns the tables that are about sessions and hands them to what needs them."

r4's target package layout at lines 902-940, the "Standard implementation" section, places session at the top level. Lines 932-933 give its contents:

```
session/         events, TurnState reducer View, topology, prompts, SessionRecord, SessionConfig,
                 service (now session_registry), delegate, runs/, bundles, workspace
```

**r4's target `session/` is ONE package.** It holds BOTH halves — the topology side (events, TurnState reducer View, topology, prompts, SessionRecord, SessionConfig) AND the service side (service, delegate, runs/, bundles, workspace). r4 does not split them into two directories.

r4's dependency order at line 942:

> "Dependencies run one way, enforced by import contracts inside `session`, `tools` and `topologies` as well as across the top level: `kernel`, then the standard modules, then `models`, `tools`, `session`, `topologies`, `assay`, `cli`."

The build-up reads left-to-right: lower names are imported by later ones. Session is listed BEFORE topologies. Under r4's target, `topologies/tool_loop`, `topologies/applications` and `topologies/_shared` import from `session` — not the reverse. Session imports only `tools`, `models`, the standard modules and `kernel`.

### SEQUENCE and the stage-12 breakdown

SEQUENCE:247 (stage 12, Module organization) reads:

> "`record/`, `encoding.py`, `errors.py` and `constants.py` move into the kernel, and standard Views, termination recipes, composition, Predicate combinators and `attach` move out. The cycles between `session`, `tool_loop`, `session_registry` and `runs` are removed. Non-topologies leave `topologies/`. Root modules move to their layers. `cli.py` becomes a package. `api.py` and `app.py` are removed in favour of the package root and named public modules. Tests move to mirror the package. Version 2.0.0."

"Non-topologies leave `topologies/`" is a verbatim SEQUENCE line. It names non-topologies — specifically, the seven r4:548-562 lists. It does not name the session topology or the `topologies/session/` package.

`process/planning/2026-12-03-refactor-stage12-module-org/BREAKDOWN-2026-12-03-stage12-module-organization.md:38-45` gives the Mikado order for stage 12. Step 2 reads: "Break the session/tool_loop/session_registry/runs cycles. The prerequisite for C-2. Move the shared types (the session event Structs among them) to a leaf so the cycle edges disappear." Step 4 reads: "Non-topologies leave `topologies/`; root modules move to their layers; tests mirror the package." The cycle-break is step 2; the non-topology moves are step 4. The breakdown orders cycle-break BEFORE non-topology moves.

### r4's four cycle causes and their cures (r4:570-581)

r4 names exactly four causes of the `session ↔ tool_loop ↔ session_registry ↔ runs` cycle and gives one cure per cause:

| Cause | Cure |
|---|---|
| `session/vocabulary.py` imports tool-name constants from `tool_loop.tools` | Tool identity moves into `tools/`, which knows nothing of sessions, and `session` imports it one way |
| `tool_loop/delegate.py` imports `session_registry` and `session.vocabulary` | `delegate` is a session operation; it moves to `session/` |
| `session/__init__.py` imports `compose_run` and `first_message` from `runs.run` inside functions and `RunSpec` under TYPE_CHECKING, while `runs` imports `session` | `RunSpec`, a plain record, moves to `session/`. `session_topology` accepts a finished fragment instead of knowing how to compose a run |
| `session_registry` imports `runs.hold` and `tool_loop.background` inside functions to clean up when a session ends | The service takes a list of end-of-session callbacks, registered by whoever owns the table |

r4 line 581: "Mikado Method to find the order: attempt a move, note what breaks, revert, and do the prerequisites first. Move Function for the four causes in the table." The ordering is Mikado — the prerequisites run first.

Tool identity moving into `tools/` is the FIRST cure r4 lists. The tools carve-out (which sprint 525's draft card targeted) is a stated r4 prerequisite for breaking the cycles. Without it, session cannot sit below `topologies` in a one-way layering.

## Part 2 — what sprint 524 landed and why it misread

### What 524's card did

`process/sprints/sprint-524-session-to-top-level.md` ran `git mv src/substrate/topologies/session src/substrate/session` as one atomic move. 250+ importer repoints in substrate, paired changes to substrate-ui's `substrate_boundary.py`. It placed `substrate.session` as a layer ABOVE `substrate.topologies`, and added two `ignore_imports` entries to make the contract parse:
- `substrate.topologies -> substrate.topologies.session.ci` → became `substrate.topologies -> substrate.session.ci` (bundled registry upward).
- `substrate.topologies.tool_loop.substrate_tools -> substrate.topologies.session.registry` → became `substrate.topologies.tool_loop.substrate_tools -> substrate.session.registry` (tool_loop upward).

### Four specific misreads

**1. Invented citation.** Sprint 524's card frontmatter cited `design r4 §"Contents of topologies/" ("session is not a topology")`. The section title is real (r4:548). The quoted phrase is not: a verbatim grep of r4 for "session is not a topology" returns zero hits. r4 never says it. The ground the card named for its decision does not exist in the source.

**2. Direction reversed.** r4:942 orders `session` BELOW `topologies`. Sprint 524 placed `substrate.session` ABOVE `substrate.topologies`. The card did not consult r4:942 and defaulted to session-above-topologies so the contract would parse without further work.

**3. Prerequisites skipped.** r4:572-577 names four cycle cures. The BREAKDOWN at step 2 names them as a prerequisite to step 4's non-topology moves. The tools carve-out (cure #1) was deferred to sprint 525, which never ran. Without the carve-out, session cannot sit below topologies — 19 of session's 23 module-level upward edges pull `Tool`, `ToolContext`, the arg Structs and the tool-name constants from `tool_loop.tools`.

**4. The whole-package move exceeds the stated scope.** r4:548-562 names specific movers (session_registry.py, workspace.py, runs/, the applications opener + parser). The package `topologies/session/` as a whole is not on that list. Sprint 524 moved the whole package in one commit. r4's plan is a set of targeted moves that converge on a new top-level `session/` package, assembled piece by piece under Mikado discipline.

### Two upward-direction exceptions logged on the contract

The intra-topologies contract after sprint 524 carried:

```
ignore_imports = [
  "substrate.topologies -> substrate.session.ci",
  "substrate.topologies.tool_loop.substrate_tools -> substrate.session.registry",
  "substrate.api -> substrate.session.bundles",   # already present pre-524
]
```

The first two are upward edges that would not exist under r4's target (topologies imports session, not the reverse; tool_loop.substrate_tools imports session.registry, still legal because session is below tool_loop). They were there BECAUSE sprint 524 placed session above topologies. A module placed outside the r4 layer that needs upward exceptions in both directions is misclassified.

## Part 3 — the Architect's paste reconsidered

The Architect's 2026-12-05 paste reads r4 as supporting a split: topology at `topologies/session/`, service at `substrate/session/`. Round 1 of this research reproduced that reading in a sprint-526 card that dispatched before being retracted.

The paste's two load-bearing claims against the project's sources:

1. **"The session topology ... is not on any of these lists"** (referring to r4's non-topology list + docs/applications.md delegate). This matches r4:548-562: the session topology is not on the seven-entry non-topology list.

2. **"The layout the definitions point to. The session topology goes back under `topologies/session/`: its Structs, vocabulary, Views, prompts, config, Producers and committed record. The session service gets its own package above topologies/."**

Claim 2 is the Architect's reading. **r4's text at lines 932-933 does not say this.** r4 places all of session_topology's artifacts (events, TurnState reducer View, topology, prompts, SessionRecord, SessionConfig) AND all the service's artifacts (service, delegate, runs/, bundles, workspace) in ONE top-level `session/` package. r4 does not split them into two directories.

The paste also says "r4 already names the service's main module, `session/service.py`." This matches the r4:554 table row: `session_registry.py` → `session/service.py`. But `session/service.py` is at r4's TOP-LEVEL `session/`, in the same package as the topology side — not under `topologies/session/` with the topology left behind.

The vocabulary and the project BLACKBOARD support "session is a topology" (vocabulary v0.7, r4:645, BLACKBOARD passim). What the paste adds is the directory-level split — the proposition that two distinct packages, one under `topologies/` and one at top level, should carry the two classifications. r4 and SEQUENCE do not call for this.

## Part 4 — SDD-kit-3's position on this kind of move

**Hard rule 2 (vocabulary is the contract).** A Topology is a named vocabulary class (v0.7 ontology). Reclassifying where a Topology-class artifact lives relative to the `topologies/` filesystem home touches the vocabulary surface. `grammar/PRINCIPLES.md:77-85` lists the eight proposal kinds. The closest match for "same conceptual entity appears under different surface forms across documents" is `ENTITY_MERGE_PROPOSED`; for "same surface term denotes different events in different contexts", `TAG_SPLIT_PROPOSED`. Neither exactly fits a directory reorganization that leaves tag names unchanged. The kit does not forbid directory reorganizations outside the proposal taxonomy; it forbids silent vocabulary changes. A move that preserves all tag names + the Topology class + its instance identity (`ci_session_topology`, `session_topology`) is a mechanical refactor, not a vocabulary change — but the classification it implies (where `topologies/` draws its boundary) is a design claim that the stage-12 breakdown already names and r4 already places.

**Hard rule 4 (resolve-and-record).** The grounds for sprint 524's decision were named in the card: "design r4 §'Contents of topologies/' ('session is not a topology')." That ground did not exist in the cited source. Hard rule 4 names three grounds — project, SDD, practice — "A claim of 'best practice' names where it comes from, or it doesn't count." The same test applies to a claim from the project: if the phrase cannot be greppd back to the cited document, it does not count. The decision was silent in the sense the rule names.

**Hard rule 6 (sprint sweet spot ≤2 files / one concept).** Sprint 524's card reported 250+ importers across two repos. Ten cards (495, 500, 512, 513, 516, 519, 520, 521, 522, 524) over the stage-12 arc have each logged a Hard Rule 6 exception in `process/WORKING_AGREEMENT.md`'s Hand-author log. The kit's text at hard rule 10 reads: "Discipline bypass is logged, never silent. If iteration repeatedly fails, rescope first..." The hazard of the bypass is visibility. When bypass is the routine form, the hazard is no longer visible. The stage-12 breakdown's Mikado step 2 (cycles) + step 4 (non-topology moves) is the kit-supported form: smaller cards, one package at a time, each prerequisite resolved before the move that needs it.

**BOOTSTRAP Step 7** (`grammar/BOOTSTRAP.md:189`, in the Vocabulary Session's Layer-6 Runtime/Operator step): "Recognize dual classification: an entity at Layer 0 may also be an operator at Layer 6 (Katybird's `Bird` is both). Declare both classifications." This is the kit's named basis for dual classification. It is specific: an ENTITY (Layer 0) that is also an OPERATOR (Layer 6). The session TOPOLOGY is the Layer-0 entity. The session SERVICE (SessionRegistry, delegate, runs, bundles, naming, workspace, templates, mcp_channel, application_registry, pair_coding_composite) is a Layer-6 named subsystem. The kit's rule says: declare both classifications. The rule does not require two packages. Declaring the dual classification in the rationale doc is the kit-canonical form.

## Part 5 — three layouts that resolve the misclassification

Each layout avoids session-above-topologies with upward exceptions in both directions. The Architect picks between them.

### Layout A — r4 as written: unified top-level `session/`, placed below `topologies/`

One package at `substrate/session/`. Contents: events, TurnState reducer View, topology, prompts, SessionRecord, SessionConfig, service (the former session_registry), delegate, runs/, bundles, workspace, templates, naming, mcp_channel, application_registry, pair_coding_composite.

Layer order (r4:942): `kernel → standard modules → models → tools → session → topologies → assay → cli`. `topologies/tool_loop` imports from `session`. `session` imports only from `tools`, `models`, the standard modules and `kernel`.

Prerequisites, from r4:572-577 and the BREAKDOWN at step 2:
1. Tools carve-out: `Tool`, `ToolContext`, the arg Structs, the suite functions, the tool-name constants move from `topologies/tool_loop/tools.py` to `substrate/tools/`. Session's 19 upward edges that pull these drop to downward edges.
2. Delegate move: `topologies/tool_loop/delegate.py` (not currently at that path; `delegate.py` already lives in `topologies/session/`, moved in sprint 517 under r4's cure for cause #2). Verify this cure is already satisfied — then skip or finish.
3. RunSpec move: the `topologies/session/run.py` file currently holds `RunSpec`, `compose_run`, `first_message`. Move to the top-level `session/` once that top-level package exists. `session_topology` takes a finished fragment and does not know about composing a run.
4. End-of-session callbacks: `session_registry` stops importing `runs.hold` and `tool_loop.background` function-locally; the service accepts callbacks the caller registers.

Only after those four cures is the layer-order move clean. The move itself becomes mechanical: `git mv src/substrate/topologies/session src/substrate/session`, repoint importers, update pyproject.toml layers (session LAYER BELOW topologies, not above).

Consequences:
- One `session` package name serves two classifications. Dual classification declared in the rationale doc / BLACKBOARD per BOOTSTRAP Step 7.
- No upward-direction `ignore_imports`. The contract reads one way.
- The session TOPOLOGY no longer lives under `topologies/`. The `topologies/` directory holds non-session topologies and `_shared/`.

### Layout B — Architect's paste: split into `topologies/session/` + `substrate/session/`

Two packages. `topologies/session/` keeps Structs, vocabulary, Views, prompts, config, Producers, SessionRecord, run.py (topology side). `substrate/session/` holds SessionRegistry, delegate, bundles, naming, templates, workspace, mcp_channel, application_registry, pair_coding_composite, runs/ (service side).

Layer order: `substrate/session/` (the service) sits above `substrate/topologies/`. `topologies/session/` sits inside `substrate/topologies/`. `topologies/tool_loop/substrate_tools` can still function-locally import `substrate.session.registry` (one ignore as today). The bundled registry at `topologies/__init__.py` still imports `topologies.session.ci` directly (no ignore needed — same layer).

Prerequisites:
- Tools carve-out (same as A — the topology side still imports Tool and ToolContext).
- Either the four wire structs (`ToolCall`, `ToolResult`, `FinalAnswer`, `ToolCallOrigin`) ALSO move out of `topologies/tool_loop/` into a leaf — or `topologies/session/` keeps its edges to `topologies/tool_loop/` (which is fine, since both sit under the same `topologies/` package and the intra-topologies contract can allow `session` → `tool_loop` as it does today).
- The RunSpec move + end-of-session callbacks same as A, but RunSpec might stay with the topology side (consulted by session_topology to compose runs).

Consequences:
- The "session" word carries two packages explicitly; a caller reads `substrate.topologies.session` for Structs/config/topology and `substrate.session` for service.
- Doesn't match r4:932-933's unified `session/` listing.
- Needs a vocabulary proposal — the split of one entity into two package homes is more than a mechanical refactor; it introduces a design claim r4 does not state.
- The intra-topologies contract stays in use — `topologies: applications, session, tool_loop` with session between applications and tool_loop — because the topology side stays under topologies/.

### Layout C — leave session where it is; do the cycle cures only

`topologies/session/` stays. The top-level `session/` package is never created. r4's layout at 932-933 is not implemented.

Prerequisites, same as the cycle-cure prerequisites for A:
1. Tools carve-out.
2. RunSpec treatment (keep in topologies/session/).
3. End-of-session callbacks for the service.
4. Tool identity already removed from session vocabulary.

Consequences:
- The r4 goal of lifting session to top-level is deferred.
- The cycles resolve; the intra-topologies contract gains layers; no upward `ignore_imports`.
- No vocabulary proposal needed; no package-naming decision.
- r4's "Standard implementation" layout is partly implemented (tools, cycle breaks, etc.) and the session-at-top-level goal remains open for a future round.

## Part 6 — what the three layouts share

All three require the tools carve-out before any session-adjacent layout move. Sprint 525's draft (now deferred) targets that work; it must be re-sized under Hard Rule 6 (the tool_loop.tools module is ~1000 lines + ~60 importers, which exceeds the two-file/one-concept limit, so a chain of cards is needed).

All three require resolving r4's four cycle causes. Three of the four causes (delegate move, RunSpec move, end-of-session callbacks) are either already done or near done per sprint 517 and sprint 506. Live-grep is needed to confirm. The remaining cause (tool identity in `tools/`) is sprint 525's scope.

All three require NOT running the module move before the cycle causes are resolved. Sprint 524's direction reversal is the direct consequence of running the move without the cures.

## Part 7 — process controls going forward

Three mechanical checks. Each catches a specific sprint 524 failure type. They are not kit-mandated (the kit's hard rule 4 already requires grounds); they are checklists the Supervisor runs before dispatch, under hard rule 10's "If iteration repeatedly fails, rescope first" discipline.

**1. Citation grep gate.** For every `plan:` field in a sprint card's frontmatter that quotes an existing document (r4, SEQUENCE, BLACKBOARD, current.json), `grep -c` the quoted phrase in the cited document. If zero, the card does not dispatch. Catches sprint 524's invented `"session is not a topology"` citation directly.

**2. Layer-order check.** Before any package move or layer-contract edit, read r4:942's dependency-order line and name explicitly which existing module-level imports would cross the proposed layer direction. If any cross, the card either names the cycle-break move that resolves them, or declares the move out of order relative to r4:572-577's cycle-cures table.

**3. Precondition check against SEQUENCE and the breakdown.** Before any card in stage 12, re-read SEQUENCE:247 and the stage-12 BREAKDOWN's Mikado order. Name which Mikado step the card belongs to. A step-4 card (non-topologies leave) does not dispatch while step 2 (cycle breaks) has open items.

These controls are cheap. The research and the reads they require are the real cost, and they are the point: a card that cannot pass them is a card whose grounds have not been established.

## Part 8 — what this research does NOT settle

- Which layout (A, B, C) the Architect picks.
- Whether a dual classification per BOOTSTRAP Step 7 is sufficient under Layout A, or whether Layout B is preferred because the directory structure itself carries the dual classification.
- The four tool-loop wire Structs (`ToolCall`, `ToolResult`, `FinalAnswer`, `ToolCallOrigin`). r4 does not explicitly place them. Under Layout A, if they stay in `topologies/tool_loop/`, then `substrate/session/` cannot sit below topologies for those four edges. Candidate homes: `substrate/tools/` (if viewed as part of the tool abstraction) or a new leaf. Under Layout B, they stay in `topologies/tool_loop/` and session's topology side imports them freely.
- Whether `session.run.py` (currently holding RunSpec, compose_run, first_message, write_report) stays topology-side or service-side under Layout A. r4:576's cure reads "RunSpec, a plain record, moves to `session/`" which is the top-level session (service side). `compose_run` is called from inside `session_topology`'s run branch, so a topology-side use of a service-side type exists.
- Whether Sprint 525's tools carve-out (deferred) re-sizes into multiple cards. Grep count is 66+ importers for `tool_loop.tools`. Hard Rule 6 says cards above that count become chains.

## Sources read, this turn

In full:
- `sdd-kit-3/AGENTS.md` (288 lines)
- `sdd-kit-3/foundations/01-signal-driven-development.md` (200 lines)
- `sdd-kit-3/foundations/02-sdd-practice.md` (514 lines)
- `sdd-kit-3/foundations/03-sdd-team-model.md` (210 lines)
- `sdd-kit-3/foundations/04-sdd-claude-design.md` (277 lines)
- `sdd-kit-3/grammar/PRINCIPLES.md` (118 lines)
- `sdd-kit-3/grammar/BOOTSTRAP.md` (309 lines)
- `sdd-kit-3/grammar/README.md` (22 lines)
- `sdd-kit-3/CLAUDE.md` (the shim, via a system reminder — Claude Code notes only)
- `process/planning/substrate-boundary-and-runbook-2026-11-09/RESEARCH-2026-11-09-substrate-design-and-boundary-r4.md` (947 lines)
- `process/planning/substrate-boundary-and-runbook-2026-11-09/SEQUENCE-2026-11-09-substrate-refactor.md` (265 lines)
- `process/planning/substrate-boundary-and-runbook-2026-11-09/RESEARCH-2026-11-09-refactor-breakdown-workflow.md` (130 lines)
- `process/planning/substrate-boundary-and-runbook-2026-11-09/REVIEW-2026-11-26-stages-0-5.md` (42 lines)
- `process/planning/2026-12-03-refactor-stage12-module-org/BREAKDOWN-2026-12-03-stage12-module-organization.md` (52 lines)
- `process/sprints/sprint-524-session-to-top-level.md` in full
- `process/sprints/sprint-525-tools-package-carve-out.md` in full
- `process/signals/current.json` targeted sections (Topology definition + version metadata)
- `src/substrate/api.py` in full
- Round 1 of this research doc (267 lines)

Live-grep passes against the current code:
- Session's upward module-level imports to `topologies/tool_loop/` — 23 edges mapped.
- Tool_loop's upward imports to session — 1 edge at `substrate_tools.py:839`.
- Topologies/__init__.py imports from session — 1 edge at line 47.
- `session_topology` signature confirmed at `__init__.py:1014`; Topology() construction at `__init__.py:1832`.
- Verbatim grep of r4 for "session is not a topology" — zero hits.
- Grep of r4 for "Contents of topologies" — section exists at r4:548.

Git state: substrate main `5be9ab8b` (sprint 524 reverted, pushed); substrate-ui main `5096af1` (same). `lint-imports` 3 kept, 0 broken.

## Still not read, but relevant

- `process/planning/2026-12-03-refactor-stage12-module-org/BREAKDOWN-2026-12-03-stage12-cycle-break.md` (not opened this turn). The cycle-break breakdown may spell out the four cures with more specificity than r4:572-577.
- `sdd-kit-3/TECHNIQUES.md` (339 lines). The Mikado Method and Strangler Fig entries may add constraint-detail relevant to the ordering question.
- Live-greps of each cycle cause's CURRENT state in the code: how many of r4:572-577's four cures are already partially or fully done through sprints 495-523.
- `src/substrate/topologies/session/__init__.py` in full (1800+ lines). The topology constructor's full wiring governs what moves and what doesn't under Layout A vs B.
- The 15 topology packages in `topologies/` and the three applications. Each contains its own imports; some of the r4 cures touch files outside session.
- The 2026-11-28-delegation and 2026-11-28-refactor-stage7-session planning folders.
