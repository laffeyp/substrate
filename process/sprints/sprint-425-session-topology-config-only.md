# Sprint 425 — session_topology takes only SessionConfig (stage 7, wave A, card A4 + A-ui, paired)

```yaml
---
id: 425
status: pending
phase: substrate-refactor-session (sequence stage 7, wave A — SessionConfig contract)
pass_kind: architecture
depends_on: [421, 422, 423, 424]
plan: process/planning/2026-11-28-refactor-stage7-session/
---
```

## scope

Parallel Change, contract phase, paired across both repos. Every caller of `session_topology` now passes a `SessionConfig` (production callers in 422/423, test callers in 424). This card removes the keyword-argument path, so `session_topology` takes one argument. substrate-ui's boundary absorbs the change: its `session_topology` becomes a wrapper that builds a `SessionConfig` from today's keyword arguments, so `server.py`, `scripts/gen_kinds.py` and substrate-ui's tests stay unchanged. Behaviour-preserving: the golden master and every record byte-identical. Paired commits, both gates green together (SEQUENCE "Stages that change the boundary module").

## prerequisites

- 421, 422, 423, 424 (SessionConfig defined; all production and test callers migrated)

## context_files

Read each in full:
- `../sdd-kit-3/AGENTS.md` and the whole kit.
- `process/planning/2026-11-28-refactor-stage7-session/{ROADMAP,REQUIREMENTS,BREAKDOWN}-2026-11-28-stage7-session.md`.
- `src/substrate/topologies/session/__init__.py` — `session_topology` (`:1156`–`:1289`): the signature, the `if config is None:` build block (`:1202`–`:1260`), the local bindings (`:1261`+).
- `src/substrate/topologies/session/config.py` (SessionConfig).
- `../substrate-ui/substrate_boundary.py` (the `session_topology` re-export at `:71`/`:229`).
- `../substrate-ui/server.py` (the `session_topology(...)` call at `:987`) — to confirm the wrapper keeps it working unchanged.

## signal contract

### Emits
No new tags. Records byte-identical.

### Invariants
- `session_topology`'s signature is `def session_topology(config: SessionConfig) -> Topology` — no keyword parameter for any `SessionConfig` field remains.
- The `if config is None:` keyword-build block and its `TypeError` guard are removed; the local bindings (`driver = config.driver`, …) stay; the function-local runtime `from .config import SessionConfig` goes if now unused, with a `TYPE_CHECKING` import for the annotation (so `SessionConfig` does not enter the session struct namespace — K266 stays green).
- substrate-ui: `substrate_boundary.py`'s `session_topology` is a wrapper that builds `SessionConfig(**settings)` and calls substrate's `session_topology(config=...)`; `server.py`, `scripts/gen_kinds.py` and substrate-ui's test callers are unchanged.
- No behaviour change: the topology and every record byte-identical.

## artifact contract

### Files modified
- `src/substrate/topologies/session/__init__.py`
- `../substrate-ui/substrate_boundary.py`

### Content assertions
- `grep -nE 'def session_topology' src/substrate/topologies/session/__init__.py` shows a signature with only `config` (no `driver`, `tools`, … parameters).
- `grep -rnE 'session_topology\([^)]*driver=' src/substrate/` returns nothing.
- `substrate_boundary.py` builds a `SessionConfig` inside its `session_topology` wrapper.

### Command exit codes
- substrate: `.venv/bin/python -m pytest -m "not realmodel" -q` returns 0; `.venv/bin/python -m pytest tests/test_golden_master_18_360.py` byte-identical; `.venv/bin/python -m mypy` clean; `.venv/bin/lint-imports` 2 kept.
- substrate-ui (from `../substrate-ui`): build-table 1–7 return 0 — `uv run --project ../substrate ruff check .`, `ruff format --check .`, `PYTHONPATH=. uv run --project ../substrate python scripts/gen_kinds.py --check`, `npm run build`, `npm run test:unit`, `npx tsx harness/vm_smoke.ts`, `npm run test:py`.

## observation contract

- The golden master and every session record byte-identical.
- substrate's full non-realmodel suite green.
- substrate-ui's build-table 1–7 green (its `server.py`/`gen_kinds.py`/tests still build sessions through the boundary wrapper).

## done criteria

`session_topology(config: SessionConfig)` — one argument, no keyword path; substrate-ui's boundary wraps it to keep its callers unchanged; records byte-identical; both repos' gates green.

## notes

Grade each command once; no loop sweeps. If either repo cannot be held green together, STOP and report the exact split point — do not leave either repo red, do not force it, do not change a record.

## self-review checklist

- [ ] `session_topology(config: SessionConfig)` only; the `if config is None:` block and the `TypeError` guard gone; K266 green (SessionConfig not in the struct namespace).
- [ ] substrate-ui boundary wraps `session_topology` to build `SessionConfig`; `server.py`/`gen_kinds.py`/tests unchanged.
- [ ] Golden master byte-identical; substrate full non-realmodel suite green; mypy + lint green; substrate-ui build-table 1–7 green.
- [ ] Two files; nothing deleted; no new tag; neither repo left red.
```
