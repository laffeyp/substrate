# Sprint 359 — the all-frames, name-map record comparator

```yaml
---
id: 359
status: closed
status_note: 2026-11-23. all_divergences added beside first_divergence in projections/inspect.py (FrameDiff result, load_name_map, _apply_name_map, _payload_field_diffs; _payload_hash refactored to share _normalized_payload so the exclusion set is literally first_divergence's). Exported on api.py; committed name map tests/golden/name_map.json ({} = identity). Graded by re-run: tests/test_record_comparator_359.py 4 passed, and the first_divergence consumers (test_sidecar, test_metering, test_session_topology_bundled) still pass — 18 passed total; ruff check and ruff format --check clean (the builder left inspect.py and the test unformatted, fixed with ruff format); strict mypy on the two changed files clean. The observation contract shown: empty map verdict == first_divergence; a flipped UserMessage.text gives one FrameDiff naming seq/field; a mapped rename reconciles, an unmapped one reports field=factory. Partial close. The three new api.__all__ names (all_divergences, FrameDiff, load_name_map) broke tests/test_api_docs_cover_the_surface.py — they were ungrouped in scripts/gen_api_docs.py; fixed by adding them to the "Inspection / provenance / divergence" group and regenerating docs/api.md. After that fix, scripts/ci_local.sh's only remaining failure is tests/test_realmodel_background_bash_103.py::test_model_runs_supervises_and_stops_a_background_server, an unseeded live-model test (seed="") that passed the prior awake run and failed the next on identical code: the model stopped the background server with a bash kill rather than the asserted bash_stop tool. Orthogonal to this comparator; recorded as a non-deterministic test in process/BLACKBOARD.md with its cause. Everything 359 touches is green (1842 passed; comparator, first_divergence consumers, strict mypy, ruff, docs).
phase: substrate-refactor-safety-net (sequence stage 1)
pass_kind: functional
depends_on: []
plan: process/planning/2026-11-23-refactor-safety-net/ROADMAP-2026-11-23-safety-net.md
---
```

## scope

Add one inspection function beside `first_divergence`: a comparator that takes two record roots and a committed old→new name map, applies the map to the old record's names (producer ids and any mapped payload names), and returns the full list of frame differences — every differing frame, not the first — with the per-run identity (`run_id`, instance ids) and `t` excluded, as `first_divergence` already excludes them. Each difference names the frame (seq) and the field that differs. The map is committed data: the card chooses its file and shape (an empty map means a straight equivalence check). This comparator is what a later renaming stage uses to check a conversion before its record regenerates, and what cards 360 and 361 use to pin frames.

`first_divergence` stops at the first difference and applies no map; `tests/test_sidecar.py` already compares every frame with `t` normalised out but without a map or a reusable surface. This card makes that a reusable inspection function with a map.

## prerequisites

- none (chain head of stage 1)

## context_files

- `../sdd-kit-3/AGENTS.md` and the whole kit (first session, read in full)
- `process/planning/2026-11-23-refactor-safety-net/REQUIREMENTS-2026-11-23-safety-net.md` and `ROADMAP-2026-11-23-safety-net.md`
- `process/planning/substrate-boundary-and-runbook-2026-11-09/SEQUENCE-2026-11-09-substrate-refactor.md` — stage 1, and why the comparator exists
- the `first_divergence` definition and the projections/inspect surface behind `substrate.api` (grep `def first_divergence`); the comparator is its sibling — read it to match its identity-exclusion and frame-reading
- `tests/test_sidecar.py` — the every-frame, `t`-normalised comparison already written in test code, as the equivalence predicate to reuse
- `tests/test_session_topology_bundled.py` — how a committed `ci_mode.record` is compared on a fresh run
- `process/WORKING_AGREEMENT.md` — the canonical-home registry (where the new function lives), the gate stack

## signal contract

### Emits
No new tags. An inspection function emits nothing.
### Invariants
- The comparator excludes exactly what `first_divergence` excludes (`run_id`, instance ids, `t`) and nothing more.
- The name map is committed data read by the comparator; an empty map is a straight equivalence check equal in verdict to `first_divergence is None`.

## artifact contract

### Files created or modified
- the projections/inspect module that owns `first_divergence` (the comparator added beside it), and `substrate.api` if the function is exported there.
- the committed name-map file (its home and shape chosen here) and a note of the shape in the module docstring.
- `tests/test_record_comparator_359.py`.
### Content assertions
- The module defines the comparator function returning a list of differences, each naming a frame seq and a field.
- An empty map yields an empty difference list for two equivalent records; the verdict matches `first_divergence is None` on the same pair.
### Command exit codes
- `uv run python -m pytest tests/test_record_comparator_359.py` returns 0.
- `scripts/ci_local.sh` (or its single-version form) returns 0.

## observation contract

`pass_kind: functional`. The comparator is the contract.
- Two equivalent records → empty difference list. Show it.
- Alter one payload field in a copy of one committed `ci_mode.record`; the comparator reports that field, naming the frame seq and the field name. Show the report.
- Rename a producer in a copy of a record and supply the matching old→new map; the comparator reports no difference. Show it. Remove the map entry; it reports the rename.

## done criteria

A map-aware comparator exists beside `first_divergence`, returns every post-mapping frame difference naming frame and field, verdict-matches `first_divergence` on an empty map, and reports a single flipped payload field. The committed map file and its shape exist.

## self-review checklist
- [ ] Identity exclusion matches `first_divergence` exactly.
- [ ] Empty map verdict equals `first_divergence is None`.
- [ ] A flipped field and an unmapped rename are each reported (shown); a mapped rename is not.
- [ ] The gate stack passes.
