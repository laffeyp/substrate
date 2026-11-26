# Sprint 401 — migrate the tool and stream probes to isinstance (stage 6 redo)

```yaml
---
id: 401
status: closed
status_note: 2026-11-26. Builder read the full SDD kit and HALTED on a real divergence the card's by-construction proof missed — correct discipline. tool_loop:229 and session:550 only read/call achat_tools, but ToolCallingResponder (card 400) bundles achat_tools AND achat_tools_metered; test_tool_loop_topology.py's _Stub (lines 179, 219) implements only achat_tools, so isinstance was False where callable(getattr(achat_tools)) was True — 2 tool_loop tests failed. Resolved (agent-resolved, Supervisor-ratified) with option (a): widen both _Stub definitions to carry an async achat_tools_metered (OllamaResponder's signature, delegating to the stub's achat_tools + word-count ModelUsage), making the double a faithful native-tool stand-in. Grounds: project — OllamaResponder (the only real native-tool driver) carries both methods, no production driver is achat_tools-only, so production behaviour is unchanged; SDD — resolve-and-record, the design's capability Protocol is the full tool interface; practice — a test double tracks its collaborator's shape (the card-385 cooldown= lesson). The five migrated sites: session __init__.py 550 (native), 746 (achat_tools_metered), _streams body 855-856 (isinstance(StreamingResponder) and bool(driver.stream_format)), 1205 (isinstance and == CLAUDE_STREAM_JSON), tool_loop 229 — all getattr(achat_tools|astream|stream_format) replaced by isinstance on the Protocols; stream truthiness preserved. The stub widening is the only test change; no assertion touched. Graded via the venv: 45 passed (golden master byte-identical + tool_loop + session e2e, no realmodel), mypy --strict clean on 77 files, lint-imports 2 kept/0 broken; the metadata probes, call_responder, base Responder, adapters/models.py, protocols.py untouched.
phase: substrate-refactor-model-interface (sequence stage 6)
pass_kind: functional
depends_on: [400]
plan: process/planning/substrate-boundary-and-runbook-2026-11-09/SEQUENCE-2026-11-09-substrate-refactor.md
---
```

## scope

Replace the tool-calling and streaming `getattr` capability probes with `isinstance` narrowing on the card-400 Protocols, in `session/__init__.py` and `tool_loop/__init__.py`. Behavior-preserving — card 400's test proved `isinstance(driver, ToolCallingResponder)` equals `callable(getattr(driver, "achat_tools"))` for the real drivers, and likewise for streaming.

The sites (read each in context; preserve the surrounding logic exactly):

- `session/__init__.py:550` — `native = callable(getattr(driver, "achat_tools", None))` → `native = isinstance(driver, ToolCallingResponder)`. After the branch narrows, call `driver.achat_tools(...)` typed (no getattr).
- `session/__init__.py:746` — `metered = getattr(driver, "achat_tools_metered", None)` → narrow with `isinstance(driver, ToolCallingResponder)` and call `driver.achat_tools_metered(...)` typed.
- `tool_loop/__init__.py:229` — `achat = getattr(responder, "achat_tools", None)` → `isinstance(responder, ToolCallingResponder)` then `responder.achat_tools(...)`.
- `session/__init__.py:855-856` — `callable(getattr(driver, "astream", None)) and bool(getattr(driver, "stream_format", None))` → `isinstance(driver, StreamingResponder) and bool(driver.stream_format)`. KEEP the `bool(...)` truthiness check — `stream_format` is `str | None`, and `isinstance` checks presence, not truthiness; dropping it changes behavior for a driver whose `stream_format` is None.
- `session/__init__.py:1205` — `getattr(driver, "stream_format", None) == CLAUDE_STREAM_JSON` → `isinstance(driver, StreamingResponder) and driver.stream_format == CLAUDE_STREAM_JSON`.

Import `ToolCallingResponder`, `StreamingResponder` from `substrate.adapters`. Do NOT migrate the metadata probes (name/command/context_tokens/_model — card 402), the `call_responder` call sites (card 403), `call_responder` itself, the base `Responder`, or `protocols.py`. No new signal tag.

## prerequisites

- 400 (the capability Protocols)

## context_files

- `../sdd-kit-3/AGENTS.md` and the whole kit, read IN FULL
- `src/substrate/adapters/models.py` — `ToolCallingResponder`, `StreamingResponder` (card 400)
- `src/substrate/topologies/session/__init__.py` — the probe sites (550, 746, 855, 1205) and their surrounding branches
- `src/substrate/topologies/tool_loop/__init__.py` — the probe at 229
- `tests/test_capability_protocols_400.py` (the faithfulness proof); the session and tool_loop tests (grep); `tests/test_golden_master_18_360.py` (session's record); `process/WORKING_AGREEMENT.md`

## signal contract

### Emits
No new tags.
### Invariants
- The tool/stream probes become `isinstance` narrows on the card-400 Protocols; no `getattr` for `achat_tools`/`achat_tools_metered`/`astream`/`stream_format` remains in these two files.
- The streaming branch keeps its `bool(stream_format)` / `== CLAUDE_STREAM_JSON` truthiness, so behavior is identical.
- The metadata probes (name/command/context_tokens/_model), `call_responder`, the base `Responder`, and `protocols.py` are unchanged.

## artifact contract

### Files created or modified
- `session/__init__.py`, `tool_loop/__init__.py`.
### Content assertions
- `grep -nE "getattr\([a-z_]*(driver|responder)[^)]*(achat_tools|astream|stream_format)" src/substrate/topologies/session/__init__.py src/substrate/topologies/tool_loop/__init__.py` returns nothing.
- `git diff src/substrate/adapters/models.py src/substrate/protocols.py` is empty.
### Command exit codes
- `.venv/bin/python -m pytest tests/test_golden_master_18_360.py tests/test_tool_loop_topology.py tests/test_session_topology_e2e.py -m "not realmodel"` returns 0 (venv, not uv; NO realmodel).
- `.venv/bin/mypy --strict src/substrate/topologies/` returns 0.
- `.venv/bin/lint-imports` reports contracts kept.

## observation contract

`pass_kind: functional`.
- The golden master passes: session's `ci_mode` record is byte-unchanged (CI uses `DeterministicResponder`, the non-tool / non-stream branch — `isinstance` gives the same False the `getattr` did).
- The session and tool_loop tests pass (non-realmodel). If any test exercises the tool/stream branch with a capable stand-in, it still passes (the stand-in satisfies the Protocol).
- Rubber Duck Pass: each probe became an `isinstance` that is True exactly when the old `getattr` was; the stream truthiness check is preserved.

## done criteria

The tool and stream probes in `session/__init__.py` and `tool_loop/__init__.py` are `isinstance` narrows on the card-400 Protocols; no `getattr` for those capabilities remains in the two files; the golden master is byte-identical; the stream truthiness is preserved; mypy + lint-imports clean; the metadata probes and `call_responder` untouched.

## self-review checklist
- [ ] Tool/stream probes → `isinstance`; no `getattr(achat_tools|astream|stream_format)` in the two files.
- [ ] Stream branch keeps `bool(stream_format)` / `== CLAUDE_STREAM_JSON`.
- [ ] Golden master byte-identical; mypy + lint-imports clean; metadata probes and `call_responder` untouched; no new tag.
```
