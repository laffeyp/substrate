# Sprint 510 — extend the layers contract inward with pinned exceptions (stage 12, Card D tail; supersedes 509)

```yaml
---
id: 510
status: pending
phase: substrate-refactor-record (sequence stage 12 — module organization, Card D tail)
pass_kind: architecture
depends_on: [508]
supersedes: sprint-509-extend-layers-contract-inward.md (closed-partial, the card's "no new ignore_imports" rule stopped the worker once two unmentioned edges surfaced)
plan: SEQUENCE :247; design r4:579 ("extend the contract inward"); BLACKBOARD 2026-12-04 (the two surfaced exceptions)
cross_repo: substrate only
---
```

## Context the builder reads first

You are a fresh builder working for a supervisor. Read, in this order, before any edit:

1. `../sdd-kit-3/AGENTS.md` IN FULL.
2. This sprint card IN FULL.
3. The project's working agreement: `process/WORKING_AGREEMENT.md`.

That is the whole context you are given. Do not read other planning documents; this card names every file and line the change touches.

## What this card knows that its predecessor didn't

Sprint 509 (closed-partial) tried to add the same contract with only one `ignore_imports` entry and the worker correctly stopped: `lint-imports` printed `Contracts: 2 kept, 1 broken.` with three real edges beyond the documented `SessionStatus` function-local. This card encodes what the worker's lint pass taught:

1. **`import-linter` 2.11 counts `TYPE_CHECKING` imports by default.** The project has two of them that are legitimate design (type-only annotations on `SessionConfig.run` and `session_topology(runs=…)`): `session/config.py:~31` and `session/__init__.py:~92`, both `from ..runs.hold import RunTable`. They do not create a runtime cycle but `grimp` sees them.
2. **`bundled.py` is the project's topology registry.** It sits at `src/substrate/topologies/bundled.py` and imports every topology family at module level — including `applications/*.best_of_n_verified`, `applications/*.fanout_review`, `applications/*.research_sweep`, `session.ci`, `tool_loop`, and more. `tool_loop/substrate_tools.py:807` does `from .. import bundled` function-local inside `_make_list_topologies_impl` to enumerate names. `grimp` follows chains, so `tool_loop → bundled → applications` and `tool_loop → bundled → session.ci` register as upward edges.

Both groups are known, documented, architecturally acceptable, and pinned in the contract's `ignore_imports` list below so a future module-level introduction of the same edge still fails.

## Scope

Add ONE new `[[tool.importlinter.contracts]]` entry to `pyproject.toml` after the existing two, exactly as below. The DAG is `applications > runs > session > tool_loop`; `bundled.py` and the other loose files stay unlisted and the contract is `exhaustive = false`.

```toml
[[tool.importlinter.contracts]]
name = "topologies: runs > session > tool_loop (applications on top)"
type = "layers"
containers = ["substrate.topologies"]
layers = [
  "applications",
  "runs",
  "session",
  "tool_loop",
]
exhaustive = false
# Four documented exceptions. Each pins ONE specific import that the project accepts, so a
# DIFFERENT module-level import of the same disallowed direction would still fail the contract.
ignore_imports = [
  # 1. tool_loop.substrate_tools reaches session.registry.SessionStatus function-local to
  #    classify sessions by lifecycle in list_sessions (BLACKBOARD 2026-12-03 "SessionStatus
  #    handled"). Lifting the import creates a module-load cycle.
  "substrate.topologies.tool_loop.substrate_tools -> substrate.topologies.session.registry",
  # 2. tool_loop.substrate_tools reaches the bundled topology registry function-local inside
  #    _make_list_topologies_impl to enumerate names (`from .. import bundled` at line 807).
  #    bundled.py is the project's shared registry; it imports every topology family at
  #    module level by design. The lookup is function-local so bundled does not load at
  #    tool_loop's import time.
  "substrate.topologies.tool_loop.substrate_tools -> substrate.topologies.bundled",
  # 3. session.config has a TYPE_CHECKING `from ..runs.hold import RunTable` to type
  #    SessionConfig.run (`runs: RunTable | None`). The import is type-only and not evaluated
  #    at runtime; import-linter 2.11 still counts it.
  "substrate.topologies.session.config -> substrate.topologies.runs.hold",
  # 4. session.__init__ has the same TYPE_CHECKING `from ..runs.hold import RunTable` to
  #    type `session_topology(runs: RunTable | None = None)`. Same reason as #3.
  "substrate.topologies.session -> substrate.topologies.runs.hold",
]
```

**Exact toml form may vary** (import-linter accepts both inline arrays and multi-line); match the style the file already uses by reading the existing two contracts and matching their indentation and quoting. Do NOT touch the existing two contracts.

## The invariant (read before the first edit)

Run `.venv/bin/lint-imports` AFTER the edit. Expected output: `Contracts: 3 kept, 0 broken.`. If lint-imports reports any broken contract, the four `ignore_imports` entries above do not match the set of real edges — either a fifth edge exists (grep did not find it), or one of the four is spelled wrong. STOP and name the exact broken edge from `lint-imports`'s output; do NOT add more entries to `ignore_imports` to silence the output.

If `lint-imports` reports `3 kept, 0 broken.`, the contract locks in the cycle-break work. Any future PR that writes a module-level `from ..session.X import Y` in `src/substrate/topologies/tool_loop/*.py`, or a module-level `from ..runs.X import Y` in `src/substrate/topologies/session/*.py` outside of `TYPE_CHECKING`, will fail the lint gate.

## Prerequisites

- 508 closed (BLACKBOARD 2026-12-04, substrate commit `e401d9c1`): `run_notice` is in `session/__init__.py`; the function-local `_hold` import is gone; the session↔runs runtime cycle is closed.

## Context files

Read each IN FULL (no `offset`/`limit` — kit rule):

- `../sdd-kit-3/AGENTS.md`.
- This card.
- `process/WORKING_AGREEMENT.md`.
- `pyproject.toml` — the `[tool.importlinter]` section and the two existing contracts; your addition goes after them; preserve their style exactly.
- `src/substrate/topologies/bundled.py` — read in full so you see what the function-local `tool_loop → bundled` reaches.
- `src/substrate/topologies/tool_loop/substrate_tools.py` lines around `800`–`850` — see both function-locals (`_make_list_topologies_impl` at ~`:807` and `_make_list_sessions_impl` at ~`:839`).
- `src/substrate/topologies/session/config.py` and `src/substrate/topologies/session/__init__.py` — confirm the two `TYPE_CHECKING` imports at the stated lines.
- The DAG greps from sprint 509's Scope — re-run each yourself.

## Signal contract

### Emits

No new tag. No source `.py` file changes. No record touched.

### Invariants

- `pyproject.toml` has three `[[tool.importlinter.contracts]]` entries, in the order: the two existing + the new one.
- The new contract is named exactly `"topologies: runs > session > tool_loop (applications on top)"`.
- The new contract's `ignore_imports` list has exactly 4 entries, each on its own line, each a documented edge from this card.
- `.venv/bin/lint-imports` prints `Contracts: 3 kept, 0 broken.`
- No source code outside `pyproject.toml` changes.
- Every record on disk byte-identical.

## Artifact contract

### Files modified

- `pyproject.toml` only.

### Content assertions

- `grep -c '^name = "topologies:' pyproject.toml` returns `1`.
- `grep -c '^\[\[tool\.importlinter\.contracts\]\]' pyproject.toml` returns `3`.
- `grep -cE 'substrate\.topologies\.(tool_loop\.substrate_tools|session(\.config)?) -> substrate\.topologies\.(session\.registry|bundled|runs\.hold)' pyproject.toml` returns `4` (the four documented exceptions).

### Command exit codes

Run on this machine from the substrate worktree root. Each must exit 0 before close.

- `.venv/bin/lint-imports` — must print `Contracts: 3 kept, 0 broken.` exactly.
- `.venv/bin/python -m pytest tests/test_golden_master_18_360.py -q` — golden master byte-identical, no record regenerated.
- `.venv/bin/python -m pytest -m "not realmodel" -q` — the full non-realmodel suite, 0 failures.
- `.venv/bin/substrate conformance --no-perf` — 15 passed, 0 failed, 1 deferred, 1 skipped.
- `.venv/bin/python -m mypy` — 0 errors.
- `.venv/bin/ruff check .` and `.venv/bin/ruff format --check .` — clean.

## Observation contract

The golden master is byte-identical (no source change). The only behavioural change is at the lint gate: a future PR that writes a module-level `from ..session.X import Y` inside `src/substrate/topologies/tool_loop/*.py`, or that moves one of the four documented exceptions to a module-level statement, will fail `lint-imports` with the exact edge named.

## Done criteria

`pyproject.toml` carries a third `[tool.importlinter]` layers contract that encodes the intra-`topologies/` DAG `applications > runs > session > tool_loop` with the four documented exceptions pinned in `ignore_imports`. `.venv/bin/lint-imports` prints `Contracts: 3 kept, 0 broken.`. No source `.py` file changes.

## Notes to the builder

- The four `ignore_imports` entries are the ground truth sprint 509 taught us. Each one is a specific allowed exception, not a blanket silencer. If `lint-imports` reports a BROKEN contract, there is a FIFTH edge the card did not foresee — STOP and name it; do not add it to `ignore_imports` yourself.
- If the existing `[tool.importlinter]` block uses a different toml layout than `[[tool.importlinter.contracts]]` (unlikely — sprint 500 wrote it in that form), match the existing style exactly. Read the file; do not guess.
- Do NOT edit any `.py` file.
- Do NOT touch the existing two contracts.
- Do NOT set `include_type_checking_imports = false` globally. The project needs TYPE_CHECKING imports counted in the two existing contracts; the four pins above are enough to document the intra-`topologies/` exceptions.
- Commit exactly once in the substrate worktree with message form `topologies: extend the layers contract inward with four documented exceptions (sprint 510, Card D tail; supersedes sprint 509)`. No `Co-Authored-By` trailers; no `🤖 Generated with [Claude Code]` footer (project rule). Do NOT push.

## Self-review checklist

Before declaring the card closed, re-run the checks yourself and confirm:

- [ ] `pyproject.toml` has three contracts; the new one is a `layers` contract with `containers = ["substrate.topologies"]` and the four-layer list.
- [ ] The new contract's `ignore_imports` contains exactly the four entries in this card, in the same order.
- [ ] `.venv/bin/lint-imports` prints `Contracts: 3 kept, 0 broken.`.
- [ ] Golden master byte-identical, no record regenerated.
- [ ] Full non-realmodel substrate suite 0 failures; conformance 0 failed; mypy 0 errors; ruff clean.
- [ ] One commit (substrate only), no attribution footer, not pushed.

## Supervisor report shape

After the final gate exits 0, write one paragraph for the supervisor naming:
- The substrate commit SHA.
- The exact `lint-imports` output line.
- The pass/fail tally from every command in Command exit codes.
- Any file you touched that is not `pyproject.toml` (should be none).
