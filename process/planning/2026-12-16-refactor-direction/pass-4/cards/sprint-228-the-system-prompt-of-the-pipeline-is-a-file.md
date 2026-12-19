---
id: 228
status: pending
phase: 4
pass_kind: architecture
---

# Sprint 228 — the system prompt of the pipeline is a file

## scope

`examples/pipeline/templates/transform_system.j2` is created. It tells a live model what to do with the text of a row. Its words are those of the old walkthrough.

## prerequisites

- none

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate/examples/spec_references/walkthrough.py`, lines 93–98

## signal contract

### Emits

- none; no Topology runs

### Consumes

- the files under `context_files`

### Invariants

- The text does not change.

## artifact contract

### Files created

- `examples/pipeline/templates/transform_system.j2`

### Files modified

- none

### Edits

**`examples/pipeline/templates/transform_system.j2`**, the whole new file:

```
Uppercase the input word. Reply with ONLY the uppercased word.
```

### Content assertions

- `grep -qx "Uppercase the input word. Reply with ONLY the uppercased word." examples/pipeline/templates/transform_system.j2`

### Command exit codes

- `test -s examples/pipeline/templates/transform_system.j2` returns 0

## observation contract

None; card 233 observes the model that is told this.

## rules

- 11: the wording of a prompt is in one file, apart from the code that sends it.

## done criteria

The file exists with the old words.

## notes

The prompt itself is the text of a row and needs no template.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
