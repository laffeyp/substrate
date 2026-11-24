# Sprint 368 — AppendCycle becomes the Bus

```yaml
---
id: 368
status: closed
status_note: 2026-11-24. AppendCycle renamed Bus, file git-mv'd sequencer.py → bus.py (grep AppendCycle in src → none). Runtime._submit_emission and _writer_loop moved into Bus verbatim, with reference redirects only (self._cyc.cycle → self.cycle; _flush_scheduled/_consult_termination/_fail_stuck_quiescent/_stats stay Runtime-owned via a transitional Bus→Runtime back-reference until 372). Admission (inbox + credit semaphore) and the sequencing fields are read where they live on RunState — the same st object the Bus holds and submissions post to; not moved (card 372). Pure refactor: every frame byte-identical. Graded by re-run on a quiet box: the session node 1 passed 0.21s, all three guards (golden master 18, resume, the 367 failure pins) 29 passed 0.87s, mypy --strict clean across the whole kernel (9 files). Supervisor misdiagnosis logged: I stacked three heavy runs at once, thrashed the box, and misread the resulting pytest fixture-setup stall (getpass/tmp_path) as a writer-loop hang; a quiet-box re-run showed 0.21s. Rename follow-through touched runstate.py/lifecycle.py/record/inputs.py (prose pointers) and test_errors_name_the_value_297.py (a file-path string). ci_local's isolated-env run failed on five tests across the three envs, all orthogonal to the Bus and all re-run green on the quiet box: test_language_measures_304 (two) — the isolated-env matplotlib get_data_path break, 85/85 in the repo env; test_background_commands_103 (two) and test_coding_gate_kills_its_group — process-group timing tests that failed only in an env that took 56 minutes (box thrash), exit 0 on the quiet box; and test_active_runtimes (an env-3 error) — 3 passed 0.44s on the quiet box. The Bus's proof is the byte-identical golden master, the 29-test guard set, test_active_runtimes, and mypy --strict, all on a quiet box.
phase: substrate-refactor-kernel-bus (sequence stage 4)
pass_kind: functional
depends_on: [367]
plan: process/planning/substrate-boundary-and-runbook-2026-11-09/SEQUENCE-2026-11-09-substrate-refactor.md
---
```

## scope

The Bus is the specification's central object; in the code it is spread across `RunState.inbox`/`credits` (admission), `Runtime._submit_emission` (submission), `Runtime._writer_loop` (the writer loop), and `AppendCycle` (the cycle). No file, class or function is named Bus. This card makes `AppendCycle` the seed and moves the pieces into it, then renames it `Bus`: admission (the inbox queue, the credit semaphore) and `_submit_emission` move in, then the writer loop. One class then owns admission, the control queue, the sequence counter, the six-step cycle, and the append path card 367 built. `RunState`'s fields are taken by the Bus at card 372, not here — this card moves the methods and renames, leaving the fields where they are and reading them as today.

Pure refactor: the frames on every record stay byte-identical, the admission bound and lifecycle-skip-the-semaphore behaviour unchanged. The design paper's grounds: a Bus that merely forwards to `RunState` would add a layer and hide nothing, so the methods move in rather than wrap.

## prerequisites

- 367 (one append path — the Bus's `_append`)

## context_files

- `../sdd-kit-3/AGENTS.md` and the whole kit, read in full
- `process/planning/substrate-boundary-and-runbook-2026-11-09/RESEARCH-2026-11-09-substrate-design-and-boundary-r3.md` — "The Bus", "How a run works" (the writer loop and admission steps), "Envelope construction"
- `src/substrate/kernel/sequencer.py` — `AppendCycle`, `_append` (card 367), the six-step `cycle`
- `src/substrate/kernel/runtime.py` — `_submit_emission`, `_writer_loop`, `_flush_scheduled`, and how `Runtime` drives the cycle
- `src/substrate/kernel/runstate.py` — `inbox`, `credits`, `control`, `next_seq` (read in place this card)
- `tests/test_golden_master_18_360.py`, `tests/test_kernel_failure_frames_367.py`, `tests/test_resume.py`, `tests/fixtures/characterization/` — the guards
- `process/WORKING_AGREEMENT.md` — the gate stack, the canonical-home registry (the Bus's row)

## signal contract

### Emits
No new tags. Admission, submission and the writer loop keep their behaviour; frames are byte-identical.
### Invariants
- One class (`Bus`, née `AppendCycle`) owns admission, submission, the control queue, the sequence counter, the cycle and the append path.
- The credit semaphore bound and the lifecycle-skips-the-semaphore rule are unchanged; a full inbox still cannot block the writer's own bookkeeping.
- `RunState` fields are read where they live today; moving them is card 372.

## artifact contract

### Files created or modified
- `src/substrate/kernel/sequencer.py` — `AppendCycle` gains admission, `_submit_emission` and the writer loop, and is renamed `Bus` (the file may rename to `bus.py` or stay; the author settles it against the canonical-home registry and updates the row).
- `src/substrate/kernel/runtime.py` — `_submit_emission` and `_writer_loop` leave `Runtime`; it calls the Bus.
### Content assertions
- A class named `Bus` owns `submit`/`post`/the writer loop/the cycle; `Runtime` no longer defines `_submit_emission` or `_writer_loop`.
- `grep -rn 'AppendCycle' src/substrate` returns nothing (fully renamed) or only a back-compat alias the card names.
### Command exit codes
- `uv run python -m pytest tests/test_golden_master_18_360.py tests/test_kernel_failure_frames_367.py tests/test_resume.py` returns 0.
- `uv run mypy --strict src/substrate/kernel/sequencer.py src/substrate/kernel/runtime.py` returns 0.
- `scripts/ci_local.sh` returns 0 (Supervisor concludes).

## observation contract

`pass_kind: functional`. The real path: runs still execute identically.
- The 18 Golden Master records match on a fresh run; the parked-session fixture resumes; the three failure pins hold. Show the counts.
- Rubber Duck Pass: no new tags; narrate that admission, submission and the writer loop moved class without changing a frame, an order or a timing.

## done criteria

`AppendCycle` is the `Bus`, owning admission, submission, the writer loop, the cycle and the append path; `Runtime` calls it; every record is byte-identical; the gate stack passes.

## self-review checklist
- [ ] One `Bus` owns admission, submission, the writer loop, the cycle.
- [ ] `Runtime` no longer defines `_submit_emission`/`_writer_loop`.
- [ ] 18 Golden Master records unchanged; parked fixture resumes.
- [ ] Canonical-home row updated; `scripts/ci_local.sh` passes.
```
