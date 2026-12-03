# Sprint 455 — on_failure, a Producer-failure Decorator, proven on best_of_n_verified (stage 9, composition, card 7)

```yaml
---
id: 455
status: pending
phase: substrate-refactor-composition (sequence stage 9 — composition)
pass_kind: architecture
depends_on: [454]
plan: design § "Failure handling in Producers" (RESEARCH-...-r4.md:687-699)
---
```

## scope

Stage 9's last piece: the failure handling buried in Producer bodies becomes a declared Decorator (design § "Failure handling in Producers", r4:691). SCOPE CORRECTION recorded on the BLACKBOARD: the 57 `# noqa: BLE001` sites are the whole codebase; the Producer bodies that SWALLOW a failure and keep the round going — what this Decorator replaces — are SIX, in three application topologies: `best_of_n_verified.py` (the drafter `:67`, the validator `:107`), `research_sweep.py` (`:137`, `:161`, `:186`), `coding_flow/__init__.py` (`:91`). The others propagate (to `ProducerFailed`, which the kernel handles) or are session/thread/record infrastructure, and are NOT touched. The "K254 retires this" note on four sites is a SEPARATE behaviour change (propagate instead of swallow) — OUT of this card, which only relocates the existing swallow, byte-identical.

This card introduces the `on_failure` Decorator and converts the ONE proving-ground topology, `best_of_n_verified`; a follow-on card converts `research_sweep` and `coding_flow`.

- The bodies do not emit a separate failure event: they catch the model/check call internally, substitute a failure-marked value, and yield the NORMAL event. The drafter (`best_of_n_verified.py:63-69`): `try: reply = await drafter.respond(...); yield reply.usage except Exception as exc: response = f"(draft failed: {type(exc).__name__})"` then `yield Candidate(round, slot, response)`. So on failure NO usage is yielded and the Candidate carries the exception-derived string. The validator (`:93-108`) is the same shape, yielding a `Verdict(passed=False, reason=f"(verify failed: {type(exc).__name__})")`.
- `on_failure` wraps a Producer body's async generator: run the body; if it RAISES, emit the failure event the body would have produced, built by a per-body `emit` callable from the body's input and the exception (it needs `round`/`slot` and `type(exc).__name__`). Any events the body yielded BEFORE raising are passed through (here the body raises at `respond`, before `yield usage`, so none leak — pin this). The body is rewritten to NOT catch — the model call raises — and `on_failure(draft, emit=...)` holds the failure path.
- Shape the Decorator and the `emit` signature from the two bodies (how it receives the input and the exception), built on the public Producer/body interface — like `RateLimitedResponder` wraps a `Responder`. Home per the design's module tree (a failure/composition helper, not `joins.py`).

Behaviour-preserving: the recorded events on a drafter/validator failure are byte-identical — the same `Candidate`/`Verdict` with the same exception-derived `response`/`reason`, and NO `ModelUsage` on the failing call. A Characterization test pins each body's current failure output FIRST, then the Decorator reproduces it.

## prerequisites

- 454 (stage 9 composition; the Fragment is the best-of-N home, `best_of_n_verified` composes it).

## context_files

Read each in full:
- `../sdd-kit-3/AGENTS.md`. Do NOT read the rest of the kit.
- `process/planning/substrate-boundary-and-runbook-2026-11-09/RESEARCH-2026-11-09-substrate-design-and-boundary-r4.md` — § "Failure handling in Producers" (`:687-699`).
- `src/substrate/topologies/applications/best_of_n_verified.py` IN FULL — `_drafter_body`/`draft` (`:63-69`), `_validator_body`/`validate` (`:93-108`), what each yields on success and on failure.
- `src/substrate/adapters/rate_limit.py` — `RateLimitedResponder`, the Decorator-over-a-callable pattern the design cites.
- `src/substrate/declaration.py` / the Producer type — a body is an async generator; the Decorator wraps one.
- `best_of_n_verified`'s tests and `tests/test_golden_master_18_360.py` (its ci_mode record), and any test that drives a drafter/validator failure.

## signal contract

### Emits
No new tag. On a drafter/validator failure the recorded `Candidate`/`Verdict` (and the absence of `ModelUsage`) are byte-identical.

### Invariants
- `on_failure` exists (a Decorator over a Producer body), built on the public body interface; `best_of_n_verified`'s drafter and validator use it and no longer catch the model/check call inline.
- A failing drafter still yields a `Candidate(response="(draft failed: <ExcType>)")` with no usage; a failing validator still yields a `Verdict(passed=False, reason="(verify failed: <ExcType>)")`; the round still gets n candidates/verdicts and does not stall.

## artifact contract

### Files modified
- the `on_failure` home (new or a composition module), `src/substrate/topologies/applications/best_of_n_verified.py`
- the on_failure unit test + the best_of_n_verified failure characterization test; `WORKING_AGREEMENT.md` (the `on_failure` home)

### Content assertions
- `on_failure` is defined and wraps a Producer body; `best_of_n_verified.py`'s drafter/validator call `on_failure(...)` and have no inline `try/except` around the model/check call.
- `grep -n 'draft failed\|verify failed' best_of_n_verified.py` shows the string in the `emit` path, not an inline except.

### Command exit codes
- `.venv/bin/python -m pytest tests/test_golden_master_18_360.py <the best_of_n_verified tests> -q` 0, golden master byte-identical.
- `.venv/bin/python -m pytest -m "not realmodel" -q` 0 failures.
- `mypy` clean; `lint-imports` 2 kept; `ruff` clean.

## observation contract

- A characterization test drives a drafter whose `respond` raises and asserts the recorded output is exactly `Candidate(round, slot, response="(draft failed: <ExcType>)")` with NO `ModelUsage`, and the round still reaches n candidates; the same for the validator → `Verdict(passed=False, reason="(verify failed: <ExcType>)")`. The test passes against the old inline-catch body AND the new `on_failure` body (same bytes).
- A unit test on `on_failure`: a body that raises mid-generator emits the `emit` event and swallows; a body that succeeds is passed through unchanged; events yielded before a raise are not lost.
- The golden master's `best_of_n_verified` record is byte-identical.

## done criteria

`on_failure` is a declared Decorator over a Producer body; `best_of_n_verified`'s drafter and validator use it instead of an inline swallow; a failing drafter/validator still emits its failure `Candidate`/`Verdict` with no usage and the round does not stall; byte-identical records; the golden master holds; the suite is green. A follow-on card moves `research_sweep` (3 sites) and `coding_flow` (1) onto `on_failure`; `on_failure` then completes stage 9's Work.

## notes

Behaviour-preserving: the failure event must be byte-identical — the same `Candidate`/`Verdict`, the same exception-derived string (`type(exc).__name__`), and NO `ModelUsage` on the failing call (today's `yield usage` runs only after a successful `respond`). If a `ModelUsage` appears on a failing call, the Decorator is yielding the body's pre-raise events wrongly. This is a behaviour-PRESERVING relocation, NOT the K254 retirement (propagate-instead-of-swallow) — do not change whether a failure keeps the round going. Pin the behaviour with the characterization test before extracting.

## self-review checklist

- [ ] `on_failure` defined (Decorator over a Producer body, public interface); `best_of_n_verified` drafter/validator use it, no inline catch of the model/check call.
- [ ] Failing drafter → `Candidate(response="(draft failed: <ExcType>)")`, no usage; failing validator → `Verdict(passed=False, reason="(verify failed: <ExcType>)")`; round reaches n and does not stall.
- [ ] Characterization test passes old-inline AND new-on_failure with the same bytes; `on_failure` unit test (raise→emit, success→passthrough, pre-raise events kept).
- [ ] K254 retirement NOT done here; golden master byte-identical; `WORKING_AGREEMENT.md` records the home; full suite + mypy + lint green.
```
