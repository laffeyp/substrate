# Sprint 409 — SessionConfig for session_topology's body (stage 7, 1/n)

```yaml
---
id: 409
status: closed
status_note: 2026-11-26. Builder read the full SDD kit (named the files) and the whole 2029-line session/__init__.py. SessionConfig (frozen, kw_only=True) created in session/config.py with 32 fields — AST-verified one-per-param against session_topology's 32 keyword-only params (exact set match). CARD CORRECTION: the card prose said "33" twice; the real count is 32 (the card's own enumerated list has 32 too) — my miscount, byte-identity is the real contract and it holds. kw_only=True is required: the params interleave required and defaulted fields, which msgspec rejects without it; it also mirrors session_topology's `*,` signature. UserMessage and RunSpec are TYPE_CHECKING-only string annotations (not runtime imports) because the cycle is real — UserMessage is defined IN session/__init__.py (which imports config), and RunSpec's module (runs/run.py) imports session; a runtime import would cycle. Consequence: SessionConfig is not runtime-introspectable/encodable (msgspec defers forward-ref resolution), which is correct — it is a construction carrier read by attribute, never encoded (golden master byte-identical proves it emits no record bytes); mypy resolves the refs statically. session_topology builds one cfg at the top (after the run preamble, so cfg.first_turn_user_message is correct) and routes its body/closures through cfg.<field>; signature unchanged, module-level factories unchanged. One test edited outside the card's set (resolve-and-record, sound): the K266 SESSION_KINDS parity guard (test_session_prompt_vocabulary_v02.py) now excludes the config module by name, exactly as it already excludes the vocabulary module's non-event RunSession — SessionConfig is a carrier, not an event kind; the full non-realmodel suite caught it (the drift lesson in action). Graded by re-running MYSELF on the full gate: golden master 19 byte-identical; full non-realmodel 1943 passed/0 failed (303s); full realmodel 44 passed/0 failed (322s, Ollama up); mypy --strict 165 files clean; lint-imports 2 kept/0 broken. Stage-7 remaining: migrate the module-level factories onto cfg; TurnState/advance -> View; split session_registry.py; SessionRecord.turns(); then both repos' checks + the packaged-app harnesses.
phase: substrate-refactor-session (sequence stage 7)
pass_kind: functional
depends_on: []
plan: process/planning/substrate-boundary-and-runbook-2026-11-09/SEQUENCE-2026-11-09-substrate-refactor.md
---
```

## scope

Stage 7's first piece: "SessionConfig replaces the 31 parameters." `session_topology` (`session/__init__.py:1155`) takes 33 keyword parameters and threads them through ~30 nested closures. This card introduces the config type and routes the function body through it; the public signature is unchanged, so substrate-ui and every caller are untouched.

Do this:
1. **New file `src/substrate/topologies/session/config.py`** — a frozen `msgspec.Struct` `SessionConfig` with one field per `session_topology` parameter (same name, same type, same default): `driver`, `driver_name`, `driver_context_tokens`, `seed`, `tools`, `per_turn`, `max_turns`, `turn_max_steps`, `session_id`, `workspace_path`, `workspace_shape`, `bundle`, `parent_session_id`, `parent_seq_at_call`, `script`, `driver_headroom_frac`, `first_turn_user_message`, `role`, `role_repo_root`, `parent_context`, `baseline`, `cache_layout`, `memory`, `model_class`, `mcp`, `driver_context_source`, `length`, `tone`, `handoff`, `language`, `run`, `continued_session`. Keep the exact types the signature uses (import the referenced types). A docstring states it is the one carrier of a session's construction parameters (stage 7).
2. **Build it once at the top of `session_topology`**: `cfg = SessionConfig(driver=driver, driver_name=driver_name, …)` from the parameters, with the signature unchanged.
3. **Route the function body through `cfg`**: every read of one of these parameters inside `session_topology`'s body and its nested closures (`_prompt_input`, `_continue_input`, `_turn_message`, `_driver_command_of`, … and the direct uses in the Producer/Trigger/Route wiring) becomes `cfg.<field>`. The module-level factories that take explicit parameter subsets (`_model_factory`, `_session_started_factory`, `_first_message_factory`, `_session_tool_factory`) keep their current signatures and are called with `cfg.<field>` arguments — migrating those factories to take `cfg` is a later card. No behavior changes; this is a field-access substitution.

Do NOT change `session_topology`'s signature, the boundary, any other topology, or the module-level factories' signatures. No new signal tag (the records are byte-identical). Update the canonical-home registry in `WORKING_AGREEMENT.md` with `SessionConfig -> session/config.py`.

## prerequisites

- none (stage 6 closed; session already converted at stage 5)

## context_files

- `../sdd-kit-3/AGENTS.md` and the whole kit, read IN FULL
- `src/substrate/topologies/session/__init__.py` — `session_topology` (`:1155`) and its nested closures, READ IN FULL (it is 2029 lines; read the whole file, no excerpts)
- `src/substrate/topologies/session/ci.py` (the CI driver that also builds the session), `views.py`, `transcript.py` for the types the params use
- `process/WORKING_AGREEMENT.md` (canonical-home registry), `tests/test_golden_master_18_360.py`

## signal contract

### Emits
No new tags. The session's lifecycle records are byte-identical.
### Invariants
- `SessionConfig` is a frozen Struct in `session/config.py` with one field per `session_topology` parameter.
- `session_topology`'s signature is unchanged; it builds a `SessionConfig` and its body reads `cfg.<field>`.
- No module-level factory signature changed; no other topology changed.

## artifact contract

### Files created or modified
- `session/config.py` (new), `session/__init__.py`, `WORKING_AGREEMENT.md`.
### Content assertions
- `session/config.py` defines `class SessionConfig(Struct, frozen=True)` with 33 fields.
- `grep -n 'cfg\.' src/substrate/topologies/session/__init__.py` shows the body reading config fields; `grep -n 'SessionConfig(' src/substrate/topologies/session/__init__.py` shows the one construction.
- `git diff` shows `def session_topology(` signature unchanged.
### Command exit codes
- `.venv/bin/python -m pytest tests/test_golden_master_18_360.py -m "not realmodel"` returns 0 (byte-identical).
- `.venv/bin/python -m pytest -m "not realmodel"` returns 0 (full non-realmodel suite).
- `.venv/bin/python -m pytest -m "realmodel"` returns 0 (full realmodel suite, Ollama up — this is session code in daily use; grade it on the real path).
- `.venv/bin/mypy --strict src/substrate/` returns 0; `.venv/bin/lint-imports` reports contracts kept.

## observation contract

`pass_kind: functional`.
- The golden master is byte-identical: the session records do not change (only how parameters are read inside the function).
- The full non-realmodel AND realmodel suites pass: the session is the daily-driver topology, and a parameter-threading change must be proven on the real model path, not just the golden master (the stage-6 lesson — DeterministicResponder-only grading hid three regressions).
- Rubber Duck Pass: each `cfg.<field>` reads the same value the parameter held; no record, order or payload changes.

## done criteria

`SessionConfig` exists in `session/config.py`; `session_topology` builds it and its body reads `cfg.<field>` with the signature unchanged; the golden master is byte-identical; the full non-realmodel and realmodel suites, mypy and lint-imports are clean; the canonical-home registry names `SessionConfig`.

## self-review checklist
- [ ] `SessionConfig` frozen Struct, 33 fields, in `session/config.py`; registry updated.
- [ ] `session_topology` signature unchanged; builds `cfg`; body reads `cfg.<field>`.
- [ ] Golden master byte-identical; full non-realmodel AND realmodel suites green; mypy + lint-imports clean; no new tag.
```
