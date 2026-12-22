---
id: 222
status: pending
phase: 6
pass_kind: observation
---

# Sprint 222 — run table keeps held Runtime.run

*Committed in substrate-ui.*

Repository: substrate-ui. Every path and command is from its root.

## scope

After substrate pass 6 removes deprecated library forms, `topologies/session/build_and_review_runs/run_table.py` needs no edit: it uses `Initial` and `start_producer` for the caller's record, and still starts each held run with `runtime.run(topology, name=name)` on a worker-thread `Runtime`, as T0 requires.

## prerequisites

- Substrate repository `worktrees/pass6/substrate` branch `pass6` has pass-6 cards 001–130 built.
- `bash scripts/release/install-local-substrate.sh` returns 0 before this card runs.

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `../substrate/process/planning/2026-12-16-refactor-direction/pass-6/T0.md`
- `../substrate/process/planning/2026-12-16-refactor-direction/FORM-substrate-ui.md`, "What pass 6 changes"
- `WORKING_AGREEMENT.md`, "Comments" and "Build and verification commands"
- `topologies/session/build_and_review_runs/run_table.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No line of `topologies/session/build_and_review_runs/run_table.py` changes.

## artifact contract

### Files created

- none

### Files modified

- none

### Content assertions

- `git grep -nE 'from substrate\.(runtime|predicate\.definition|producer\.(definition|embedded|failure)|topology\.(builder|definition)|trigger\.definition|view\.definition)' -- topologies/session/build_and_review_runs/run_table.py` exits 1.
- `git grep -nE 'inject_event|append_at_rest|resume_event=|as_fragment|Topology\.external' -- topologies/session/build_and_review_runs/run_table.py` exits 1.
- `grep -n 'runtime.run(topology, name=name)' topologies/session/build_and_review_runs/run_table.py` returns exactly one line.
- `git diff --exit-code -- topologies/session/build_and_review_runs/run_table.py` returns 0.

### Command exit codes

- `uv run --project . python -m pytest tests/topologies/session/build_and_review_runs/test_run_table_ownership.py tests/topologies/session/build_and_review_runs/test_callers_hold.py -q -p no:cacheprovider` returns 0.

### Builder commit

`git -c core.hooksPath=.githooks commit --allow-empty -m "pass 6, card 222: run table keeps held Runtime.run"`

## observation contract

None; the card changes no behavior.

## done criteria

The module is unchanged, names no deprecated form, and the held-run tests pass.

## notes

Pass 5 cards 449, 465 and 469 refactored this file; pass 6 does not revisit it.

## self-review checklist

- [x] Scope names one verifiable property.
- [x] `context_files` lists what the builder reads.
- [x] Signal contract reads "none — behavior-preserving".
- [x] Assertions and pytest are runnable.
- [x] One file, one concept; no source edit.