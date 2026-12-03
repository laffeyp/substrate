# Sprint 463 — re-judge the blob-offload output caps (stage 10, wave C, card C2)

```yaml
---
id: 463
status: pending
phase: substrate-refactor-record (sequence stage 10 — reading the record)
pass_kind: architecture
depends_on: [462]
plan: stage-10 breakdown wave C; design r4:849-857
---
```

## scope

Design r4:855: three output caps exist because an offloaded (>64 KiB) payload once reached Triggers as a blob STUB, so a Trigger read a stub instead of the data and the loop wedged. Live Triggers now receive the full payload, so that reason is gone — "those caps should be judged again on what they are still for, and the comments should go."

The three blob-offload-reasoned caps:
- `localize_elements.py` (`:112-147`): caps elements-per-file to keep `EditLocations` under `BLOB_THRESHOLD_BYTES` (64 KiB), citing the kernel rewriting it as a stub (the pass-1 failure).
- `tool_loop/tools.py:121`/`:543`: `_MAX_GLOB_HITS` (200), "a huge match set would blob-offload the ToolResult and wedge the loop".
- `tool_loop/tools.py:123`: `_WEB_FETCH_MAX_BYTES` (48000), "under the 64 KiB blob threshold".

Re-judge EACH on what it still does, then fix its comment:
- The stub-reaching-a-Trigger reason is stale — remove that wording from each comment.
- Each cap, JUDGED: it still bounds the `ToolResult`/`EditLocations` so a huge output does not flood the model's context (the model reads the ToolResult) and bloat the record — a purpose independent of the (now-fixed) blob-stub-Trigger bug. So KEEP each cap, with the comment restated to the real reason (context/record size). The cap VALUES do not change, so behaviour is byte-identical.
- If, reading a cap's full context, you find its ONLY reason was the blob-stub-Trigger bug (nothing about context/record size), do NOT remove it unilaterally — FLAG it in the report with the evidence, because removing a cap changes behaviour (larger outputs), and that is the Supervisor's ruling, not this card's.

Behaviour-preserving: the cap values are unchanged, so every `ToolResult`/`EditLocations` is byte-identical; only the comments change (the stale blob reason out, the real reason in). Judge the non-blob caps (`_MAX_READ_LINES`, `_MAX_LINE_CHARS`, `_MAX_GREP_HITS`) are untouched — they were never blob-reasoned.

## prerequisites

- 462 (wave C; the Record/blob model in place; `Record.events()` resolves by default, so live Triggers get the full payload — the fact that makes the old reason stale).

## context_files

Read each in full:
- `../sdd-kit-3/AGENTS.md`. Do NOT read the rest of the kit.
- `process/planning/2026-12-03-refactor-stage10-record/BREAKDOWN-2026-12-03-stage10-record.md`.
- `process/planning/substrate-boundary-and-runbook-2026-11-09/RESEARCH-2026-11-09-substrate-design-and-boundary-r4.md` — § "Blob resolution" (`:849-857`).
- `src/substrate/topologies/swebench_solver/localize_elements.py` (the elements-per-file cap, `:112-147`) IN FULL.
- `src/substrate/topologies/tool_loop/tools.py` — `_MAX_GLOB_HITS` (`:121`), its use (`:543`), `_WEB_FETCH_MAX_BYTES` (`:123`), and `BLOB_THRESHOLD_BYTES`/`_maybe_offload` for how offload actually behaves now (live Triggers get the full payload).
- The glob / web_fetch / localize tests (to confirm the cap values and behaviour are pinned and unchanged).

## signal contract

### Emits
No new tag. Every `ToolResult`/`EditLocations` is byte-identical (cap values unchanged).

### Invariants
- The three caps keep their values; their comments no longer cite the blob-stub-Trigger reason and state the real reason (context/record size).
- No cap is removed (unless flagged and ruled by the Supervisor); the non-blob caps are untouched.

## artifact contract

### Files modified
- `src/substrate/topologies/swebench_solver/localize_elements.py`, `src/substrate/topologies/tool_loop/tools.py`

### Content assertions
- `grep -rniE 'blob.offload|blob.threshold|reached a trigger as a stub|wedge the loop' src/substrate/topologies/tool_loop/tools.py src/substrate/topologies/swebench_solver/localize_elements.py` returns nothing (the stale reason is gone), OR only a corrected mention of `BLOB_THRESHOLD_BYTES` that no longer claims a Trigger reads a stub.
- `_MAX_GLOB_HITS` is still 200, `_WEB_FETCH_MAX_BYTES` still 48000, the localize elements-per-file cap unchanged.

### Command exit codes
- `.venv/bin/python -m pytest tests/test_golden_master_18_360.py <the glob/web_fetch/localize tests> -q` 0, golden master byte-identical.
- `.venv/bin/python -m pytest -m "not realmodel" -q` 0 failures.
- `mypy` clean; `lint-imports` 2 kept; `ruff` clean.

## observation contract

- A test confirms the cap values are unchanged (glob at 200, web_fetch at 48000, localize elements-per-file at its value) and the outputs byte-identical. No behaviour test needs to change — the caps did not move.
- The glob/web_fetch/localize tests stay green; the golden master is byte-identical.

## done criteria

The three blob-offload output caps are re-judged; each keeps its value with its comment restated to the real reason (context/record size) and the stale blob-stub-Trigger wording removed; no cap is silently removed; the outputs are byte-identical; the golden master and suites green. Wave C is complete; wave D is the stage's integration check.

## notes

Behaviour-preserving: do NOT change a cap value — this card corrects the WHY, not the WHAT. The outputs stay byte-identical. The design asks for the comments to go and each cap judged; the judgment here is that each still bounds the output for the model's context and the record, so each stays. Only FLAG (do not act on) a cap you find served solely the blob bug — removing it is a behaviour change the Supervisor rules. Leave the non-blob caps (`_MAX_READ_LINES`, `_MAX_LINE_CHARS`, `_MAX_GREP_HITS`).

## self-review checklist

- [ ] The three caps keep their values; the stale blob-stub-Trigger wording removed from each comment; the real reason (context/record size) stated.
- [ ] No cap removed (any blob-only cap FLAGGED, not acted on); non-blob caps untouched.
- [ ] Outputs byte-identical; the grep for the stale wording is clean; golden master byte-identical.
- [ ] Full suite + mypy + lint green.
```
