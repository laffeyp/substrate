---
id: 225
status: pending
phase: 6
pass_kind: observation
---

# Sprint 225 — interrupt pending test unchanged

*Committed in substrate-ui.*

Repository: substrate-ui. Every path and command is from its root.

## scope

After substrate pass 6 removes deprecated library forms, `tests/topologies/session/session_inputs/test_interrupt_pending.py` needs no edit: it still reaches a live run through `threads.run_on_worker` and `runtime.run(session)` on a held `Runtime`, and still exercises pending interrupts through the session stack pass 5 left in place.

## prerequisites

- Substrate repository `worktrees/pass6/substrate` branch `pass6` has pass-6 cards 001–130 built.
- `bash scripts/release/install-local-substrate.sh` returns 0 before this card runs.

## context_files

- `../standards/python-form.md`, rule 21
- `../sdd-kit-3/AGENTS.md`
- `../substrate/process/planning/2026-12-16-refactor-direction/pass-6/T0.md`
- `tests/topologies/session/session_inputs/test_interrupt_pending.py`
- `topologies/session/turn_execution/threads.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No line of the test file changes; all four tests keep their names.

## artifact contract

### Files created

- none

### Files modified

- none

### Content assertions

- `git grep -nE 'inject_event|append_at_rest|resume_event=|Runtime\.resume\(' -- tests/topologies/session/session_inputs/test_interrupt_pending.py` exits 1.
- `grep -n 'runtime.run(session)' tests/topologies/session/session_inputs/test_interrupt_pending.py` returns exactly one line.
- `git diff --exit-code -- tests/topologies/session/session_inputs/test_interrupt_pending.py` returns 0.

### Command exit codes

- `uv run --project . python -m pytest tests/topologies/session/session_inputs/test_interrupt_pending.py -q -p no:cacheprovider` returns 0.

### Builder commit

`git -c core.hooksPath=.githooks commit --allow-empty -m "pass 6, card 225: interrupt pending test unchanged"`

## observation contract

None; the card changes no behavior.

## done criteria

The test module is unchanged and all four tests pass on pass-6 substrate.

## notes

Pass 5 card 447 added the dispatcher wait this file depends on; pass 6 does not revisit it.

## self-review checklist

- [x] Scope names one verifiable property.
- [x] Signal contract reads "none — behavior-preserving".
- [x] C12: no test removed.
- [x] One file, one concept; no source edit.