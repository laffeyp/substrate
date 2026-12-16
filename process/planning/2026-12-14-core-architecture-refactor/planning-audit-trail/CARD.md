# Core type system research card

Status: closed (bounded research only). Scope: documentation and isolated diagnostic probes only.

Read context: sdd-kit-3/AGENTS.md; process/WORKING_AGREEMENT.md; latest process/BLACKBOARD.md; README.md; current core declaration, registration, context, event, runtime and existing typed-topology tests.

Artifacts: README.md, RESEARCH-2026-12-14-core-type-system-r1.md, PLAN-2026-12-14-core-type-system-r1.md, evidence/probe.py.txt, evidence/results.txt, REPORT.md in this folder; planning index and append-only blackboards in both repositories.

Acceptance: explain every raised concept (including registration and Bus ownership); distinguish verified defects, typing gaps, valid generic relationships and candidate designs; retain reproducible probe source/results; specify next decision gates without claiming a final file manifest; no production source, dependencies, record format or vocabulary changes. Independent read-only correctness review informs the integrated research.

Commands: diagnostic probe exits 0 while recording expected failures; existing typed-topology and builder-equivalence tests exit 0; git diff --check exits 0. Deliberately invalid static examples are stored as .txt, executed only in a temporary directory.

Signal contract: research-only narrated audit; no runtime lifecycle signals claimed or vocabulary tags invented. Observation: captured checker diagnostics and explicit runtime exception types, plus existing regression tests. Report records checks and limits, and a Rubber Duck pass against these acceptance assertions.
