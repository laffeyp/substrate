---
id: 136
status: pending
phase: 6
pass_kind: docs
---

# Sprint 136 — draft6 baseline not on Topology

## scope

`docs/specs/technical_spec/draft6.md` §7 states that `RunStarted.payload.baseline` may appear on records written before pass 6, but a new `Topology` declaration does not carry `baseline`; session-owned baseline has one home on `SessionStarted` (application topology), not on the kernel `Topology` type.

## prerequisites

- 132

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/PLAN-2026-12-16-refactor-direction-r4.md`, Topology.baseline bullet
- `process/planning/2026-12-16-refactor-direction/pass-6/T0.md`
- `src/substrate/event/lifecycle.py`, `RunStarted`
- `docs/specs/technical_spec/draft6.md`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- files under `context_files`

### Invariants

- Only `docs/specs/technical_spec/draft6.md` changes.

## artifact contract

### Files created

- none

### Files modified

- `docs/specs/technical_spec/draft6.md`

### Edits

After the §7 JSON example closing ``` (after line 628), insert before **"Schema descriptors are full JSON Schema documents"**:

```markdown
**Baseline metadata.** Frame 0 may still carry a `baseline` object on
records written before pass 6; readers decode it through `RunStarted`
unchanged. The `Topology` type no longer has a `baseline` field — the
session topology records fixture and seed metadata once on
`SessionStarted.baseline` (application layer) instead of duplicating it
on `RunStarted` (plan pass 6, rule 16 one home). New kernel runs omit
`RunStarted.baseline` unless a topology layer still supplies it during a
transition; the field is not part of the normative `Topology` authoring
surface in §16.
```

### Content assertions

- `git grep -n 'no longer has a `baseline` field' docs/specs/technical_spec/draft6.md` exits 0
- `git grep -n 'SessionStarted.baseline' docs/specs/technical_spec/draft6.md` exits 0

### Command exit codes

- none (Markdown only)

## observation contract

- omitted

## done criteria

§7 explains baseline on old records and the removal from `Topology` without deleting the example JSON line.

## notes

The example JSON `baseline` key stays as an illustration of historical frames.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] Context includes plan and `RunStarted`.
- [x] Signal contract: none — behavior-preserving.
- [x] Gradable assertions.
- [x] One file, one concept.