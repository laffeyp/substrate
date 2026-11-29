# Sprint 434 — per-line read guard and the web_fetch cap

```yaml
---
id: 434
status: closed
status_note: 2026-11-28. tools.py gained _MAX_LINE_CHARS = 2000 (read_file elides a line over 2,000 chars with a marker naming the total) and _WEB_FETCH_MAX_BYTES = 48000 (web_fetch reads at most 48,000 bytes and marks a cut when Content-Length exceeds it, via getattr on headers so the stub response without headers does not raise). Graded by re-run: test_tool_loop_topology.py + test_realmodel_tool_network.py 21 passed; a live probe confirmed the line guard and the web_fetch cut marker; ruff check + format clean.
phase: tool-loop-output-caps
pass_kind: functional
depends_on: [431, 432]
---
```

## scope

Two output-cap gaps in `src/substrate/topologies/tool_loop/tools.py`. First, add a per-line guard: `_MAX_LINE_CHARS = 2000`, so a read_file elides any single line longer than 2,000 characters instead of flooding one read (a minified file is one line; Cline and opencode both cap at 2,000 — the field value). Second, raise `web_fetch`'s read from `read(20000)` to 48,000 bytes and, when the server's Content-Length is larger, append a note saying the page was cut. Before this, a page over 12 KB fell to the generic "narrow the request" stub, which no URL can honor; after, the fetch returns its 48,000-byte window with a truthful marker. One verifiable property: a read_file over a file with a 10,000-character line returns that line elided at 2,000 characters, and a web_fetch of a page whose Content-Length exceeds 48,000 returns a marker naming the cut.

## prerequisites

- 431 (blob threshold at 64 KiB), 432 (tool-result cap at 48,000).

## context_files

Read each in full:

- `../sdd-kit-3/AGENTS.md` and the whole kit
- `src/substrate/topologies/tool_loop/tools.py` (lines 108–112, 206–232, 346–352)
- `tests/test_realmodel_tool_network.py` (the web_fetch stub test)
- `tests/support/_sandbox.py` (lines 243–278, the `stub_urlopen` response shape)

## signal contract

### Emits

No new tags. No record change.

### Invariants

- `_MAX_LINE_CHARS == 2000`; a line longer than that is elided with a marker, short lines pass through untouched.
- `web_fetch` reads at most 48,000 bytes and marks a cut when Content-Length says more; a page under the cap returns whole with no marker.
- The stub `_Response` in `tests/support/_sandbox.py` has no `headers`, so `getattr(r, "headers", None)` must not raise.

## artifact contract

### Files modified

- `src/substrate/topologies/tool_loop/tools.py` (the read loop, `_web_fetch`)

### Content assertions

- `tools.py` defines `_MAX_LINE_CHARS = 2000` and `_WEB_FETCH_MAX_BYTES = 48000`.
- `_read_file` elides any line over 2,000 characters with a marker naming the total.
- `_web_fetch` reads `_WEB_FETCH_MAX_BYTES` and appends a truncation note when `headers["Content-Length"]` exceeds it.

### Command exit codes

- `.venv/bin/python -m pytest tests/test_tool_loop_topology.py tests/test_realmodel_tool_network.py -q` returns 0.

## observation contract

- `read_file` on a file holding one 10,000-character line returns that line cut at 2,000 with the elision marker.
- `web_fetch` of a stub body under 48,000 bytes returns it whole (no marker), as `test_web_fetch_reads_stub_and_model_quotes_body` asserts.

## done criteria

`read_file` elides over-long lines at 2,000 characters; `web_fetch` returns up to 48,000 bytes with a truthful cut marker; the read and network tests pass.

## notes

The generic "narrow the request" stub in `tool_loop/__init__.py` still exists for tools with no continuation (glob, grep, list_dir). web_fetch no longer reaches it: its own read cap now equals the result cap, so its output stays inline. The stub response in `_sandbox.py` lacks `headers`; guard the Content-Length read with `getattr`.

## self-review checklist

- [ ] Scope is concrete and bounded: two caps in one file.
- [ ] The per-line guard and the web_fetch cut are both marked, never silent.
- [ ] No new tags; no record change.
- [ ] The stub response path (no `headers`) does not raise.
