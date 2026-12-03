# Sprint 456 — research_sweep and coding_flow move to on_failure (stage 9, composition, card 8)

```yaml
---
id: 456
status: pending
phase: substrate-refactor-composition (sequence stage 9 — composition)
pass_kind: architecture
depends_on: [455]
plan: design § "Failure handling in Producers"; completes stage 9's on_failure Work
---
```

## scope

The `on_failure` follow-on: convert the four remaining swallow-and-emit producer bodies to the `on_failure` Decorator sprint 455 introduced. All four are the SAME single-event shape best_of_n_verified used — the body catches its model/reader call inline, substitutes a failure string into a local, and yields the NORMAL event — so the single-event `emit(inp, exc)` closure works for each; no new Decorator shape is needed.

- `research_sweep.py`: the reader (`:137`, `except: note = "(read failed: <ExcType>)"` → `yield Finding(index, source, note)`), the critic (`:161`, `note = "(critic failed: <ExcType>)"` → `yield Gaps(note)`), the synthesizer (`:186`, `text = "(synthesis failed: <ExcType>)"` → `yield Synthesis(text)`). Each yields `usage` only after a successful `respond`, so on failure there is no `ModelUsage`.
- `coding_flow/__init__.py` (`:91`): `except: yield Candidate(round, slot, response=f"[model call failed: {describe_error(exc)}]"); return`. NOTE it uses `describe_error(exc)`, NOT `type(exc).__name__` — its emit closure reproduces that exact string. The body yields nothing before `respond`, so on failure only the failure `Candidate` is emitted.
- Rewrite each body to NOT catch — the model/reader call raises — and return `on_failure(body, emit=<per-body closure>)`, the closure building the body's failure event from the input (`index`/`source`, `round`/`slot`, the findings) and the exception. Each closure reproduces that body's exact failure event and string.

Behaviour-preserving: each body's recorded failure event is byte-identical — the same `Finding`/`Gaps`/`Synthesis`/`Candidate`, the same failure string (`type(exc).__name__` for research_sweep, `describe_error(exc)` for coding_flow), and NO `ModelUsage` on the failing call. A characterization test pins each body's current failure output FIRST, as in 455. K254 retirement (propagate-instead-of-swallow) is OUT — the swallow is only relocated.

## prerequisites

- 455 (`on_failure` in `src/substrate/failure.py`; the characterization idiom; the single-event `emit(inp, exc)` shape proven on best_of_n_verified).

## context_files

Read each in full:
- `../sdd-kit-3/AGENTS.md`. Do NOT read the rest of the kit.
- `src/substrate/failure.py` (the `on_failure` from 455) and `src/substrate/topologies/applications/best_of_n_verified.py` (its two converted bodies + their emit closures, as the pattern).
- `src/substrate/topologies/applications/research_sweep.py` IN FULL — the reader (`:128-140`), critic (`:155-168`), synthesizer (`:170-190`) bodies.
- `src/substrate/topologies/coding_flow/__init__.py` — the candidate body (`:82-100`), and `describe_error`.
- research_sweep's and coding_flow's tests and `tests/test_golden_master_18_360.py` (research_sweep's ci_mode record).

## signal contract

### Emits
No new tag. Each body's failure event (and the absence of `ModelUsage`) is byte-identical.

### Invariants
- The reader, critic, synthesizer (research_sweep) and the candidate body (coding_flow) use `on_failure`; none catches its model/reader call inline.
- A failing reader still yields `Finding(note="(read failed: <ExcType>)")`, critic `Gaps(note="(critic failed: <ExcType>)")`, synthesizer `Synthesis(text="(synthesis failed: <ExcType>)")`, coding_flow `Candidate(response="[model call failed: <describe_error>]")`, each with no usage; the run still reaches its terminal, not a stall.

## artifact contract

### Files modified
- `src/substrate/topologies/applications/research_sweep.py`, `src/substrate/topologies/coding_flow/__init__.py`
- the research_sweep / coding_flow failure characterization tests

### Content assertions
- Neither file has an inline `try/except` around its model/reader call; each body is wrapped by `on_failure`.
- `grep -nE 'read failed|critic failed|synthesis failed|model call failed' src/substrate/topologies` shows the strings in the emit closures, not in an inline except.

### Command exit codes
- `.venv/bin/python -m pytest tests/test_golden_master_18_360.py <research_sweep/coding_flow tests> -q` 0, golden master byte-identical.
- `.venv/bin/python -m pytest -m "not realmodel" -q` 0 failures.
- `mypy` clean; `lint-imports` 2 kept; `ruff` clean.

## observation contract

- A characterization test drives each body with a raising `respond` and asserts the exact failure event (the right `Finding`/`Gaps`/`Synthesis`/`Candidate`, the right string, NO `ModelUsage`); it passes against the old inline-catch body AND the new `on_failure` body with the same bytes. A topology test confirms the sweep still finalises (critic/synthesizer fire) and coding_flow's round still reaches n on a drafter failure.
- The golden master's research_sweep record is byte-identical.

## done criteria

research_sweep's three bodies and coding_flow's candidate body use `on_failure`; no inline catch of a model/reader call remains in either; each failure event (and no-usage) is byte-identical; the run still reaches its terminal; the golden master holds; the suite is green. `on_failure` is then applied to all six swallow-and-emit producer bodies, and stage 9's Work is complete.

## notes

Behaviour-preserving: coding_flow uses `describe_error(exc)`, research_sweep uses `type(exc).__name__` — reproduce EACH exactly in its emit closure. No `ModelUsage` on a failing call (the `yield usage` runs only after a successful `respond`). This is the relocation, NOT the K254 retirement — a failure still keeps the run going. Pin with the characterization test before extracting. If any body needs a multi-event emit (it should not — each yields exactly one failure event), STOP and report rather than widening `on_failure`.

## self-review checklist

- [ ] research_sweep reader/critic/synthesizer and coding_flow candidate use `on_failure`; no inline catch of the model/reader call in either file.
- [ ] Each failure event byte-identical incl. its string (`type(exc).__name__` vs `describe_error`) and no usage; run still reaches its terminal (tested).
- [ ] Characterization test passes old-inline AND new-on_failure with the same bytes for all four; single-event `emit` sufficed.
- [ ] K254 retirement NOT done; golden master byte-identical; full suite + mypy + lint green.
```
