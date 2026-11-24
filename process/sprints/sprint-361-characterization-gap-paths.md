# Sprint 361 — characterization pinning for the paths the records miss

```yaml
---
id: 361
status: closed
status_note: 2026-11-24. All six gap paths now pin their frame stream via card 359's all_divergences against committed JSON fixtures under tests/fixtures/characterization/ (resume, cli_failure, fragment_source_failure, interrupt_e2e, language_producer, mcp_write_file, settings_change — 7 fixtures). None pinned frames before; every existing test asserted behaviours only. New: tests/_characterization_361.py (the shared normalize/pin helper) and tests/test_settings_change_characterization_361.py (the missing path — a settings change on a running session, SessionChanged length short→long, tone plain→warm). normalize() strips exactly two per-run noise classes — wall_ms (a timing measurement, the payload analogue of the comparator's measured_us drop) and the absolute workspace path (→ <WS>) — and keeps every other field (prompt_tokens, completion_tokens, model, estimated). The interrupt pin is order-invariant (sorts frames by kind+payload) because inject_event lands at a nondeterministic bus seq by design; its ordering stays pinned by the existing behavioural assertions. language measurement pinned at test_language_producer_310 (the record-writing path); test_language_measures_304 writes no record. A missing fixture fails loudly; regen is gated on SUBSTRATE_REGEN_CHARACTERIZATION_361=1. Graded by re-run: 44 passed, 3/3 deterministic; the planted-frame-change demo is caught. ci_local concluded with the stage-1 batch.
phase: substrate-refactor-safety-net (sequence stage 1)
pass_kind: functional
depends_on: [359]
plan: process/planning/2026-11-23-refactor-safety-net/ROADMAP-2026-11-23-safety-net.md
---
```

## scope

The 18 `ci_mode` records are single straight-through runs; they do not exercise resume, interrupt, a change of settings, an MCP call, language measurement, or the kernel failure paths that write frames directly. Pin each of these paths' frame stream on today's code so a later refactor that changes it fails. For each path, audit the existing test, and where it checks a behaviour but not the frame stream, add frame-level pinning through 359's comparator against a committed fixture record; add the one path that has no test, a settings change to a running session.

The paths and their current tests, to audit (do not assume they pin frames): resume — `test_resume.py`; interrupt — `test_interrupt_e2e.py`, `test_interrupt_pending_355.py`; MCP call — `test_mcp_channel_284.py`; language measurement — `test_language_measures_304.py` and the `test_language_*` set; kernel failure paths — `test_cli_failure_surfacing.py`, `test_fragment_source_failure_handling.py`. Settings change — no test exists; write one.

## prerequisites

- 359 (the comparator pins frames against a fixture)

## context_files

- `../sdd-kit-3/AGENTS.md` and the whole kit (first session, read in full)
- `process/planning/2026-11-23-refactor-safety-net/ROADMAP-2026-11-23-safety-net.md` and `REQUIREMENTS-2026-11-23-safety-net.md`
- `tests/test_record_comparator_359.py` and 359's comparator
- each existing test named above — read to see whether it already pins the frame stream or only asserts a behaviour
- the session paths under test: resume, interrupt, settings change, MCP call, language measurement (grep the kernel for where each writes frames)
- `process/WORKING_AGREEMENT.md` — the gate stack, `tests/fixtures/` conventions

## signal contract

### Emits
No new tags.
### Invariants
- A path already pinned at frame level is left as is; the card adds pinning only where a test checks a behaviour but not the frames, and records which it changed and which it left.
- Fixture records for these paths are committed and read by the comparator; the per-run identity is excluded as elsewhere.

## artifact contract

### Files created or modified
- the new settings-change characterization test (`tests/test_settings_change_characterization_361.py`).
- the existing path tests that gain frame-level pinning (named in the card's close).
- any committed fixture records the new pins compare against, under `tests/fixtures/`.
### Content assertions
- Each of the six paths (resume, interrupt, settings change, MCP call, language measurement, kernel failure) has a test that compares its run's frames to a committed fixture via 359's comparator.
- The settings-change test exists and exercises a settings change on a running session.
### Command exit codes
- `uv run python -m pytest` over the changed and new tests returns 0.
- `scripts/ci_local.sh` returns 0.

## observation contract

`pass_kind: functional`. The tests are the contract.
- Each path's test runs and pins its frames on today's code; all pass. List which paths already pinned frames and which this card added.
- For one path, alter a frame the pin covers (a copy or revert-after), run the test, see it report the difference via the comparator. Show it.

## done criteria

Each of the six paths has a frame-pinning characterization test passing on today's code; the settings-change test exists; a planted frame change in one pinned path is caught.

## self-review checklist
- [ ] Every path audited; the card names which already pinned frames and which it added.
- [ ] The settings-change test exists and changes settings on a running session.
- [ ] A planted frame change is caught by the comparator (shown).
- [ ] The gate stack passes.
