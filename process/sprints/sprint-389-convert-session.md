# Sprint 389 — convert session (stage 5, group 8, last)

```yaml
---
id: 389
status: closed
status_note: 2026-11-26. session_topology (__init__.py:1042) is a frozen Topology — 8 ci_mode Producers (session_started, model, tool, return, session_end, session_prompt, interrupt_fragment, skill_fragment; first_message/language/report added conditionally), 17 Triggers, 7 Views, external=(RunStarted, ProducerCompleted, ProducerFailed, ProducerCancelled, SessionEndRequested, InterruptRequested). The old b.instrument(SessionStarted, on=RUN_STARTED) became a stateless Producer + a Trigger on the RunStarted lifecycle kind (declared external), id pinned "session_started". Every kind/id/view is enum-pinned to its committed string (a PRODUCER_KIND_*/TRIGGER_ID_* constant names it and ci.py/daemon/~70 tests read it, so deriving would move the record AND break readers — deriving was right for 379/387 but wrong here); report/report-on-returned on the run path do derive. Only tool keeps per-run state (prev_write) → state= (card 388); all others start=body. all_divergences(old committed, typed run, name_map) == [] — only the 8 Producer fingerprint.qualname values move (name_map_session_389.json, 8 entries). compose_run (runs/run.py) changed from (b, spec, *, own_record)->None to (spec, *, own_record)->Fragment (a frozen Topology can't take a builder-mutating call; only caller was session_topology). The _refuse_all_completed guard now fires at session_topology() construction (eager value) rather than at wiring, strictly earlier; its test wraps the call in pytest.raises. daily (= ci_session_topology() under a 2nd bundled key) and 5 characterization fixtures pin the same topology, so their records regenerated too — daily by machine regen here (the builder's hand-CRC edit was replaced with a coherent machine run), the fixtures via SUBSTRATE_REGEN_CHARACTERIZATION_361=1. tool_loop imports (_tool_factory, ToolCall, ToolResult, FinalAnswer) intact. Graded via the venv: core gate 28 passed, broad session/characterization/runs/daily sweep 234 passed, mypy --strict clean on 19 files, no builder form. Separately fixed an escaped regression from card 385 (see BLACKBOARD): test_container_solve_and_grade_arm.py's _RecordingBuilder.trigger double lacked the cooldown= kwarg that declaration.py:431 passes for every Topology, red since _backend_topology_with_grade became a Topology at 385; added cooldown=None, 4 tests green.
phase: substrate-refactor-topology-conversion (sequence stage 5)
pass_kind: functional
depends_on: [373, 387, 388]
plan: process/planning/substrate-boundary-and-runbook-2026-11-09/SEQUENCE-2026-11-09-substrate-refactor.md
---
```

## scope

Convert `session_topology` (`src/substrate/topologies/session/__init__.py:1042`, builder form — `topo(b)` at 1288) to a frozen `Topology` built from typed parts, names derived or enum-pinned where a contract. This is the largest topology: ~48 builder-internal calls (`producer_kind`/`view`/`trigger`/`route`/`initial`). The Producer and View bodies live in the package's modules — `session_prompt_producer.py`, `transcript.py`, `vocabulary.py`, `views.py`, `language_lines.py`, `mcp_channel.py`; declare the Producers and Views from those bodies. The pattern is cards 379 (code_review), 384 (swebench), and 387 (tool_loop — the state= and enum-pin cases).

`session` imports `_tool_factory`, `ToolCall`, `ToolResult`, `FinalAnswer` from `tool_loop` (`session/__init__.py:32,1829`), which card 387 kept byte-identical — use them as-is, do not change tool_loop.

Check every Producer for per-run state. If a Producer's body keeps state across its firings (the pattern `prev_write` had in tool_loop), use the `state=` form (fixed in card 388: the body is built once per run and shared across firings). A stateless Producer uses `start=body`. Pin a kind to a `_Vocab` enum only where a derived name would collide or is a record contract; otherwise derive.

`session` has a committed `ci_mode` record. Compare the converted run against the old committed record with a committed old→new derived-name map (`all_divergences == []`, only derived names and `fingerprint.qualname` differing), then regenerate it scoped so no other record changes. The golden master pins `session` (`test_session_topology_bundled.py`, in the 18).

Do NOT modify `src/substrate/declaration.py` (it was fixed in 388; leave it). If a form is missing beyond `state=`, STOP and report it precisely. This is the last conversion in stage 5; if it is too large to finish cleanly in one turn, convert and verify what you can and report exactly what remains rather than leaving a half-built topology.

## prerequisites

- 373 (the conversion pattern), 387 (tool_loop imports kept), 388 (the state= form)

## context_files

- `../sdd-kit-3/AGENTS.md` and the whole kit, read in full
- `process/planning/substrate-boundary-and-runbook-2026-11-09/RESEARCH-2026-11-09-substrate-design-and-boundary-r3.md` — "Topology construction", "Other builder declarations", "Names and references"
- `src/substrate/topologies/tool_loop/__init__.py` (card 387 — state= + enum-pin + Ctx[E] input builders), `code_review/__init__.py` (379), `swebench_solver/assemble.py` (384) — the patterns
- `src/substrate/topologies/session/__init__.py` — `session_topology`; `session/session_prompt_producer.py`, `transcript.py`, `vocabulary.py`, `views.py`, `language_lines.py`, `mcp_channel.py` — the Producer/View bodies
- `src/substrate/declaration.py` (read, do not modify) — the Producer/View/Trigger/Route/Slot/Initial/Topology forms, and the fixed state= path; the scoped record regen (`scripts/gen_topology_records.py` `_fresh`)
- `tests/test_golden_master_18_360.py`, `tests/test_session_topology_bundled.py` (pins session), and session's own tests (grep `session` under `tests/`) — guards; `process/WORKING_AGREEMENT.md`

## signal contract

### Emits
No new tags. Only derived names and `fingerprint.qualname` change, by the map.
### Invariants
- `session_topology` returns a `Topology`; no author-typed string names a part; no builder-function form remains.
- Any stateful Producer uses the `state=` form; stateless ones use `start=body`.
- `_tool_factory`/`ToolCall`/`ToolResult`/`FinalAnswer` still import from `tool_loop`, unchanged.
- The record regenerates only after its name-mapped comparison is `[]`; no other record changes.
- `declaration.py` untouched.

## artifact contract

### Files created or modified
- `session/__init__.py` (and the package modules where a body replaces a factory); the regenerated `session/records/ci_mode.record`; `tests/golden/name_map_session_389.json`; `tests/test_session_declared_389.py`.
### Content assertions
- `grep -nE 'Callable\[\[.*TopologyBuilder\], None\]|def topo\(b' src/substrate/topologies/session/__init__.py` returns nothing.
- Among records, only `session` changes.
### Command exit codes
- `.venv/bin/python -m pytest tests/test_golden_master_18_360.py tests/test_session_topology_bundled.py tests/test_session_declared_389.py` returns 0 (venv, not uv).
- `.venv/bin/mypy --strict src/substrate/topologies/session/` returns 0.

## observation contract

`pass_kind: functional`.
- The converted run vs the old committed record under `all_divergences` with its name map is `[]`. Show it and the map.
- The record regenerates; the golden master passes; only `session` changed.
- session's own tests (the prompt/transcript/vocabulary paths) still pass — run them.
- Rubber Duck Pass: the session fires the same events; only derived names moved; name which Producers (if any) are stateful and use state=.

## done criteria

`session_topology` is a `Topology`; its record regenerates equivalent and passes the golden master; stateful Producers use state=; tool_loop's imports stay intact; no builder-function form remains; the subset gate passes; `declaration.py` untouched. This closes stage 5's conversions; the single-version stage gate (`ci_local.sh 3.14`) runs after.

## self-review checklist
- [ ] `Topology`; no builder-function form; no author-typed string names.
- [ ] Stateful Producers use state=; stateless use start=body.
- [ ] Equivalence `[]` (shown); only `session` record changed; tool_loop imports intact.
- [ ] Golden master passes; mypy --strict clean; `declaration.py` untouched.
```
