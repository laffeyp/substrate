# Sprint 450 — the remaining live fan-in topologies move to Join (stage 9, composition, card 2)

```yaml
---
id: 450
status: pending
phase: substrate-refactor-composition (sequence stage 9 — composition)
pass_kind: architecture
depends_on: [449]
plan: SEQUENCE stage 9; design § "Join"
---
```

## scope

Carry the `Join` extracted in sprint 449 to the three other LIVE fan-in topologies. (The fourth site, the `len(_round_verdicts(...)) >= n` in `swebench_solver/assemble.py:671`, is inside the retired 270-line solver topology the design marks for removal — design r4:873; it is DELETED by a later stage-9 card, not converted here.) All three use the typed `when=lambda c` / `input=lambda c` trigger API, which `Join.ready_in`/`group_in` already serve.

- **research_sweep** (`applications/research_sweep.py:243-250`): `when=lambda c: len(c[FINDINGS]) >= n`, `input=lambda c: {"findings": list(c[FINDINGS])}`. Ungrouped — the whole `FINDINGS` View counts. Use `Join(on=Finding, view=FINDINGS, count=n)` with a whole-View key (every event in one group): `when=join.ready_in`, `input=lambda c: {"findings": join.group_in(c)}`.
- **code_review** (`code_review/__init__.py:191-199`): `when=lambda c: len(c[CRITIQUES]) >= quorum`, `input=lambda c: {"critiques": list(c[CRITIQUES])}`. The same ungrouped shape: `Join(on=CritiquePosted, view=CRITIQUES, count=quorum)`.
- **code_evolution** (`code_evolution/__init__.py:344-350`): `when=lambda c: sum(1 for f in c[fitness] if f.gen == c.event.gen) >= n`. Grouped by generation: `Join(on=Fitness, view=fitness, key=lambda f: f.gen, count=n)`, `when=join.ready_in`. Its `input=_breed_input` is a named function — read it; if it re-derives the generation's fitnesses (the `f.gen == c.event.gen` filter), have it read `join.group_in(c)` so the one grouping lives in `Join`; if it reads the whole View for another reason, leave that.

For the ungrouped two, `Join`'s key is a whole-View group (one group for all events). If sprint 449's `Join` requires a `key`, give the ungrouped callers a constant key, or add an optional `key` that defaults to the whole View — whichever keeps `Join` built on the public View interface and the record byte-identical; `group_in` must return the View's items in the same order `list(c[VIEW])` gave.

Behaviour-preserving: each trigger fires on the same event with the same input, so the records are byte-identical. `research_sweep`'s `ci_mode` record is in the golden master and must not move; check whether `code_review`/`code_evolution` have golden-master records too and hold them.

## prerequisites

- 449 (`Join` in `joins.py`, `ready`/`group` and `ready_in`/`group_in`; the best_of_n conversion as the pattern).

## context_files

Read each in full:
- `../sdd-kit-3/AGENTS.md`. Do NOT read the rest of the kit.
- `src/substrate/joins.py` (the `Join` from 449) and `src/substrate/topologies/best_of_n/__init__.py` (its converted sites, as the pattern).
- `src/substrate/topologies/applications/research_sweep.py` — the `critique` Trigger (`:243`), the `FINDINGS` View.
- `src/substrate/topologies/code_review/__init__.py` — the `adjudicate` Trigger (`:191`), the `CRITIQUES` View.
- `src/substrate/topologies/code_evolution/__init__.py` — the breeder Trigger (`:344`), `_breed_input`, the `fitness` View.
- `tests/test_golden_master_18_360.py` (which of these three it records) and the tests for the three topologies.

## signal contract

### Emits
No new tag. Records byte-identical.

### Invariants
- research_sweep, code_review and code_evolution each build their fan-in with `Join`; no `len(c[VIEW]) >= n` / `sum(... >= n)` fan-in arithmetic remains in them.
- Each fan-in trigger fires on the same event with the byte-identical input; `Join.group_in` returns the same items in the same order as `list(c[VIEW])`.

## artifact contract

### Files modified
- `src/substrate/topologies/applications/research_sweep.py`, `code_review/__init__.py`, `code_evolution/__init__.py`
- `src/substrate/joins.py` only if a whole-View key needs an optional `key`
- the three topologies' tests; `tests/test_joins_449.py` if the whole-View mode wants a unit test

### Content assertions
- `grep -rnE 'len\(c\[FINDINGS\]\)|len\(c\[CRITIQUES\]\)|sum\(1 for f in c\[fitness\]' src/substrate/topologies` returns nothing.
- Each of the three references `Join`.

### Command exit codes
- `.venv/bin/python -m pytest tests/test_golden_master_18_360.py <the three topologies' tests> -q` 0, golden master byte-identical.
- `.venv/bin/python -m pytest -m "not realmodel" -q` 0 failures.
- `mypy` clean; `lint-imports` 2 kept; `ruff` clean.

## observation contract

- For each topology, a test runs it to the fan-in and asserts the gated producer (critic / judge / breeder) fires once at the nth item with the same input (the findings / critiques / this generation's fitnesses) it had before — the same firing the arithmetic gave, through `Join`. The grouped case (code_evolution) fires once per generation at that generation's nth fitness.
- The golden master records for any of the three stay byte-identical.

## done criteria

research_sweep, code_review and code_evolution build their fan-in with `Join`; the inline count arithmetic is gone from all three; every record is byte-identical; the golden master holds; the suite is green. Only the retired-solver `assemble.py` fan-in remains, to be deleted with that topology; then `on_failure`, the export map, and the removal finish stage 9.

## notes

Behaviour-preserving: `group_in` must return the View's items in the same order `list(c[VIEW])` produced, and `ready_in` the same count test, so the trigger input and firing event do not change. Do NOT touch the `swebench_solver/assemble.py` fan-in — it is deleted with the retired topology, not converted. Keep `Join` on the public View interface; no kernel primitive. If a golden-master record moves, the firing or input changed — diff it.

## self-review checklist

- [ ] research_sweep, code_review, code_evolution each use `Join`; no `len(c[VIEW]) >= n`/`sum(...)>=n` fan-in left; `assemble.py` untouched.
- [ ] Each trigger fires on the same event with byte-identical input; `group_in` order matches `list(c[VIEW])`.
- [ ] Golden master byte-identical for any recorded topology; the grouped (code_evolution) and ungrouped (research_sweep/code_review) cases tested.
- [ ] `Join` stays on the public View interface (no kernel primitive); full suite + mypy + lint green.
```
