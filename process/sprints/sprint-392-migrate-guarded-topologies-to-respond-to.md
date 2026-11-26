# Sprint 392 — migrate the guarded topologies to respond_to (stage 6)

```yaml
---
id: 392
status: closed
status_note: 2026-11-26. MeteredResponder — a narrow Protocol declaring respond_to(ModelRequest)->ModelResponse, not runtime_checkable (capabilities declared at construction per the design). The builder first placed it in protocols.py under a TYPE_CHECKING import of ModelRequest/ModelResponse, which the layer contract rejects (lint-imports: protocols may not import adapters); relocated during grading to adapters/models.py beside the types it names, exported from adapters. Homing the model-call types below protocols so the capability Protocols can rejoin the structural protocols is a later stage-6 step. Base Responder and the rest of adapters/models.py (call_responder, call_responder_metered, the getattr probes) untouched. code_review/__init__.py, applications/best_of_n_verified.py, applications/research_sweep.py migrated: each model-calling param retyped Responder->MeteredResponder, each call_responder_metered(r, prompt) -> reply = await r.respond_to(ModelRequest(prompt=prompt)); text,usage = reply.text,reply.usage; the call_responder_metered import dropped (grep clean). best_of_n_verified keeps Responder imported for its isinstance(verify, Responder) discriminator. Two behavior-neutral ripples forced by the narrowed signatures: fanout_review.py forwards the retyped params (annotations only, no record); and three test files' spy stand-ins (test_best_of_n_verified/research_sweep/fanout_review) gained an async respond_to delegating to their recording respond, the raising stand-ins still raising through respond. Graded via the venv: golden master 19 passed BYTE-IDENTICAL (respond_to derives the same text+word-count ModelUsage as call_responder_metered, so the records did not move), the three topology tests + fanout 33 passed, mypy --strict clean on 78 files. No new tag.
phase: substrate-refactor-model-interface (sequence stage 6)
pass_kind: functional
depends_on: [390, 391]
plan: process/planning/substrate-boundary-and-runbook-2026-11-09/SEQUENCE-2026-11-09-substrate-refactor.md
---
```

## scope

Replace Conditional with Polymorphism at the first call sites: move three topologies off `call_responder_metered` onto the adapter's own `respond_to`. Scope is bounded to the three application topologies that hold a committed `ci_mode` record in the golden master — `code_review`, `best_of_n_verified`, `research_sweep` — so byte-identity is proven directly by `test_golden_master_18_360.py`. `swebench_solver` (no golden-master guard — non-deterministic) and `session` (its call sites interleave with the capability probes) are later cards.

Two changes:

- **`src/substrate/protocols.py`** — add a narrow capability Protocol beside the existing `Responder` (the design's narrow-Protocol shape; one wide Protocol would force every stand-in to implement everything):
  ```python
  class MeteredResponder(Protocol):
      async def respond_to(self, request: ModelRequest) -> ModelResponse: ...
  ```
  `ModelRequest`/`ModelResponse` live in `adapters/models.py` (card 390); import them under `TYPE_CHECKING` or re-home the import to avoid a cycle (protocols.py imports only from `.types` today — check and keep the layering). Do NOT change the existing `Responder` Protocol; its widening and the `respond_to`→`respond` convergence are a later card.
- **`code_review/__init__.py`, `applications/best_of_n_verified.py`, `applications/research_sweep.py`** — type each model-calling parameter as `MeteredResponder` (was `Responder`), and replace each `text, usage = await call_responder_metered(r, prompt, system=s)` with `reply = await r.respond_to(ModelRequest(prompt=prompt, system=s)); text, usage = reply.text, reply.usage`. Drop the `call_responder_metered` import. A `call_responder` (non-metered) site becomes `(await r.respond_to(ModelRequest(prompt=prompt, system=s))).text`.

Do NOT touch `call_responder`/`call_responder_metered` in `adapters/models.py` (other callers remain), the `getattr` probes, session, tool_loop, swebench, or the base `Responder`. No new signal tag — `ModelUsage` is unchanged, and byte-identity is the point.

## prerequisites

- 390, 391 (respond_to on every adapter)

## context_files

- `../sdd-kit-3/AGENTS.md` and the whole kit, read in full
- `process/planning/substrate-boundary-and-runbook-2026-11-09/RESEARCH-2026-11-09-substrate-design-and-boundary-r3.md` — "The `Responder` interface" (narrow Protocols; Replace Conditional with Polymorphism; `respond` always carries usage)
- `src/substrate/protocols.py` — the existing `Responder` (:49); the layering rule (imports only `.types`)
- `src/substrate/adapters/models.py` — `ModelRequest`/`ModelResponse`/`respond_to` (:104,118,155), `call_responder_metered` (:797, the behavior being replaced — read it to match exactly)
- `src/substrate/topologies/code_review/__init__.py`, `applications/best_of_n_verified.py`, `applications/research_sweep.py` — the call sites (grep `call_responder`)
- `tests/test_golden_master_18_360.py` (the byte-identity guard — all three topologies are in the 18) and each topology's own test; `process/WORKING_AGREEMENT.md`

## signal contract

### Emits
No new tags. `ModelUsage` produced unchanged (byte-identical records).
### Invariants
- `MeteredResponder` declares exactly `respond_to(ModelRequest) -> ModelResponse`; `protocols.py` keeps its layering (no new heavy import).
- The three topologies call `respond_to`; none imports `call_responder_metered` any longer.
- `call_responder`/`call_responder_metered` in `adapters/models.py`, the `Responder` Protocol, and all other call sites are unchanged.

## artifact contract

### Files created or modified
- `src/substrate/protocols.py`; `code_review/__init__.py`, `applications/best_of_n_verified.py`, `applications/research_sweep.py`.
### Content assertions
- `grep -n 'class MeteredResponder' src/substrate/protocols.py` finds it.
- `grep -rn 'call_responder' src/substrate/topologies/code_review/__init__.py src/substrate/topologies/applications/best_of_n_verified.py src/substrate/topologies/applications/research_sweep.py` returns nothing.
### Command exit codes
- `.venv/bin/python -m pytest tests/test_golden_master_18_360.py` returns 0 — the three records are byte-unchanged (venv, not uv).
- `.venv/bin/mypy --strict src/substrate/topologies/ src/substrate/protocols.py` returns 0.

## observation contract

`pass_kind: functional`.
- The golden master passes: `code_review`, `best_of_n_verified`, `research_sweep` produce byte-identical `ci_mode` records after the swap (same `ModelUsage`, same text, same order).
- Each topology's own test passes (grep its test file).
- Rubber Duck Pass: the model-call frames (`ModelUsage`) are identical; only the call expression changed, not the stream.

## done criteria

The three guarded topologies call `respond_to` through `MeteredResponder`; none imports `call_responder_metered`; the golden master is byte-unchanged; mypy --strict clean; `call_responder` and the base `Responder` untouched.

## self-review checklist
- [ ] `MeteredResponder` added; `Responder` and `call_responder` untouched.
- [ ] Three topologies migrated; no `call_responder` import remains in them.
- [ ] Golden master byte-identical; each topology's test passes; mypy --strict clean; no new tag.
```
