---
id: 364
status: pending
phase: 4
pass_kind: docs
---

# Sprint 364 — two dated designs name no bundled catalogue

## scope

One line of `docs/design/interactive-agent.md` and one of `docs/design/output-conformance-design.md` speak of bundled topologies. The first names the examples, the second the ready-made topologies.

## prerequisites

- 321 (every example is in `examples/`)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `docs/design/interactive-agent.md`
- `docs/design/output-conformance-design.md`

## signal contract

### Emits

- none — documentation

### Consumes

- the files under `context_files`

### Invariants

- No decision, question or proposal of either design changes.

## artifact contract

### Files created

- none

### Files modified

- `docs/design/interactive-agent.md`
- `docs/design/output-conformance-design.md`

### Edits

Line numbers are those of the files at `27931d79`. Each old text is a part of its line.

**`docs/design/interactive-agent.md`**, line 40. Old:

```markdown
- `run <topology>` — launch a bundled topology live
```

New:

```markdown
- `run <topology>` — launch one of the examples live
```

**`docs/design/output-conformance-design.md`**, line 185. Old:

```markdown
5. **Where the topology lives in the bundled catalogue.** `topologies/output_conformance/` is the proposed home;
```

New:

```markdown
5. **Where the topology lives.** `topologies/output_conformance/`, beside the ready-made topologies, is the proposed home;
```

### Content assertions

- `sh -c '! grep -n "bundled" docs/design/interactive-agent.md docs/design/output-conformance-design.md'`

### Command exit codes

- `git diff --check -- docs/design/interactive-agent.md docs/design/output-conformance-design.md` returns 0

## observation contract

None; documentation.

## rules

- 17: one concept keeps one word. There are examples and there are ready-made topologies, and nothing is bundled.

## done criteria

Neither page speaks of a bundled topology.

## notes

Both pages are designs with a date, of 2026-07-01 and 2026-08-09, and say so in their first lines. What else they name, such as `CliResponder`, `/api/launch` and `assay/stats.py`, is the state their design was written against, and stays.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
