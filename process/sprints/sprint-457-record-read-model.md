# Sprint 457 — Record, a read model over the log (stage 10, wave A, card A1)

```yaml
---
id: 457
status: pending
phase: substrate-refactor-record (sequence stage 10 — reading the record)
pass_kind: architecture
depends_on: [456]
plan: process/planning/2026-12-03-refactor-stage10-record/BREAKDOWN-...; design r4:806-823, 849-853
---
```

## scope

Stage 10's foundation: a read model over the log. Today `projections/` functions take `record: Any` (a path or an iterable) and each calls `load_envelopes` first, so two questions about one record read it twice; the blob flag (`resolve_blobs`, default False) is every reader's to remember. Introduce `Record`, owning the loaded frames, the firing index, and the blob resolver. This card adds the class and a unit test ONLY — NO projection moves onto it yet (A2/A3), NO manifest Struct (`topology()` is wave B), NO writer/reader file split (stage 12).

- `Record.open(path)` loads the record's frames once and caches them (several questions, one read); a raw dict iterator stays available for byte tooling (`read_record` is unchanged, kept for external callers).
- `record.events()` yields the typed lifecycle Structs — build on the existing `lifecycle.py` Structs (`RunStarted` `:67`, `TriggerFired` `:83`, `ProducerStarted` `:114`, `ProducerCompleted` `:137`, and the rest) and `Event.from_envelope` (`types.py:65`); confirm these cover EVERY kind the projections read before relying on them. Blobs resolve BY DEFAULT and lazily (via `resolve_blob_payload`, `record.py:392`); a separate raw path (`events_raw()` or a flag) gives the bytes as written for integrity readers (torn-tail, blob-integrity).
- `record.explain(instance)` returns the firing provenance a Producer instance has today from `explain_producer` — the firing index this card builds, so A2 can move `explain_producer` onto it. (Do not move `explain_producer` here; just provide what it needs.)
- Home: `record/` beside the readers (the public `substrate.record` reader; the physical reader/writer split is stage 12). Add `Record` to `substrate.api` if a projection or the boundary will import it.

Behaviour-preserving: nothing on disk changes and nothing reads `Record` yet except its unit test; `read_record`/`load_envelopes` keep today's behaviour and flag. The golden master is untouched (no recorded path uses `Record`).

## prerequisites

- 456 (stage 9 complete). Stage 3's typed lifecycle Structs exist (`lifecycle.py`).

## context_files

Read each in full:
- `../sdd-kit-3/AGENTS.md`. Do NOT read the rest of the kit.
- `process/planning/2026-12-03-refactor-stage10-record/BREAKDOWN-2026-12-03-stage10-record.md`.
- `process/planning/substrate-boundary-and-runbook-2026-11-09/RESEARCH-2026-11-09-substrate-design-and-boundary-r4.md` — § "Reading the record" (`:802-857`), especially the `Record` sketch (`:812-819`) and blob resolution (`:849-853`).
- `src/substrate/record/record.py` — `read_record` (`:416`), `load_envelopes` (`:282`), `resolve_blob_payload`/`_resolved`/`_is_blob_stub` (`:388-413`), `read_range`, `read_first/last_envelope`.
- `src/substrate/lifecycle.py` (the lifecycle Structs) and `src/substrate/types.py` (`Event`, `from_envelope`).
- `src/substrate/projections/inspect.py` — `explain_producer`/`trace_ancestry` and `_firing_index`/`_started_index` (what `explain()` and the firing index must provide); the other projections' `env.get("kind")` parsing (what `events()` must cover).
- `src/substrate/api.py` (the record re-exports).

## signal contract

### Emits
No new tag. Nothing recorded changes; `Record` is a read model.

### Invariants
- `Record.open(path)` loads and caches the frames once; `record.events()` yields typed lifecycle Structs with blobs resolved by default; a raw path gives the bytes as written; `record.explain(instance)` gives the firing provenance.
- No projection takes a `Record` yet; `read_record`/`load_envelopes` and their flag are unchanged; the golden master is byte-identical.

## artifact contract

### Files modified
- `src/substrate/record/record.py` (or a new `record/` module for `Record`), `src/substrate/api.py` (re-export if needed)
- a new `Record` unit test; `WORKING_AGREEMENT.md` (the `Record` home)

### Content assertions
- `Record` is defined with `open`, `events`, `explain`, and a raw path; `events()` returns typed lifecycle Structs (not dicts).
- `read_record`/`load_envelopes` still exist with their `resolve_blobs` flag unchanged.

### Command exit codes
- `.venv/bin/python -m pytest tests/test_golden_master_18_360.py <the new Record test> -q` 0, golden master byte-identical.
- `.venv/bin/python -m pytest -m "not realmodel" -q` 0 failures.
- `mypy` clean; `lint-imports` 2 kept; `ruff` clean.

## observation contract

- A unit test opens a sample record (a committed `ci_mode` record or a built one) and asserts: `events()` yields the typed lifecycle Structs in seq order, matching the dicts `read_record` gives; a blob-stub payload comes back resolved by default and raw through the raw path; `explain(instance)` returns the same provenance `explain_producer` gives for that instance today; opening once and asking two questions reads the file once (the cache).
- The golden master is byte-identical; `read_record` callers are unaffected.

## done criteria

`Record` exists — cached frames, typed `events()` with blobs resolved by default, a raw path, `explain()` and the firing index — unit-tested against a real record; no projection uses it yet; `read_record`/`load_envelopes` unchanged; the golden master byte-identical; the suite green. A2/A3 then move the projections onto `Record`; B1 adds `topology()` with the manifest Struct.

## notes

Behaviour-preserving: `Record` reads existing records; nothing on disk or in the golden master changes. Confirm the lifecycle Structs cover every kind the projections read BEFORE building `events()` on them — if a kind has no Struct, FLAG it (that is a stage-3 gap, not this card's to invent). Blobs resolve by default in `events()` only; `read_record` keeps its flag so external callers are untouched. Do NOT move a projection or split the writer/reader file here.

## self-review checklist

- [ ] `Record.open`/`events`/`explain`/raw path defined; frames cached (one read for several questions); `events()` yields typed lifecycle Structs with blobs resolved by default.
- [ ] Every kind the projections read has a lifecycle Struct `events()` covers (or flagged); `explain()` matches today's `explain_producer` provenance.
- [ ] No projection uses `Record` yet; `read_record`/`load_envelopes`/the flag unchanged; golden master byte-identical.
- [ ] `WORKING_AGREEMENT.md` records the `Record` home; full suite + mypy + lint green.
```
