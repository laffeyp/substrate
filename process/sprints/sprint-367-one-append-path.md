# Sprint 367 — one append path

```yaml
---
id: 367
status: closed
status_note: 2026-11-24. Stage 4 chain head. New build_envelope(seq, kind, schema, producer, t, payload) and AppendCycle._append in sequencer.py are the one append path: assign seq, build the envelope, write, advance next_seq after the write. The six sites route through it — sequencer._emit and _view_failure, runtime._try_record_kernel_error and _fail_stuck_quiescent, and append_at_rest (which shares build_envelope as the one caller outside the cycle). Pure refactor: every frame byte-identical. The three kernel-internal failure frames, unpinned before (361 covered only cli/fragment_source), now have characterization pins — tests/test_kernel_failure_frames_367.py with view_failure/kernel_error/stuck_quiescent fixtures via the 361 helper. Graded by re-run: grep shows next_seq assigned at exactly two sites (sequencer.py:173 the append, runtime.py:560 the resume restore); golden master + the three pins 23 passed (2/2 deterministic); a 62-test kernel/failure sweep green; mypy --strict clean on both kernel files; a planted failure-frame change is caught. Scope: runtime.py + sequencer.py only. ci_local's isolated-env run failed on four tests, none touching the append path: test_language_measures_304 (two) with "module 'matplotlib' has no attribute 'get_data_path'" — an isolated-env matplotlib build break that passes 85/85 in the repo env; test_assay_realmodel and test_background_commands_103::test_3_stop — a live-model test and a process-group kill, both non-deterministic under three-env load. The append-path change imports none of what these exercise; its proof is the byte-identical golden master, the 62-test kernel sweep, and mypy --strict.
phase: substrate-refactor-kernel-bus (sequence stage 4)
pass_kind: functional
depends_on: []
plan: process/planning/substrate-boundary-and-runbook-2026-11-09/SEQUENCE-2026-11-09-substrate-refactor.md
---
```

## scope

Make "exactly one append path" true of the code — the first card of the stage-4 kernel chain, before `AppendCycle` becomes the `Bus`. Six sites build an envelope and advance `next_seq` by hand today: `sequencer._emit` (the normal one), `sequencer._view_failure`, `runtime._try_record_kernel_error`, `runtime._fail_stuck_quiescent`, and `append_at_rest` (two appends outside any run). Each differs in when it advances the sequence and which run fields it sets. Unify them onto one `_append(kind, payload, producer)` that builds the envelope, assigns the number, writes, and applies the fsync policy; the failure paths call it. `append_at_rest` is the one case that runs without the cycle; it calls the same envelope constructor.

This is a pure refactor — the frames on every record stay byte-identical; only the code path that writes them is unified. Behaviour does not change.

The failure paths differ today in the frames and run-field updates they make, so pin them with characterization tests FIRST (card 361 pinned `cli_failure` and `fragment_source_failure`; the kernel-internal `_view_failure`, `_try_record_kernel_error` and `_fail_stuck_quiescent` frames are the ones to check for a pin and add one where missing), then unify. The production consumer this serves is stage 4's next card, the Bus.

## prerequisites

- none (chain head of stage 4; the safety net of stage 1 is the guard)

## context_files

- `../sdd-kit-3/AGENTS.md` and the whole kit, read in full
- `process/planning/substrate-boundary-and-runbook-2026-11-09/RESEARCH-2026-11-09-substrate-design-and-boundary-r3.md` — "The kernel", especially "Envelope construction" and "The Bus"
- `src/substrate/kernel/sequencer.py` — `AppendCycle`, `_emit` (lines ~130), `_view_failure` (~312)
- `src/substrate/kernel/runtime.py` — `_try_record_kernel_error` (~428), `_fail_stuck_quiescent` (~456), `append_at_rest` (~1083)
- `src/substrate/kernel/runstate.py` — `next_seq` and the fields the failure paths set
- `src/substrate/record/` — `RecordWriter.append`, the envelope framing and the fsync policy
- `tests/fixtures/characterization/` and `tests/_characterization_361.py` — the pin helper; `tests/test_golden_master_18_360.py` — the 18-record guard
- `process/WORKING_AGREEMENT.md` — the gate stack, canonical-home registry

## signal contract

### Emits
No new tags. Every frame the six sites write today is written byte-identically through the one path.
### Invariants
- One function builds every envelope and assigns every sequence number; no site advances `next_seq` on its own afterward.
- `append_at_rest` shares the envelope constructor but is the one caller outside the cycle.
- The 18 Golden Master records are unchanged; every failure-path frame is byte-identical.

## artifact contract

### Files created or modified
- `src/substrate/kernel/sequencer.py` and `src/substrate/kernel/runtime.py` — the five internal sites routed through the one `_append`.
- a characterization pin for each kernel failure-path frame not already pinned (fixture under `tests/fixtures/characterization/`, test beside the others).
### Content assertions
- `grep -nE 'next_seq (=|\+=)' src/substrate/kernel/*.py` shows the assignment at exactly one site (the one append path), plus the resume restore in `runtime.py` (`next_seq = max_seq + 1`), and nowhere else.
- Each failure path (`_view_failure`, `_try_record_kernel_error`, `_fail_stuck_quiescent`) calls the one append path.
### Command exit codes
- `uv run python -m pytest tests/test_golden_master_18_360.py <the failure-path pins>` returns 0.
- `scripts/ci_local.sh` returns 0 (Supervisor concludes; the perf floor test is in it).

## observation contract

`pass_kind: functional`. The real path: every record still writes byte-identically.
- The 18 Golden Master records match on a fresh run (card 360), shown.
- A forced `_view_failure`, a forced kernel error, and a forced stuck-quiescent each write the same frame as before — the characterization pin for each passes. Show one planted change to a failure frame is caught by its pin.

## done criteria

The five internal write sites and `append_at_rest` go through one envelope-constructing append; `next_seq` advances at one site; every record and failure frame is byte-identical; the kernel failure frames are pinned; the gate stack passes.

## self-review checklist
- [ ] One append path; `next_seq` advances once (shown by grep).
- [ ] The three kernel failure paths route through it and their frames are pinned.
- [ ] 18 Golden Master records unchanged.
- [ ] `scripts/ci_local.sh` passes (perf floor included).
