---
id: 221
status: pending
phase: 6
pass_kind: observation
---

# Sprint 221 — one-shot runs keeps held Runtime.run

*Committed in substrate-ui.*

Repository: substrate-ui. Every path and command is from its root.

## scope

After substrate pass 6 removes deprecated library forms, `backend/applications/one_shot_runs.py` needs no edit: it imports only public `substrate` names, names no removed API, and still starts a held application run with `await runtime.run(topology, name=run.application)` in `_drive`, as T0 requires.

## prerequisites

- Substrate repository `worktrees/pass6/substrate` branch `pass6` has pass-6 cards 001–130 built.
- `bash scripts/release/install-local-substrate.sh` returns 0 before this card runs.

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `../substrate/process/planning/2026-12-16-refactor-direction/pass-6/T0.md`
- `../substrate/process/planning/2026-12-16-refactor-direction/FORM-substrate-ui.md`, "What pass 6 changes"
- `WORKING_AGREEMENT.md`, "Comments" and "Build and verification commands"
- `backend/applications/one_shot_runs.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No line of `backend/applications/one_shot_runs.py` changes.

## artifact contract

### Files created

- none

### Files modified

- none

### Content assertions

Run from substrate-ui root. Each command exits 1 (no match) unless noted.

- `git grep -nE 'from substrate\.(runtime|predicate\.definition|producer\.(definition|embedded|failure)|topology\.(builder|definition)|trigger\.definition|view\.definition)' -- backend/applications/one_shot_runs.py`
- `git grep -nE 'inject_event|append_at_rest|resume_event=|as_fragment|Topology\.external' -- backend/applications/one_shot_runs.py`
- `grep -n 'await runtime.run(topology, name=run.application)' backend/applications/one_shot_runs.py` returns exactly one line.
- `git diff --exit-code -- backend/applications/one_shot_runs.py` returns 0.

### Command exit codes

- `uv run --project . python -m pytest tests/backend/applications/test_one_shot_runs_report.py -q -p no:cacheprovider` returns 0.

### Builder commit

No substrate-ui file changes. After every assertion and command returns 0:

`git -c core.hooksPath=.githooks commit --allow-empty -m "pass 6, card 221: one-shot runs keeps held Runtime.run"`

## observation contract

None; the card changes no behavior.

## done criteria

The module is unchanged on disk, names no deprecated substrate form, and the one-shot run test passes against the installed pass-6 substrate.

## notes

Pass 5 card 991 stands in `Runtime` for some backend tests; this card runs the report test that exercises `OneShotRuns` and a real `Runtime.run` on an attached runtime.

## self-review checklist

- [x] Scope names one verifiable property.
- [x] `context_files` lists what the builder reads.
- [x] Signal contract reads "none — behavior-preserving".
- [x] Assertions and pytest are runnable; exit 0 means pass.
- [x] One file, one concept; no source edit.