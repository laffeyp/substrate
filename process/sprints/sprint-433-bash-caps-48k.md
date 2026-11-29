# Sprint 433 — raise the bash output caps to 48,000

```yaml
---
id: 433
status: closed
status_note: 2026-11-28. _BASH_STDOUT_BYTES raised 8,000 -> 48,000 and _BASH_STDERR_CHARS 2,000 -> 48,000 in tools.py. The cut-marker test re-pointed: stdout fixture seq 1 12000 with the regex asserting 48,000; stderr fixture seq 1 20000 1>&2 asserting the last 48,000. Graded by re-run: 3 passed; ruff check + format clean.
phase: tool-loop-output-caps
pass_kind: functional
depends_on: [431, 432]
---
```

## scope

Raise `_BASH_STDOUT_BYTES` from 8,000 to 48,000 and `_BASH_STDERR_CHARS` from 2,000 to 48,000 in `src/substrate/topologies/tool_loop/tools.py`. Cline caps command output at `MAX_COMMAND_OUTPUT_CHARS = 48_000`; the two substrate caps were an order of magnitude under that. The cut marker and the whole-output file path stay as they are — only the numbers move. The observer `tests/test_bash_cut_marker_295.py` pins both numbers in its regex, its assertions, and its fixture commands, which now must produce over 48,000 units to trip the cut. One verifiable property: `seq 1 12000` (66,894 bytes) and `seq 1 20000 1>&2` (88,894 chars) each trip their cut, and the marker names 48,000.

## prerequisites

- 431 (blob threshold at 64 KiB), 432 (tool-result cap at 48,000).

## context_files

Read each in full:

- `../sdd-kit-3/AGENTS.md` and the whole kit
- `src/substrate/topologies/tool_loop/tools.py` (lines 422–424, 540–577)
- `tests/test_bash_cut_marker_295.py` (whole file)

## signal contract

### Emits

No new tags. No record change.

### Invariants

- `_BASH_STDOUT_BYTES == 48_000` and `_BASH_STDERR_CHARS == 48_000`.
- A cut is always marked; short output stays marker-free.

## artifact contract

### Files modified

- `src/substrate/topologies/tool_loop/tools.py` (lines 423, 424)
- `tests/test_bash_cut_marker_295.py` (docstring, both fixture commands, both assertions, the stdout regex)

### Content assertions

- `tools.py` line 423 reads `_BASH_STDOUT_BYTES = 48000`; line 424 reads `_BASH_STDERR_CHARS = 48000`.
- `test_bash_cut_marker_295.py` asserts the cut at 48,000 and its fixtures produce over 48,000 units.

### Command exit codes

- `.venv/bin/python -m pytest tests/test_bash_cut_marker_295.py -q` returns 0.

## observation contract

- `seq 1 12000` returns its first 48,000 bytes with the marker naming the whole; the whole-output file's last line is `12000`.
- `seq 1 20000 1>&2` returns its last 48,000 characters with the marker.
- `echo hi; echo err 1>&2` returns no marker.

## done criteria

Both bash caps are 48,000; the cut-marker test trips at the new numbers; short output stays marker-free.

## notes

The stderr cut keeps the last N characters (a tail), unlike stdout's head — that asymmetry predates this card and stays. `tests/support/_sandbox.py` line 223 (`proc.stdout[:8000]`) is a test helper, not the bash tool; untouched.

## self-review checklist

- [ ] Scope is concrete and bounded: two values plus one observer.
- [ ] The cut marker still names the whole output and the file path.
- [ ] Fixtures produce over 48,000 units so the cut actually trips.
- [ ] No new tags; no record change.
