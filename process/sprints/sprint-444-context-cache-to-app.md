# Sprint 444 — the driver-context cache moves to a passed DriverContextCache (stage 8, wave C, card C2)

```yaml
---
id: 444
status: pending
phase: substrate-refactor-tools (sequence stage 8, wave C — process-wide tables)
pass_kind: architecture
depends_on: [443]
plan: process/planning/2026-12-02-refactor-stage8-tools/ (round 2)
---
```

## scope

The second process-wide table to its owner. `transcript.py` holds a module-global `_context_cache: dict[tuple[str, str], tuple[float, int]]` (`:68`), keyed by `(responder_class, model_tag)` with a 60s TTL, read and written only inside `resolve_driver_context` (`:122`, the get at `:160`, the set at `:169`). It caches a driver's advertised context-token count so a cluster of session opens on one model make a single `/api/show` call. Move it into a `DriverContextCache` object the caller holds and passes.

OWNER (agent-resolved, recorded on BLACKBOARD): the cache is keyed by driver/model and is cross-session by design, so it is driver-introspection data, not a per-session table. Its owner is the daemon's long-lived `App` (substrate-ui `server.py:135`, the one per-process object spanning session opens), not the per-session `SessionRegistry`. `App` holds one `DriverContextCache`; the two daemon call sites pass it.

- Follow the design's recipe (§ Process-wide tables): Encapsulate Variable → Move Field → Replace Query with Parameter. Add `class DriverContextCache` to `transcript.py` (home beside `resolve_driver_context`): it owns `self._entries: dict[tuple[str, str], tuple[float, int]]` and encapsulates the get/TTL-check/set — e.g. `get(key, clock) -> int | None` and `put(key, clock, value)`, or a single `resolve(key, clock, compute)` — keeping the 60s TTL and the exact expiry semantics.
- `resolve_driver_context(driver_name, responder, *, config_path=None, now=None, cache: DriverContextCache)` takes the cache (required keyword) and uses it where it used `_context_cache`. `resolve_driver_context_tokens` (`:182`) forwards the `cache`.
- substrate-ui `server.py`: `App` gains a `DriverContextCache` field (one per App); the two `resolve_driver_context(...)` call sites (`:986`, `:1064` in `_run_driver`) pass `app.<cache>`. Trace the exact field placement (where `App`'s other long-lived state is set) and that both call sites have `app` in scope; if `:986`'s enclosing function lacks `app`, thread it from its caller.
- Delete the module-global `_context_cache`.

Behaviour-preserving: one cache per daemon, keyed and TTL'd identically, shared across that daemon's session opens exactly as the module global was (one daemon per process). Tests build their own `DriverContextCache`. The record is untouched (the cache is a probe optimization, never emitted).

## prerequisites

- 443 (C1: the SemaphorePool pattern — a table into an object the caller holds and passes).

## context_files

Read each in full:
- `../sdd-kit-3/AGENTS.md`. Do NOT read the rest of the kit.
- `process/planning/2026-12-02-refactor-stage8-tools/{ROADMAP,REQUIREMENTS,BREAKDOWN}-2026-12-02-stage8-tools-r2.md`.
- `src/substrate/topologies/session/transcript.py` — `_context_cache` (`:68`), `resolve_driver_context` (`:122-172`), `resolve_driver_context_tokens` (`:174-182`), the TTL constant.
- `../substrate-ui/server.py` — `class App` (`:135`) and where its long-lived fields are set (`install_registry` `:176`), the `resolve_driver_context` call sites (`:986`, `_run_driver` `:1055-1064`), the `App` construction.
- `src/substrate/topologies/session/__init__.py` (the `resolve_driver_context*` re-exports) and any substrate caller of `resolve_driver_context_tokens`.
- The transcript / context-budget tests: grep `resolve_driver_context` in `tests` (both repos) and read each.

## signal contract

### Emits
No new tag. The record is untouched.

### Invariants
- `_context_cache` module global is gone; `DriverContextCache` owns the dict; `resolve_driver_context` takes it as a required keyword and `resolve_driver_context_tokens` forwards it.
- `App` holds one `DriverContextCache`; both daemon call sites pass it; one daemon shares one cache across its session opens.
- The 60s TTL, the expiry check and the `CONTEXT_SOURCE_PROBED`/`_FIXED` outcomes are unchanged; no module-global mutable cache remains; tests isolate with their own cache.

## artifact contract

### Files modified
- `src/substrate/topologies/session/transcript.py`, `src/substrate/topologies/session/__init__.py` (if the export signature changes)
- `../substrate-ui/server.py`
- the transcript/context tests in both repos
- `WORKING_AGREEMENT.md` (the canonical-home line for `DriverContextCache`)

### Content assertions
- `grep -rn '_context_cache' src/substrate` returns nothing.
- `transcript.py` defines `class DriverContextCache`; `resolve_driver_context`'s signature has a `cache` keyword; `App` has a `DriverContextCache` field.

### Command exit codes
- `.venv/bin/python -m pytest -m "not realmodel" -q` (substrate) 0 failures.
- substrate-ui: `../substrate/.venv/bin/python -m pytest tests/ -m "not realmodel" -q` 0 failures.
- `mypy` clean; `lint-imports` 2 kept; `ruff` clean (both repos).

## observation contract

- A test resolves the same `(driver_class, model_tag)` twice through one `DriverContextCache` and asserts the underlying probe (`responder.context_tokens()`) runs ONCE within the TTL and again after it expires (drive `now`), exactly as the module global gave. A second cache does not see the first's entry (isolation, what the module global lacked).
- The existing context-budget tests stay green; `CONTEXT_SOURCE_PROBED` vs `_FIXED` vs the CLI fallback are unchanged.

## done criteria

The driver-context cache lives in a `DriverContextCache` the daemon's `App` holds and passes to `resolve_driver_context`; the module global is gone; one daemon shares one cache; the TTL and source outcomes are unchanged; tests isolate with their own cache; both repos' suites green. C3 then moves `_CHANNELS` (the per-session MCP channels) to the session service.

## notes

Behaviour-preserving: the TTL and the probe-once-within-window behaviour are the thing to protect — the cache computes the value once per key per window and reuses it. Do not change the `/api/show` probe or the CLI fallback. `now` (the injected clock) still drives expiry in tests. If `:986`'s function lacks `app`, thread the cache from the caller rather than reintroducing a module default. Grep both repos for every `resolve_driver_context*` caller.

## self-review checklist

- [ ] `DriverContextCache` owns the dict; `_context_cache` deleted; `resolve_driver_context`/`_tokens` take and forward `cache`.
- [ ] `App` holds one cache; both call sites pass it; probe-once-per-window + TTL + source outcomes unchanged (tested); two caches isolated (tested).
- [ ] `grep '_context_cache' src/substrate` empty; `WORKING_AGREEMENT.md` records the home; both repos' suites + mypy + lint green.
- [ ] Record untouched; no module-global cache or default remains.
```
