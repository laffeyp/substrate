# Orchestration core topologies — research round 1

2026-12-14.

**Thesis.** Substrate is an **abstract computational orchestrator**: the **topology of the computation** in this system. A finite library of **general, shipped, named core topologies** generates most application backends by **composition**; **producers** (and event schemas) carry domain semantics. The **Bus** is the **ordered history and admission contract**—not a particular Python module or JSONL layout. The same cores and producers run on a process-local reference spine or on a **production spine** (Kafka, Pulsar, WAL, partitioned log + stream processors): **known pieces, one architectural move**, semantics unchanged. Scope includes high-scale checkout, payments, authorization, and the bulk of backend engineering on apps and websites.

## 1. Program

| Commitment | Meaning |
|---|---|
| Fixed medium | Orchestrated computation—ordered admitted facts, derived state, conditional activation, run lifecycle, policy—is modeled in this topology vocabulary before domain design. |
| Core catalog | Shipped named cores are **general** motifs in {Bus, Producer, View, Predicate, Trigger, Route, Slot, TerminationPolicy}, not one-off examples. Cores are **spine-agnostic**: wiring and guarantees do not assume JSONL or a single process. |
| Composition | Application topologies are **compose(core₁, …, coreₙ)** plus parameter binding, not bespoke control graphs per product. |
| Producer plug-in | Cores fix lawful wiring and guarantees; **producers can be anything** (HTTP, SQL, Stripe, JWT, LLM, hardware). |
| **Portable spine** | **Bus = port**: total order (per run or partition), durable append, admission, cycle hooks, replay, phase/outcome. Implementations swap (in-process record, **Kafka topic**, event store, object segments). Reaction cycle may run colocated or as consumers/processors on the log. |
| Scope | Most common software and **high-scale backends**: same core compositions; scale comes from the spine and deployment profile, not a different paradigm. |

Toy topologies are **instances** that stress a core, not definitions of the catalog.

### 1.1 What the Bus is (and is not)

The Bus in theory is:

- a **totally ordered admitted fact log** with lifecycle and application schemas;
- **synchronous reaction cycle** semantics—project, stage, evaluate, policy consult, then activation gates;
- **producer-only** application admission;
- the persistence and ordering authority **inside** a topology’s run.

It is **not** “asyncio plus JSONL.” Today’s `record/` stack is a **reference spine** for correctness and authoring; a payment or authorization **production** system is still **the same topology and cores**, with the port implemented on infrastructure already used at scale.

| Spine (examples) | Same port, different machinery |
|---|---|
| Reference (current) | Process-local writer, segments, blobs, in-process cycle |
| **Apache Kafka** / Pulsar / Redpanda | Ordered partition per run (or tenant); retention; replay; cross-service fan-out |
| WAL / change stream | Postgres logical replication, Dynamo streams, when single-partition order suffices |
| Object store + manifest | Segment pattern at scale |

Producers may execute in-process, in worker pools, or **outbox into the log**; Views and Routes may be colocated or **materialized consumers**. **Guarantees attach to semantics** (one append cycle, policy before activation, producer-only facts, resume identity)—not to a codec or fsync policy.

**Invariant across spines:** Topology as executable composition; producer-only application input; typed admission boundaries; policy order relative to activation; pause/resume/history identity (per integrated kernel spec).

**Swappable for scale:** framing, blob store, single- vs multi-process, where the cycle runs, how producer side effects are hosted.

## 2. Scope: what “most software” means here

**Most behavior that matters** on websites and backends fits: facts in order, projections, conditional work, staging, run boundaries (compensate, 3DS gate, timeout).

Checkout ≈ **Stage + Act + Gate + Bound + Project**. Payments ≈ **Source + Project (ledger) + Act + Bound**. Authorization ≈ **Source + Project + Act + Branch**. Each is **compose(cores) + payment/auth producers**—deployed on the reference spine in development and on **Kafka (or equivalent) + services** in production without changing the composition.

**Parallel orchestrators:** many topologies, many buses (many topics/partitions), coupled via producers to foreign systems.

**Edge of natural fit:** stateless RPC with no run narrative (degenerate cores); continuous control unless sampled as events.

## 3. Finding the generating set (theoretical method)

Cores are **discovered** by motif, closure, and compilation—not listed as demos.

### 3.1 Motifs from the role graph

Minimal recurring subgraphs of kernel roles with fixed **wiring semantics**; domain scrubbed.

### 3.2 Closure under composition

Sequential glue, parallel product (separate orchestrators / partitions), choice, nest—then quotient isomorphisms. Finite irreducible set = catalog candidate.

### 3.3 Compilation equivalence

Workflow, saga, CQRS, enterprise integration patterns compile to **compose(cores)** or reveal a missing core. Adequacy = total compilation for mainstream backend pattern families—**on any spine** that implements the Bus port.

### 3.4 Role questionnaire

| Question | Role |
|---|---|
| What are the immutable fact types? | Event schemas |
| Who may speak application facts? | Producers only |
| What state is a fold over the log? | Views |
| What gates work cheaply? | Predicates |
| What starts bounded work with sealed input? | Triggers |
| What prepares future input without firing? | Routes, Slots |
| How may the run end, pause, or compensate? | TerminationPolicy (+ scoped policies) |
| What is the wired whole? | Topology |
| Where is total order and persistence? | **Bus (port)** |

Automation: classifier → core matcher → parametric compiler → validate/dry-run against **kernel contract**, including port conformance—not free-form topology code.

## 4. Hypothesis catalog (round 1, not ratified)

| Core | Fixes in the medium | Producer plug-in examples |
|---|---|---|
| **Source** | Admission of stream or episode | HTTP, queue consumer, webhook, Kafka ingress |
| **Project** | Fold log → derived state | Ledger, cart, session, scopes |
| **Act** | Event → trigger → invocation | Capture, void, notify, DB write |
| **Stage** | Route → slot without firing | Hold, pending auth |
| **Consume** | Trigger pulls staged facts | Settlement amount, checkout total |
| **Branch** | Predicate paths on one Bus | Risk tier, deny |
| **Join** | Fan-in before act | Quorum, batch complete |
| **Gate** | Pause / resume / await | 3DS, manual review |
| **Bound** | Termination / saga shell | Compensate, deadline |
| **Nest** | Sub-orchestrator + export | Fraud subprocess, pricing |

Domain systems (pricing, authz, email) are **producer packs** on these cores. Catalog entries ship with **deployment notes** (ordering key, partition boundary) where Join/Source need them on a partitioned log—not a second catalog per spine.

## 5. Composition and producers

**Composition** = control structure and event/policy wiring (spine-agnostic). **Producers** = effects and protocols.

**Cores = orchestration physics. Producers = chemistry.** Physics is the same on reference and Kafka; chemistry talks to Stripe, IAM, Postgres.

Product path for “problem X”:

1. Recognize orchestrated computation.
2. Sketch facts and boundaries.
3. Compose cores.
4. Bind schemas and policies; implement producers.
5. Choose **spine profile** (reference vs partitioned log + consumer topology).
6. Validate against kernel + **port** contracts.

## 6. Relation to other planning

**Session-shaped cores** ([2026-10-13-core-topologies](../2026-10-13-core-topologies/)): build, review, swarm—**above** kernel cores.

**Create-topology** ([2026-10-14-create-topology/](../2026-10-14-create-topology/)): plan/dry-run/findings automation applies once the catalog exists.

**Core architecture refactor** ([2026-12-14-core-architecture-refactor](../2026-12-14-core-architecture-refactor/)): **shape of the reference implementation** (honest Topology, Bus-owned history in `src/`). Does not define the spine port or the core catalog; does not limit production to JSONL.

## 7. Open work

1. Ratify core list (motif extraction + pattern compilation).
2. Formalize composition operators for matcher/compiler.
3. Separate **kernel core** catalog from session/product layers.
4. **Specify the Bus / History port** (operations, ordering scope, cycle entrypoints)—**equal deliverable** to the catalog; trace to Kafka (or equivalent) without weakening semantics.
5. **Deployment profiles** per core where partition/order matters.
6. Classifier, matcher, parametric instantiation, dry-run validation (reference and port conformance).

## 8. Status

Round 1: theoretical program **including** portable spine as part of the definition of Substrate’s orchestration model—not an implementation footnote. Core names not ratified; hypothesis table feeds §3.