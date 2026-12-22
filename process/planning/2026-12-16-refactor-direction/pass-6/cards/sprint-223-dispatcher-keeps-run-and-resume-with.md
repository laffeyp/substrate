---
id: 223
status: pending
phase: 6
pass_kind: observation
---

# Sprint 223 — dispatcher keeps run and resume_with

*Committed in substrate-ui.*

Repository: substrate-ui. Every path and command is from its root.

## scope

After substrate pass 6 removes deprecated library forms, `topologies/session/turn_execution/dispatcher.py` needs no edit: a fresh turn still uses `runtime.run(topology, name="session")` and a later turn still uses `runtime.resume_with(topology, Initial(SESSION_INPUT, event))`, with no `resume_event=` on `Runtime.resume`, as T0 and the form require.

## prerequisites

- Substrate repository `worktrees/pass6/substrate` branch `pass6` has pass-6 cards 001–130 built.
- `bash scripts/release/install-local-substrate.sh` returns 0 before this card runs.

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `../substrate/process/planning/2026-12-16-refactor-direction/pass-6/T0.md`
- `../substrate/process/planning/2026-12-16-refactor-direction/FORM-substrate-ui.md`, "Input from outside" and "What pass 6 changes"
- `WORKING_AGREEMENT.md`, "Comments" and "Build and verification commands"
- `topologies/session/turn_execution/dispatcher.py`
- `topologies/session/session_inputs/input_producer.py` (`SESSION_INPUT`)

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No line of `topologies/session/turn_execution/dispatcher.py` changes.

## artifact contract

### Files created

- none

### Files modified

- none

### Content assertions

- `git grep -nE 'from substrate\.(runtime|predicate\.definition|producer\.(definition|embedded|failure)|topology\.(builder|definition)|trigger\.definition|view\.definition)' -- topologies/session/turn_execution/dispatcher.py` exits 1.
- `git grep -nE 'inject_event|append_at_rest|resume_event=|as_fragment|Topology\.external' -- topologies/session/turn_execution/dispatcher.py` exits 1.
- `grep -n 'runtime.run(topology, name="session")' topologies/session/turn_execution/dispatcher.py` returns exactly one line.
- `grep -n 'runtime.resume_with(topology, Initial(SESSION_INPUT, event))' topologies/session/turn_execution/dispatcher.py` returns exactly one line.
- `git diff --exit-code -- topologies/session/turn_execution/dispatcher.py` returns 0.

### Command exit codes

- `uv run --project . python -m pytest tests/topologies/session/turn_execution/test_first_turn_uses_run.py tests/topologies/session/turn_execution/test_dispatcher.py -q -p no:cacheprovider` returns 0.

### Builder commit

`git -c core.hooksPath=.githooks commit --allow-empty -m "pass 6, card 223: dispatcher keeps run and resume_with"`

## observation contract

None; the card changes no behavior.

## done criteria

The dispatcher is unchanged and its first-turn and dispatcher tests pass against pass-6 substrate.

## notes

Pass 5 card 447 moved later turns to `resume_with` and left `_run` on `runtime.run`; pass 6 substrate deletion must not remove those public methods.

## rules

- 12: `resume_with`, `Initial`, and `SESSION_INPUT` are the existing forms named in the form.

## self-review checklist

- [x] Scope names one verifiable property.
- [x] `context_files` lists what the builder reads.
- [x] Signal contract reads "none — behavior-preserving".
- [x] Assertions and pytest are runnable.
- [x] One file, one concept; no source edit.