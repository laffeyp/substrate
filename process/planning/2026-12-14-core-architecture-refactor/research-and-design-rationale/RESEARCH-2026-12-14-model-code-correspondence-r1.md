# Making Substrate's software express its model — research edition 1

2026-12-14. Current foundation assessment and process recommendation. Complements the earlier research; supersedes edition-1 implementation readiness because the Architect has now required user input to be represented by a Producer. This is a bounded research pass, not a replacement API specification. Production sources are unchanged.

## Finding

The computation is already described substantially. We are not discovering from scratch what an abstract computational orchestrator is. But the current founding-spec editions are not a mutually consistent, direct software model of it. Some intent was preserved in prose while the public API does not embody it; some unwanted structure was explicitly prescribed. Refeeding these documents without resolving their contradictions can reproduce the problem.

A running cockpit demonstrates important behavior. It does not by itself demonstrate that an independent author can compose a new topology cleanly. Both are product requirements. Source structure, object relationships, types, extension points and the authoring experience must be acceptance surfaces as well as runtime output.

## What was inspected

Only the latest numbered editions: [kernel v17](../../../../docs/specs/kernel_spec/v17.md), [product draft8](../../../../docs/specs/product_spec/draft8.md), [technical draft6](../../../../docs/specs/technical_spec/draft6.md), and [design draft2](../../../../docs/specs/design_spec/draft2.md). The separate [input-isolation amendment](../../../../docs/specs/AMENDMENT-2026-10-09-input-isolation.md) was read, not earlier drafts. Code checks covered Topology declaration/lowering, Runtime construction/injection/resume, payload resolution, append-at-rest, and the session input adapter. This is not a complete repository audit or a runtime test.

These are the current editions of the founding specification family, not untouched original documents. Kernel v17's opening explicitly dates a November 24 design amendment and limits its supersession to piece counting. Product/technical headings still reference kernel v15; their latest edits also cite that refactor. The latest documents retain references to older amendments/reconciliation notes. Those older papers were not read here. Consequently the latest-files-only set is not demonstrably self-contained, despite technical draft6's stated self-contained intent.

## Evidence and implications

| Question | Current latest-spec evidence | Actual implementation / implication |
|---|---|---|
| Is this already an abstract computational orchestrator? | Kernel v17:80–100 says so, covering arbitrary typed concurrent computations coordinated by an append-only log. | Its core identity is established; no new general theory is needed to recognize the intended system. |
| Is the computation cycle defined? | Kernel v17:150–195 specifies validation, sequencing/append, View updates, Routes, Predicates/Triggers and FIFO control drain. | The target must make this cycle recognizable in operations and traces; documentation must distinguish observed implementation defects from undefined computation. |
| Are human input streams Producers? | Kernel v17:509–511 and 546–548 describe them as patterns from Producer/View/Route; :808–813 explicitly includes them among Producers. | The Architect's direction agrees with the kernel's general model. Human interaction is not a new core primitive. |
| Was external injection nevertheless specified? | Design draft2:1105–1114 says resume appends an application event without a Producer, bypassing Producer schema validation via the lifecycle path. | runtime/execution.py:261–264 and :292–299 implement that path. runtime/payload_resolution.py:48–60 gives these application events producer=None. This is not merely a claim copied from documentation. |
| Does the UI use that exception? | Latest design's halt/resume narrative describes it. | substrate-ui/topologies/session/session_inputs/append.py uses Runtime.inject_event for a live run and append_at_rest for an idle record. runtime/external_event.py writes those frames with producer=None. They are recorded, but not represented as Producer emissions. |
| Were Fragment and the incomplete Topology only invented by generated code? | Product draft8 F-API-1 explicitly exports Fragment. Technical draft6:901–917 defines Fragment and as_fragment and a Topology without Bus. Product F-API-2 lists declaration fields without Bus and prohibits run state. | topology/definition.py mirrors that arrangement and lowers it through to_registration. The spec itself needs correction; blaming implementation alone would be false. |
| Does registration vocabulary justify a second topology object? | Specs use registration for declaring/validating components, schemas and ordering. | topology/registration.py contains the second structure; topology/definition.py builds it; runtime/execution.py:145–155 constructs Bus and supervisor from it. The word registration does not establish a requirement for this separate representation. The Architect has rejected it. |
| Is the record a separate topology primitive? | Kernel v17:495–505 calls it the persisted Bus and a ninth piece, while also saying the Bus is the record. | The Architect resolved this: persisted history belongs to Bus. Retain storage behavior, remove the peer-level conceptual duplication. |

Two further checks distinguish actual implementation drift from misleading documentary inheritance. Technical draft6:878–882 defines a View with update/value behavior, but view/definition.py:15–18 exposes a name/make/decode handle; topology/definition.py:118–125 constructs a separate projection and trigger/context.py:42–48 looks it up and decodes it. That is a concrete model-to-code split. Conversely, design draft2:7–14 and :357–365 explicitly retire its older builder examples, even though later text still describes that form. Those passages must not override its own pointer to technical §16.

Internal helpers are not inherently false concepts. Indexing, storage encoding and asynchronous task machinery have real implementation responsibilities. The test is whether they support the actual authoritative objects or replace the composition with another executable representation and displace its behavior. The specifications do not themselves demand one file per noun; the Architect's current file-organization rule adds that legibility requirement.

The architectural gap is therefore **model/code correspondence plus consistency between specifications**. A list of correctly named concepts is insufficient if their actual relationships and responsibilities are different in code.

## Names for the work

**Model-driven design**, in Eric Evans's sense, is the closest fit: software is structured around the model's concepts. It also applies to technical domains and infrastructure. **Domain-driven design** supplies the collaboration with the domain expert and refinement of the shared model. This does not require adopting a catalogue of enterprise repository/service/aggregate classes. [Evans's distinction](https://www.dddcommunity.org/uncategorized/evans_2004/).

**Ubiquitous language** means the same precise vocabulary in conversation, model and software. Here it requires Producer/Bus/Topology to mean the same thing across definitions, types and execution—not merely renaming files. [Fowler](https://martinfowler.com/bliki/UbiquitousLanguage.html).

**Conceptual integrity** names the consistency of the whole design. Kernel v17's general Producer story and the special external-input exception are a concrete place to test it. [Brooks excerpt](https://warwick.ac.uk/fac/sci/dcs/research/em/teaching/cs405-0708/conceptual_integrity.pdf).

**An internal domain-specific language** describes the topology-authoring API when Python constructors/builder operations provide a small language for composing these computations. It needs neither a custom parser nor a second compiled topology representation. [Fowler](https://martinfowler.com/bliki/DomainSpecificLanguage.html).

**Architectural fitness functions** name automated checks that protect required architectural characteristics over time. Import rules, object-identity tests, typed construction examples and single-writer checks can serve this role. **Specification by example** adds concrete scenarios that make an abstract contract assessable. [Ford/Parsons/Kua](https://evolutionaryarchitecture.com/precis.html); [Fowler on examples](https://martinfowler.com/bliki/SpecificationByExample.html).

These are established practices composed into a workflow, not a newly discovered universal LLM methodology. Pattern catalogues provide candidate solutions and their applicability/tradeoffs; they cannot mechanically assign a uniquely correct architecture to every noun.

## The input correction and current plan

The accepted requirement is: **user-input application events enter the topology as Producer emissions**. A file, terminal, UI transport or webhook supplies input to an appropriate Producer adapter. These transport resources belong in configuration, not mutable access to another Producer's sealed input. Substrate's control/lifecycle facts remain distinct from application input; this does not demand inventing a user-input Producer for every control event.

The just-reviewed API still contains Topology.external, add_external, ExternalInput, raw-event injection/resume and append_at_rest. Its improvements to validation do not resolve the conceptual exception. The prior correctness review assessed that target; it did not prove it against this newly explicit requirement and missed the broader kernel/design inconsistency. Edition 1 is therefore retained as a reviewed historical candidate, **not cleared for execution under the latest direction**.

The next complete specification edition must replace the bypass consistently across API, operations, cards and verification. Its concrete cases are live input, input while paused, input while no Runtime is active, and resume after restart. Each must identify the actual Producer, typed emission/provenance, admission/backpressure, lifecycle and resulting trigger cycle. At-rest persistence cannot merely acquire a fake Producer label. Decide and express when input is accepted versus when the topology runs the Producer; make that execution real and testable. This is completion of the software representation, not permission to redesign the established append cycle.

## A practical process for LLM development

1. Classify each area: use established platform conventions for standard code; model the custom computation explicitly.
2. Write a compact concept/relationship/responsibility contract, including sources of all application events and runtime facilities. Record forbidden alternate representations.
3. Write a tiny executable core example and a second materially different composition. Exercise input, fan-out, failure and pause/resume. Do this before product-scale expansion; signatures alone are weaker evidence.
4. Fix the exact API and module homes from those examples. Require a bidirectional map: every model concept has an implementation home; every abstraction has a stated responsibility and justification.
5. Freeze the complete transformation plan and bounded cards. Include retain/move/delete decisions from inspected code/history, not just a desired tree.
6. Run behavior, typing and architecture checks at integration points. A reviewer traces the real call/data paths; symbol presence alone cannot prove ownership.
7. Test authorability with a fresh human or model building an unseen topology using public API/examples only, without changing core or importing private internals. Record success, needed corrections and invented workarounds. This is a proposed experiment, not a measured result yet.
8. Feed detected failures into contracts/checks and the reusable checklist. Keep final documents integrated and versioned.

Retrieval can supply the relevant pattern's conditions, a small vetted example and applicable invariants. It is context delivery, not enforcement. Start with a small versioned local reference catalogue and deterministic contract selection; evaluate whether retrieval helps before building a RAG platform. Planners/reviewers may consult the corpus. Builders still receive only AGENTS plus the self-contained card with required contracts embedded. Never retrieve superseded rules as current authority. No evidence here establishes that RAG or self-review alone guarantees the right shape; retain human review of the model and independent code inspection.

## Review and verification scope

Independent read-only founding_spec_audit read all four latest editions and checked core source. Its review of this assessment found no blocking error in the spec/core-source claims; two historical-causation wording cautions were incorporated. The supervisor separately inspected the UI adapter and input amendment and verified external reference pages. The subagent did not independently verify those additions or web citations. Checklist items are proposed gates, not claims that they already pass. git diff --check passed in both repositories. No production code or runtime behavior was changed/tested in this research pass.
