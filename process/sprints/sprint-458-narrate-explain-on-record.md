# Sprint 458 — narrate and explain move onto Record (stage 10, wave A, card A2)

```yaml
---
id: 458
status: pending
phase: substrate-refactor-record (sequence stage 10 — reading the record)
pass_kind: architecture
depends_on: [457]
plan: stage-10 breakdown wave A; design r4:825-831
---
```

## scope

Move the first projections onto the `Record` from sprint 457, dropping the defensive dict parsing they no longer need. These stay free functions (substrate-ui calls `api.narrate`/`api.explain_producer`/`api.trace_ancestry`), so their SIGNATURES keep working and their BODIES move to `Record`.

- `narrate` (`narrate.py:231`) and `narration_summary` (`:244`): iterate `record.events()` (typed, blobs resolved by default) instead of `load_envelopes(record, resolve_blobs=True)` + `payload if isinstance(payload, dict) else {}`. The rendered `NarrationLine` strings and the `NarrationSummary` counts are byte-identical.
- `explain_producer` (`inspect.py:155`) and `trace_ancestry` (`:164`): delegate to `Record.explain` / the firing index `Record` now owns; delete the duplicated `_firing_index` (`:102`), `_started_index` (`:115`) and `_parse_producer_id` (`:94`) from `inspect.py` (they live in `record/read_model.py` since A1 — have `inspect.py` use those, or the method). The returned `Explanation` is unchanged.
- Signature: take `record: Record | Path | str` — open a `Record` from a path, use a `Record` as given (so a caller holding a `Record` reuses its cache; a path-caller like the `api` wrapper reads once, as today). No function here takes `record: Any`. The `api`/`substrate_boundary` callers pass a path and are UNCHANGED.
- Leave `graph` (`topology_graph`/`run_graph`), `replay`, `view_at`, `decisions_between` for A3; leave `topology()`/the manifest Struct for B1.

Behaviour-preserving: each function produces the same output — the same narration lines, summary counts, and `Explanation` — read through `Record` instead of raw dicts. `read_record`/`load_envelopes` stay for the not-yet-moved projections.

## prerequisites

- 457 (`Record.open`/`events`/`explain`/the firing index; `Explanation` in `record/read_model.py`).

## context_files

Read each in full:
- `../sdd-kit-3/AGENTS.md`. Do NOT read the rest of the kit.
- `process/planning/2026-12-03-refactor-stage10-record/BREAKDOWN-2026-12-03-stage10-record.md`.
- `src/substrate/record/read_model.py` (the `Record` from A1 — `events()`, `explain()`, the firing index).
- `src/substrate/projections/narrate.py` IN FULL — `narrate`, `narration_summary`, `_render`, `_fields`, `_LIFECYCLE_NOISE`.
- `src/substrate/projections/inspect.py` — `explain_producer`, `trace_ancestry`, `_firing_index`, `_started_index`, `_parse_producer_id`.
- The narrate / inspect tests; `src/substrate/api.py` and `../substrate-ui/substrate_boundary.py` (the callers, to confirm they pass a path and stay unchanged).

## signal contract

### Emits
No new tag. The narration/summary/explanation outputs are byte-identical.

### Invariants
- `narrate`, `narration_summary`, `explain_producer`, `trace_ancestry` read through `Record`; none takes `record: Any`; the defensive `isinstance(payload, dict)` parsing and the duplicated `_firing_index`/`_started_index`/`_parse_producer_id` in `inspect.py` are gone.
- The `api`/boundary callers are unchanged (they pass a path; the function opens a `Record`).

## artifact contract

### Files modified
- `src/substrate/projections/narrate.py`, `src/substrate/projections/inspect.py`
- the narrate/inspect tests

### Content assertions
- `grep -n 'record: Any' src/substrate/projections/narrate.py src/substrate/projections/inspect.py` shows these four functions no longer use it (`view_at`/`decisions_between` may still, A3).
- `inspect.py` no longer defines `_firing_index`/`_started_index`/`_parse_producer_id`; `narrate.py` has no `isinstance(payload, dict)` in `narrate`.

### Command exit codes
- `.venv/bin/python -m pytest tests/test_golden_master_18_360.py <the narrate/inspect tests> -q` 0, golden master byte-identical.
- `.venv/bin/python -m pytest -m "not realmodel" -q` 0 failures.
- `mypy` clean; `lint-imports` 2 kept; `ruff` clean.

## observation contract

- A test asserts `narrate(Record.open(root))` yields the same `NarrationLine`s (seq, kind, text) as `narrate(root)` did before, for a committed `ci_mode` record; `narration_summary` the same counts; `explain_producer`/`trace_ancestry` the same `Explanation`. Passing a `Record` and a path give the same result, and the `Record` path reads the file once.
- The narrate/inspect tests stay green; the golden master is byte-identical.

## done criteria

`narrate`, `narration_summary`, `explain_producer` and `trace_ancestry` read through `Record`; none takes `record: Any`; the defensive parsing and the duplicated firing/started/parse helpers are gone; the outputs are byte-identical; the api/boundary callers unchanged; the golden master holds; the suite green. A3 then moves `graph`, `replay`, `view_at`, `decisions_between`.

## notes

Behaviour-preserving: the narration strings, summary counts and `Explanation` must not change — `Record.events()` resolves blobs by default (narrate used `resolve_blobs=True`, so that matches), and the firing index is last-wins as before. If a narration line or an `Explanation` differs, the typed payload is being rendered differently from the dict — align `_render`/`_fields` to read the Struct the same way. Leave `graph`/`replay`/`view_at`/`decisions_between` and the manifest for A3/B1. Grep the api/boundary to confirm they pass a path and need no change.

## self-review checklist

- [ ] `narrate`/`narration_summary`/`explain_producer`/`trace_ancestry` read through `Record`; none takes `record: Any`; `isinstance(payload, dict)` and the dup firing/started/parse helpers gone.
- [ ] Outputs byte-identical (narration lines, summary counts, `Explanation`); `Record` and path give the same result; path reads once.
- [ ] api/boundary callers unchanged; `graph`/`replay`/`view_at`/`decisions_between`/manifest left for A3/B1.
- [ ] Golden master byte-identical; full suite + mypy + lint green.
```
