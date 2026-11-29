# Sprint 432 — raise _MAX_RESULT_BYTES from 12,000 to 48,000

```yaml
---
id: 432
status: closed
status_note: 2026-11-28. _MAX_RESULT_BYTES raised to 48_000 in tool_loop/__init__.py; the line-454 comment and the tools.py read_file describe string both now name 48 KB / 64 KiB. The byte-cap test in test_tool_loop_topology.py asserts <= 48_000. Graded by re-run: test_tool_loop_topology.py 20 passed, golden master 19 passed, ruff check + format clean.
phase: tool-loop-output-caps
pass_kind: functional
depends_on: [431]
---
```

## scope

Raise `_MAX_RESULT_BYTES` in `src/substrate/topologies/tool_loop/__init__.py` from `12_000` to `48_000`. The old value held every tool result under the old 16 KiB blob threshold; sprint 431 moved that threshold to 64 KiB, so the read cap no longer needs to sit at 12 KB. 48,000 bytes matches Cline's `MAX_READ_OUTPUT_CHARS` and sits under opencode's `MAX_READ_BYTES = 50 * 1024`, both under the new 64 KiB offload line. Two observers re-point: the read-file byte-cap test in `tests/test_tool_loop_topology.py` (which pins `<= 12_000`), and the read_file tool description in `tools.py` (which names "~12 KB"). One verifiable property: a read_file whose line window exceeds 48,000 bytes truncates to 48,000 bytes with the pagination marker intact, and the test asserting `<= 48_000` passes.

## prerequisites

- 431 (the blob threshold at 64 KiB).

## context_files

Read each in full:

- `../sdd-kit-3/AGENTS.md` and the whole kit
- `src/substrate/topologies/tool_loop/__init__.py` (line 58, lines 453–483)
- `src/substrate/topologies/tool_loop/tools.py` (line 652, the read_file describe string)
- `tests/test_tool_loop_topology.py` (lines 543–581, the byte-cap test)

## signal contract

### Emits

No new tags. No record change.

### Invariants

- `_MAX_RESULT_BYTES == 48_000`.
- The read_file pagination marker still appends when the byte cap trips; the generic "narrow the request" stub still does not appear for read_file.
- The loop-wedge test (`test_a_huge_tool_output_cannot_wedge_the_loop`) still passes: a glob over a big tree stays inline.

## artifact contract

### Files modified

- `src/substrate/topologies/tool_loop/__init__.py` (line 58, the value; line 454 comment)
- `src/substrate/topologies/tool_loop/tools.py` (line 652, the describe string)
- `tests/test_tool_loop_topology.py` (lines 546, 554, 580)

### Content assertions

- `src/substrate/topologies/tool_loop/__init__.py` reads `_MAX_RESULT_BYTES = 48_000`.
- The comment at line 454 names 64 KiB, not 16 KiB.
- `tools.py` line 652 reads "~48 KB", not "~12 KB".
- `test_tool_loop_topology.py` line 580 asserts `<= 48_000`.

### Command exit codes

- `.venv/bin/python -m pytest tests/test_tool_loop_topology.py -q` returns 0.

## observation contract

- The byte-cap test passes: a read_file over a file whose window exceeds 48,000 bytes returns at most 48,000 bytes with the "read_file(... for the rest)" marker.
- The loop-wedge test passes: a glob result still stays inline (no `$blob` on the ToolResult, `step` present).

## done criteria

`_MAX_RESULT_BYTES` is 48,000; the byte-cap test asserts 48,000; the read_file description names 48 KB; the loop-wedge test still passes.

## notes

`test_compaction_live_293.py` line 88 sets a 12,000-token driver context window (`driver_context_tokens`), not the tool-result cap. It is unrelated to `_MAX_RESULT_BYTES` and stays unchanged. `test_render_seed_alone_exceeds.py` uses 12,000/12,288 as a seed length and a driver token window, also unrelated — untouched.

## self-review checklist

- [ ] Scope is concrete and bounded: one value plus its two observers.
- [ ] `context_files` covers the constant, the describe string, and the byte-cap test.
- [ ] No new tags; no record change.
- [ ] The two unrelated 12,000 uses (compaction window, seed length) are left alone.
