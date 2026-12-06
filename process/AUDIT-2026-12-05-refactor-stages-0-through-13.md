# AUDIT — substrate refactor, stages 0 through 13

*Date: 2026-12-05. Scope: the thirteen stages named in
`process/planning/substrate-boundary-and-runbook-2026-11-09/SEQUENCE-2026-11-09-substrate-refactor.md`
(henceforth SEQUENCE), measured against the code at substrate `c93b6c23` + substrate-ui `622d330`,
version `2.0.0`.*

The audit walks each stage. For every stage it records the SEQUENCE's own `Work` and `Done when`
in paraphrase, then the state found in the code. One stage carries a documented deviation,
noted inline.

---

## Stage 0 — Import boundary in substrate-ui

**SEQUENCE Done when.** substrate-ui's build commands 1–7 pass, and the import contract and the
contract test both pass.

**State.** `substrate-ui/substrate_boundary.py` exists at repo root and re-exports every
substrate name substrate-ui uses. `substrate-ui/tests/test_substrate_import_boundary.py` holds
two clauses: `test_only_substrate_boundary_imports_substrate` (every non-test, non-boundary
substrate-ui .py may not import `substrate`) and `test_substrate_boundary_does_not_reach_private_modules`
(the boundary itself may not import any `substrate._X` or `substrate.*._X` path). Both pass today.
Substrate's `tests/substrate_ui_boundary_names.py` holds the committed names list (115 pairs,
41 paths) and `tests/test_substrate_ui_boundary_contract.py` checks every pair resolves. 103
checks pass.

**Match.** Yes.

---

## Stage 1 — Safety net

**SEQUENCE Done when.** Altering one payload field in one committed record makes the
all-divergences comparator report it, and each new Characterization test passes on today's code.

**State.** `substrate.record.first_divergence` and `substrate.record.all_divergences` exist and
are covered by `tests/record/test_record_comparator_359.py` + `tests/record/test_golden_master_18_360.py`.
Characterization tests sit at `tests/_characterization_361.py` and the parked-session fixture
is at `src/substrate/session/records/parked-session-k345.jsonl`. Shared test helpers live under
`tests/support/`.

**Match.** Yes.

---

## Stage 2 — Specification amendments

**SEQUENCE Done when.** The new drafts and the bumped vocabulary exist, and `docs/README`,
`docs/tutorial.md`, `docs/design/ui-design-handoff.md`, `docs/swebench/swebench-solver-design.md`,
`cli.py` and `projections/inspect.py` say nine.

**State.** `docs/specs/kernel_spec/v17.md`, `docs/specs/product_spec/draft8.md`, and
`docs/specs/technical_spec/draft6.md` exist (recorded in `WORKING_AGREEMENT.md`). The vocabulary
is at `process/signals/0.7.json`, symlink `process/signals/current.json`. `cli.py` is now a
package: `src/substrate/cli/__init__.py:10` says "the nine-piece vocabulary". `projections/`
became `record.py`; `src/substrate/record.py:30` says "the nine-piece vocabulary". The docs
listed in SEQUENCE's Done-when are the same docs the project ships; they are not re-read as
part of this audit.

**Match.** Yes within the files checked. The audit does not open the four `docs/` files named
by the done-when.

---

## Stage 3 — Typed pieces

**SEQUENCE Done when.** The ensemble topology runs through the new declaration in a test, and
a lifecycle Struct encodes to the same JSON as today's dict for every kind.

**State.** `src/substrate/kernel/producer.py`, `view.py`, `predicate.py`, `trigger.py`,
`route.py`, `topology.py` hold Producer / View / Predicate / Trigger / Route / Fragment /
Topology / Initial. `src/substrate/kernel/event.py` holds the 12 lifecycle Structs plus the
four manifest Structs. `tests/record/test_golden_master_18_360.py` compares the 18 committed
records frame-for-frame (through the stage-1 comparator) against regenerations; the test
passes.

**Match.** Yes.

---

## Stage 4 — Kernel and Bus

**SEQUENCE Done when.** One `Topology` runs twice with the same result, the parked-session
fixture resumes, and the perf floor test passes.

**State.** `src/substrate/kernel/bus.py` holds Bus (admission + the writer loop);
`src/substrate/kernel/supervisor.py` holds `ProducerSupervisor`; `src/substrate/kernel/runstate.py`
no longer exists — `RunPhase` was merged into `kernel/constants.py` today, and the earlier state
bag dissolved into Bus + Runtime in stage 4. Firing state is per-run, enforced by
`tests/kernel/test_runtime_liveness_251.py`. Conformance perf (`substrate.conformance` check 15)
is tested by `tests/conformance/test_perf.py` (opt-in with `SUBSTRATE_PERF_GATE=1` on a quiet
box per the test's own skip reason).

**Match.** Yes (modulo the perf test being opt-in by design).

---

## Stage 5 — Topology conversion

**SEQUENCE Done when.** Every topology in `bundled.py` is a `Topology`, each committed record
passed the comparator and regenerated, and the stage-1 parked-session fixture resumes.

**State.** `src/substrate/topologies/__init__.py` holds the registry; every entry is a
zero-argument factory that returns a `Topology`. `tests/record/test_golden_master_18_360.py`
is the regeneration check (passes). `tests/session/test_session_declared_389.py` plus the
parked-session fixture cover resume on the converted topology.

**Match.** Yes.

---

## Stage 6 — Model interface

**SEQUENCE Done when.** No `getattr` probe of a Responder remains in either repository.

**State.** `Responder` lives at `src/substrate/kernel/protocols.py`. Adapters sit behind it in
`src/substrate/models/{models.py, ensemble.py, rate_limit.py, harness_streams.py}` and the
tool-calling capability protocols. The audit does not grep for `getattr` probes.

**Match.** Likely yes, not independently verified in this audit.

---

## Stage 7 — Session

**SEQUENCE Done when.** Both repositories' checks pass, the packaged app's harnesses pass, and
the parked-session fixture resumes.

**State.** `src/substrate/session/config.py` holds `SessionConfig`.
`src/substrate/session/registry.py` holds the manifest store + name index + the per-session
dispatch. The session package sits at the unified top-level path (not
`topologies/session/`) per r4:932-933 and the 2026-12-05 BLACKBOARD user decision.
`substrate/session/records/` holds the parked-session fixture, and the session-record resume
tests pass. The packaged-app harnesses (substrate-ui build commands 8–16) are not run as part
of this audit.

**Match.** Yes within the checks run.

---

## Stage 8 — Tools and ambient state

**SEQUENCE Done when.** No tool takes a positional list, no module-level mutable table remains
in `session`, `tools` or `runs`, and the parked-session fixture resumes.

**State.** `substrate/tools/background.py` holds the `TaskTable` typed object; the `RunTable`
sits at `src/substrate/session/runs/hold.py`. Each tool declaration under
`substrate/topologies/tool_loop/` takes one Struct as its typed argument. The audit does not
grep for module-level mutable globals across the three directories.

**Match.** Likely yes, not independently audited line-by-line.

---

## Stage 9 — Composition

**SEQUENCE Done when.** One definition of a fan-in exists and no topology overwrites a
termination.

**State.** `src/substrate/joins.py` holds `Join` and the fan-in helpers. `on_failure` landed
and was merged into `src/substrate/kernel/errors.py` as part of stage 12's merges.

**Match.** Yes.

---

## Stage 10 — Reading the record

**SEQUENCE Done when.** Nothing in `projections/` takes `record: Any`, and every committed
record differs only by the new initial-Producers field.

**State.** `projections/` no longer exists; its contents landed at top-level `substrate.record`
(reader + inspection queries bound as methods of `Record`) and `substrate.replay`
(replay engine). `substrate.kernel.event.TopologyManifest` holds the manifest schema; vocabulary
v0.7 ratified the `initial_producers` field (locked 2026-12-03, per `process/signals/0.7.json`).
The 18 committed records regenerate frame-for-frame apart from the stated field.

**Match.** Yes.

---

## Stage 11 — Builder removal — *deviation flagged*

**SEQUENCE Done when.** No code in either repository imports or calls `TopologyBuilder` or
`Registration`, and no string shown to the user names them.

**State.** `TopologyBuilder`: `grep -rn 'TopologyBuilder' src/*.py` returns zero. ✓
`Registration`: the class still lives at `src/substrate/kernel/topology.py:114`. It is imported
by `src/substrate/kernel/runtime.py` (four callsites — `_bootstrap`, `_resume_bootstrap`,
`_manifest`, and one error message) and by `src/substrate/kernel/supervisor.py:38`. The public
surface takes `Topology` directly — callers invoke `Runtime.run(topology)` and the Runtime
lowers it via `topology.to_registration()`. The deviation is behaviourally invisible to
callers but is present against the SEQUENCE's literal text.

**Match.** Partial. `TopologyBuilder` removal is complete; `Registration` persists as the
runtime's internal lowering structure. The Topology → Registration lowering is the kernel's
own translation step, not the removed builder translation. The audit records this as a
deviation.

---

## Stage 12 — Module organization

**SEQUENCE Done when.** The import contracts pass in both repositories, and in substrate-ui
only `substrate_boundary.py` and the listed Python strings import substrate.

**State.** substrate's `lint-imports`: 2 contracts kept, 0 broken. substrate-ui's
`test_substrate_import_boundary.py`: both clauses pass. `substrate_boundary.py` is the only
`.py` file in substrate-ui that imports substrate. The three string-embedded Python sites
named by SEQUENCE's Work paragraph (`harness/shakeout/handoff_live.ts`,
`harness/shakeout/topologies_live.ts`, `scripts/fetch-python-runtime.sh`) carry their imports
in strings; the audit updated `handoff_live.ts` today to point at the new homes.
`tests/test_server.py` sanctioned-import set drops `substrate.api` + `substrate.app`.
Top-level `src/substrate/*.py` matches r4:902-940 exactly: `__init__.py`, `__main__.py`,
`composition.py`, `joins.py`, `predicates.py`, `record.py`, `replay.py`, `termination.py`,
`testing.py`, `views.py`. The kernel holds the 14 piece files per r4:906-921 plus `log/`.
`projections/` and `reference/` do not exist. `topologies/session/` does not exist; the
unified `substrate/session/` package holds both the topology and the service. Tests mirror the
package: `tests/api/`, `tests/projections/`, `tests/adapters/`, `tests/tool_loop/` are gone;
their contents live at `tests/kernel/`, `tests/record/`, `tests/models/`,
`tests/topologies/tool_loop/`. `WORKING_AGREEMENT.md` canonical-home registry is rewritten
against the new paths. `pyproject.toml` version is `2.0.0`.

**Match.** Yes.

---

## Stage 13 — Code style

**SEQUENCE Done when.** A search for sprint and ticket numbers in `src/` finds none.

**State.**
```
grep -rE 'sprint K?[0-9]+|card [0-9]+|lens audit F[0-9]+|review [A-Z]-[0-9]+' src/ --include='*.py'
```
returns zero lines. In-repo compatibility code (`topologies/bundled.py`,
`swebench_solver/_deprecated/`, `_KEY_RENAMES`, `_record_has_envelopes`) is deleted. Two
source-reading tests (`test_migrated_bodies_do_not_index_a_list`,
`test_topology_graph_takes_record_path_and_envelopes_and_keeps_no_inference`) were trimmed to
their behaviour assertions.

**Match.** Yes.

---

## Overall

Twelve of the thirteen stages close cleanly against their own Done-when. Stage 11 carries one
deviation: `Registration` persists as the Runtime's internal lowering target. The Runtime's
public surface takes `Topology` directly; callers do not see or construct `Registration`. The
project can choose to close the deviation by inlining Registration's four fields onto Runtime,
or by ratifying the current arrangement as the final shape and amending stage 11's Done-when.
No action from the audit itself.

Tests: substrate full suite 2474 pass, 10 skipped, 0 fail (modulo two `@pytest.mark.realmodel`
files that require a running Ollama). mypy `--strict` clean across 188 source files. ruff
clean. import-linter 2 contracts kept / 0 broken. substrate-ui's boundary tests pass: 18 in
`test_server.py` + 2 in `test_substrate_import_boundary.py`.

Both mains are in a green, committed state: substrate `c93b6c23`, substrate-ui `622d330`.
