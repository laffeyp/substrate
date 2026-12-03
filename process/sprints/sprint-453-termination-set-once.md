# Sprint 453 — a termination is set once, never overwritten (stage 9, composition, card 5)

```yaml
---
id: 453
status: pending
phase: substrate-refactor-composition (sequence stage 9 — composition)
pass_kind: architecture
depends_on: [452]
plan: SEQUENCE stage 9 done-when ("no topology overwrites a termination"); design r4:651-655
---
```

## scope

Stage 9's last done-condition: "no topology overwrites a termination" (SEQUENCE stage 9). Today `b.termination` (`kernel/topology.py:359`) is a plain assign — `self._reg.termination = policy` — so a second call silently wins. `session/ci.py:137` relies on that: `_ci_base()(b)` runs `session_topology`, which sets a `pause_await_input` termination, and ci.py then OVERWRITES it with `threshold_count(SESSION_ENDED, 1)` (its comment: "Overwrite session_topology's pause_await_input termination"). The design (r4:653): "Raising an error on a second `b.termination` call would catch the accident"; (r4:655): "Move Statements to Callers — the termination argument and each overwrite move to the code that builds the whole Topology, and Remove Dead Code takes out the placeholders."

- Make `b.termination` RAISE a `RegistrationError` when a run-scoped termination is already set (a second run-scoped call), instead of overwriting. This enforces the done-condition at the builder.
- Fix `session/ci.py` so the CI topology sets its `SESSION_ENDED` termination ONCE, not set-by-`session_topology`-then-overwritten. Thread the termination into the session build — `session_topology` chooses its termination from `SessionConfig` (default `pause_await_input`, the daemon's interactive value; the CI path sets `SESSION_ENDED`) — so no caller overwrites. Keep the FINAL recorded termination policy byte-identical: the daemon's sessions still record `pause_await_input`, the CI run still records `SESSION_ENDED`.
- Verify every other `b.termination` caller sets once under the new guard. `swebench_solve_and_grade` (`assay/swebench_solve_and_grade.py`) already rebuilds the Fragment minus its `RepairSummary` termination and sets its own `GradeResult | quiescence` once (its comment, `:56-59`) — confirm it does not trip the guard; if it does, move its termination to the single build point too. Remove any `termination=api.quiescence()` placeholder argument that exists only to be overwritten (the retired-topology one went with sprint 451; confirm none remains).

Behaviour-preserving: the RECORDED termination policy for every topology is unchanged — the daemon session, the CI run, swebench_solve_and_grade, and every application each record the same final policy as before; only the path by which it is set changes (set once, not overwritten). The golden master's `ci_mode` records pin these policies.

## prerequisites

- 452 (stage 9 composition in focus; the Fragment is the best-of-N home).

## context_files

Read each in full:
- `../sdd-kit-3/AGENTS.md`. Do NOT read the rest of the kit.
- `process/planning/substrate-boundary-and-runbook-2026-11-09/RESEARCH-2026-11-09-substrate-design-and-boundary-r4.md` — the termination-overwrite paragraph (`:651-655`).
- `process/planning/substrate-boundary-and-runbook-2026-11-09/SEQUENCE-2026-11-09-substrate-refactor.md` — "### 9. Composition" done-when.
- `src/substrate/kernel/topology.py` — `b.termination` (`:359`), `self._reg.termination`, `RegistrationError`.
- `src/substrate/topologies/session/ci.py` — `_ci_base`, the overwrite (`:135-137`).
- `src/substrate/topologies/session/__init__.py` — `session_topology`, where it sets the termination, and `SessionConfig` (the config it reads; add the termination choice there).
- `src/substrate/assay/swebench_solve_and_grade.py` — its termination set (`:56-59`, `:94`), to confirm single-set.
- A grep of every `b.termination(` / `.termination(` caller across `src/substrate/topologies` and the assay; `tests/test_golden_master_18_360.py` (the ci_mode records that pin the policies).

## signal contract

### Emits
No new tag. Every topology's recorded termination policy is byte-identical.

### Invariants
- `b.termination` raises `RegistrationError` on a second run-scoped call; no topology sets a termination and then overwrites it.
- `session/ci.py` does not overwrite `session_topology`'s termination; the CI run records `SESSION_ENDED`, the daemon session records `pause_await_input`, each set once.
- Every `b.termination` caller sets at most once; no placeholder `termination=` argument remains that exists only to be overwritten.

## artifact contract

### Files modified
- `src/substrate/kernel/topology.py`, `src/substrate/topologies/session/ci.py`, `src/substrate/topologies/session/__init__.py` (and `session/config.py` if the termination choice is a `SessionConfig` field)
- `src/substrate/assay/swebench_solve_and_grade.py` only if it trips the guard
- the ci / session-topology tests; `WORKING_AGREEMENT.md` if a home changes

### Content assertions
- `b.termination` contains a raise-if-already-set guard; `grep -n 'Overwrite' src/substrate/topologies/session/ci.py` returns nothing.
- `session_topology` sets its termination from the config, not a fixed `pause_await_input` that ci.py overwrites.

### Command exit codes
- `.venv/bin/python -m pytest tests/test_golden_master_18_360.py <the ci/session/swebench tests> -q` 0, golden master byte-identical.
- `.venv/bin/python -m pytest -m "not realmodel" -q` 0 failures.
- `mypy` clean; `lint-imports` 2 kept; `ruff` clean.

## observation contract

- A test builds the CI session topology and asserts its recorded termination policy is `threshold_count(SESSION_ENDED, 1)` set once (no second `b.termination`), and a daemon-shaped session records `pause_await_input` — the same policies as before, now unoverwritten. A test asserts `b.termination` called twice (run scope) raises `RegistrationError`.
- The golden master's ci_mode records (session, swebench, the applications) are byte-identical in their `TerminationMatched`/manifest policy.

## done criteria

`b.termination` raises on a second run-scoped set; no topology sets then overwrites a termination; `session/ci.py` sets `SESSION_ENDED` once through the session build; every caller sets at most once; recorded termination policies byte-identical; the golden master holds; the suite is green. With the fan-in already one definition (`Join`), stage 9's done-when is met; `on_failure` and the `inner_root` typing remain as the stage's Work.

## notes

Behaviour-preserving: the FINAL recorded termination for each topology must not change — set the same policy, once, at the build point. If a golden-master policy moves, the CI/daemon termination choice is threaded wrong. The guard must not break a legitimate single-set — run the whole suite to find any caller that set twice and fix it to set once (do not weaken the guard to allow overwrites). Keep `scope != "run"` still raising as it does today.

## self-review checklist

- [ ] `b.termination` raises on a second run-scoped set; `session/ci.py` no longer overwrites; `session_topology` sets the termination from the config.
- [ ] CI run records `SESSION_ENDED`, daemon session records `pause_await_input`, each set once; no placeholder `termination=` remains.
- [ ] Every `b.termination` caller sets at most once (full suite green under the guard); the twice-call raise is tested.
- [ ] Golden master byte-identical (all ci_mode termination policies unchanged); mypy + lint green.
```
