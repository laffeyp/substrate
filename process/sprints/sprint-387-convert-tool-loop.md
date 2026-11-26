# Sprint 387 — convert tool_loop (stage 5, group 7)

```yaml
---
id: 387
status: closed
status_note: 2026-11-26. tool_loop_topology (__init__.py:489) is a frozen Topology. model Producer — stateless, start=body, kind derives to "model". tool Producer — uses the card-388 state= form (per-run factory lambda: _tool_factory(suite)()), so prev_write is shared across a run's firings and fresh per run; kind pinned to _Vocab.TOOL="tool" (its body run_tool would derive "run-tool", colliding with the Trigger id). Triggers run-tool/continue/wrap-up and View results pinned to _Vocab; input builders rewritten against Ctx[E] typed access; results View uses an identity decode so the bodies still index raw dicts. delegate/background are Tools run inside the tool body, not graph Producers — no form needed; declaration.py untouched. Name map (name_map_tool_loop_387.json): two qualname renames (_model_factory.<locals>.<lambda>→...model, _tool_factory.<locals>.<lambda>→...run_tool). all_divergences(old_committed, new_run, map) == [] — only fingerprint.qualname moved; producer kinds, trigger ids, views, schemas, policies and order byte-identical. session's imports (_tool_factory, ToolCall, ToolResult, FinalAnswer) still resolve and are byte-identical. Record regenerated scoped — only tool_loop/records/ci_mode.record changed. Graded via the venv: 42 passed (golden master + declared + tool-count + reply-and-return + fewer-producers), mypy --strict clean on 7 files, no builder form.
phase: substrate-refactor-topology-conversion (sequence stage 5)
pass_kind: functional
depends_on: [373]
plan: process/planning/substrate-boundary-and-runbook-2026-11-09/SEQUENCE-2026-11-09-substrate-refactor.md
---
```

## scope

Convert `tool_loop_topology` (`src/substrate/topologies/tool_loop/__init__.py:489`, builder form) to a frozen `Topology` built from typed parts, names derived or enum-pinned where a contract. The tool bodies live in `tools.py`, `substrate_tools.py`, `delegate.py` (the delegate tool that spawns a child), `background.py` (background commands); declare the Producers from their bodies. The pattern is cards 379 (code_review) and 384 (swebench — pre/post phases + a composed loop).

`session` imports `_tool_factory` and the Structs `ToolCall`, `ToolResult`, `FinalAnswer` from `tool_loop` (`session/__init__.py:32,1829`), and session converts next (group 8). Keep those names exported and working — `_tool_factory` may become the tool Producer's body/factory, but the name session imports must stay until session is converted, byte-identical in what it produces.

`tool_loop` has a committed `ci_mode` record. Compare the converted run against the old committed record with a committed old→new derived-name map (`all_divergences == []`, only derived names and `fingerprint.qualname` differing), then regenerate it, scoped so no other record changes.

Do NOT modify `src/substrate/declaration.py`; if a form is missing (delegate/background may need one), STOP and report it precisely.

## prerequisites

- 373 (the conversion pattern)

## context_files

- `../sdd-kit-3/AGENTS.md` and the whole kit, read in full
- `process/planning/substrate-boundary-and-runbook-2026-11-09/RESEARCH-2026-11-09-substrate-design-and-boundary-r3.md` — "Topology construction", "Other builder declarations", "Names and references"
- `src/substrate/topologies/code_review/__init__.py` (card 379), `swebench_solver/assemble.py` (card 384) — the patterns
- `src/substrate/topologies/tool_loop/__init__.py` — `tool_loop_topology`, `_tool_factory`, the Structs session imports; `tool_loop/tools.py`, `substrate_tools.py`, `delegate.py`, `background.py` — the tool bodies
- `src/substrate/topologies/session/__init__.py:32,1829` — what session imports (keep working)
- `src/substrate/declaration.py` (read, do not modify); the scoped record regen (`gen_topology_records.py` `_fresh`)
- `tests/test_golden_master_18_360.py`, `tests/test_tool_count_args_097.py`, `tests/test_reply_and_return_262.py`, `tests/test_fewer_producers_263.py`, `tests/test_bash_deadline_101.py`, the delegate/background tests — guards; `process/WORKING_AGREEMENT.md`

## signal contract

### Emits
No new tags. Only derived names and `fingerprint.qualname` change, by the map.
### Invariants
- `tool_loop_topology` returns a `Topology`; no author-typed string names a part; no builder-function form remains.
- `_tool_factory`, `ToolCall`, `ToolResult`, `FinalAnswer` stay importable from `tool_loop` and produce byte-identical results (session still uses them).
- The record regenerates only after its name-mapped comparison is `[]`; no other record changes.
- `declaration.py` untouched.

## artifact contract

### Files created or modified
- `tool_loop/__init__.py` (and `tools.py`/`delegate.py`/`background.py` where a body replaces a factory); the regenerated `tool_loop/records/ci_mode.record`; `tests/golden/name_map_tool_loop_387.json`; `tests/test_tool_loop_declared_387.py`.
### Content assertions
- `grep -nE 'Callable\[\[.*TopologyBuilder\], None\]|def topo\(b' src/substrate/topologies/tool_loop/__init__.py` returns nothing.
- `_tool_factory`, `ToolCall`, `ToolResult`, `FinalAnswer` still import from `tool_loop`.
- Among records, only `tool_loop` changes.
### Command exit codes
- `.venv/bin/python -m pytest tests/test_golden_master_18_360.py tests/test_tool_loop_declared_387.py tests/test_tool_count_args_097.py tests/test_reply_and_return_262.py tests/test_fewer_producers_263.py` returns 0 (venv, not uv).
- `.venv/bin/mypy --strict src/substrate/topologies/tool_loop/` returns 0.

## observation contract

`pass_kind: functional`.
- The converted run vs the old committed record under `all_divergences` with its name map is `[]`. Show it and the map.
- The record regenerates; the golden master passes; only `tool_loop` changed.
- session's imports (`_tool_factory`, the Structs) still resolve and produce the same results — session's own tests that use the tool path still pass (run a few).
- Rubber Duck Pass: the loop fires the same events; only derived names moved.

## done criteria

`tool_loop_topology` is a `Topology`; its record regenerates equivalent and passes the golden master; `_tool_factory`/`ToolCall`/`ToolResult`/`FinalAnswer` still work for session; no builder-function form remains; the subset gate passes; `declaration.py` untouched.

## self-review checklist
- [ ] `Topology`; no builder-function form; no author-typed string names.
- [ ] session's imports preserved and byte-identical.
- [ ] Equivalence `[]` (shown); only `tool_loop` record changed.
- [ ] Golden master passes; mypy --strict clean; `declaration.py` untouched.
```
