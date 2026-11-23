# Sprint 358 — the substrate-ui boundary contract test

```yaml
---
id: 358
status: closed
status_note: 2026-11-23. tests/substrate_ui_boundary_names.py (105 pairs, 32 paths) + tests/test_substrate_ui_boundary_contract.py; 106 passed, ruff clean; graded by re-run and an independent name-swap that fails exactly that case; tree clean.
phase: substrate-refactor-import-boundary (sequence stage 0)
pass_kind: functional
depends_on: []
plan: process/planning/2026-11-23-refactor-import-boundary/ROADMAP-2026-11-23-import-boundary.md
---
```

## scope

Commit, in substrate, the list of the names `substrate-ui/substrate_boundary.py` imports from substrate — 105 names across 32 substrate paths — and a test that imports every one from its path. The test fails when substrate drops or renames a name substrate-ui needs, so a stage of the refactor that would break substrate-ui fails substrate's own gate first. This is a consumer-driven contract: substrate owns the list and the check; substrate-ui's boundary module is the consumer it protects. One verifiable property: the test imports all 105 names green today, and removing one name from substrate (then restoring it) makes the test fail.

## prerequisites

- substrate-ui card 540 (the boundary module and its 105-name surface exist)

## context_files

- `../sdd-kit-3/AGENTS.md` and the whole kit (first session)
- `../substrate-ui/substrate_boundary.py` — read once to derive the committed (path, name) list; the test does not import across the repo boundary at run time
- `process/planning/2026-11-23-refactor-import-boundary/ROADMAP-2026-11-23-import-boundary.md` and `REQUIREMENTS-2026-11-23-import-boundary.md`
- `process/WORKING_AGREEMENT.md`, `CONTRIBUTING.md` (the gate stack)

## signal contract

### Emits
No new tags.
### Invariants
- The list is committed data in substrate (a module or a data file), derived once from `substrate_boundary.py`; the test reads the committed list, not substrate-ui.
- The test asserts importability, nothing about behaviour.

## artifact contract

### Files created
- `tests/substrate_ui_boundary_names.py` (or a data file) — the 105 (path, name) pairs.
- `tests/test_substrate_ui_boundary_contract.py` — for each pair, `from <path> import <name>` must succeed.
### Content assertions
- The committed list holds 105 names across the 32 paths the boundary uses.
- The test iterates the list and imports each name.
### Command exit codes
- `uv run pytest tests/test_substrate_ui_boundary_contract.py` returns 0.
- `scripts/ci_local.sh 3.13` (or the single-version gate) returns 0.

## observation contract

`pass_kind: functional`. The test is the contract.
- The test imports all 105 names and passes.
- Remove one name from its substrate module (or rename it), run the test, see it fail naming the missing name; restore and see it pass. Show the failure.

## done criteria

Substrate commits the 105-name list and a test that imports every one; it passes today and fails if substrate drops a name substrate-ui's boundary needs.

## self-review checklist
- [ ] The list is committed in substrate, derived once from the boundary module.
- [ ] The test imports every name; a dropped name fails it (shown).
- [ ] The gate stack passes.
