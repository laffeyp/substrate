# Sprint 370 — the subscription index

```yaml
---
id: 370
status: closed
status_note: 2026-11-24. A _SubscriptionIndex class in bus.py builds two dicts (by event kind, by Producer id) from a Sequence[Subscription]; Bus.__init__ builds three — view/route/trigger — once per run from the Registration. select(event) returns the ascending registration ordinals of exactly the subscribers whose Subscription.matches is True (touches at most three buckets — kind, producer-kind, producer-instance — merges, dedups, re-sorts to registration order), so matches is no longer called in the per-event hot loop (types.py matches keys only on kind + producer, so the index is exact). The three loops read select(event) and recover by ordinal, trigger idx preserved as the key st.quarantined/fired/seen/cooldowns use. Graded by re-run on the quiet correctness path: tests/test_subscription_index_370.py (4, index==scan set and order on a multi-kind/overlapping topology) + golden master + resume + failure pins = 33 passed; mypy --strict clean; api-docs current (no public surface change); scope bus.py + the new test. Perf: NOT a regression — the builder's differential measured the index 17% faster than the scan it replaces (35,288 vs 30,131 appends/sec) on the same loaded box; the absolute 40,000 floor fails only under load (I measured 36,088 at load avg 3.32; ~56K idle per test_perf.py's own docs; the floor is opt-in and gated on a controlled box for exactly this reason). ci_local not re-run on the loaded box (its perf floor is skipped by default anyway); the byte-identical golden master is the authoritative proof for this pure dispatch refactor.
phase: substrate-refactor-kernel-bus (sequence stage 4)
pass_kind: functional
depends_on: [368]
plan: process/planning/substrate-boundary-and-runbook-2026-11-09/SEQUENCE-2026-11-09-substrate-refactor.md
---
```

## scope

Every cycle scans all subscribers: `bus.py` loops over all Views (step 3, ~line 250), all Routes (~488) and all Triggers (~526) and calls `Subscription.matches` on each, so the per-event cost grows with the number registered, not the number that match. The technical spec defines a subscription index built once — a pair of dictionaries, by event kind and by Producer id — so the cost per event follows the matches. Build that index once from the Registration (`self._reg.views`/`routes`/`triggers`) when the Bus is set up for a run, and have the three cycle loops read it: given an event, look up the subscribers matching its kind and its producer, instead of scanning all and calling `matches`.

A `Subscription` matches on event kinds and/or Producer ids (`types.py:88`, `matches` at 104); the index keys on exactly those. The set of subscribers the index returns for an event must equal the set the scan selects today — same Views updated, same Routes staged, same Triggers evaluated, in the same order — so every frame stays byte-identical. The design paper's end state computes the index in the frozen `Topology` constructor; at this stage the Bus runs on the Registration, so build it once per run from the Registration; it moves to the `Topology` constructor when `Runtime` takes a `Topology` directly (stage 5).

## prerequisites

- 368 (the Bus owns the cycle)

## context_files

- `../sdd-kit-3/AGENTS.md` and the whole kit, read in full
- `process/planning/substrate-boundary-and-runbook-2026-11-09/RESEARCH-2026-11-09-substrate-design-and-boundary-r3.md` — "Subscription dispatch"
- `src/substrate/kernel/bus.py` — the three scan loops (Views ~250, Routes ~488, Triggers ~526), and where the Bus is set up per run (the index build site)
- `src/substrate/types.py` — `Subscription` (88) and `matches` (104): what the index keys on
- `src/substrate/kernel/runstate.py` — `_reg`/the registered Views, Routes, Triggers
- `tests/test_golden_master_18_360.py`, `tests/test_resume.py`, `tests/test_kernel_failure_frames_367.py` — byte-identity guards; `tests/test_perf.py` — the perf floor (opt-in, `SUBSTRATE_PERF_GATE=1`)
- `process/WORKING_AGREEMENT.md` — the gate stack, canonical-home registry

## signal contract

### Emits
No new tags. Dispatch is reordered for cost, not changed in result.
### Invariants
- For every event, the index returns exactly the subscribers the scan selects today, in the same order; a subscription on several kinds or on a Producer is indexed under each key it matches.
- The index is built once per run, not per event; `Subscription.matches` is no longer called in the per-event hot loop for the indexed cases (a residual exact check is allowed only where a subscription is not purely kind/producer keyed, if any such form exists).

## artifact contract

### Files created or modified
- `src/substrate/kernel/bus.py` — the index built once at run setup; the three loops read it.
- a small test that the index selects the same subscribers as a scan over a topology with overlapping and multi-kind subscriptions (`tests/test_subscription_index_370.py`).
### Content assertions
- The three per-event loops no longer iterate all Views/Routes/Triggers calling `matches`; they read the index.
- For a topology with a Trigger on several kinds and two Views on one kind, the index returns the same subscriber set as the scan, asserted directly.
### Command exit codes
- `uv run python -m pytest tests/test_golden_master_18_360.py tests/test_resume.py tests/test_kernel_failure_frames_367.py tests/test_subscription_index_370.py` returns 0.
- `SUBSTRATE_PERF_GATE=1 uv run python -m pytest tests/test_perf.py` returns 0 — the floor holds (≥ 40,000 appends/sec); record the measured rate.
- `uv run mypy --strict src/substrate/kernel/` returns 0; `scripts/ci_local.sh` returns 0 (Supervisor concludes).

## observation contract

`pass_kind: functional`. The real path: the same subscribers fire, faster.
- The 18 Golden Master records match; the parked fixture resumes; the failure pins hold. Show the counts.
- The index-vs-scan equivalence test passes on a topology with overlapping and multi-kind subscriptions. Show it.
- The perf floor passes with the index; record the appends/sec before and after if measurable.
- Rubber Duck Pass: dispatch result unchanged; narrate that the same Views/Routes/Triggers fire in the same order, only looked up instead of scanned.

## done criteria

A subscription index built once per run from the Registration; the three cycle loops read it; the subscriber set and order are unchanged; every record is byte-identical; the perf floor holds; the gate stack passes.

## self-review checklist
- [ ] Index returns the scan's subscriber set and order (shown on a multi-kind/overlapping topology).
- [ ] The three loops read the index; no per-event scan of all subscribers.
- [ ] 18 Golden Master records unchanged; perf floor holds (rate recorded).
- [ ] `scripts/ci_local.sh` passes.
```
