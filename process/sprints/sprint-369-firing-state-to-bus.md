# Sprint 369 — firing state moves to the Bus

```yaml
---
id: 369
status: closed
status_note: 2026-11-24. Once and PerKey are now msgspec frozen Structs with no mutable field (Once has none; PerKey keeps only fn, its key function — config, not run state); admit(event, append_index, fired, seen, idx) reads/writes the per-run state. RunState gained fired: set[int] and seen: dict[int, set[bytes]] beside trigger_match_count/trigger_last_fired_match, same per-run/per-resume freshness, keyed by trigger idx (the existing key). bus.py's Evaluate-Triggers step passes st.fired/st.seen to admit; cooldown-before-admit ordering preserved (a suppressed cycle never consumes PerKey's seen-set). declaration.py's _fresh_policy dodge removed — the frozen description is reusable, so the translation passes policy=t.policy straight through (this file touched beyond the named three because the dodge lived here and the _fn→fn rename forced it). The tech-spec rebuild-from-record-by-trigger_id is logged in-code, not done. Graded by re-run on a quiet box: grep self._fired/_seen → none; Once/PerKey setattr raises; golden master + resume + run-twice + failure pins 37 passed 1.2s (run-twice now fires both times because the Bus keeps the state); mypy --strict clean 10 files; scope the four files. ci_local's one real failure, consistent across all three envs, was test_api_docs_cover_the_surface: making Once/PerKey frozen Structs changed their public surface (Once() lost its -> None and is "Stateless by construction"; PerKey(fn) changed shape, "the dedup state lives on the Bus"), so docs/api.md was stale — regenerated with scripts/gen_api_docs.py, now passes. The other ci_local failures were env-1-only thrash (that env took 34 minutes): test_assay_realmodel, five test_background_commands_103, test_coding_gate — process/model tests, green on a quiet box.
phase: substrate-refactor-kernel-bus (sequence stage 4)
pass_kind: functional
depends_on: [368]
plan: process/planning/substrate-boundary-and-runbook-2026-11-09/SEQUENCE-2026-11-09-substrate-refactor.md
---
```

## scope

`Once` stores `_fired` on itself and `PerKey` stores `_seen` on itself (`src/substrate/kernel/triggers.py`). Those objects live in the declaration, so a declaration cannot be a reusable frozen value — a second run reuses the same `Once`/`PerKey` and inherits stale state. (Card 365's `Topology.__call__` dodges this by re-running the translation each run, which builds fresh policy objects; this card removes the dodge.) Move the state to the Bus: `Once()` and `PerKey` become frozen descriptions with no mutable field, and the Bus holds the per-run firing state keyed by Trigger — a `fired` set for `Once`, a `seen` map for `PerKey` — exactly as it already holds `trigger_match_count` and `trigger_last_fired_match` per run in `RunState`. A View declaration that holds accumulated state becomes a factory the Bus calls once per run, as the design paper's `View.make` does, if any View keeps state on the declaration today.

Firing state stays fresh per run and per resume, as it is today. The technical spec describes rebuilding it from the record keyed on `trigger_id`; that difference between code and spec is logged and left to its own change, not done here. This is a pure refactor: every recorded frame is byte-identical.

## prerequisites

- 368 (the Bus owns the cycle and the per-run state home)

## context_files

- `../sdd-kit-3/AGENTS.md` and the whole kit, read in full
- `process/planning/substrate-boundary-and-runbook-2026-11-09/RESEARCH-2026-11-09-substrate-design-and-boundary-r3.md` — "Run state in firing policies and Views", and "Test rewrite of the ensemble topology" (the run-twice failure the prototype hit)
- `src/substrate/kernel/triggers.py` — `Once._fired`, `PerKey._seen`, `PerEvent`, `WhileTrue`, the `admit` methods
- `src/substrate/kernel/bus.py` — the cycle's Evaluate-Triggers step, the `admit` call, and `trigger_match_count`/`trigger_last_fired_match` as the model for per-run firing state
- `src/substrate/kernel/runstate.py` — where the per-run firing state is held (`trigger_match_count`, `trigger_last_fired_match`); add the `fired`/`seen` homes beside them (they move onto the Bus with the others at card 372)
- `tests/test_golden_master_18_360.py`, `tests/test_resume.py`, `tests/test_typed_topology_365.py` (the run-twice test), `tests/test_kernel_failure_frames_367.py` — the guards
- `process/WORKING_AGREEMENT.md` — the gate stack, canonical-home registry

## signal contract

### Emits
No new tags. Firing decisions are unchanged; the frames are byte-identical.
### Invariants
- `Once` and `PerKey` carry no mutable field; `admit` reads and writes the per-run state the Bus holds, keyed by Trigger.
- Firing state is fresh per run and per resume; a declaration runs twice with the same result.
- The cooldown ordering (the logical cooldown checked before `admit` so a suppressed cycle does not consume `PerKey`'s seen-set) is preserved.

## artifact contract

### Files created or modified
- `src/substrate/kernel/triggers.py` — `Once`/`PerKey` become frozen descriptions; `admit` takes the per-run state.
- `src/substrate/kernel/bus.py` (and `runstate.py` for the field home) — the Bus holds `fired`/`seen` per run and passes them to `admit`.
### Content assertions
- `grep -nE 'self\._fired|self\._seen' src/substrate/kernel/triggers.py` returns nothing — no mutable firing state on the policy objects.
- `Once` and `PerKey` are frozen (assignment raises).
### Command exit codes
- `uv run python -m pytest tests/test_golden_master_18_360.py tests/test_resume.py tests/test_typed_topology_365.py tests/test_kernel_failure_frames_367.py` returns 0.
- `uv run mypy --strict src/substrate/kernel/` returns 0.
- `scripts/ci_local.sh` returns 0 (Supervisor concludes, perf floor included).

## observation contract

`pass_kind: functional`. The real path: runs and resumes execute identically, and a declaration is now reusable.
- The 18 Golden Master records match; the parked-session fixture resumes; the run-twice test (card 365) still fires both times — now because the Bus keeps the state, not because the translation re-runs. Show the counts.
- Run one shared `Once` declaration twice through the Bus directly (no re-translation) and show the second run fires — the prototype could not.
- Rubber Duck Pass: firing decisions unchanged; narrate that only the home of `_fired`/`_seen` moved, so no frame, order or firing-count changed.

## done criteria

`Once` and `PerKey` hold no run state; the Bus keeps the firing state per run keyed by Trigger; a declaration runs twice and resumes with the same result; every record is byte-identical; the gate stack passes.

## self-review checklist
- [ ] No `_fired`/`_seen` on the policy objects (shown by grep); `Once`/`PerKey` frozen.
- [ ] Run-twice and resume both fire correctly; 18 Golden Master records unchanged.
- [ ] Cooldown-before-admit ordering preserved.
- [ ] `scripts/ci_local.sh` passes.
```
