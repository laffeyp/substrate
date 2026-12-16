# Independent correctness review — core grammar candidate r1

2026-12-14. Reviewer: founding-spec audit agent. Scope: conceptual and computational correctness of `grammar-r1/GRAMMAR-2026-12-14-core-substrate-r1.md` and its JSON counterpart against current Architect decisions, latest founding specifications and inspected core sources. This is not a kit-compliance review, checker assessment, runtime test or implementation approval.

## Candidate verdict

**PASS for candidate progression to the next exact API/specification edition. No remaining blocking correctness finding in this reviewed candidate.** The candidate expresses the required core architecture correctly: complete Topology with actual Bus and constituent relationships, direct `Runtime.run(topology)`, Bus-owned saved history, no Registration/Fragment replacement, and real Producer execution for application input. All corrections listed below were incorporated and rechecked. This verdict is not a locked lifecycle-schema certification or a dispatch-ready implementation approval.

## Corrections found and verified during drafting

- **InjectionApplied:** technical draft6 §10 says contributions are recorded at firing; current `src/substrate/bus.py:269–293` records them during staging even without a consumer firing. P6 now distinguishes observed behavior from required meaning and requires correlated resolved-input evidence. This is an explicit correction, not a behavior-preservation claim.
- **Normal finalisation:** `runtime/run_finalisation.py:40–62` permits an empty normal payload; `runtime/run_terminator.py:60–68` precedes it with the policy decision. The candidate now accepts evidence from that correlated sequence instead of inventing a mandatory terminal field.
- **Route versus Trigger failure:** failed Route transformation does not suppress independent Triggers (`bus.py:175–183,269–282`). Layers 2, 4 and 5 now distinguish this from a failed Trigger input build, which schedules no invocation.
- **Fatal View failure:** the candidate now states the terminal-write exception, stops remaining reactions/control work, and avoids recursively invoking the failed View; this corresponds to technical draft6 §6.3 and `bus.py:246–267`.
- **State lifetime:** P4 carries the prior explicit exclusive lease, same-component reuse with fresh single-use Runtime and reset/reconstruction decision (`FINAL-2026-12-14-core-substrate-refactor-r1.md:125,155`). Input correction does not reopen that design automatically.
- **Evidence hierarchy:** P5 now treats current traces as observations, not authority to override the kernel or Architect. Configurable defaults are correctly attributed to normative technical §19.

## Final-artifact findings resolved and rechecked

1. **ProducerStarted body-execution witness corrected.** Cancellation before coroutine entry is an established exception: `runtime/producer_supervisor.py:79–92` records Started then Cancelled without entering the body. The final prose audit explicitly distinguishes that path from ordinary body execution. The JSON lifecycle pairing does not assert that its pair alone proves body execution.
2. **Unrelated UI template content removed.** JSON no longer carries the unused `view_payload_universal` frame/visible/scene_id/layer fields.
3. **Failure evidence aligned.** JSON `evidence_constraints.build-location` now restricts invocation suppression to the failed Trigger input build and explicitly preserves independent Triggers after Route failure.
4. **Replay semantics aligned.** The added Level-3 JSON relation initially allowed selective substitution with remaining live Producers. Final prose and JSON instead follow technical draft6 §12: 3a requires deterministic Producers and ceiling 3a; 3b substitutes every Producer, follows recorded admission order and claims no real Producer-body effects. The candidate states the spec's required replay behavior; this review does not claim current production implements it.
5. **No invented universal saga relation.** The generic JSON `compensates` relation was replaced with a cancellation-is-not-compensation state constraint. Applications, rather than the core, declare concrete compensating relationships. This agrees with the prose.
6. **Replay implementation scope retained.** Final prose Replay scope and JSON `implementation_scope` explicitly retain A1.1's deferral; `src/substrate/record/replay.py:215` still raises `NotImplementedError` for 3b. Defining the semantics of a claimed 3b run does not authorize adding that deferred feature or report it as implemented.

These were bounded candidate-document corrections. They did not require changing the settled architecture or inventing new computational semantics.

## Work correctly left for the next integrated target

- P3: complete conditional lifecycle payload schemas, policy-decision emission rules, resume-condition/baseline/config/budget/outcome shapes, and explicit versioning where a real wire change is needed. Observed permissive Structs are not sufficient validation contracts.
- P1: exact real input-Producer invocation/transport interface and live, paused, idle and restart examples. Buffered transport input remains outside Bus history until actual Producer execution emits it.
- P5/P6: exact cascade/start/policy boundaries, terminal/failure paths and firing-time contribution evidence, compared against both required semantics and observed code.
- Exact API, operation/removal map, implementation cards and executable authoring/behavior evidence. Candidate agreement cannot stand in for these artifacts.

The historical grammar-first research was separately checked against Sprint 000, its signed rationale and the archived blackboard: the retained records support vocabulary before implementation and an early oversized Runtime correction. They do not establish that a grammar mechanically generated the code structure. No older founding-spec edition was read for this review.

## Review limits

Read latest kernel v17, product draft8, technical draft6 and design draft2 in the preceding audit; checked the relevant current source paths again for this review. Read K2 AGENTS and grammar reference as requested. The source checks are inspections, not runtime experiments. No production source, production vocabulary or implementation card was edited by this reviewer. Only this review file was authored.
