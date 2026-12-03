# Sprint 449 — Join, a named fan-in replacing the round-count arithmetic (stage 9, composition, card 1)

```yaml
---
id: 449
status: pending
phase: substrate-refactor-composition (sequence stage 9 — composition)
pass_kind: architecture
depends_on: [448]
plan: SEQUENCE stage 9; design § "Join" (RESEARCH-...-r4.md:678-685)
---
```

## scope

Stage 9's first piece, the first of the four the stage names (Join, then `on_failure`, the export map, and the solver-topology/placeholder-termination removal — later cards). The design (§ "Join"): `round_done = Join(on=Verdict, key=lambda v: v.round, count=n)`; "`Join` is a View plus a predicate, built on public interfaces." It replaces the fan-in arithmetic — `len(_round_verdicts(ctx, round)) >= n` — that counts a group of events until a count. This card extracts `Join` and converts the clearest caller, `best_of_n`, as the proving ground; later cards convert `research_sweep`, `code_review`, `code_evolution` and `swebench_solver/assemble`.

Fan-in today in `best_of_n/__init__.py`: a trigger on `Verdict` whose `predicate` fires when the current event's round has `n` verdicts in the `"verdicts"` View, and whose `input_builder` passes that round's verdicts on. It appears twice, in two trigger APIs: the `predicate=lambda ctx: len(_round_verdicts(ctx, int(ctx.event.payload["round"]))) >= n` form (`:202`, with `_round_verdicts` `:90` reading `ctx.views["verdicts"].value()`), and the `when=lambda c: len(_round_verdicts_in(c, c.event.round)) >= n` form (`:385`, with `_round_verdicts_in` `:300` over a typed `Ctx[Verdict]`).

- Create `joins.py` (home per the design's module tree — read `RESEARCH-...-r4.md` around the module listing, `joins.py` "Join and the fan-in helpers"; re-export `Join` through `api.py` if the topologies import it there). `Join` is built on the public View + predicate interfaces — do NOT add a kernel primitive (the design: "A primitive would widen the kernel for something the existing pieces can express").
- `Join` holds `on` (the event kind/type it counts), the View it reads, `key` (the grouping function over an event), and `count`. It exposes the predicate — the current event's group has reached `count` — and the group accessor — the events in the current event's group — for both trigger APIs (`ctx.views`/`ctx.event.payload` and the typed `Ctx`). Match whatever `_round_verdicts`/`_round_verdicts_in` returned so the `input_builder` payload is byte-identical.
- Convert both `best_of_n` sites to one `Join` each; delete `_round_verdicts` and `_round_verdicts_in` once no caller remains in the file.

Behaviour-preserving: the trigger fires on the same event with the same `{round, verdicts}` input, so the record — the `judge` ProducerStarted and its input, the `Solved`/`Exhausted`, the `TerminationMatched` — is byte-identical. `best_of_n_verified`'s `ci_mode` record is in the golden master and must not move.

## prerequisites

- 448 (stage 8 complete).

## context_files

Read each in full:
- `../sdd-kit-3/AGENTS.md`. Do NOT read the rest of the kit.
- `process/planning/substrate-boundary-and-runbook-2026-11-09/RESEARCH-2026-11-09-substrate-design-and-boundary-r4.md` — § "Join" (`:678-685`) and the module-tree listing that names `joins.py`.
- `process/planning/substrate-boundary-and-runbook-2026-11-09/SEQUENCE-2026-11-09-substrate-refactor.md` — "### 9. Composition" (`:213`).
- `src/substrate/topologies/best_of_n/__init__.py` IN FULL — `_round_verdicts` (`:90`), the `predicate`/`input_builder` trigger (`:199-209`), `_round_verdicts_in` (`:300`), the `when` trigger (`:385`), and the View named `"verdicts"` (where it is declared).
- `src/substrate/kernel/topology.py` and `src/substrate/api.py` — the `TriggerContext`/`Ctx` types, `b.trigger`'s `predicate`/`when`/`input_builder`, `ctx.views[...].value()`, so `Join` reads the public View interface.
- The best_of_n tests and `tests/test_golden_master_18_360.py` (the `best_of_n_verified` record it pins).

## signal contract

### Emits
No new tag. The record is byte-identical.

### Invariants
- `Join` exists in `joins.py`, built on the View + predicate interfaces (no kernel primitive added); it serves both trigger APIs.
- `best_of_n`'s two fan-in sites use `Join`; `_round_verdicts`/`_round_verdicts_in` are gone; the `judge` trigger fires on the same event with the byte-identical `{round, verdicts}` input.

## artifact contract

### Files modified
- `src/substrate/joins.py` (new; or the design's named home), `src/substrate/api.py` (re-export if needed)
- `src/substrate/topologies/best_of_n/__init__.py`
- the best_of_n tests; `WORKING_AGREEMENT.md` (the `Join` canonical home)

### Content assertions
- `joins.py` defines `Join`; `best_of_n/__init__.py` references `Join` and no longer defines `_round_verdicts`/`_round_verdicts_in`.
- `grep -n 'len(_round_verdicts' src/substrate/topologies/best_of_n/__init__.py` returns nothing.

### Command exit codes
- `.venv/bin/python -m pytest tests/test_golden_master_18_360.py <the best_of_n tests> -q` 0, golden master byte-identical.
- `.venv/bin/python -m pytest -m "not realmodel" -q` 0 failures.
- `mypy` clean; `lint-imports` 2 kept; `ruff` clean.

## observation contract

- A test runs `best_of_n` (or `best_of_n_verified`'s ci_mode) to completion and asserts the `judge` producer fires once per round exactly when the round's `n`th verdict lands, with the `{round, verdicts}` input it had before — the same firing the arithmetic gave, now through `Join`. A unit test on `Join` asserts `.ready` is false at `count-1` and true at `count`, grouped by `key`.
- The golden master's `best_of_n_verified` record is byte-identical.

## done criteria

`Join` is a named fan-in in `joins.py`, built on the View + predicate; `best_of_n`'s round-count arithmetic is gone, both sites use `Join`, and the record is byte-identical; the golden master holds; the suite is green. Later stage-9 cards convert the other four fan-in topologies, then `on_failure`, the export map, and the solver/termination removal.

## notes

Behaviour-preserving: the `judge` trigger must fire on the same `Verdict` event and build the same `{round, verdicts}` input — `Join.group` returns what `_round_verdicts` returned (a `list[dict]` in round order), and `Join.ready` is the same `len >= n`. If the golden master moves, the firing event or the input changed. Do NOT add a kernel primitive; build on `ctx.views` and the predicate. Convert only `best_of_n` this card; leave the other four topologies' fan-in for later cards.

## self-review checklist

- [ ] `Join` in `joins.py`, built on the View + predicate (no kernel primitive); serves both the `predicate`/`ctx` and `when`/typed-`Ctx` APIs.
- [ ] Both `best_of_n` sites use `Join`; `_round_verdicts`/`_round_verdicts_in` deleted; `{round, verdicts}` input byte-identical.
- [ ] A `Join` unit test (ready at count, grouped by key); the `judge`-fires-once-per-round behaviour tested; golden master byte-identical.
- [ ] `WORKING_AGREEMENT.md` records `Join`'s home; full suite + mypy + lint green.
```
