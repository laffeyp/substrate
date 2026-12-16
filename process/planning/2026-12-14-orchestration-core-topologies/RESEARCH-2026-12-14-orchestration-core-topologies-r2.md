# Orchestration core topologies — research round 2

2026-12-14. **Extends** [round 1](RESEARCH-2026-12-14-orchestration-core-topologies-r1.md) (program, Bus port, hypothesis catalog, open work). This round records the **class claim**, **universality**, **positioning**, **discovery inputs**, and **tooling contract** from the architecture discussion—material thin or absent in r1.

## 1. Class claim and prior art

**Claim.** Substrate’s object is a **distinct class** of abstract computational orchestrator: the **topology of the computation** in this system. The claim is **semi-novel** in **articulation and design commitment**, not in inventing “composition” or “events.”

| Nearby idea | Relationship |
|---|---|
| **Dataflow / process networks** | Operators and streams; scheduling story; usually **no** single totally ordered bus with reserved lifecycle, pause/resume on retained history, and policy-before-activation on that stream. |
| **Actors** | Mailbox-sized unit of concurrency; **not** this decomposition (view / predicate / trigger / route / slot / policy) on **one** admitted fact log. |
| **Process / Petri nets** | Abstract static token games; **no** typed producer streaming, slot staging, or integrated termination/drain semantics without building another system on top. |
| **Agent / LLM DAG frameworks** | Graph of steps or messages; checkpoints; **rarely** first-class total order of facts, producer-only admission, per-event policy, or resume conditions on recorded history. |

They are **family resemblance**, not **the same class**. Substrate factorizes orchestration into **smaller kernel roles** that still form **one** executable topology; many stacks collapse those roles into “agent,” “node,” or “task.”

**Useful distinction.** Calling that out is load-bearing: builders stop choosing among DAG libraries and start **recognizing orchestrated computation**, then **compose cores** and **plug producers**. Domain frameworks (payments SDK shape, auth middleware shape) are **producer and schema packs**, not competing orchestration paradigms.

## 2. Universality and decision order

**Universality thesis (orchestration).** For problems that **are** work over time—facts, derived state, conditional side effects, run boundaries—the honest medium is **typed streaming computation with durable order, lifecycle, and policy**. That is not “one way to model things”; it is the **fixed medium** once the problem is admitted as **orchestrated computation**.

**Decision order** (removes design uncertainty early):

1. **Medium** — orchestrated computation → topology vocabulary (Bus port + roles + composition).
2. **Shape** — select and compose **kernel cores** (finite catalog).
3. **Domain** — schemas, policy parameters, **producer bodies** only.
4. **Spine profile** — reference stack vs partitioned log (Kafka, etc.) per r1 §1.1.

Domain tables, REST resource charts, or agent personas are **downstream** of steps 1–2. Skipping straight to “what agents do I need?” hides the spine and reintroduces shadow admission paths.

**Sustain any orchestration problem** means **expressive coverage**: any such problem can be written as compose(cores) + producers, including degenerate cases (single-shot producer, trivial view). It does **not** require that every HTTP handler deserve a full topology—only that **backend behavior worth governing** (audit, replay, policy, pause) belongs in this medium.

**End states** vary by **reparameterizing** the same roles (schemas, subscriptions, policies, producer implementations)—different **topologies**, same primitive vocabulary—not by inventing new control-flow primitives per product.

## 3. Positioning: LLM, agents, session, today’s code

**LLM orchestration** is a **stress test**, not the definition: long runs, tools, human input, pause/resume, durable record—same physics as payments or auth.

**Vs agent frameworks.** Surface moves overlap (branch, tools, memory, human-in-the-loop). Substrate adds a **stricter run account**:

- total **order** of admitted facts;
- **producer-only** application input (no parallel inject channel);
- **lifecycle** as reserved facts, not best-effort logging;
- **policy** tied to the stream (including per-event consultation before activation, per kernel spec);
- **resume** on recorded history with explicit conditions.

Frameworks that only checkpoint graph state do not provide that spine; they can be **encoded** as producer/view/trigger patterns **inside** a topology, not as equals.

**Session** (build, review, swarm, delegate, tool loop) is **one application layer**: session topology ∘ **kernel cores** ∘ domain producers. Session-shaped cores from [2026-10-13-core-topologies](../2026-10-13-core-topologies/) are **not** the kernel catalog.

**Works today; wrong shape.** Production behavior already exists in `src/` through registration, fragments, and legacy ingress; the [core architecture refactor](../2026-12-14-core-architecture-refactor/README.md) corrects **representation**, not whether orchestration runs. Core catalog, Bus port, and Kafka-scale spine are **orthogonal** to that reshape.

**Delegation.** Session delegate paths are **composition above** kernel cores; known gaps in delegation mechanics are **session/product** risks, not refutations of the medium. Kernel cores should stabilize before session features stack assumptions on unstable wiring.

## 4. Discovery inputs for the catalog

Round 1 §3 gives the **method** (motifs, closure, compilation). Round 2 fixes **inputs**.

### 4.1 Structural axes (classify before domain)

| Axis | Values (examples) |
|---|---|
| Arrival | stream, batch, interactive episode, external poll |
| Activation | per-event, keyed, once, while-true |
| Input path | direct trigger, staged slots, nested inner topology |
| Concurrency | single topology; **parallel topologies**; nested subprocess |
| Termination | quiescence, explicit finalise, pause-await, fail-fast, saga compensate |

Core candidates are **motifs that recur** across axis tuples; compilation from EIP/workflow/saga patterns must not require axes outside this lattice.

### 4.2 Strip live topologies

From `src/substrate/topologies/` and session machinery, **remove schemas and producer bodies**; keep subscription edges, trigger wiring, policy attachment, nest boundaries. **Merge isomorphic skeletons.** Known seeds: `tool_loop`, `coding_flow`, `best_of_n`, code-review CI record patterns—plus session run/hold/report graphs from planning history.

### 4.3 Historical cardinality

Architect (core-topologies r9): **fewer than twenty natural shapes**, all **plays on each other**—expect **~10–20 ratified kernel cores** after quotienting, not hundreds. Session shapes (build, review, swarm) count toward **product-layer** plays, not toward doubling the kernel basis.

### 4.4 Pattern corpus for compilation proof

Maintain explicit **pattern set P** (workflow control-flow patterns, saga/orchestration, CQRS write/read split, selected EIP). **Catalog adequacy** = every pattern in P compiles to compose(cores) without ad hoc glue, on any spine implementing the Bus port.

## 5. Tooling contract (create-topology direction)

Automation must **not** emit bespoke topology Python as the source of truth. Target pipeline:

**classifier → core matcher → parametric compiler → validate / dry-run** (kernel + port conformance).

[Create-topology research](../2026-10-14-create-topology/RESEARCH-2026-10-14-create-topology.md) already specifies the **interaction shape**; it applies at **kernel fidelity** once cores exist:

| Property | Meaning for core compiler |
|---|---|
| Tool computes; model decides | Wiring, kind names, loop bounds, end conditions are **compiler** output from core ids + parameters. |
| Plan, then run | `topology_plan` (name TBD) returns plan id, filled wiring lines, dry-run trace; `topology_run` executes after review. |
| Description teaches language | Help generated from **ratified core table**, not prose drift. |
| Results point to next move | Findings: step, defect, fix, certainty; optional `fixed_plan_id`. |
| Forgiving input, compact output | Line-oriented plan editable one field at a time. |
| Any fill level works | Minimal input defaults to pipeline-like sequential core glue; extra fields add branch/join/gate. |

The five plan parts (`model`, `agent`, `command`, `collect`, `split`) are a **compressed dialect** for **session-step** orchestration—useful as **one product dialect**, not a substitute for the kernel core catalog. **Order of work:** ratify kernel cores and port → compiler targets cores → session dialect maps to compose(session-layer, kernel cores).

**Stone / water:** partial plans get sensible defaults (sequential activation, quiet end) so automation can start from a list of steps and tighten.

## 6. Growing the library

Size increases in two dimensions only:

1. **More ratified cores** when motif extraction or pattern compilation exposes an irreducible motif.
2. **More composition operators** (and documented laws) at the library level—sequential, parallel product, choice, nest, and session-layer ∘ kernels.

**Not** growth by accumulating one-off example topologies (game theory, demos); those **instantiate** cores for regression and docs.

Producer libraries (payments, authz, notify, model drivers) grow **without** new cores when physics unchanged.

## 7. Round integration

| Document | Role |
|---|---|
| [r1](RESEARCH-2026-12-14-orchestration-core-topologies-r1.md) | Program, Bus port, scope examples, hypothesis catalog, open work checklist |
| **r2 (this)** | Class claim, universality, positioning, discovery inputs, tooling contract, growth model |

Next round (r3) candidate: draft **ratified core list** after one stripping pass on `topologies/` + first P-compilation table; or **Bus port** outline as standalone spec sibling.

## 8. Status

Round 2 closes the gap between r1’s outline and the full architecture conversation. Nothing here ratifies core names or port bytes; r1 hypothesis table still feeds quotient work.