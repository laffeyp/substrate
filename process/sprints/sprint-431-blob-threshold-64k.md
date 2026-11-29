# Sprint 431 — raise BLOB_THRESHOLD_BYTES from 16 KiB to 64 KiB

```yaml
---
id: 431
status: closed
status_note: 2026-11-28. BLOB_THRESHOLD_BYTES raised to 64 KiB in constants.py. Five test observers re-pointed from a hardcoded 20 KiB / 16 KiB to BLOB_THRESHOLD_BYTES + 1: test_robustness.py (lines 171, 189, 359, 380), test_record_integrity_250.py (145), test_blob_claim_check_095.py (27), test_append_at_rest_k340.py (untouched, already derived from the constant), and test_replay.py (152 — the Level-2 blob-input test, found after the card was written; it names 20 KiB the same way). Graded by re-run: 48 offload tests passed, golden master 19 passed, ruff check + format clean. No record byte changed.
phase: tool-loop-output-caps
pass_kind: functional
depends_on: []
```

## scope

Change `BLOB_THRESHOLD_BYTES` in `src/substrate/constants.py` from `16 * 1024` to `64 * 1024`. Three test fixtures hardcode the old line as `20 * 1024` with a "> 16 KiB" comment and would stop exercising the offload path; re-point each to `BLOB_THRESHOLD_BYTES + 1` so they stay honest at the new threshold. No committed record crosses the line (no `"$blob"` in `tests/golden` or any topology `records/`), so the golden master is byte-identical. One verifiable property: a payload of `BLOB_THRESHOLD_BYTES + 1` bytes offloads to a `{"$blob", "bytes"}` stub, and the golden master test returns 0.

## prerequisites

none

## context_files

Read each in full:

- `../sdd-kit-3/AGENTS.md` and the whole kit
- `src/substrate/constants.py` (line 28)
- `src/substrate/kernel/bus.py` (`_maybe_offload`, lines 495–504)
- `src/substrate/kernel/runtime.py` (line 889)
- `tests/test_robustness.py` (line 170), `tests/test_record_integrity_250.py` (line 144), `tests/test_blob_claim_check_095.py` (line 26)
- `tests/test_append_at_rest_k340.py` (line 92 — the one test that already derives its size from the constant; the pattern to follow)
- `docs/specs/technical_spec/draft5.md` §3.7 and §19

## signal contract

### Emits

No new tags. No record change.

### Invariants

- `BLOB_THRESHOLD_BYTES == 64 * 1024`.
- The three re-pointed tests exercise the offload path at the new threshold; `test_append_at_rest_k340.py` is untouched.
- The golden master and every committed record stay byte-identical.

## artifact contract

### Files modified

- `src/substrate/constants.py` (one value, line 28)
- `tests/test_robustness.py` (lines 171, 189, 359, 380)
- `tests/test_record_integrity_250.py` (line 145)
- `tests/test_blob_claim_check_095.py` (line 27)
- `tests/test_replay.py` (line 152 — the Level-2 blob-input test; found after the card was written)

### Content assertions

- `src/substrate/constants.py` reads `BLOB_THRESHOLD_BYTES = 64 * 1024`.
- Each of the three tests now imports `BLOB_THRESHOLD_BYTES` from `substrate.constants` and sets its payload length to `BLOB_THRESHOLD_BYTES + 1` (or a literal above 64 KiB), with the comment updated to name 64 KiB.
- `test_append_at_rest_k340.py` is unchanged.

### Command exit codes

- `.venv/bin/python -m pytest tests/test_robustness.py tests/test_record_integrity_250.py tests/test_blob_claim_check_095.py tests/test_append_at_rest_k340.py` returns 0.
- `.venv/bin/python -m pytest tests/test_golden_master_18_360.py` returns 0.

## observation contract

- A payload of `BLOB_THRESHOLD_BYTES + 1` bytes lands on the record as a `{"$blob", "bytes"}` stub; `resolve_blob_payload` redeems it to the full text.
- A payload of `BLOB_THRESHOLD_BYTES - 1` bytes stays inline (no stub).
- The golden master test passes (byte-identical replay holds).

## done criteria

The threshold is 64 KiB; the four offload tests pass at the new line; the golden master is byte-identical.

## notes

64 KiB sits above the field's 48–50 KiB read cap (Cline `MAX_READ_OUTPUT_CHARS = 48_000`, opencode `MAX_READ_BYTES = 50 * 1024`) and 16× under `FRAME_MAX_BYTES` (1 MiB). Hard-rule-6 bypass logged: four files, one concept — the three test files are observers of one constant change. The canonical spec is `draft5.md` per `WORKING_AGREEMENT.md` line 40; the §19 row update is a separate docs card, not this one.

## self-review checklist

- [ ] Scope is concrete and bounded: one constant plus its three test observers.
- [ ] `context_files` covers the constant, both offload call sites, and all four tests.
- [ ] No new tags; no record change.
- [ ] Command exit codes are runnable and named.
- [ ] The three test fixtures derive from the constant, not a hardcoded 16 KiB.
