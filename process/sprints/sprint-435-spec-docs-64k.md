# Sprint 435 — spec and comment name the 64 KiB blob threshold

```yaml
---
id: 435
status: closed
status_note: 2026-11-29. draft6.md line 1010 (§19) now reads 64 KiB; localize_elements.py line 115 comment now reads BLOB_THRESHOLD_BYTES=64 KiB. grep for "16 KiB" over both files returns nothing. ruff check + format clean. draft5 untouched. The WORKING_AGREEMENT line-40 stale citation to draft5 is flagged, not folded in (separate edit).
phase: tool-loop-output-caps
pass_kind: docs
depends_on: [431]
---
```

## scope

Two prose edits that still name the old threshold. `docs/specs/technical_spec/draft6.md` line 1010 (§19 table) reads `BLOB_THRESHOLD_BYTES | 16 KiB`; change it to `64 KiB`. `src/substrate/topologies/swebench_solver/localize_elements.py` line 115 reads `BLOB_THRESHOLD_BYTES=16 KiB` in the blob-offload guard comment; change it to `64 KiB`. §3.7 names the constant, not a number, so no text change there. draft6 is the live spec per the BLACKBOARD's 2026-11-24 card-364 entry; draft5 stays byte-unchanged as audit-trail history. One verifiable property: `grep -rn "16 KiB"` over `docs/specs/technical_spec/draft6.md` and `src/substrate/topologies/swebench_solver/localize_elements.py` returns nothing.

## prerequisites

- 431 (the threshold raised to 64 KiB).

## context_files

Read each in full:

- `../sdd-kit-3/AGENTS.md` and the whole kit
- `docs/specs/technical_spec/draft6.md` §19 (line 1010) and §3.7 (line 336)
- `src/substrate/topologies/swebench_solver/localize_elements.py` (lines 112–128)
- `process/BLACKBOARD.md` (the 2026-11-24 card-364 entry, which makes draft6 the live spec)

## signal contract

### Emits

No new tags. No record change.

### Invariants

- No `16 KiB` or `16KiB` string remains in draft6 or localize_elements.py.
- draft5.md is untouched (audit-trail history, hard rule 12).
- The swebench 20-elements-per-file cap itself is unchanged; only the comment's number moves.

## artifact contract

### Files modified

- `docs/specs/technical_spec/draft6.md` (line 1010, one cell)
- `src/substrate/topologies/swebench_solver/localize_elements.py` (line 115, one comment)

### Content assertions

- draft6 line 1010 reads `| \`BLOB_THRESHOLD_BYTES\` | 64 KiB | frame size vs blob-store churn |`.
- localize_elements.py line 115 reads `BLOB_THRESHOLD_BYTES=64 KiB`.

### Command exit codes

- `.venv/bin/python -m ruff check src/substrate/topologies/swebench_solver/localize_elements.py` returns 0.

## done criteria

Both prose references name 64 KiB; no `16 KiB` string remains in the two files; ruff is clean.

## notes

`WORKING_AGREEMENT.md` line 40 still cites `technical_spec/draft5.md` as canonical, which card 364 made stale. That citation fix is a separate one-line edit, not this card; flag it, do not fold it in.

## self-review checklist

- [ ] Both edits are one cell / one comment, no other text moved.
- [ ] draft5 is untouched.
- [ ] No `16 KiB` string remains in the two files.
- [ ] No new tags; no record change.
