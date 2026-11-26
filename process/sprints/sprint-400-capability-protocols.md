# Sprint 400 — the narrow capability Protocols (stage 6 redo)

```yaml
---
id: 400
status: closed
status_note: 2026-11-26. Builder read the full SDD kit (named the files). Three @runtime_checkable Protocols in adapters/models.py (154/175/191), homed in adapters (protocols.py untouched, lint-imports 2 kept): ToolCallingResponder (async achat_tools + achat_tools_metered, OllamaResponder's exact signatures), StreamingResponder (astream returning AsyncIterator + stream_format: str | None property, CliResponder), DriverMetadata (name: str + command property). RATIFIED card-flaw correction (agent-resolved): my card asked DriverMetadata to name name+command+context_tokens+_model, but those split across DISJOINT drivers (CliResponder: name+command; OllamaResponder: _model+context_tokens; Deterministic: none), and a runtime_checkable Protocol means "has EVERY member", so a four-member DriverMetadata is satisfied by no driver and narrows nothing — the card's own test ("a driver with name/command satisfies DriverMetadata") pins it to name+command. The builder scoped DriverMetadata to name+command and added no public model alias (_model stays private, read by the untouched probe). CONSEQUENCE for the next card: the OllamaResponder introspection probes in transcript.py:151,153 (context_tokens, _model) need their OWN narrow Protocol — they cannot ride in DriverMetadata. isinstance faithfulness (test_capability_protocols_400): ToolCalling — Ollama True, Deterministic/Cli False; Streaming — Cli True, others False; DriverMetadata — Cli True, others False; cli.name=="claude", cli.command==("claude","-p"). Graded via the venv: 25 passed (faithfulness + golden master), mypy --strict clean on 5 files, lint-imports 2 kept/0 broken; the probes, call_responder, base Responder, protocols.py untouched.
phase: substrate-refactor-model-interface (sequence stage 6)
pass_kind: architecture
depends_on: [395, 396]
plan: process/planning/substrate-boundary-and-runbook-2026-11-09/SEQUENCE-2026-11-09-substrate-refactor.md
---
```

## scope

Define the narrow capability Protocols the session and tool_loop probe for, so the later cards replace `getattr(driver, "achat_tools")` / `getattr(driver, "astream")` / `getattr(driver, "command")` with `isinstance` narrowing and typed attribute reads. Additive only — no call site changes this card.

The probes (survey, do not change them here): `getattr(driver, "achat_tools")` and `achat_tools_metered` (session `__init__.py:550,746`, `tool_loop/__init__.py:229`); `getattr(driver, "astream")` + `stream_format` (session `:855,856,1205`); `getattr(driver, "name"|"command"|"context_tokens"|"_model")` (session `:756,973,1430`, `transcript.py:147,151,153`). Each is an OPTIONAL capability (read with a default) that only some drivers have.

In `adapters/models.py` (NOT `protocols.py` — the layer decision on BLACKBOARD; `ModelRequest`/`ModelUsage` live in adapters), add `@runtime_checkable` Protocols declaring exactly the probed surface, matching the concrete signatures:

- `ToolCallingResponder(Protocol)` — `achat_tools(...)` and `achat_tools_metered(...)` as `OllamaResponder` declares them (`models.py:461,473`). `runtime_checkable` is sound here: both are always async, so presence is the whole test (the design's sync/async caveat bites only on `respond`, not these).
- `StreamingResponder(Protocol)` — `astream(...)` (`models.py:689`) and the `stream_format: str` attribute (the tag `parser_for` keys on).
- `DriverMetadata(Protocol)` — the introspection a driver may expose: `name: str`, `command: tuple[str, ...]` (or its real type), `context_tokens` (its real type), and the model-id attribute the record tags (`_model`, or expose a public `model`). Match the real types on `OllamaResponder` / the CLI and stream drivers; where an attribute is private (`_model`), decide on the grounds whether to read it as-is in the Protocol or expose a public alias — record the choice.

Export the Protocols from `adapters/__init__.py`. Have the concrete drivers satisfy them structurally (they already carry the methods/attributes — do not add behavior). Do NOT touch the `getattr` probes, `call_responder`, the base `Responder`, `protocols.py`, or any call site. No new signal tag.

## prerequisites

- 395, 396 (ModelRequest/ModelResponse, MeteredResponder in adapters)

## context_files

- `../sdd-kit-3/AGENTS.md` and the whole kit, read IN FULL
- `process/planning/substrate-boundary-and-runbook-2026-11-09/RESEARCH-2026-11-09-substrate-design-and-boundary-r3.md` — "The `Responder` interface" (narrow Protocols; capabilities declared at construction; `runtime_checkable` ignores signatures)
- `src/substrate/adapters/models.py` — `OllamaResponder` (`achat_tools` :461, `achat_tools_metered` :473, `astream` :689, `_model` :266, `stream_format`, `context_tokens`), `MeteredResponder` (card 396, the pattern)
- `src/substrate/adapters/harness_streams.py` — the stream parsers and `stream_format` tags
- the probe sites (read only, to match the Protocol surface to what is probed): session `__init__.py:550,746,855,973,1205,1430`, `transcript.py:147,151,153`, `tool_loop/__init__.py:229`
- `.importlinter`; `src/substrate/protocols.py` (read, do not change); `process/WORKING_AGREEMENT.md`

## signal contract

### Emits
No new tags.
### Invariants
- `ToolCallingResponder`, `StreamingResponder`, `DriverMetadata` declare exactly the probed surface and home in `adapters`; `protocols.py` is untouched (lint-imports green).
- The concrete drivers satisfy them structurally with no behavior change; `OllamaResponder` is a `ToolCallingResponder` by `isinstance`.
- The `getattr` probes, `call_responder`, the base `Responder`, and all call sites are unchanged.

## artifact contract

### Files created or modified
- `adapters/models.py` (the three Protocols), `adapters/__init__.py` (export); `tests/test_capability_protocols_400.py`.
### Content assertions
- `grep -nE 'class ToolCallingResponder|class StreamingResponder|class DriverMetadata' src/substrate/adapters/models.py` finds all three.
- `git diff src/substrate/protocols.py` is empty; no `getattr` probe changed.
### Command exit codes
- `.venv/bin/python -m pytest tests/test_capability_protocols_400.py tests/test_golden_master_18_360.py` returns 0 (venv, not uv; no realmodel).
- `.venv/bin/mypy --strict src/substrate/adapters/` returns 0.
- `.venv/bin/lint-imports` reports contracts kept.

## observation contract

`pass_kind: architecture`.
- `test_capability_protocols_400.py` asserts the concrete drivers satisfy the Protocols: `isinstance(OllamaResponder(...), ToolCallingResponder)` is True; `DeterministicResponder` (no tools) is False; the stream driver satisfies `StreamingResponder`; a driver with `name`/`command` satisfies `DriverMetadata`. These mirror what the probes test, proving the Protocols are a faithful replacement before any probe migrates.
- The golden master stays green (nothing emitted changed).
- Rubber Duck Pass: the Protocols name exactly the probed surface; no signal, no call site, no behavior moved.

## done criteria

The three capability Protocols exist in `adapters`, declaring exactly the probed surface; the concrete drivers satisfy them (asserted by `isinstance`); the probes, `call_responder`, the base `Responder`, and `protocols.py` are untouched; mypy + lint-imports clean.

## self-review checklist
- [ ] Three Protocols in `adapters`, matching the real driver signatures; `protocols.py` untouched; lint-imports green.
- [ ] `isinstance` tests prove each concrete driver's capability (and a non-capable driver's absence).
- [ ] No probe, call site, or base `Responder` changed; golden master green; mypy clean.
```
