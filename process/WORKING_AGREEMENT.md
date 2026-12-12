# process/WORKING_AGREEMENT.md — Substrate

*Current as of 2026-10-11; the version it replaces is kept at `process/archive/WORKING_AGREEMENT-to-2026-10-11.md`.*

*Project-specific overrides and additions on top of `sdd-kit-3/AGENTS.md` (imported by `CLAUDE.md` at the project root). The Agent reads AGENTS.md first (the methodology) then this file (the project specifics). This file augments; it never overrides AGENTS.md hard rules. When the two conflict, AGENTS.md wins.*

---

## Project identity

- **Project name:** Substrate
- **Project type:** Python library + CLI (concurrent streaming dataflow runtime)
- **Primary language(s):** Python 3.12+ (CI matrix 3.12, 3.13, 3.14); asyncio
- **Primary build commands:** `uv run pytest` (suite) · `uv run substrate conformance` (release gate) · `uv run mypy --strict` (public-API type gate) · `uv run ruff check`
- **Adopted SDD kit version:** `sdd-kit-3` (read-only canon at `../sdd-kit-3/`; earlier work ran under `sdd-kit-2`; `../sdd-kit-4/` is kept for analysis, not in use)
- **License:** Apache-2.0 (product D-1)

---

## Project class

**Backend / data-pipeline** + **CLI / command-line** + (optional extras) **LLM-integration**. Consult `TECHNIQUES.md` Section 2 → those three subsections during sprint composition. Notable class techniques in play: Wave-0 carry / pre-filled contract files (the public API surface is consumed by many subsystems); N.INT integration sprints at wave boundaries; always-emit-summary + paired-incident; operator-chain category alignment; exit-codes-as-contract; stdout-for-data/stderr-for-narration; flag-driven instrumentation; external-SDK reverse-engineer-first (msgspec, rfc8785).

---

## Project scope (verbatim from BLACKBOARD ## Decisions)

> Substrate is a concurrent streaming dataflow runtime: an importable Python 3.12+ library plus a `substrate` CLI, Apache-2.0. It runs Producers concurrently, coordinates them through one totally-ordered append-only bus, creates new Producers dynamically when predicates over the log are satisfied, and persists every run as a replayable, diffable, provenance-complete record — the record is the product surface. v1.0 is the full build per product spec DRAFT 7 (all eight primitives, both persistence modes, replay Levels 1–3a, composition, the CLI, the inspection API), gated by the 17 conformance checks with R-1..R-3 as integration proofs. Out of scope for v1.0: a UI in-repo (substrate-ui is the separate companion), distributed execution, Windows persistent bus. Corrections folded from 2026-06-27: ALL models are legitimate arms (no local-vs-cloud cost tier — the only surviving distinction is sample size), and running command-line models/agents as Producers is baseline substrate capability, not a cockpit feature.

*(Ratified into `## Decisions` 2026-07-22, recording the Architect's 2026-06-12 verbal endorsement + 2026-06-27 corrections. The same ruling opened `## Decisions` to any writer recording a made decision.)*

---

## Canonical specs (the corpus this project implements)

| Spec | Canonical file | Draft |
|---|---|---|
| Kernel semantics (append cycle, replay) | `docs/specs/kernel_spec/v17.md` | v17 |
| Product (requirements F-*, N-*, conformance §7, reference topologies §8, decisions D-1..D-9) | `docs/specs/product_spec/draft8.md` | DRAFT 8 |
| Technical (byte layout, writer cycle, public API, constants §19) | `docs/specs/technical_spec/draft6.md` | DRAFT 6 |
| Design (API ergonomics, CLI UX, error UX) | `docs/specs/design_spec/draft2.md` | DRAFT 2 |

Superseded drafts under `docs/specs/product_spec/`, `docs/specs/technical_spec/`, `docs/specs/kernel_spec/` are audit-trail history (no deletions, hard rule 12); cite only the canonical drafts above.

**Additive amendments** (govern over the base draft where they conflict; the base draft is preserved): `docs/specs/product_spec/draft7_amendment_A1_replay_3b.md` + `docs/specs/technical_spec/draft5_amendment_A1.md` — 2026-06-13 Ruling 2: Level 3(b) replay deferred (F-RPLY-1 relaxed to SHOULD for v1.0; conformance check 6 = "deferred (spec-amended)"), and the D-8 supplementary-metadata exclusion set enumerated. `docs/specs/product_spec/draft7_amendment_A2_nperf1.md` — 2026-06-13: N-PERF-1 floor recalibrated 100K → 40K appends/sec (the 100K was derived from a prototype that didn't measure the required canonical encoding; measured ~56K). Cite the base draft + its amendments together.

---

## Canonical home registry

*Per AGENTS.md hard rule 7. Seeded from technical spec §16 (public API) + §3 (record format). Firms up as architecture sprints land; add rows as types stabilize. Import root is the package name (B-Q-1, unresolved — placeholder `substrate`).*

| Type / module | Canonical home (planned) | Notes |
|---|---|---|
| `Event`, `BlobRef`, `ProducerRef`, `Subscription` | `substrate/kernel/envelope.py` | Frozen msgspec Structs; the on-disk envelope (tech §3.4). Sole declaration. With `build_envelope`. Hides the one on-disk envelope shape; writes no state (B2, 2026-12-11). |
| The twelve lifecycle Structs (`RunStarted`, `TriggerFired`, `InputBuildFailed`, `ProducerStarted`, `ProducerEmittedInvalidEvent`, `ProducerCompleted`, `ProducerFailed`, `ProducerCancelled`, `InjectionApplied`, `PredicateQuarantined`, `TerminationMatched`, `RunFinalised`) + `LIFECYCLE_STRUCT_BY_KIND` | `substrate/kernel/lifecycle.py` | Frozen msgspec Structs, one per `constants.LIFECYCLE_KINDS`, each naming its reserved wire kind; added beside the dict-literal emit path (card 366, refactor stage 3). Byte-identical to today's dict through `encoding.py`. Emit sites and readers move here at stages 4 and 10. |
| Typed topology declaration (`Body`/`ContextBody`, `Producer[In,Out]`, `View[T]`, `Predicate[E]`, `Ctx[E]`, `Trigger[E,In]`, `Route[E,S]`, `Slot[S]`, `Initial`, `Fragment`, `Topology`, the identifier `NewType`s) | `substrate/kernel/{producer,view,route,topology,trigger}.py` | The frozen typed declaration pieces, added beside the builder (card 365, refactor stage 3). `Topology.__call__` translates the declaration onto today's `TopologyBuilder`, so `Runtime.run(topology)` is unchanged; the declaration holds no run state. Not exported from `api.py` until each type is finished (stage 5+). |
| `Initial`, `Fragment`, `Topology` and its lowering to a `Registration` (`to_registration`, the producer-kind registration) | `substrate/kernel/topology.py` | Hides how a frozen declaration lowers to the run structure and which malformed declarations it refuses at build time. Writes no state (a fresh View and firing policy are minted per run; B12, sprint 104). |
| `Registration` with `ProducerKindReg`, `TriggerReg`, `RouteReg`, `InitialReg`; `Budget`, `Cap`; `RegistrationError`; `Registrable`; the name registry (`register_topology`, `get_topology`) | `substrate/kernel/registration.py` | Hides the shape of the run structure the runtime drives (`Registration.external_kinds`: the wire names of the kinds the topology declares `external`, which `substrate validate` admits as Trigger and Route subscriptions; sprint 121); the kernel names the one method it calls as the `Registrable` Protocol because it sits below `declaration`. Writes the module-level `_REGISTRY` dict (the name registry; B18 removes it). B12, sprint 104. |
| `Runtime`, the run's lifecycle and the writer loop | `substrate/kernel/runtime.py` | Single writer: lock, record writer, sidecars, the Bus and supervisor, `run`, `resume`, `inject_event`, `cancel_producer`; writes the phase, run id and kernel-error text, and the Bus's restored counts. `RunResult` is in `run_result.py`, the manifest in `run_manifest.py`, the at-rest append in `external_event.py`, how the run ends in `run_terminator.py` (sprint 118). |
| How a run ends: `RunTerminator` (`consult`, `fail_stuck_quiescent`, `record_kernel_error`) | `substrate/kernel/run_terminator.py` | Hides the decision of how the run ends: the TerminationPolicy consultation, the stuck-quiescent guard, the kernel-error terminal frame; writes the finalisation payload (`final_payload`, read into `RunResult`), and through its Runtime reference the phase and kernel-error text that stay on the Runtime because the Bus reads them. The frames' payloads are built in `run_finalisation.py` (B11, sprint 118). |
| A run's terminal frames (`matched_payload`, `finalisation_payloads`, `kernel_error_terminal`, `stuck_quiescent_terminal`) | `substrate/kernel/run_finalisation.py` | What `TerminationMatched` and `RunFinalised` carry, and the kernel-error and stuck-quiescent failures; writes no state (sprint 100). |
| A run's opening (`opening_frames`, `restore_run`, `fold_views`) | `substrate/kernel/run_start.py` | The frames a fresh run opens with, and what a resumed run restores from the record's latest run (kind counts, started/ended totals, run id, name, whether it finalised, so a resume after `RunFinalised` opens the next run with counts at zero); writes no state of its own (sprint 100, B9). |
| The Bus (`Bus`): admission, submission, the six-step cycle, the control queue, the one append path | `substrate/kernel/bus.py` | Single writer; bounded inbox (credit semaphore). Dispatch is `subscription_index.py`, trigger evaluation `firing.py`, input canonicalisation `producer_input.py` (B5), payload resolution `payload_resolution.py` (sprint 119). |
| Firing policies (`Once`, `PerEvent`, `PerKey`, `WhileTrue`), cooldowns (`Logical`, `WallClock`) | `substrate/kernel/trigger.py` | Tech §10. |
| Standard Views (`BufferView`, `KindBuffer`, `KindCount`, `PerKindLatest`, started/completed counts) and `kind_buffer` | `substrate/views.py` | F-VIEW-2. Each View writes its own fold (B4). |
| Standard termination recipes (`cancel_all_others`, `threshold_count`, `all_completed`, `pause_await_input`, `finalise_on`, `any_of`, `all_of`) | `substrate/termination.py` | F-LIFE-2. `quiescence` and the policy types are in `kernel/termination.py` (B4). |
| Canonical encoding (RFC 8785 pipeline, type whitelist, `B_hash`/`B_disk`) | `substrate/kernel/encoding.py` | Tech §4. |
| Run record on disk (segments, sealing, frame and CRC, manifest, blob store, recovery, locking, sidecars) | `substrate/kernel/log/` (`record_writer.py`, `record_reader.py`, `framing.py`, `blobstore.py`, `sealing.py`, `locking.py`, `sidecar.py`) | Tech §3. The writer and reader rows below say what each holds (B7). |
| `Record` (the read model over a log: `Record.open(path)` caches the frames once; `events()` typed `Event`s with lifecycle payloads as Structs and blobs resolved by default, `events_raw()` the frames as written, `explain(instance)` over the firing index, `runs()` each run's frames as a `RunSpan`, `topology()` the latest run's manifest) and `Explanation`, `RunSpan` | `substrate/kernel/log/read_model.py` | Stage 10 (sprint 457). `Explanation` moved here from `projections/inspect.py` (record sits below projections; inspect re-imports it, so `substrate.api.Explanation` is unchanged). No projection reads `Record` yet; `read_record`/`load_envelopes` and their `resolve_blobs` flag are unchanged. |
| `TopologyManifest` (the `RunStarted.topology` descriptor) with `ProducerKindManifest`, `Fingerprint`, `TriggerManifest`, `RouteManifest` | `substrate/kernel/lifecycle.py` | One schema for writer and reader (sprint 461; moved in B2). |
| Replay engine (Levels 1–3b) | `substrate/replay.py` | Tech §12. `complete`, the replay ceiling and the 3a precondition read the record's latest run (B9). |
| `DriverFamily`, `DriverParamKey` | `substrate/models/__init__.py` | The driver names the daemon dispatches on. It no longer re-exports the model adapters (sprint 134); each adapter is imported from its own `substrate/agents/` module, per the rows below. |
| Test helpers (`assert_event`, `assert_no_event`, `assert_sequence`) | `substrate/testing.py` | F-API-4 / tech §15. |
| The public API (`substrate.__all__`) and `docs/api.md` | `substrate/__init__.py` | The written `__all__` (84 names, the package's only public surface) and `__version__`; `docs/api.md` has one `###` heading per name, and check C8 holds the two equal. |
| CLI (`run`, `replay`, `inspect`, `validate`, `tail`, `conformance`, `resume`, `stats`) | `substrate/cli/` | Click + Rich; public API only. |
| The locked vocabulary | `process/signals/current.json` (symlink to `0.8.json`; earlier versions kept as the record) | 0.8 adds `RunStarted.previous_run_id` and states the run boundary per run (V1, sprints 97 and 106). The emitted stamp, `kernel/kinds.VOCAB_VERSION`, is 0.8 (B9); a committed record that is only read keeps stamp 0.4. |
| Shared best-of-N + correction contract: `Draft`, `Candidate`, `Verdict`, `Solved`, `Exhausted` (+ `ModelUsage`) | RECORDS: `substrate/agents/patterns/best_of_n/contracts.py` (NEUTRAL canonical home) | **3-CONSUMER shared contract** (Wave-0 #15) — coding_flow, the swebench_solver Repairer, the tests and code_evolution all import from `best_of_n`, never from coding_flow; reused, not re-rolled (review #57 / KIT_DIARY 12). Moved out of coding_flow (review #61) so the shared loop doesn't import its records from a consumer; moved to `agents/patterns/` in E5. Sprint 133 / moved 136. |
| `Join` (the named fan-in: `on`, `view`, `key`, `count`; `.ready`/`.group` for the raw `TriggerContext`, `.ready_in`/`.group_in` for the typed `Ctx`) | `substrate/joins.py` | Stage 9 composition, card 449. A View plus a predicate over the public interfaces; no kernel primitive. Replaces the inline `len(_round_verdicts(...)) >= n` arithmetic; `best_of_n` (both trigger APIs) converted first, the other fan-in sites follow in later cards. |
| Shared best-of-N + correction LOOP BUILDER: `best_of_n_fragment(...)` | `substrate/agents/patterns/best_of_n/__init__.py` | The reusable wiring (seeder/drafter/validator/judge + triggers + termination), parameterized by the caller's draft+validate factories (the work), judge (terminal policy), and termination. Sprint 136 (Wave-0); moved to `agents/patterns/` in E5. coding_flow composes it. |
| The code-review topology (`code_review_topology`, `DEFAULT_ROLES`, `CRITIQUES`, `CritiquePosted`, `VerdictRendered`) and its committed CI record | `substrate/agents/patterns/code_review/__init__.py`; `substrate/agents/patterns/code_review/records/ci_mode.record/` | N role-distinct reviewers, a quorum Join that fires one judge, cancel-all-others on the verdict; the record is the one `substrate.topologies.record_path("code_review")` names (E5). |
| The coding-flow topology (`coding_flow_topology`, `ci_responders`, `walkthrough_responders`) | `substrate/agents/patterns/coding_flow/__init__.py` | Best-of-N code generation composed from `best_of_n_fragment`, validated by a real gate; run-and-observe, not replay-deterministic, and not in `BUNDLED` (E5). |
| The coding-flow gate (`run_gate`, `GateResult`, `parse_artifacts`, `sanitize_candidate_artifacts`, `gate_environment`) and task (`CodingTask`, `kvstore_task`) | `substrate/agents/patterns/coding_flow/gate.py`; `substrate/agents/patterns/coding_flow/task.py` | The gate runs the task's shell command in a throwaway sandbox and normalizes its verdict; the task is the spec, the tests and the gate command (E5). |
| delegate tool: `make_delegate(...)` (an agent hands a subtask to a child agent, folds the answer back) | `substrate/session/delegate.py` (moved from `tool_loop/` in sprint 505, stage 12 cycle break step 3) | Application-parity W2.1 (sprint 141), the first engine seam. A `Tool` the caller composes into a suite (`{**full_suite(root), "delegate": make_delegate(...)}`); the child runs to a FinalAnswer at its OWN record root in a worker thread (sync tool seam, blocks like `bash`), and `child_root` on the ToolResult is the run-granularity provenance link (composition.py §20). Depth + fan-out capped (typed failures). The child is caller-supplied (`child_factory`) — session, named topology, or a deterministic scripted agent for CI. `delegate`'s schema registers in `tool_loop/tools.py` `_TOOL_SCHEMAS` (a tool absent there is invisible to native tool-calling — a real-model walkthrough caught this). Launch: `scripts/run_tool_agent.py --delegate`. |
| Applications: `research_sweep_topology` + `gather` (fan readers over a doc set, critique gaps, synthesize) | `substrate/topologies/applications/research_sweep.py`; records locked in `process/signals/applications-vocabulary.md` (F-17) | Application-parity W1.3 (sprint 139). Map-reduce, AUTHORED from primitives (no whole topology composes for map-over-different-inputs) — seeder-fan (best_of_n shape) + fan-in quorum (code_review shape). Four topology-local Structs (ReadRequest/Finding/Gaps/Synthesis), like code_review's own. Launch: `scripts/run_research_sweep.py`. Closes W1. |
| Applications: `best_of_n_verified_topology` (generate N, verify each, select the survivor) | `substrate/topologies/applications/best_of_n_verified.py` | Application-parity W1.2 (sprint 138). COMPOSES `best_of_n_correction` — a drafter Responder + a caller-supplied verifier (deterministic `check` OR an independent judge Responder, finding #42). No engine change, no new vocabulary (reuses Draft/Candidate/Verdict/Solved/Exhausted). Launch: `scripts/run_best_of_n_verified.py`. |
| Applications: `fanout_review_topology` + `changed_files` (the review panel on a real git diff) | `substrate/topologies/applications/fanout_review.py`; the `ReviewSubject` record locked in `process/signals/applications-vocabulary.md` (S-8) | Application-parity W1.1 (sprint 137). COMPOSES `code_review_topology` fed a real diff — no engine change. Reuses `CritiquePosted`/`VerdictRendered` AND emits one own kind, `ReviewSubject` (the gathered diff on the record, review C-2). The launchable surface is `scripts/run_fanout_review.py`. best_of_n_verified + research_sweep join this package (phase W1). |
| swebench_solver records: `SuspectFiles`, `SuspectElements`, `EditLocations`, `AppliedPatch`, `TestResults`, `SelectedPatch`, `RepairOutcome`, `RepairSummary` | `research/swebench/solver/records.py` | The LOCALIZE + SELECT + terminal-OUTCOME records wrapping the shared loop. Fields locked in `process/signals/swebench-solver-vocabulary.md` (sprint 133; `RepairOutcome`/`RepairSummary` ADDED for `swebench_repair_topology` — the always-emit terminal summary, techniques #51/#53, so the no-patch failure modes are ENUMERATED typed events not reconstructed). `TestResults` is `replayable=False`; the SELECT regression set is repo-derived, NOT the `PASS_TO_PASS` grade field (firewall). |
| `on_failure` (the failure path: a body's exception becomes one declared event, catching `Exception` only) | `substrate/failure.py` | Writes no state (B3). The kernel's error types and `describe_error` stay in `kernel/errors.py`. |
| The follower of a growing record (`attach`, `LiveRecord`, `follow(until=...)`) | `substrate/kernel/log/live.py` | Hides how new frames are found (size polling, per-segment cursors, CRC-valid lines); never stops on a kind unless the caller says (B8). Holds cursors, `runs_seen`, `last_kind` in memory. |
| `substrate tail` | `substrate/cli/tail.py` | Hides how its flags map onto the follower; `--until-finalised` stops at the next `RunFinalised` (B8). Writes stdout only. |
| Conformance result (`Status`, `CheckResult`, `ConformanceReport`) | `substrate/conformance/result.py` | The four verdict states; only FAIL fails the gate (B13). |
| Conformance report (`_CHECKS`, `run_conformance`) | `substrate/conformance/report.py` | The check order; one temporary root per check (B13). |
| Conformance checks 1-9 and their shared fixture (`BASIC`, `COUNTER`, `CountReached`) | `substrate/conformance/run_checks.py` | Each writes records under its temporary root (B13). |
| Conformance checks 10-17 | `substrate/conformance/record_checks.py` | Each writes records under its temporary root (B13). |
| The append-rate measure (N-PERF-1) | `substrate/conformance/performance.py` | Writes one record (B13). |
| The assay cell format (`read_meta`, `read_rows`, `read_cases_sidecar`, `provenance_status`, `Verdict`, `CellSource`, the assay kinds, `REASON_*`, `classify_reason_string`) | `substrate/assay_format.py` | Hides the cells file shape and the verdict and reason vocabulary; writes no state (B14a, ruling 5). |
| The container workspace of an eval instance | `research/swebench/container.py` | Hides how the eval image runs and how paths reach its shell (quoted, R5); writes the container (`_cid`, files by `docker cp`). |
| The confirmatory run's wire shapes (`classify_cell_error`, `shape_row`, `build_arms_for_mode`, `write_cases_sidecar`) | `research/swebench/confirmatory.py` | Hides how a cell exception, verdict and mode become a reason, a row and an arm set; writes the cases sidecar (R6, brought forward). |
| The confirmatory runner process | `scripts/assay_swebench_confirmatory.py` | Hides the sweep's environment, pre-pull, pre-flight and resume rules; writes the cells, meta and per-cell records. Moves to `research/scripts/` in R6. |
| SWE-bench predictions (`KEY_INSTANCE_ID`, `KEY_MODEL`, `KEY_PREDICTION`, `DEFAULT_MODEL_NAME`, `make_prediction`, `write_predictions`, `read_resolved`, `read_run_report`, `verify_constants`) | `research/swebench/predictions.py` | Hides the harness's prediction field names and where its reports land on disk; writes the predictions file it is given (R3). |
| The SWE-bench harness call (`HarnessOutcome`, the per-repo timeout table, `run_swebench`, `run_swebench_one`, `grade_patch`, the `docker kill` and the harness events) | `research/swebench/harness.py` | Hides how one grade runs in Docker under a wall-clock and how its outcome maps to a verdict and a reason; writes the harness's report directory and stderr events (R3). |
| The SWE-bench Oracles (`SwebenchRecordOracle`, `SwebenchLogProjectionOracle`, `SwebenchExtractOnlyOracle`, `swebench_oracle`, the record readers, the recall measure) | `research/swebench/oracles.py` | Hides how a cell's record becomes a `Result`, by the harness, by its `GradeResult` event, or deferred; writes no state (R3). |
| The SWE-bench batch grade (`batch_grade_from_records`) | `research/swebench/batch_grade.py` | Hides how every cell's patch is graded in one harness call after the sweep; writes the report directory (R3). |
| The prepared SWE-bench case (`PreparedPayload`, `prepare_swebench_case`, `safe_case_id`) and its Suites (`swebench_suite`, `swebench_solve_and_grade_suite`) | `research/swebench/suite.py` | Hides the clone, the mother-clone cache and the base-suite run behind a Case payload; writes the clones and the mother cache (R3). |
| The SWE-bench Arms (`swebench_solver_arm`, `swebench_solve_and_grade_arm`, `solver_topology_from_payload`) | `research/swebench/arms.py` | Hides how a prepared payload becomes a repair or solve-and-grade topology; writes no state (R3). |
| The assay report (`ArmReport`, `RunUnpublishable`, `Report`, `build_report`, `exact_mcnemar_p`) | `research/assay/report.py` | Hides the paired comparison, the floor and the multiplicity correction; writes no state (R3). |
| The report's per-arm measures (`cell_passed`, `Mid`, `extract_reason`, `repro_aggregate`, `arm_trial_bools`) | `research/assay/arm_measures.py` | Hides how an arm's results become a pass^k cell, a repro 2x2 with kappa and per-trial booleans; writes no state (R3). |
| The coding problem bank (`coding_problem_bank`) and its families | `research/assay/coding_problems/` (`__init__.py` assembles `opening.py`, `numbers.py`, `strings.py`, `lists.py`, `parsing.py`, `algorithms.py`; `problem.py` holds `make_problem` and the gate) | The pre-registered problem set and its order; writes no state (R3). |
| The limits (segment, frame, blob, admission, fsync, budget, hysteresis, poll, sidecar flush, writer stats), the JSON-safe integer range, `INITIAL_TRIGGER_ID` | `substrate/kernel/constants.py` | Writes no state (B1). |
| The kind vocabulary (`VOCAB_VERSION`, `RESERVED_PREFIX`, the twelve kinds, `LIFECYCLE_KINDS`, `FAILURE_KINDS`, `InvalidReason`, `RunStatus`, `RunFailureReason`, `RunPhase`) | `substrate/kernel/kinds.py` | Writes no state (B1). |
| The naming rule (the id NewTypes, kebab case, `_wire_kind`) | `substrate/kernel/names.py` | Writes no state (B1). |
| `substrate_home` (the per-user state root: `SUBSTRATE_HOME`, else `~/.substrate`) | `substrate/home.py` | Writes no state (B1, ruling 8). |
| The run record's writer (`RecordWriter`, the fsync policies) | `substrate/kernel/log/record_writer.py` | Hides the fsync policy, `F_FULLFSYNC`, the roll threshold; writes the segment files, their seal and rename, and `manifest.json` (B7). |
| The run record's reader (segment listing, CRC and seq checks, blob redemption, tail and range reads, `read_record`) | `substrate/kernel/log/record_reader.py` | Its one write is truncating the hot segment's torn tail (B7). |
| The run's graph projections (`topology_graph`, `run_graph`, `ProducerStatus`) | `substrate/record_views/graph.py` | Hides how a Producer's status is derived, per run: a record of several runs lists every run's instances and reports the latest run's status; writes no state (B14, B9). |
| The provenance queries (`explain_producer`, `trace_ancestry`, `view_at`, `decisions_between`) | `substrate/record_views/provenance.py` | Hides how a cause chain is walked and a View folded to a seq; writes no state (B14). |
| The decision comparators (`first_divergence`, `all_divergences`, `frame_sort_key`, `load_name_map`, `error_sentinel`) | `substrate/record_views/divergence.py` | Hides what counts as decision identity; writes no state (B14). |
| The prose projection (`narrate`, `narration_summary`) | `substrate/record_views/narration.py` | Hides which beats are suppressed and how each kind renders; `narration_summary` counts every run and reports the latest run's `finalised`; writes no state (B14, B9). |
| Composition: `Embedded` (satisfies `kernel.protocols.EmbeddedShape`), `EmbeddedSubstrate`, `EmbeddedInput`, `embedded_substrate`, `EmbeddedRunFailed` | `substrate/composition.py` | An inner run inside a Producer, exported onto the outer Bus; writes the inner record through its Runtime (tech §20, B4). |
| The Protocols the runtime drives: `ProducerShape`, `ViewShape`, `EmbeddedShape`, `ProducerFactory`, `TriggerContext` | `substrate/kernel/protocols.py` | Write no state (B4, B15). |
| `SubscriptionIndex` | `substrate/kernel/subscription_index.py` | How an event finds its subscribers (by kind and producer, in registration order); writes its own buckets, built once (B5). |
| `Firing` | `substrate/kernel/firing.py` | When a Trigger fires (quarantine, cooldown, admission) and what a raising or slow Predicate costs; writes the six firing fields, and the Bus's queues only through the callables it is given (B5). |
| `producer_input` | `substrate/kernel/producer_input.py` | How a resolved input is made canonical once (inline or blob, hash, isolated copy); writes no state (B5). |
| `Emission`, `Lifecycle`, `resolve_pending`, `offload_payload` | `substrate/kernel/payload_resolution.py` | How a message off the inbox becomes a frame's kind, schema, producer and payloads: Producer emissions validated against their registered kinds and schemas (an invalid one becomes `ProducerEmittedInvalidEvent`), and oversized payloads written to the blob store with a `BlobRef` on disk and the full data in memory; writes no state but the blob store (sprint 119). |
| `run_manifest` | `substrate/kernel/run_manifest.py` | What `RunStarted` records about a registration (schemas without descriptions, fingerprints, export maps, config, `previous_run_id` on a run that follows another); writes no state (B11, B9). |
| `RunResult`, `current_record_root`, `CURRENT_RUNTIME` | `substrate/kernel/run_result.py` | The shape `run()` and `resume()` return, and the ambient read of the current run; the Runtime sets the context variable (B11). |
| `ExternalEvent`, `append_at_rest`, `RecordNotAtRestError` | `substrate/kernel/external_event.py` | What an event from outside the topology must be (`ExternalEvent`: not a reserved kind, canonical; built by `resume`, `inject_event` and `append_at_rest`), and how it is appended to a record at rest under its lock: after a pause the event and the pause restated, after a `RunFinalised` the next run's `RunStarted`, the event and a pause; writes those frames (B11, B10, B9). |
| One model call (`ModelUsage`, `ModelRequest`, `ModelResponse`, `Responder`, `joined_prompt`, `ProviderStatusError`, `parse_retry_after`) | `substrate/agents/model_call.py` | The shape of a model call, its metered result and its typed 429/503 failure with the `Retry-After` it carried; writes no state (B6 with A1, A12). |
| A prompt's token count (`count_tokens`, `CLAUDE_FACTOR`, `TOKENIZER_NAME`, the tokenizer file) | `substrate/agents/token_count.py`, `substrate/agents/tokenizers/` | Which tokenizer and the per-model factor; caches only (B6, ruling 3). |
| The measure catalog (`CATALOG`, `RELATION_LANES`, `LSM_MIN_WORDS`; re-exports `Measure`, `Family`, `Group`) | `substrate/language/catalog/__init__.py` | Which family files make up the table and in what order; assembles `CATALOG` by measure name and writes no other state (L1). |
| The types a measure is described in (`Measure`, `Family`, `Group`, `PER_K`, `measure_entry`) | `substrate/language/catalog/measure.py` | What one catalog entry holds and how the `count` flag is set; the family files and `__init__` import it, so neither imports the other (L1). |
| The form measures' entries (`FORM_ENTRIES`: size, diversity, frequency, information, repetition, format, readability) | `substrate/language/catalog/form.py` | Each one-text form measure's short name, unit, display range and explanation; no state (L1). |
| The word-list measures' entries (`LEXICON_ENTRIES`: lexicons, padding, LIWC2007) | `substrate/language/catalog/lexicon.py` | Each word-list measure's short name, unit, display range and explanation; no state (L1). |
| The relation measures' entries (`RELATION_ENTRIES`: user message against reply) | `substrate/language/catalog/relation.py` | Each between-two-texts measure's short name, unit, display range and explanation; no state (L1). |
| What a tool is to the loop (`Tool`, `ToolContext`, `ToolCancelled`) and the two argument helpers every body shares (`positive_int`, `require_argument`), the library tools' name constants (`TOOL_NAME_READ_FILE` through `TOOL_NAME_BASH_TASKS`), `as_boolean` and `resolve_path` | `substrate/agents/tools/tool.py` | The fields of a tool (name, describe, deterministic, run, schema, args_type), what the producer hands a body for one call, the interrupt a walking tool raises, the error text a model reads for a count below 1, and the error text for a missing required argument; writes no state (A3, A6, A9). Each argument Struct lives with the module that owns its body (A6). |
| The tool-call argument helpers (`ARG_ERROR_KEY`, `args_schema`, `decode_args`, `schema_for`, `required_params`, `named_to_positional`, `parse_tool_call`, `ollama_tools`, `suite_describe`) | `substrate/agents/tools/tool_arguments.py` | How a named or JSON-in-text model call becomes the recorded positional list, how that list becomes a body's Struct, and the model-facing schema each tool shows; writes no state (A6). |
| The file tools (`ReadFile`, `ListDir`, `Glob`, `Grep`, `EditFile`, `WriteFile` and `read_file`, `list_dir`, `glob`, `grep`, `edit_file`, `write_file`, `walk_files`) | `substrate/agents/tools/file_tools.py` | Root-relative paths, the read window, the hit caps (`MAX_READ_LINES`, `MAX_GLOB_HITS`, `MAX_GREP_HITS`) and unique-or-error edits; writes no state (A6). |
| The image tools (`ReadImage`, `FetchUrlImage`, `read_image`, `fetch_url_image`) | `substrate/agents/tools/image_tools.py` | Probe with `sips`, downscale to 1,568 px, store as a blob in the run's record; writes no state (A6). |
| The web tool (`WebFetch`, `web_fetch`, `WEB_FETCH_MAX_BYTES`) | `substrate/agents/tools/web_tools.py` | The http(s) scheme check and the 48,000-byte cap; writes no state (A6). |
| The shell tools (`Bash`, `BashOutput`, `BashStop`, `BashTasks` and `bash`, `bash_output`, `bash_stop`, `bash_tasks`, `kill_process_group`, `BASH_DEFAULT_TIMEOUT_S`, `BASH_MAX_TIMEOUT_S`) | `substrate/agents/tools/shell_tool.py` | The deadline, the move to the background, the output caps, the progress lines and the environment variables a command does not inherit (`environment_exclusions`, a parameter); writes no state outside the `TaskTable` it is handed (A6). |
| `file_and_shell_suite` | `substrate/agents/tools/suite.py` | Which tools a rooted suite holds and how each binds the root, the owner, the `TaskTable` and the environment exclusions; writes no state (A6). `substrate/tools/tools.py` keeps the demo calculator, the tool names the program composes, the launch-variable set and `full_suite`, which adds the first and the set to this suite until A7 and A8 retire them. |
| The `inspect_record` tool (`make_inspect_record`, `InspectRecordArgs`, `INSPECT_RECORD_SCHEMA`, `TOOL_NAME_INSPECT_RECORD`, `cap_tokens`, `sign_cursor`, `verify_cursor`) | `substrate/agents/tools/record_tools.py` | The five formats, the five filters, the token cap `min(1024, 0.25 * context tokens)`, and the HMAC-signed cursor a model pages with; the key is a parameter, so it writes no state (A9). |
| The two record projections both tool libraries read (`run_name`, `terminal_output`) | `substrate/record_views/summary.py` | Which envelope names a run and which payload is an application's terminal: `RunStarted.payload.name`, and the last envelope whose kind is not `substrate.*`; writes no state (A9). |
| `ToolCallingResponder`, `StreamingResponder`, `CommandMetadata`, `ModelIntrospection`, `VisionCapable`, `DriverIntrospectionUnavailable`, `ContextTokensUnknown` | `substrate/agents/model_capabilities.py` | How a caller tells adapters apart without attribute probes; writes no state (A4). |
| `DeterministicResponder` | `substrate/agents/deterministic_responder.py` | The seeded canned answer and its word-count usage; writes `_seed` and `_menu` (A4). |
| `EnsembleResponder` | `substrate/agents/ensemble_responder.py` | Round-robin routing over backing Responders; writes `_counter` (A4). |
| `ProviderQuota`, `OllamaQuota`, `SemaphorePool`, `RateLimitedResponder`, `ProviderRateLimited` | `substrate/agents/rate_limit.py` | Per-model concurrency cap and the 429/503 retry; writes the pool's semaphores (A4). |
| `is_ollama_cloud_model`, `ollama_base_url`, `post_chat`, `stream_chat`, `show_model` | `substrate/agents/ollama/connection.py` | The Ollama HTTP shape: the one retrying POST (backoff on connection errors and 5xx other than 503; `ProviderStatusError` at once on 429 and 503), the streaming POST under the same policy, the `/api/show` read, the endpoint address; writes no state (A4, A12). |
| `OllamaResponder`, `ToolStreamEvent`, `ollama_think_field` | `substrate/agents/ollama/responder.py` | The options a real Ollama model needs and how reply, thinking and usage are read; writes its configuration fields (A4). |
| `context_tokens`, `vision_capable` | `substrate/agents/ollama/introspection.py` | Where the `/api/show` body (read by `connection.show_model`) holds a model's context length and vision capability; writes no state (A4, A12). |
| `CliResponder` | `substrate/agents/command_line/responder.py` | Spawn a command-line model, feed it on standard input, cancel it, read its reply; writes command, folder, flags, environment and stream format (A4). |
| `Stream*` items, `ClaudeStreamParser` and the other parsers, `parser_for`, `STREAM_FORMATS`, `HarnessStreamError` | `substrate/agents/command_line/stream_parsers.py` | Each harness's JSON-lines format; writes each parser's cursor (A4). |
| `SUBSTRATE_MCP_SERVER`, `calls_substrate_mcp` | `substrate/models/harness_streams.py` | The name of the MCP channel as a harness stream shows it; stays here until A5 moves it to orchestration. |
| The tool loop's event kinds (`ToolCall`, `ToolResult`, `FinalAnswer`, `ToolProgress`, `ToolCallOrigin`, `INJECTED_EVENT_KINDS`, `FINAL_ANSWER`, `TOOL_CALL`, `TOOL_RESULT`) | `substrate/agents/tool_loop/events.py` | The fields a tool step puts on the record; a record names each kind by its Struct's class name, and `ToolProgress` is injected, so `INJECTED_EVENT_KINDS` declares it for readers of the registration; writes no state (A2). |

---

## Canonical home registry — daily driver

*Per AGENTS.md hard rule 7. Seeded from TECH-SPEC-2026-08-25-round6 §1.6.1 (piece 0, sprint 204). Every downstream sprint reads a row here before writing code — new consumers do not re-derive a path. Additions land as new rows before dispatch.*

| Entity | Canonical home | Owner (sprint or module) |
|---|---|---|
| Session record | `~/.substrate/sessions/<session_id>/record/` | kernel `Runtime` (existing) |
| Session manifest | `~/.substrate/sessions/<session_id>/manifest.json` | daemon piece C — sprint 217 |
| Name → session_id index | `~/.substrate/sessions/by-name.json` | daemon piece C — sprint 217 |
| Session workspace (Mode 1) | `~/.substrate/sessions/<session_id>/workspace/` | daemon piece B — sprint 213 |
| Session worktree (Mode 2) | `~/.substrate/sessions/wt/<repo>-<session_id>/` on branch `substrate/<session_id>` | `_session_worktree` at `server.py:173-193` (existing) |
| Delegate child dir | `<parent_workspace>/delegate-runs/d<depth>-c<N>/` | `_unique_child_root` at `topologies/session/delegate.py:174` (moved from `tool_loop/` in sprint 505) |
| Session registry (in-memory) | `substrate/src/substrate/session/registry.py` | daemon piece C — sprint 211; in the kernel since UI sprint 099 |
| Bundle | `~/.substrate/bundles/<name>/` | user (runtime resolution — sprint 226) |
| Bundle assembler | `substrate/src/substrate/session/bundles.py` | piece H — sprint 226 |
| Application registry (in-memory) | daemon module `topologies/applications/registry.py` | piece E — sprint 222 |
| Application manifest | `substrate/src/substrate/topologies/applications/<name>.manifest.toml` | piece E — sprint 222 |
| Role prompts | `substrate/src/substrate/session/prompts/<role>.md` | piece A — sprint 205 (default.md); sprint 209 (reviewer/planner/tester/explainer) |
| Substrate config | `~/.substrate/config.toml` | user (runtime resolution — sprint 208) |
| Daemon socket | `~/.substrate/daemon.sock` | daemon boot — sprint 215 |
| Daemon pidfile | `~/.substrate/daemon.pid` | daemon boot — sprint 215 |
| Signal vocabulary — substrate kernel side | topology's own `producer_kind(schemas=[...])` calls; reserved namespace enforced at `topology.py:194` | topology author (existing kernel invariant) |
| Signal vocabulary — substrate-ui grader side | `substrate-ui/signals/versions/current.json` | substrate-ui SDD — v0.6 ratified 2026-08-25 (sprint 203) |
| Topology vocabulary — daily driver (substrate side) | `substrate/process/signals/session-vocabulary.md` (topology-scoped Markdown per repo convention; kernel JSON `0.1.json` / `0.2.json` do not bump for application signals) | Sprint-0 Vocabulary Session — sprint 202 (v0.1 RATIFIED 2026-08-25) |
| Session topology skeleton (Producers + Views + eight Structs) | `substrate/src/substrate/session/__init__.py` | sprint 205 (skeleton) + sprint 206 (triggers + termination + `all_completed` refusal) |
| `SessionConfig` (frozen Struct: `session_topology`'s 32 keyword arguments as one value) | `substrate/src/substrate/session/config.py` | sprint 421 (stage 7 wave A — Introduce Parameter Object, expand; the keyword-argument path is kept until A4) |
| `SemaphorePool` (one `asyncio.Semaphore` per `(provider, model)` key; passed to every `RateLimitedResponder`, created once by the SWE-bench arm construction) | `substrate/src/substrate/agents/rate_limit.py` | sprint 443 (stage 8 wave C — the rate-limit semaphores move from a module global to a passed pool) |
| `DriverContextCache` (a driver's advertised context-token count by `(driver_class, model_tag)`, 60 s TTL; the daemon's `App` holds one and passes it to `resolve_driver_context`/`_tokens`) | `substrate/src/substrate/session/transcript.py` | sprint 444 (stage 8 wave C — the driver-context cache moves from a module global to a cache `App` holds) |
| `McpChannels` (the open MCP channels by session id: `open`, `deliver`, `handle_jsonrpc`, `tool_list`; one per `SessionRegistry` as `registry.channels`, reached by the session build through `SessionConfig.channels` and by the daemon through `app.registry.channels`) | `substrate/src/substrate/session/mcp_channel.py` | sprint 445 (stage 8 wave C — the MCP channels move from a module global to an object the session registry owns) |
| `TaskTable` (the bash tool's background tasks by owner session id: `new_files`, `add`, `get`, `tasks_of`, `stop`, `stop_owner`, `stop_all`, `drain_ended`; one per `SessionRegistry` as `registry.tasks`, bound into a session's bash tools by `full_suite(tasks=)`, reached by the model step through `SessionConfig.tasks`, by `_stop_background_tasks` on session end and by the daemon through `app.registry.tasks`; a `full_suite` built without one gets a fresh table) | `substrate/src/substrate/agents/tools/background_tasks.py` | sprint 446 (moved from `topologies/tool_loop/` in sprint 527, to `agents/tools/` in A6) (stage 8 wave C — the bash-task table moves from a module global to an object the session registry owns) |
| `RunTable` (the topology runs a session holds, by owner session id: `start`, `stop`, `running`, `events`, `replay`, `stop_owner`, `listing`, `drain_ended`; one per `SessionRegistry` as `registry.runs`, bound into a session's run tool by `make_run_tool(runs=)`, reached by the model step through `SessionConfig.runs`, by `_stop_background_tasks` on session end and by the daemon through `app.registry.runs` (the build and review starters and the run endpoints); a `make_run_tool` built without one gets a fresh table) | `substrate/src/substrate/session/runs/hold.py` | sprint 447 (stage 8 wave C — the held-runs table moves from a module global to an object the session registry owns) |
| Session `model_failures` View (filters `substrate.ProducerFailed` where `producer.kind == "model"`) | `substrate/src/substrate/session/views.py` | sprint 205 |
| Session role prompts (`default.md` and role variants) | `substrate/src/substrate/session/prompts/<role>.md` | piece A — sprint 205 (default.md); sprint 209 (reviewer / planner / tester / explainer) |
| Session transcript renderer (`render_transcript`, `RenderedTranscript`, `TranscriptCompacted` Struct — the ONE Python home for the wire name) | `substrate/src/substrate/session/transcript.py` | sprint 207 |
| Driver context lookup (`resolve_driver_context`, `resolve_driver_context_tokens`; Ollama `/api/show`, `deterministic` at 4,096) | `substrate/src/substrate/session/transcript.py` | sprint 208; the CLI chain moved out in K294 |
| A CLI driver's context window, in order: live report, the CLI's settings, the maker's documented window, Substrate's config, 100,000 (vocabulary § S.9) | `substrate/src/substrate/session/context_windows.py` | K294 (2026-10-11) |
| History compaction: clearing old tool output before dropping turns (`plan_history`, `HistoryPlan`) | `substrate/src/substrate/session/transcript.py`; vocabulary § S | K290–K293 (2026-10-11) |
| The Length and Tone controls: positions, texts, defaults (`Control`, `LengthPosition`, `TonePosition`, `LENGTH_TEXTS`, `TONE_TEXTS`); their fragments (`control_fragments`) | `substrate/src/substrate/session/vocabulary.py`; `session_prompt_producer.py`; vocabulary § T | K296 (2026-10-11). substrate-ui reads the positions through its generated `web/vm/controls.gen.ts`. |
| Driver introspection API (`OllamaResponder.context_tokens()`, typed `ContextTokensUnknown` and `DriverIntrospectionUnavailable` errors) | `substrate/src/substrate/agents/ollama/introspection.py` (the `/api/show` reads), `substrate/src/substrate/agents/model_capabilities.py` (the errors) | sprint 208 |
| Session `session_warning` producer + seed-alone-exceeds guard (registered on `session_topology`, binds `initial("session_warning", ...)` only when `_est_tokens(seed) + _est_tokens(per_turn) > driver_context_tokens * 0.6`) | `substrate/src/substrate/session/__init__.py` | sprint 208 |
| SessionRegistry (in-memory name index + per-session `asyncio.Lock` map + boot scan) | `substrate/src/substrate/session/registry.py` | sprint 211; moved into the kernel in UI sprint 099 (2026-10-01); `substrate-ui/session_registry.py` is gone |
| Session name → session_id index (persistent, `fcntl.flock`-atomic writes via `.by-name.lock` sibling; atomic-write via tempfile+rename) | `~/.substrate/sessions/by-name.json` | sprint 211 |
| Session manifest (per-session hint the boot scan reads to rebuild the in-memory catalog; `SessionManifest` msgspec Struct per TECH-SPEC §5; status one of `running`/`parked`/`interrupted`/`ended`) | `~/.substrate/sessions/<session_id>/manifest.json` | sprint 211 |
| A workspace as a git repository: `ensure_repository`, `make_worktree`, `worktree_diff` (replaces the `_session_worktree` row above, K315) | `substrate/src/substrate/session/workspace.py`; a run's worktree at `~/.substrate/sessions/wt/<session_id>/` on the branch it asks for | K315 (2026-10-13) |
| Topology runs: the card (`read_card`, `read_sdd_card`, `CardRefused`), and from K317 on the checks, the report and the caller's hold | `substrate/src/substrate/session/runs/`; vocabulary § X | K316 (2026-10-13) |
| A build of one card (`runs/build.py`): its worktree at `~/.substrate/sessions/wt/<run_id>/` on branch `build/<run_id>`, its record at `~/.substrate/sessions/runs/<run_id>/` | `substrate/src/substrate/session/runs/build.py` | K321 (2026-10-13) |
| Review styles (one text per style; sources in its README) and the review run | `substrate/src/substrate/session/runs/review_styles/`, `runs/review.py`; a run's record at `~/.substrate/sessions/runs/<run_id>/`, its worktree at `~/.substrate/sessions/wt/<run_id>/` (detached at the target) | K320 (2026-10-13) |

Every claim in TECH-SPEC-2026-08-25-round6 about where a daily-driver entity lives cites a row above. When a downstream sprint discovers a new entity, it halts on `canonical_home_missing` and adds the row before writing code.

---

## External SDK bridge mappings

*Per AGENTS.md hard rule 10 / technique 46. The first sprint that imports an SDK without a bridge mapping here MUST halt with `bridge_mapping_required`. Reverse-engineer the real API surface before authoring against it. To be completed in a `pass_kind: bridge` sprint before the encoding/record sprints dispatch.*

### msgspec — VERIFIED against installed **0.21.1** (2026-06-13, `.venv/bin/python` introspection)
- **Used for:** Struct definitions, schema validation at the bus boundary, `msgspec.to_builtins()` (input to the JCS pipeline), `msgspec.json.schema()` for `RunStarted` descriptors, pre-built `msgspec.json.Decoder` per (kind, version).
- **Verified surface:**
  - `class X(msgspec.Struct, frozen=True)` — mutating a frozen instance raises **`AttributeError`** (`"immutable type: 'X'"`). (Not a custom exception — catch `AttributeError`.)
  - `msgspec.json.Decoder(Type)` then `.decode(bytes) -> Type`; on validation failure raises **`msgspec.ValidationError`** with a JSON path (e.g. `Expected \`int\`, got \`str\` - at \`$.x\``). Malformed JSON raises `msgspec.DecodeError`.
  - `msgspec.json.encode(obj) -> bytes`; `msgspec.json.Encoder`.
  - `msgspec.to_builtins(obj, *, str_keys=False, builtin_types=None, enc_hook=None, order=None) -> builtins` — returns dict/list/scalars. **Raw `bytes` fields become base64 strings** (confirms tech §4.2: forbid inline variable bytes; use schema-declared hex-`str` fields for `bytes16/20/32`).
  - `msgspec.json.schema(Type) -> dict` (JSON Schema, `$ref` + `$defs`, draft 2020-12 shape); `msgspec.json.schema_components([Types]) -> (schemas, components)` for the multi-kind `RunStarted` manifest.
  - `msgspec.convert(obj, Type)` — builtins→Struct (boundary conversion path for frozen Pydantic → Struct).
  - Errors available: `msgspec.ValidationError`, `msgspec.DecodeError`, `msgspec.EncodeError`.
  - Constrained/fixed types: `typing.Annotated[T, msgspec.Meta(min_length=…, max_length=…, ge=…, le=…)]`. *Status: VERIFIED.*

### rfc8785 — VERIFIED against installed **0.1.4** (2026-06-13)
- **Used for:** RFC 8785 (JCS) canonical JSON encoding — the bytes everything hashes over (`B_hash`).
- **Verified surface:** `rfc8785.dumps(obj) -> bytes` (UTF-8, minimal, sorted keys); `rfc8785.dump(obj, io)` writes to a binary file-like. Accepts dict/list/str/int/float/bool/None (tuples→lists). Raises **`rfc8785.CanonicalizationError`** (or subclass) on failure. **Does NOT coerce non-`str` dict keys** — our type whitelist already mandates str keys, and `substrate/kernel/encoding.py` enforces the whitelist (int range, finite floats, str keys) BEFORE calling `dumps`, rather than relying on rfc8785 to reject. Pipeline: `obj → msgspec.to_builtins → whitelist check → rfc8785.dumps → bytes`. CI runs the RFC 8785 conformance vectors every commit (an upgrade that changes any byte fails CI). *Status: VERIFIED.*

### Ollama `/api/show` — VERIFIED live 2026-08-25 against local daemon at `127.0.0.1:11434`
- **Used for:** driver context resolution — `session_topology` asks the responder how many tokens the model's window holds so `render_transcript`'s `_compute_k` can size the transcript. Added by sprint 207.5 (this row) ahead of sprint 208 per TECHNIQUE #46: the bridge mapping lands before the code, not folded into the same sprint.
- **Endpoint:** `POST <OLLAMA_BASE_URL>/api/show` with body `{"name": "<tag>"}`. Same `OLLAMA_BASE_URL` env the responder's `/api/chat` reads (defaults to `http://localhost:11434`; the container test arena points it at `host.docker.internal`).
- **Response shape (top-level `model_info` dict):** exactly one `<family>.context_length` key names the driver's window size. Family names are model-family, not tag. Verified against three tags:
  - `POST /api/show {"name":"huihui_ai/qwen2.5-coder-abliterate:7b"}` → `model_info.qwen2.context_length = 32768`.
  - `POST /api/show {"name":"deepseek-v4-flash:cloud"}` → `model_info.deepseek4.context_length = 1048576`.
  - `POST /api/show {"name":"llama3.2:1b"}` → `model_info.llama.context_length = 131072` (per TECH-SPEC §3a note; not re-verified this run but published there).
- **Read rule:** iterate `model_info.keys()`, take the first key ending in `.context_length`, return its int value. Do not hardcode the family prefix — new models bring new prefixes. A tag with no matching key raises `ContextTokensUnknown` (typed), caller falls back to the `~/.substrate/config.toml` `[driver.<name>].context_tokens` value.
- **Rate class:** local daemon path; no provider rate limit. Cache per tag with a 60-second TTL — the value does not change during a session's lifetime; TTL lets a model reload after config change without a session restart.
- **httpx:** lazy import inside the call site (matches the existing responder pattern; keeps `openai-compat` optional-extra).
- **Failure modes:** connection refused (daemon down) → typed `DriverIntrospectionUnavailable` (fallback to config table); 404 (unknown tag) → typed `ContextTokensUnknown`; malformed body → typed `DriverIntrospectionUnavailable`. *Status: VERIFIED.*

### tokenizers — VERIFIED against installed **0.23.3** (2026-11-14, sprint K352)
- **Used for:** counting a prompt's tokens (`language/token_count.py`, session vocabulary § AG; moved out of `topologies/session/` in sprint 507 to the `substrate.language` leaf) with the Claude tokenizer file the package ships (`language/tokenizers/claude-tokenizer.json`, MIT, from Xenova/claude-tokenizer).
- **Verified surface:** `tokenizers.Tokenizer.from_file(path: str) -> Tokenizer`; `Tokenizer.encode(sequence, pair=None, is_pretokenized=False, add_special_tokens=True) -> Encoding`; `Encoding.ids -> list[int]`. "hello world" encodes to `[9381, 2253]`, as the tokenizer's card states; 1,350,000 characters encode in 0.38 s. No network: the file is read from the package. *Status: VERIFIED.*

### python-ulid, click, rich
- python-ulid: `run_id` generation. click: CLI parsing. rich: terminal output. Document surfaces before the CLI sprints.

---

## SWE-bench external substrates (boundary-as-producer mapping)

*Added 2026-08-12 by Sprint 162 per the 2026-08-12 halt at `BLACKBOARD ## Surfaced for review` (ratified) and roadmap v2 at `docs/review/ROADMAP-2026-08-12-swebench-rebuild-sprint-chain-v2.md`. Six external non-deterministic substrates sit under the SWE-bench assay. Each has a scheduled producer sprint (S5.1 through S5.6, plus S6 for the topology-level grade). This table is the contract: any new SWE-bench code that touches a boundary listed here goes through the corresponding producer once the producer lands; a boundary interaction from anywhere else halts with `bridge_mapping_required` at the runtime. Producer events land on the record; failures become typed events, not exception-handler strings.*

| # | Boundary | Non-determinism | Current defense | Producer (roadmap v2) | Reason string in `_HARNESS_REASONS` on failure |
|---|---|---|---|---|---|
| B1 | LLM via provider (Ollama Cloud) | model latency, model output | `OllamaResponder` + `ModelUsage` event | S5.1 VERIFIED (Sprint 189): every SWE-bench producer that calls a model uses `call_responder_metered` (`repair.py:74`, `localize.py:74`, `localize_elements.py:130`, `reproduction.py:110`) which returns `(text, ModelUsage)` and emits the `ModelUsage` event onto the cell's record. Every rate-limit failure surfaces as a typed exception (`ProviderRateLimited`) the runner catches and maps to `REASON_RATE_LIMITED` on the cell row. `swebench_repair_topology` declares `ModelUsage` in the localizer producer's schema list at `assemble.py:293`; the shared best-of-N drafter declares it via `agents/patterns/best_of_n/__init__.py`. Nothing more to do here. | `harness_error` (adapter exception surfaces as `HarnessError`) |
| B2 | Provider rate limits (Ollama tier, OpenAI RPM, ...) | 429/503 throttling, per-model concurrency caps | `RateLimitedResponder` shim at `agents/rate_limit.py` | S5.2 — `RateLimitProducer` emitting `RateLimitAttempted` / `Granted` / `Denied` / `Retried` | `rate_limited` |
| B3 | Docker daemon | container start, OOM eviction, kill, exec | `run_swebench_one` subprocess + `docker kill` | S5.3 — `ContainerProducer` emitting `ContainerRequested` / `Started` / `Exited` / `Killed` | `container_crashed`, `docker_error` |
| B4 | Docker image registry | image pull, image 404, digest resolution | `verify_constants` at boundary | S5.4 — `ImageProducer` emitting `ImageRequested` / `Pulled` / `Missing` | `harness_error` (image 404) |
| B5 | GitHub for repo clones | bandwidth throttling, parallel-clone contention | mother-clone cache at `research/swebench/suite.py:_mother_clone` | S5.5 — `RepoCloneProducer` wrapping the cache with typed events | `git_error` |
| B6 | swebench harness subprocess | pytest execution, report parsing, harness raise | `run_swebench_one` wrapping + wall-clock timeout | S5.6 — `HarnessProducer` emitting `HarnessCallFired` / `Completed` / `Timeout` / `Error` (embeds `ContainerProducer`) | `timed_out`, `harness_error`, `container_crashed` |

### Producer-authorship rules

- Every producer declares a `Budget` (from the S1 kernel change; shipped registration-only at Sprint 164, `Cap` struct amendment at Sprint 166). Two axes: `wall_seconds: Cap | None` (max wall-clock from `ProducerStarted` to any terminal, seconds) and `event_counts: dict[str, Cap] | None` (per-emit cap per event kind, keyed by the event's Struct class name). Each `Cap` carries `limit: int | float` and `reason: str`. Concrete patterns: `ContainerProducer` caps `event_counts={"ContainerRequested": Cap(limit=1, reason="one grade container per instance")}`; `HarnessProducer` caps `wall_seconds=Cap(limit=<per-repo-timeout>, reason="per-instance grade budget")` from `research/swebench/swebench_timeouts.json`; `RateLimitProducer` caps `event_counts={"RateLimitAttempted": Cap(limit=<max_retries>, reason="tier's max retry budget")}`. Runtime enforcement lands in the follow-on kernel sprint (roadmap v2 S1b); overrun emits `substrate.BudgetExceeded` and terminates the factory.
- Every producer's typed events carry payload shapes ratified in `signals/swebench-solver-vocabulary.md` § G (v0.3 additions, S0.75).
- Every producer's failure path raises exactly one typed exception carrying a class-level `reason` attribute from `_HARNESS_REASONS`. Callers catch by type; no string-matching on `repr(exc)`.
- Every producer is testable in isolation against a mocked substrate seam (mock-Docker, mock-Responder, mock-git); the tests survive replay via `assert_replayable` on the recorded events.

### Cross-cutting invariants

- No new SWE-bench code catches `BaseException` around a boundary call; every catch handles a typed exception a producer raises.
- No boundary event fires outside its producer once the producer ships. A boundary interaction from anywhere else halts with `bridge_mapping_required` at the runtime.
- The runner (post-S7) contains zero boundary-specific code; it wires the topology, calls `run_suite`, and reads the record.
- Every producer added here is Substrate-level (`src/substrate/models/`), not SWE-bench-specific. Future assays that touch Docker, provider rate limits, subprocess-based graders, or GitHub inherit these producers directly.

---

## Primitive-plus-consumer discipline (Sprint 183, external round-2 R7)

*Round-2 review R7 named a pattern: three sprints in a row (164 Budget, 170 RunUnpublishable, 172 Budget UserWarning) landed substrate primitives whose production paths had zero consumers at close time. Each sprint closed clean because the primitive's tests passed; each left the tree with a primitive that exists and does nothing. Under the pre-Sprint-183 dual-contract shape, "primitive lands; consumer follows in a separate sprint the next day" is permitted; the pattern accumulates dead surface area whose consumer sometimes never dispatches (Sprint 170 shipped and its runner-wire waited five sprints for Sprint 177).*

*Sprint 183 tightens the dual-contract at the sprint-card level: every sprint that lands a substrate primitive (a new public class, a new module under `src/substrate/`, a new API-surface field, a new event kind) must EITHER wire a live production consumer in the same sprint OR name the sprint that will, with a card number filed alongside the primitive's own card.*

**The rule.** A sprint whose `artifact contract → files created` adds a new public type / module / function / event kind must name in `notes` one of:

1. **In-sprint consumer.** The same sprint contains a modification to a non-test source file that consumes the primitive in a production path. The card asserts the consumer exists.
2. **Named next-sprint consumer.** The card names the sprint id + slug that will wire the consumer. That sprint card exists on disk (status: `pending` at minimum) before this primitive-adding sprint closes. The consumer sprint dispatches within one working session of the primitive sprint's close.

**What counts as a consumer.** A production code path (a file under `src/substrate/`, `scripts/`, or elsewhere on the runtime graph) that invokes the primitive under normal operation. Tests do not count. Documentation does not count. A `notes:` mention with no code binding does not count.

**Why the rule.** A primitive without a consumer is unrefuted design. The tree grows surface area whose only proof of correctness is unit tests against invented inputs. When the consumer finally dispatches (if it does), it may reveal the primitive's shape was subtly wrong for the real path; each intervening sprint that touches the primitive under the "tests pass, ship it" discipline accretes error the consumer sprint has to unwind. The primitive-plus-consumer rule catches the mismatch at the earliest possible sprint boundary.

**Grace clause.** A kernel primitive that requires runtime enforcement (Sprint 164's `Budget` needing Sprint 165 runtime enforcement) may split across two sprints when the split is honestly at the ≤2-file boundary AND the enforcement sprint is named on the primitive sprint's card. Sprint 172's UserWarning was the right shape for the interim — the interim carries a build-time observable that names the missing consumer. Any interim exceeding one working session escalates to a halt.

**What Sprint 183 does not change.** Every existing primitive sprint stays closed under its original discipline. The rule applies to sprints dispatching after Sprint 183's ratification.

---

## Vocabulary discipline overrides

- **Validator-extras posture:** **strict.** Payload fields not declared in the schema raise at emit time (emission becomes `substrate.ProducerEmittedInvalidEvent` with reason `non_canonical_value`/`schema_violation`). Rationale: matches the substrate's own product principle 4 — bus-boundary validation is *mandatory and non-configurable*; a documentation-only posture would contradict the product the project ships.
- **View-payload-universal convention:** the substrate has no `view` *category* in the UI sense — Views are runtime projections, not rendered scenes. The dual contract's "view-side counterpart" maps instead to **the run record on disk**: every behavior tag's effect must be reconstructable from the persisted log (replay Level 1/2). The dual-contract audit (BOOTSTRAP Step 9) pairs each behavior tag with a record-observable assertion (a sequenced event + a `view_at`/`decisions_between` reconstruction), not a screen element. Documented in the rationale doc.
- **Reserved namespace:** kernel/control-plane kinds use the `substrate.` prefix (F-OBS-5); Producer-declared kinds MUST NOT collide. The vocabulary JSON marks each tag's namespace.
- **Vocabulary location:** `process/signals/current.json` → `0.8.json` (the kernel's lifecycle kinds; earlier versions kept as the record). The session topology's own vocabulary is `process/signals/session-vocabulary.md`, v0.8 as of 2026-10-11. Rationale docs: `process/signals/0.2-rationale.md` (+ founding `process/signals/0.1-rationale.md`). Open/ratified proposals: `process/signals/proposals.json`.

---

## Build and verification commands

*The Architect runs these; the Agent does not silently retry failed builds (reports exit code + last 200 lines).*

- **THE DEFAULT GATE (Architect ruling 2026-07-22): `scripts/ci_local.sh`** — the exact CI stack (ruff check, format --check, strict mypy, pytest, lint-imports, conformance --no-perf) across py3.12/3.13/3.14 in isolated envs, locally. Hosted GitHub Actions is unavailable (minutes exhausted) and the verification bar must never depend on a hosted runner: "gates green" = this script exiting 0, watched to conclusion (the finding-33/36 bar, local form). `scripts/ci_local_ubuntu.sh` covers the linux axis via Docker. When Actions returns it becomes a backstop, not the bar.
- **Primary build / test:** `uv run pytest` — expected exit 0
- **Release gate:** `uv run substrate conformance` (the 17 checks) — expected exit 0
- **Type gate (public API):** `uv run mypy --strict` — expected exit 0
- **Lint/format:** `uv run ruff check` / `uv run ruff format --check` — expected exit 0
- **Perf floor (N-PERF-1, as amended by A2.1):** the reference-shape append-rate probe — **≥40K appends/sec** (recalibrated from 100K, which was derived from a prototype that didn't measure the required canonical encoding; measured ~56K, floor at a ~28% margin); ≤20% regression vs previous release tag (conformance check 15)
- **Canonical-encoding stability:** RFC 8785 conformance vectors — byte-identical, every commit

---

## Observation contract environment

*Substrate has no UI/simulator. The "observation" surface is the run record on disk + the CLI reading it. Behavior-touching sprints (writer cycle, replay, record, attach, CLI) declare an observation contract whose driving step runs a topology (or a recorded fixture) and whose assertions are: expected sequenced events in the JSONL trace, expected `assert_event`/`assert_sequence` results, expected exit code, expected `replay --level N` outcome, expected `inspect`/`tail` output substrings. Tools: `pytest`, the CLI subcommands, `assert_event`/`assert_no_event`/`assert_sequence` (tech §15), and a confirmed-good run record as a regression fixture (F-API-4 / technique 38).*

---

## Hand-author authorization log

*Per AGENTS.md hard rule 10. Explicit hand-authorizations logged here.*

- None to date.
- **2026-11-28** — The Supervisor hand-authored the fix for the pre-existing interrupt-test non-determinism rather than dispatching a worker. What: `projections/inspect.py` gains `frame_sort_key` (sort by the kind plus the D-8-normalized payload), and `tests/_characterization_361.py` sorts both sides of an order-invariant pin by it; no `api` surface change. Why direct: one concept but three files, above the 2-file limit, root-caused from the code, and faster and safer graded by the Supervisor than round-tripped through a worker on foundational comparator code. Bypassed: the ≤2-file sprint limit and the card-and-worker dispatch flow. Accepted drift: none — behaviour-preserving, no record moved, `api` unchanged. The dual contract was re-run on the result: interrupt test 0 failures in 1500 runs (was 1 in 1200), comparator + characterization + golden-master 125 passed, full non-realmodel suite 1938 passed / 0 failed, mypy clean.
- **2026-12-04** — Sprint 513 (stage 12, wave C-2; supersedes 512) exceeds the ≤2-file limit under hard rule 6, the same exception as cards 495 and 500. What: the 23 session and 4 tool_loop event-kind string constants are deleted and every consumer compares `Struct.__name__`, in substrate and in substrate-ui's `substrate_boundary.py`. Why: the constants cannot be half-removed; once one is deleted, every remaining importer breaks at load. Most touched: `session/vocabulary.py`, `session/transcript.py`, `session/views.py`. Accepted drift: none; every record is byte-identical.
- **2026-12-04** — Sprint 516 (stage 12, Contents of `topologies/`, 3 of 5) exceeds the ≤2-file limit under hard rule 6, the same exception as cards 495, 500, 512 and 513. What: the `topologies/runs/` package (`build.py`, `hold.py`, `review.py`, `review_styles/`) moves into `topologies/session/runs/`, its importers (`app.py`, `session/config.py`, `session/__init__.py`, seven tests) are repointed, and the intra-topologies layers contract drops the `runs` layer and its two TYPE_CHECKING `ignore_imports`. Why: `runs` sits below `session` in the contract, so the move and the contract change cannot land apart without `lint-imports` failing between files. Most touched: `session/runs/hold.py`, `session/runs/review.py`, `pyproject.toml`. Accepted drift: none; every record is byte-identical.
- **2026-12-04** — Sprint 519 (stage 12, package-root cleanup, part 1) exceeds the ≤2-file limit under hard rule 6, the same exception as cards 495, 500, 512, 513 and 516. What: `bundles.py`, `naming.py` and `templates/` move into `topologies/session/` together with the `pyproject.toml` main layers-contract edit (`substrate.bundles` and `substrate.naming` leave the cli forbidden list and the layers list). Why: the contract and the file paths cannot be half-migrated. Bypassed: the ≤2-file sprint limit. Accepted drift: none — pure move plus import repoints; no record moved.
- **2026-12-04** — Sprint 520 (stage 12, `cli.py` becomes a package) exceeds the ≤2-file limit under hard rule 6, the same exception as cards 495, 500, 512, 513, 516 and 519. What: `src/substrate/cli/` (1,923 lines) splits into `src/substrate/cli/` with one module per command group, plus `_common.py` and a `builder.py` for the one command the card's list omits; 13 test files repoint their `substrate.cli` imports and monkeypatch targets to the submodule that now holds each name. Why: one concept (repackage), one atomic card; a partial split leaves the entry point unresolvable. Bypassed: the ≤2-file sprint limit. Accepted drift: none — command text, options and exit codes carried over unchanged; no record moved.
- **2026-12-04** — Sprint 521 (stage 12, tests mirror the package) exceeds the ≤2-file limit under hard rule 6, the same exception as cards 495, 500, 512, 513, 516, 519 and 520. What: 301 `tests/test_*.py` files `git mv` from the flat `tests/` into `tests/{kernel,session,tool_loop,topologies,adapters,conformance,language,assay,cli,record,projections,api}/` (plus `topologies/best_of_n/` and `topologies/swebench_solver/` for the two families of more than three tests); 38 files repoint `Path(__file__)`-relative locators one level deeper, 3 repoint `from tests.test_X import` to the new package path, and `test_interpreter_home_177.py` registers the `SUBSTRATE_PYTHONHOME` variable it sets with monkeypatch so the directory order no longer leaks it into the coding-gate tests. Why: one concept (mirror the package), one atomic commit; a partial move leaves tests in two layouts. Bypassed: the ≤2-file sprint limit. Accepted drift: none — 2450 tests collected before and after, no test body edited.
- **2026-12-04** — Sprint 522 (stage 12, package-root rename `adapters/` to `models/`) exceeds the ≤2-file limit under hard rule 6, the same exception as cards 495, 500, 512, 513, 516, 519, 520, 521. What: one atomic package rename cascades through the substrate importers, the pyproject.toml layers contract, the boundary pin tuples and the substrate-ui boundary imports; it cannot be split without a broken import in between. Accepted drift: none — behaviour-preserving, no record moved.
- **2026-12-04** — Sprint 523 (stage 13, strip history-only comments and single-file aliases) exceeds the ≤2-file limit under hard rule 6, the same exception as cards 495, 500, 512, 513, 516, 519, 520, 521, 522. What: one mechanical sweep removes the sprint/ticket prefix from comments across 25 source files, drops six single-file `_NAME = NAME` aliases and two `import os as _os` doubles, and narrows two source-scan tests to an AST check. Why: one concept; a partial sweep leaves two comment styles. Accepted drift: none — no record moved.
- **2026-12-05** — Sprint 527 (Layout B step 1, tools carve-out) exceeds the ≤2-file limit under hard rule 6, the same exception as cards 495, 500, 512, 513, 516, 519, 520, 521, 522 and 523. What: `tool_loop/tools.py` and `tool_loop/background.py` move to `substrate/tools/`, the importers in substrate and substrate-ui repoint, and the main layers contract gains `substrate.tools`. Why: one coherent carve-out; 107+ importer repoints across both repos, atomic because a partial state would create upward layer edges and churn the contract. Accepted drift: none — no record moved.
- **2026-12-05** — Sprint 528 (Layout B step 2, delegate to the session service) exceeds the ≤2-file limit under hard rule 6, the same exception as cards 495, 500, 512, 513, 516, 519, 520, 521, 522, 523 and 527. What: `topologies/session/delegate.py` moves to the new top-level `substrate/session/`, 11 substrate importers and the substrate-ui boundary import repoint, and the main layers contract gains `substrate.session`. Why: one atomic service-package creation plus first file placement; a partial state (file moved without the contract) would allow an upward edge from topologies to session. Accepted drift: none — no record moved.
- **2026-12-05** — Sprint 529 (Layout B step 3 wave 1, three leaf service files) exceeds the ≤2-file limit under hard rule 6, the same exception as cards 495, 500, 512, 513, 516, 519, 520, 521, 522, 523, 527 and 528. What: `application_registry.py`, `pair_coding_composite.py` and `templates/` move from `topologies/session/` to `substrate/session/` and their importers in both repos repoint. `workspace.py` stays: `registry.py`, `runs/build.py` and `runs/review.py` import it, so moving it first would add three upward edges; it moves with them. Why: three Mikado leaves in one atomic batch; each has zero intra-service edges, and the batch shares its Worker context across the moves. Accepted drift: none — no record moved.

---

## Tone canon (CLI / error strings)

The substrate's user-facing strings (CLI output, error messages, `tail`/`inspect` lines) follow the design spec's structured-output discipline:

- **Structured output everywhere; never natural language from the runtime.** `explain_producer` returns a typed `Explanation`, not prose. Errors carry typed fields (`error_kind`, `at_path`, `sequence`).
- **Sequence numbers everywhere identification happens.** "At seq 1247" — never "around the third trigger."
- **Vocabulary discipline (product principle 6 / design §2):** the eight words (Producer, Bus, View, Predicate, Trigger, Route, TerminationPolicy, Topology) and no anthropomorphic synonyms ("agent", "actor", "speaker") and no marketing REFRAMES OF SUBSTRATE'S OWN CONCEPTS (a topology as a "workflow", a firing as a "step", a run as a "task"). This applies to docs, CLI output, log fields, AND code identifiers. (Narrowed 2026-08-07, review S-5, per the C-6 ruling in `## Decisions`: the ENGLISH word "task" for the problem an agent solves is the input domain, not a reframe — it is FINE; only reframing substrate's own primitives is banned.)
- **No emoji** (kit tone canon + design spec). Registration errors follow the design §6.1 shape: where → one-line summary → what's wrong → upstream constraint → inline fix.
- Tonal constraints bind Layer 7 (Evidence) for any payload field carrying user-visible strings.

---

## Custom techniques (project-specific orchestration, layered on top of the kit)

*The Architect mandated maximal use of parallel agent teams and worktree isolation. The kit defers these to TECHNIQUES Section 3 ("compose with any orchestrator"); they are NOT in the kit canon, so they live here as project techniques. They sit ON TOP of the kit discipline and never bypass it: the dual contract, the Rubber Duck Pass, the vocabulary lock, and hard rule 10 (no silent hand-author) still gate every close.*

- **CT-1 — Parallel subagent teams (fan-out → synthesize → adversarially verify).** Decomposable work (research strands; per-subsystem vocabulary drafting; per-dimension review) is fanned out to concurrent subagents, synthesized by the Supervisor hat, then adversarially verified by independent agents before anything lands. Pattern: Workflow `pipeline`/`parallel`. Apply when the work-list is independent and the conclusion (not the file dumps) is what matters.
- **CT-2 — Originals over summaries for every spawned agent (hard rule 11, enforced).** Every subagent prompt transmits *file paths to read* (the kit foundations/grammar/TECHNIQUES, the canonical specs, the locked vocabulary) — never my summary of them. An agent that hasn't read the originals for its slice halts. This is the load-bearing transmission discipline; summary-induced drift is the documented failure mode.
- **CT-3 — Per-sprint git worktree isolation for parallel implementation.** When two or more implementation sprints touch file-disjoint slices and could run concurrently, each runs in its own git worktree (`Agent` `isolation: "worktree"`) so parallel file mutation can't conflict; results merge back via the Architect's integration-manager review (technique 21). Worktrees are EXPENSIVE and only used when agents genuinely mutate files in parallel — NOT for read-only research or for sprints that return structured proposals to the Supervisor (Sprint 0 is the latter: no worktrees needed). Requires git (initialized).
- **CT-4 — Best-of-N for high-stakes architecture sprints.** For architecture-band sprints establishing load-bearing contracts (encoding, writer cycle, record format), generate N independent candidate implementations from different angles, score against the dual contract + conformance checks, synthesize from the winner grafting the best of runners-up. Deferred-in-kit (Section 3); used here because the substrate's contracts are conjunctive and a wrong contract is expensive. Never lands a candidate that fails its dual contract.
- **CT-5 — Conformance-check-as-acceptance-spine.** The 17 conformance checks (product §7) and R-1..R-3 (§8) are the project's integration proofs. Every implementation wave ends with an N.INT sprint asserting the relevant checks pass end-to-end (technique 16). Each conformance check maps to the sprints that satisfy it (tech §21 table is the seed).

---

## Sprint cadence policy

- **Phase 0 (Vocabulary Session):** plan-mode (Architect drives; ratifies the locked vocabulary + rationale).
- **Phase 1+ (implementation):** **auto-within-phase (Architect directive 2026-06-13: "keep going autonomously, parallelize as much as possible, never make stuff up, stop and research if any issues, refer to the original docs").** The Agent dispatches Wave/sprint chains without per-card go-ahead, surfacing to BLACKBOARD only on a genuine halt (spec ambiguity, unverifiable API, dual-contract fail, vocabulary-change-required). Discipline unchanged: author against the locked vocabulary + canonical specs; verify external API surfaces from their real docs before use (bridge-mapping-required halt if undocumented); dual contract + Rubber Duck Pass at every close; never invent vocabulary or APIs.

---

## Project-specific halt conditions

*In addition to AGENTS.md base halts.*

- `spec_ambiguity` — a sprint needs a semantic the canonical specs underspecify (vs. a vocabulary gap). Surface with the exact spec section + the ambiguity. Resume: Architect rules, or cuts a spec revision (specs are revised additively — new draft, prior preserved).
- `conformance_unmapped` — a sprint's artifact is needed by a conformance check but no sprint chain yet covers that check end-to-end. Surface for wave re-planning.

## Documents

The project keeps four kinds of document, each with its own rule for how it changes.

- **Records** — `process/BLACKBOARD.md`, `process/RESEARCH.md`, `process/KIT_DIARY.md`. Append-only, newest entry last; a correction is a new entry naming the one it corrects. The BLACKBOARD is one stream, reordered from the sdd-kit-2 sectioned shape on 2026-11-20 (the sectioned original is `process/archive/BLACKBOARD-to-2026-11-20.md`); every new entry opens `- **{YYYY-MM-DD} {kind}** —`, the kinds being surfaced, user, agent-resolved, built, deferred, open question, drift.
- **Reference files** — `README.md`, `CLAUDE.md`, this file, and the runbook at the repository top. One copy, edited in place, dated on its first line. A large change to a record or reference file puts the prior version in `process/archive/` under a dated name. The runbook is the exception: each round is a new file, `RUNBOOK-YYYY-MM-DD-project-rN.md`, and the old round moves to its planning folder's `superseded/`.
- **Working documents** — everything under `process/planning/<piece>/`: research, design, plan, roadmap, status, postmortem. One round per file, never edited; a new round's first lines name the file it supersedes, and the old round moves to the piece's `superseded/`.
- **Task cards** — `process/sprints/sprint-NNN-*.md`. The `status` field changes as the work moves; the rest of a closed card does not.

Names carry type and date (`TYPE-YYYY-MM-DD-subject.md`, a later round adding `-rN`) and do not change on a move. A session reads the current set named in the runbook's Session-startup section; history under `superseded/`, `process/archive/` and `scripts/_deprecated/` is opened only when a current document points to it.

---

*process/WORKING_AGREEMENT.md for Substrate. Project class backend/library + CLI. Strict validator-extras. Orchestration (teams + worktrees + best-of-N) layered on top of the kit as project techniques CT-1..CT-5, never bypassing the dual contract or vocabulary lock. Canonical specs: kernel v17, product DRAFT 8, technical DRAFT 6, design DRAFT 2.*
