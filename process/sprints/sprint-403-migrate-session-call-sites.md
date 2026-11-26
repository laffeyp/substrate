# Sprint 403 — migrate session's call_responder sites to respond_to (stage 6 redo)

```yaml
---
id: 403
status: closed
status_note: 2026-11-26. Builder read the full SDD kit (named the files). Session's two call_responder_metered sites (598 driver_command path, 792 non-streaming prompt path) migrated to reply = await driver.respond_to(ModelRequest(...)); reply_text, usage = reply.text, reply.usage. Import block dropped call_responder_metered and the now-unused Responder, added MeteredResponder + ModelRequest; the :881 docstring reworded off the function name so grep is clean. Driver-typing decision (agent-resolved): MeteredResponder, NOT _MeteredSeam — grepped the file, session calls no driver.respond/arespond anywhere; the only direct driver calls are achat_tools(_metered)/astream/stream_format/name/command, all already isinstance-narrowed on the capability Protocols, none touching the base respond seam. Both _model_factory's driver param and the public session_topology driver param retyped Responder→MeteredResponder (the latter feeds the former). Public signature change noted (session_topology(driver: MeteredResponder)) — the session-stage change the SEQUENCE's substrate-ui boundary absorbs; substrate-ui untouched; internal callers typecheck (runs/build.py and review.py pass Any; ci.py passes DeterministicResponder which satisfies the Protocol). No test double needed respond_to (the graded tests drive DeterministicResponder/ci_session_topology, which has it). Graded via the venv: 25 passed (golden master byte-identical + session e2e, no realmodel), mypy --strict clean on 77 files, lint-imports 2 kept/0 broken; call_responder in adapters/models.py and protocols.py untouched. Only session/__init__.py changed.
phase: substrate-refactor-model-interface (sequence stage 6)
pass_kind: functional
depends_on: [395, 396, 401, 402]
plan: process/planning/substrate-boundary-and-runbook-2026-11-09/SEQUENCE-2026-11-09-substrate-refactor.md
---
```

## scope

Migrate session's two `call_responder_metered` call sites onto `respond_to`, the last call sites in the stage:

- `session/__init__.py:598` — `reply_text, usage = await call_responder_metered(driver, str(driver_text))` → `reply = await driver.respond_to(ModelRequest(prompt=str(driver_text))); reply_text, usage = reply.text, reply.usage`.
- `session/__init__.py:792` — `reply_text, usage = await call_responder_metered(driver, prompt, system=system_text)` → `reply = await driver.respond_to(ModelRequest(prompt=prompt, system=system_text)); reply_text, usage = reply.text, reply.usage`.

Drop the `call_responder_metered` import. Type `driver` so `respond_to` resolves: `driver` is a model driver that now needs `respond_to`. Check whether any session path also calls `driver.respond`/`arespond` directly — if NOT, retype `driver: MeteredResponder` (from `substrate.adapters`); if session also needs the base `respond`, use the module-internal `_MeteredSeam` pattern (card 396) or widen minimally. Record which. `session_topology`'s public `driver` parameter changes type from `Responder` to the metered type; this is the session-stage signature change the SEQUENCE's substrate-ui boundary absorbs — note it, do not touch substrate-ui.

Do NOT remove `call_responder`/`call_responder_metered` from `adapters/models.py` (card 404 — other internal callers may remain until then), the base `Responder`, or `protocols.py`. No new signal tag. Byte-identity: `respond_to` equals `call_responder_metered` (card 395), so the records are unchanged.

## prerequisites

- 395, 396 (respond_to, MeteredResponder), 401, 402 (the probes migrated)

## context_files

- `../sdd-kit-3/AGENTS.md` and the whole kit, read IN FULL
- `src/substrate/adapters/models.py` — `MeteredResponder`, `ModelRequest`, `respond_to`, `call_responder_metered`, `_MeteredSeam`
- `src/substrate/topologies/session/__init__.py` — the two call sites (598, 792) and how `driver` is used elsewhere (isinstance checks, `.respond`?)
- `src/substrate/topologies/code_review/__init__.py` (the migration pattern)
- `tests/test_golden_master_18_360.py` (session's record), `tests/test_session_topology_e2e.py`; `process/WORKING_AGREEMENT.md`

## signal contract

### Emits
No new tags. `ModelUsage` produced unchanged.
### Invariants
- Session's two sites call `driver.respond_to(ModelRequest(...))`; `session/__init__.py` no longer imports `call_responder_metered`.
- The driver param is typed so `respond_to` resolves statically; the session isinstance checks (DeterministicResponder, ToolCallingResponder, etc.) still narrow.
- `call_responder`/`call_responder_metered` in `adapters/models.py`, the base `Responder`, and `protocols.py` are unchanged.

## artifact contract

### Files created or modified
- `session/__init__.py`; any test double now needing `respond_to`.
### Content assertions
- `grep -n 'call_responder' src/substrate/topologies/session/__init__.py` returns nothing (only the two sites + import existed; the docstring mention at :881 may be reworded).
- `git diff src/substrate/adapters/models.py src/substrate/protocols.py` is empty.
### Command exit codes
- `.venv/bin/python -m pytest tests/test_golden_master_18_360.py tests/test_session_topology_e2e.py -m "not realmodel"` returns 0 (venv, not uv; NO realmodel).
- `.venv/bin/mypy --strict src/substrate/topologies/` returns 0.
- `.venv/bin/lint-imports` reports contracts kept.

## observation contract

`pass_kind: functional`.
- The golden master passes: session's `ci_mode` record is byte-unchanged (the CI driver is `DeterministicResponder`, whose `respond_to` equals `call_responder_metered` by card 395).
- The session e2e tests pass (non-realmodel).
- Rubber Duck Pass: the `ModelUsage` frames are identical; only the call expression changed.

## done criteria

Session's two call sites call `respond_to`; `session/__init__.py` no longer imports `call_responder_metered`; the driver param is typed for `respond_to`; the golden master is byte-identical; mypy + lint-imports clean; `call_responder` in `adapters/models.py` and the base `Responder` untouched.

## self-review checklist
- [ ] Two sites migrated; no `call_responder_metered` import in session.
- [ ] Driver typed for `respond_to`; isinstance checks still narrow; the public signature change recorded.
- [ ] Golden master byte-identical; mypy + lint-imports clean; `adapters/models.py` and `protocols.py` unchanged; no new tag.
```
