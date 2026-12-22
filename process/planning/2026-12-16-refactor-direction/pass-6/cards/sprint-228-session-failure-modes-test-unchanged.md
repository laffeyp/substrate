---
id: 228
status: pending
phase: 6
pass_kind: observation
---

# Sprint 228 — session failure modes test unchanged

*Committed in substrate-ui.*

Repository: substrate-ui. Every path and command is from its root.

## scope

After substrate pass 6 removes deprecated library forms, `tests/topologies/session/test_session_topology_failure_modes.py` needs no edit: first turns use `topology.run` or held `runtime.run`, later turns use `Runtime(…).resume_with(…, Initial(SESSION_INPUT, …))`, and interrupts still cancel through `cancel_producer`, with no `resume_event=` path.

## prerequisites

- Substrate repository `worktrees/pass6/substrate` branch `pass6` has pass-6 cards 001–130 built.
- `bash scripts/release/install-local-substrate.sh` returns 0 before this card runs.

## context_files

- `../standards/python-form.md`, rule 21
- `../sdd-kit-3/AGENTS.md`
- `../substrate/process/planning/2026-12-16-refactor-direction/pass-6/T0.md`
- `../substrate/process/planning/2026-12-16-refactor-direction/FORM-substrate-ui.md`, "Input from outside"
- `tests/topologies/session/test_session_topology_failure_modes.py`
- `topologies/session/session_inputs/input_producer.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No line of the test file changes; every `@pytest.mark.asyncio` test keeps its name.

## artifact contract

### Files created

- none

### Files modified

- none

### Content assertions

- `git grep -nE 'inject_event|append_at_rest|resume_event=|Runtime\.resume\(' -- tests/topologies/session/test_session_topology_failure_modes.py` exits 1.
- `grep -c 'resume_with' tests/topologies/session/test_session_topology_failure_modes.py` prints `5`.
- `grep -n 'return await runtime.run(topology)' tests/topologies/session/test_session_topology_failure_modes.py` returns exactly one line.
- `git diff --exit-code -- tests/topologies/session/test_session_topology_failure_modes.py` returns 0.

### Command exit codes

- `uv run --project . python -m pytest tests/topologies/session/test_session_topology_failure_modes.py -q -p no:cacheprovider` returns 0.

### Builder commit

`git -c core.hooksPath=.githooks commit --allow-empty -m "pass 6, card 228: session failure modes test unchanged"`

## observation contract

None; the card changes no behavior.

## done criteria

The test module is unchanged and all async failure-mode tests pass on pass-6 substrate.

## notes

Pass 5 card 968 removed filters that hid warnings; this file was read again and still names only public substrate APIs.

## self-review checklist

- [x] Scope names one verifiable property.
- [x] Signal contract reads "none — behavior-preserving".
- [x] One file, one concept; no source edit.