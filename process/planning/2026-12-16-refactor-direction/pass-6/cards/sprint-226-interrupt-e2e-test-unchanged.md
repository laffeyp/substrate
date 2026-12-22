---
id: 226
status: pending
phase: 6
pass_kind: observation
---

# Sprint 226 — interrupt end-to-end test unchanged

*Committed in substrate-ui.*

Repository: substrate-ui. Every path and command is from its root.

## scope

After substrate pass 6 removes deprecated library forms, `tests/topologies/session/test_interrupt_end_to_end.py` needs no edit: it still runs `SessionTopology` on a held `Runtime`, injects `InterruptRequested` through `start_producer(Initial(SESSION_INPUT, request))`, and pins the frame stream fixture as before.

## prerequisites

- Substrate repository `worktrees/pass6/substrate` branch `pass6` has pass-6 cards 001–130 built.
- `bash scripts/release/install-local-substrate.sh` returns 0 before this card runs.

## context_files

- `../standards/python-form.md`, rule 21
- `../sdd-kit-3/AGENTS.md`
- `../substrate/process/planning/2026-12-16-refactor-direction/pass-6/T0.md`
- `tests/topologies/session/test_interrupt_end_to_end.py`
- `topologies/session/session_inputs/input_producer.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No line of the test file changes.

## artifact contract

### Files created

- none

### Files modified

- none

### Content assertions

- `git grep -nE 'inject_event|append_at_rest|resume_event=' -- tests/topologies/session/test_interrupt_end_to_end.py` exits 1.
- `grep -n 'start_producer(Initial(SESSION_INPUT, request))' tests/topologies/session/test_interrupt_end_to_end.py` returns exactly one line.
- `grep -n 'runtime.run(topology)' tests/topologies/session/test_interrupt_end_to_end.py` returns exactly one line.
- `git diff --exit-code -- tests/topologies/session/test_interrupt_end_to_end.py` returns 0.

### Command exit codes

- `uv run --project . python -m pytest tests/topologies/session/test_interrupt_end_to_end.py -q -p no:cacheprovider` returns 0.

### Builder commit

`git -c core.hooksPath=.githooks commit --allow-empty -m "pass 6, card 226: interrupt e2e test unchanged"`

## observation contract

None; the card changes no behavior.

## done criteria

The test module is unchanged and every test in it passes on pass-6 substrate.

## notes

Card 448 moved production interrupts to `SESSION_INPUT`; this file already matched that form in pass 5.

## self-review checklist

- [x] Scope names one verifiable property.
- [x] Signal contract reads "none — behavior-preserving".
- [x] One file, one concept; no source edit.