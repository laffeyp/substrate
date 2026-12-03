# Sprint 459 — run_graph, replay, view_at, decisions_between move onto Record (stage 10, wave A, card A3)

```yaml
---
id: 459
status: pending
phase: substrate-refactor-record (sequence stage 10 — reading the record)
pass_kind: architecture
depends_on: [458]
plan: stage-10 breakdown wave A; design r4:825-831
---
```

## scope

Move the EVENT-reading projections onto `Record`, the pattern A2 set. These read lifecycle events, not the manifest, so they move now; `topology_graph` reads the manifest and waits for B1.

- `run_graph` (`graph.py:236`): builds the run-as-graph from `TriggerFired`/`ProducerStarted`/`Completed`/`Failed`/`Cancelled`. Iterate `Record.of(record).events()`; drop the `env.get("kind")`/`env.get("payload") or {}` parsing where the typed event gives the field.
- `replay` and `assert_replayable` (`replay.py:198`, `:274`), via `_load` (`:81`): take a `Record`; `_load` becomes `Record.of(record)` plus the root. If the re-derivation needs the bytes as written, use the raw path (`events_raw()`); otherwise `events()`. The `ReplayResult` is byte-identical.
- `view_at` (`inspect.py:119`): folds events up to `seq` (today `load_envelopes(resolve_blobs=True)`); iterate `Record.of(record).events()` (blobs resolved by default). The reconstructed View value is unchanged.
- `decisions_between` (`inspect.py:148`): the `TerminationMatched`/decision events between `a` and `b`; iterate `Record.of(record).events()`. Output unchanged.
- Signature: `record: Record | Path | str | Iterable[dict]` via `Record.of` (A2's type) — the cli and `server.py` callers pass iterables/paths and stay UNCHANGED. None takes `record: Any`.
- LEAVE `topology_graph` (`graph.py:124`, it reads the manifest) for B1. `read_record`/`load_envelopes` stay for `topology_graph` and external callers.

Behaviour-preserving: `RunGraph`, `ReplayResult`, the `view_at` value and `decisions_between` output are byte-identical — the same results read through typed events.

## prerequisites

- 458 (`Record.of`, `events()`/`events_raw()`, the projection-on-Record pattern).

## context_files

Read each in full:
- `../sdd-kit-3/AGENTS.md`. Do NOT read the rest of the kit.
- `process/planning/2026-12-03-refactor-stage10-record/BREAKDOWN-2026-12-03-stage10-record.md`.
- `src/substrate/record/read_model.py` (`Record.of`, `events`, `events_raw`).
- `src/substrate/projections/graph.py` IN FULL — `run_graph` (`:236`) and its event parsing; `topology_graph` (`:124`, LEFT for B1).
- `src/substrate/projections/replay.py` — `_load` (`:81`), `replay` (`:198`), `assert_replayable` (`:274`); what the re-derivation needs (typed events vs bytes).
- `src/substrate/projections/inspect.py` — `view_at` (`:119`), `decisions_between` (`:148`).
- The graph/replay/inspect tests; `src/substrate/cli.py` and `../substrate-ui/server.py` (the callers of these four — confirm they pass paths/iterables and stay unchanged).

## signal contract

### Emits
No new tag. `RunGraph`/`ReplayResult`/`view_at`/`decisions_between` outputs byte-identical.

### Invariants
- `run_graph`, `replay`, `assert_replayable`, `view_at`, `decisions_between` read through `Record`; none takes `record: Any`; their defensive `env.get` parsing is gone where typed events give the field.
- `topology_graph` is unchanged (B1); `read_record`/`load_envelopes` stay; the cli/server callers are unchanged.

## artifact contract

### Files modified
- `src/substrate/projections/graph.py`, `src/substrate/projections/replay.py`, `src/substrate/projections/inspect.py`
- the graph/replay/inspect tests

### Content assertions
- `grep -n 'record: Any' src/substrate/projections/graph.py src/substrate/projections/replay.py src/substrate/projections/inspect.py` leaves ONLY `topology_graph` (graph.py:124).
- `run_graph`/`replay`/`view_at`/`decisions_between` reference `Record.of`; no `load_envelopes` in them.

### Command exit codes
- `.venv/bin/python -m pytest tests/test_golden_master_18_360.py <the graph/replay/inspect tests> -q` 0, golden master byte-identical.
- `.venv/bin/python -m pytest -m "not realmodel" -q` 0 failures.
- `mypy` clean; `lint-imports` 2 kept; `ruff` clean.

## observation contract

- A test asserts `run_graph`, `replay`/`assert_replayable`, `view_at`, `decisions_between` give the SAME results through a `Record`, a path, and an envelope list as before, on a committed `ci_mode` record (and a replay fixture). `replay` on a known record yields the same `ReplayResult` (same determinism verdict).
- The graph/replay/inspect tests stay green; the golden master is byte-identical.

## done criteria

`run_graph`, `replay`, `assert_replayable`, `view_at`, `decisions_between` read through `Record`; only `topology_graph` still takes `record: Any` (B1's); outputs byte-identical; cli/server callers unchanged; the golden master holds; the suite green. A4 adds the schema-version error; B1 moves `topology_graph` with the manifest Struct and finishes the `record: Any` removal.

## notes

Behaviour-preserving: `replay` is determinism-sensitive — if its re-derivation reads payloads as bytes-as-written (CRC, raw frames), use `events_raw()`, not the blob-resolved `events()`; match today's `ReplayResult` exactly. `view_at` used `resolve_blobs=True`, which `events()` gives by default. Leave `topology_graph` and the manifest for B1. Grep cli/server to confirm these four callers pass iterables/paths and need no change.

## self-review checklist

- [ ] `run_graph`/`replay`/`assert_replayable`/`view_at`/`decisions_between` on `Record`; only `topology_graph` still takes `record: Any`.
- [ ] Outputs byte-identical (RunGraph, ReplayResult, view value, decisions) through Record/path/iterable; `replay` determinism verdict unchanged (raw path if it needs bytes).
- [ ] cli/server callers unchanged; `topology_graph`/manifest left for B1; `load_envelopes` kept for them.
- [ ] Golden master byte-identical; full suite + mypy + lint green.
```
