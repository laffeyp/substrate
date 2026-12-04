# Sprint 509 — extend the `[tool.importlinter]` layers contract inward (stage 12, Card D tail)

```yaml
---
id: 509
status: closed-partial
phase: substrate-refactor-record (sequence stage 12 — module organization, Card D tail)
pass_kind: architecture
depends_on: [508]
plan: SEQUENCE :247 (the layers contract extends inward once the cycle edges are gone); design r4:579 ("extend the contract inward"); BLACKBOARD 2026-12-03 cycle-break order step 5 (Card D tail)
cross_repo: substrate only
---
```

## Context the builder reads first

You are a fresh builder working for a supervisor. Read, in this order, before any edit:

1. `../sdd-kit-3/AGENTS.md` IN FULL.
2. This sprint card IN FULL.
3. The project's working agreement: `process/WORKING_AGREEMENT.md`.

That is the whole context you are given. Do not read other planning documents; this card names every file and line the change touches.

## Scope

Sprints 503–508 broke every runtime cross-package cycle inside `substrate/topologies/`: `session↔runs` and `session↔tool_loop` are gone except for one documented function-local (`tool_loop/substrate_tools.py:839` `from ..session.registry import SessionStatus`, BLACKBOARD 2026-12-03 marks it "handled"). Two TYPE_CHECKING `from ..runs.hold import RunTable` lines remain (at `session/__init__.py:~92` and `session/config.py:~31`) and are correct — TYPE_CHECKING imports do not create runtime cycle edges.

Today the `[tool.importlinter]` layers contract in `pyproject.toml` treats `substrate.topologies` as one layer. This card adds a NEW layers contract that encodes the DAG inside `topologies/` so a future PR cannot silently reintroduce the cycles this stage cleaned up.

**The DAG this card encodes** (verified by grepping module-level `^from ..NAME` imports across `src/substrate/topologies/*/`; confirm independently by reading before writing the contract):

- **Top:** `applications` — imports `code_review`, `best_of_n`, and (TYPE_CHECKING) `session.registry`; nothing imports applications.
- **Below applications:** `runs` — imports `session.*` and `tool_loop.*`; nothing imports runs at module level.
- **Below runs:** `session` — imports `tool_loop.*`; nothing imports session at module level from siblings other than `runs` and `applications` (the latter TYPE_CHECKING only).
- **Below session:** `tool_loop` — imports nothing from siblings at module level.
- **Other topologies** (`best_of_n`, `code_review`, `game_of_life`, `natural_conversation`, `swebench_solver`, `pair_coding`, `instruments`, etc., plus loose files `bundled.py`, `conversation.py`, `workspace.py`): no cross-sibling module-level imports found by grep. They stand independent; `applications` imports some of them (`code_review`, `best_of_n`) and nothing else.

**Add to `pyproject.toml`** one new `[[tool.importlinter.contracts]]` entry after the existing two:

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
# One documented function-local exception: `tool_loop.substrate_tools._make_list_sessions_impl`
# reaches `session.registry.SessionStatus` function-local to classify sessions by lifecycle
# (BLACKBOARD 2026-12-03 "SessionStatus handled"). The function-local pattern prevents a module-
# load cycle; the exception is pinned here so a module-level import of the same path would still
# fail the contract.
ignore_imports = [
  "substrate.topologies.tool_loop.substrate_tools -> substrate.topologies.session.registry",
]
```

**The exact toml form may vary** (import-linter accepts both inline arrays and multi-line); match the style the file already uses (read `pyproject.toml`'s existing contracts section before writing to see how multi-line tables are formatted there). Do NOT touch the existing two contracts.

## The invariant (read before the first edit)

Run `.venv/bin/lint-imports` AFTER the edit. Expected output: `3 kept, 0 broken.` If lint-imports reports 1 or more broken contracts, STOP and name the exact broken edge. A broken edge means the DAG as grepped does not match the DAG at runtime — either the grep missed an import or a function-local edge beyond the one documented exists. Do NOT weaken the contract to make it pass; report what broke and stop.

If `lint-imports` reports `3 kept, 0 broken.`, the contract locks in the cycle-break work. Any future PR that reintroduces `tool_loop -> session` (module-level) or `session -> runs` (module-level) will fail at the lint gate.

## Prerequisites

- 508 closed (BLACKBOARD 2026-12-04, substrate commit `e401d9c1`): `run_notice` is in `session/__init__.py`; the function-local `_hold` import is gone; the session↔runs runtime cycle is closed.

## Context files

Read each IN FULL (no `offset`/`limit` — kit rule):

- `../sdd-kit-3/AGENTS.md`.
- This card.
- `process/WORKING_AGREEMENT.md`.
- `pyproject.toml` — the `[tool.importlinter]` section and the two existing contracts; your addition goes after them; preserve their style exactly.
- The grep listings in Scope — re-run each grep yourself to verify the DAG:
  - `grep -rnE '^from \.\.tool_loop|^from substrate\.topologies\.tool_loop' src/substrate/topologies/session/`
  - `grep -rnE '^from \.\.runs|^from substrate\.topologies\.runs' src/substrate/topologies/session/`
  - `grep -rnE '^from \.\.session|^from substrate\.topologies\.session' src/substrate/topologies/tool_loop/`
  - `grep -rnE '^from \.\.runs|^from substrate\.topologies\.runs' src/substrate/topologies/tool_loop/`
  - `grep -rnE '^from \.\.session|^from substrate\.topologies\.session' src/substrate/topologies/runs/`
  - `grep -rnE '^from \.\.tool_loop|^from substrate\.topologies\.tool_loop' src/substrate/topologies/runs/`
  - `grep -rnE '^from \.\.(session|tool_loop|runs)|^from substrate\.topologies\.(session|tool_loop|runs) ' src/substrate/topologies/applications/`
- `src/substrate/topologies/tool_loop/substrate_tools.py` — read the one function-local import at line 839 and the surrounding function `_make_list_sessions_impl`, so you understand the one documented exception.

## Signal contract

### Emits

No new tag. No source file changed. No record touched.

### Invariants

- `pyproject.toml` has three `[[tool.importlinter.contracts]]` entries, in the order: the two existing + the new one.
- The new contract is named exactly `"topologies: runs > session > tool_loop (applications on top)"`.
- `.venv/bin/lint-imports` prints `Contracts: 3 kept, 0 broken.`
- No source code outside `pyproject.toml` changes.
- Every record on disk byte-identical.

## Artifact contract

### Files modified

- `pyproject.toml` only.

### Content assertions

- `grep -c '^name = "topologies:' pyproject.toml` returns `1`.
- `grep -c '^\[\[tool\.importlinter\.contracts\]\]' pyproject.toml` returns `3`.
- `grep -n 'substrate.topologies.tool_loop.substrate_tools -> substrate.topologies.session.registry' pyproject.toml` finds exactly one line (the documented exception).

### Command exit codes

Run on this machine from the substrate worktree root. Each must exit 0 before close.

- `.venv/bin/lint-imports` — `3 kept, 0 broken.`
- `.venv/bin/python -m pytest tests/test_golden_master_18_360.py -q` — golden master byte-identical, no record regenerated.
- `.venv/bin/python -m pytest -m "not realmodel" -q` — the full non-realmodel suite, 0 failures. (Pure annotation-only change; the suite count should match the pre-card baseline.)
- `.venv/bin/substrate conformance --no-perf` — 15 passed, 0 failed, 1 deferred, 1 skipped.
- `.venv/bin/python -m mypy` — 0 errors.
- `.venv/bin/ruff check .` and `.venv/bin/ruff format --check .` — clean.

## Observation contract

The golden master is byte-identical (no source change). The only behavioural change is at the lint gate: a future PR that writes a module-level `from ..session.X import Y` inside `src/substrate/topologies/tool_loop/*.py` will fail `lint-imports` with the exact edge named.

## Done criteria

`pyproject.toml` carries a third `[tool.importlinter]` layers contract that encodes the intra-`topologies/` DAG. `.venv/bin/lint-imports` prints `Contracts: 3 kept, 0 broken.`. The documented `tool_loop.substrate_tools -> session.registry` exception is the one line in the new contract's `ignore_imports` list. No source file outside `pyproject.toml` changes.

## Notes to the builder

- The invariant that matters is `3 kept, 0 broken`. If lint-imports reports any broken contract, the DAG as grepped does not match the DAG at import-link time — either a function-local edge beyond the one documented exists, or the grep missed a module-level edge. STOP and name the exact broken edge. Do NOT add more entries to `ignore_imports` to make it pass — that hides the problem this card is designed to surface.
- If the existing `[tool.importlinter]` block uses the older `[tool.importlinter]` table-of-arrays form instead of `[[tool.importlinter.contracts]]`, match the existing style exactly. Read the file; do not guess.
- The two TYPE_CHECKING imports at `session/__init__.py:~92` and `session/config.py:~31` (both `from ..runs.hold import RunTable`) are NOT runtime edges; `lint-imports` ignores `if TYPE_CHECKING` imports by default. If it flags them, the contract's intent still holds — report and stop.
- Do NOT edit any `.py` file.
- Do NOT add a new contract type (keep this as a `layers` contract; do not reach for `forbidden` or `independence`).
- Commit exactly once in the substrate worktree with message form `topologies: extend the layers contract inward (sprint 509, Card D tail)`. No `Co-Authored-By` trailers; no `🤖 Generated with [Claude Code]` footer (project rule). Do NOT push.

## Self-review checklist

Before declaring the card closed, re-run the checks yourself and confirm:

- [ ] `pyproject.toml` has three contracts; the new one is a `layers` contract with `containers = ["substrate.topologies"]` and the four-layer list `applications, runs, session, tool_loop`.
- [ ] The new contract's `ignore_imports` contains exactly one entry: the documented `substrate.topologies.tool_loop.substrate_tools -> substrate.topologies.session.registry`.
- [ ] `.venv/bin/lint-imports` prints `Contracts: 3 kept, 0 broken.`.
- [ ] Golden master byte-identical, no record regenerated.
- [ ] Full non-realmodel substrate suite 0 failures; conformance 0 failed; mypy 0 errors; ruff clean.
- [ ] One commit (substrate only), no attribution footer, not pushed.

## Supervisor report shape

After the final gate exits 0, write one paragraph for the supervisor naming:
- The substrate commit SHA.
- The exact `lint-imports` output line (`Contracts: 3 kept, 0 broken.`).
- The pass/fail tally from every command in Command exit codes.
- Any file you touched that is not `pyproject.toml`, with its reason (should be none).
