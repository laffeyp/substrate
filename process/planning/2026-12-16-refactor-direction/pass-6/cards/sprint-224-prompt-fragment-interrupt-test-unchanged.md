---
id: 224
status: pending
phase: 6
pass_kind: observation
---

# Sprint 224 — prompt fragment interrupt test unchanged

*Committed in substrate-ui.*

Repository: substrate-ui. Every path and command is from its root.

## scope

After substrate pass 6 removes deprecated library forms, `tests/topologies/session/prompt_assembly/test_prompt_fragment_interrupt.py` needs no edit: as pass 5 card 963 leaves it, the topology holds `SESSION_INPUT`, the interrupt is sent with `start_producer(Initial(SESSION_INPUT, request))`, and the live run uses `runtime.run` on a constructed `Runtime`.

## prerequisites

- Substrate repository `worktrees/pass6/substrate` branch `pass6` has pass-6 cards 001–130 built.
- `bash scripts/release/install-local-substrate.sh` returns 0 before this card runs.

## context_files

- `../standards/python-form.md`, rule 21
- `../sdd-kit-3/AGENTS.md`
- `../substrate/process/planning/2026-12-16-refactor-direction/pass-6/T0.md`
- `../substrate/process/planning/2026-12-16-refactor-direction/FORM-substrate-ui.md`, "Input from outside"
- `tests/topologies/session/prompt_assembly/test_prompt_fragment_interrupt.py` as pass 5 card 963 leaves it
- `topologies/session/session_inputs/input_producer.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No line of the test file changes; both tests keep their names and assertions.

## artifact contract

### Files created

- none

### Files modified

- none

### Content assertions

- `git grep -nE 'inject_event|append_at_rest|resume_event=|external=' -- tests/topologies/session/prompt_assembly/test_prompt_fragment_interrupt.py` exits 1.
- `grep -n 'start_producer(Initial(SESSION_INPUT, request))' tests/topologies/session/prompt_assembly/test_prompt_fragment_interrupt.py` returns exactly one line.
- `test "$(grep -c '^def test_' tests/topologies/session/prompt_assembly/test_prompt_fragment_interrupt.py)" -eq 2`
- `git diff --exit-code -- tests/topologies/session/prompt_assembly/test_prompt_fragment_interrupt.py` returns 0.

### Command exit codes

- `uv run --project . python -m pytest tests/topologies/session/prompt_assembly/test_prompt_fragment_interrupt.py -q -p no:cacheprovider` returns 0.

### Builder commit

`git -c core.hooksPath=.githooks commit --allow-empty -m "pass 6, card 224: prompt fragment interrupt test unchanged"`

## observation contract

None; the card changes no behavior.

## done criteria

The test file is unchanged and both tests pass on pass-6 substrate.

## notes

`PromptFragment` is a session event type, not the removed substrate `Fragment` topology form.

## self-review checklist

- [x] Scope names one verifiable property.
- [x] Prerequisite card 963 state is quoted.
- [x] Signal contract reads "none — behavior-preserving".
- [x] One file, one concept; no source edit.