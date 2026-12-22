---
id: 227
status: pending
phase: 6
pass_kind: observation
---

# Sprint 227 — reply and return test unchanged

*Committed in substrate-ui.*

Repository: substrate-ui. Every path and command is from its root.

## scope

After substrate pass 6 removes deprecated library forms, `tests/topologies/session/test_reply_and_return.py` needs no edit: most cases still call `Topology.run` on `SessionTopology`, and the hard-interrupt-during-tool case still holds a `Runtime` and uses `runtime.run(topo, name="session")` with `cancel_producer`, as T0 allows.

## prerequisites

- Substrate repository `worktrees/pass6/substrate` branch `pass6` has pass-6 cards 001–130 built.
- `bash scripts/release/install-local-substrate.sh` returns 0 before this card runs.

## context_files

- `../standards/python-form.md`, rule 21
- `../sdd-kit-3/AGENTS.md`
- `../substrate/process/planning/2026-12-16-refactor-direction/pass-6/T0.md`
- `tests/topologies/session/test_reply_and_return.py`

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

- `git grep -nE 'inject_event|append_at_rest|resume_event=|Runtime\.resume\(' -- tests/topologies/session/test_reply_and_return.py` exits 1.
- `grep -n 'runtime.run(topo, name="session")' tests/topologies/session/test_reply_and_return.py` returns exactly one line.
- `git diff --exit-code -- tests/topologies/session/test_reply_and_return.py` returns 0.

### Command exit codes

- `uv run --project . python -m pytest tests/topologies/session/test_reply_and_return.py -q -p no:cacheprovider` returns 0.

### Builder commit

`git -c core.hooksPath=.githooks commit --allow-empty -m "pass 6, card 227: reply and return test unchanged"`

## observation contract

None; the card changes no behavior.

## done criteria

The test module is unchanged and all five tests pass on pass-6 substrate.

## self-review checklist

- [x] Scope names one verifiable property.
- [x] Signal contract reads "none — behavior-preserving".
- [x] One file, one concept; no source edit.