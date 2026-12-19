---
id: 234
status: pending
phase: 4
pass_kind: architecture
---

# Sprint 234 — the prompts of code synthesis are files

## scope

`examples/code_synthesis/templates/` is created with the writer's prompt and its system prompt. With the old walkthrough's task the prompt renders to the old text.

## prerequisites

- 008 (creates `examples/prompts.py`, whose settings decide how a `.j2` file renders)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate/examples/spec_references/walkthrough.py`, lines 147–159

## signal contract

### Emits

- none; no Topology runs

### Consumes

- the files under `context_files`

### Invariants

- The text does not change.

## artifact contract

### Files created

- `examples/code_synthesis/templates/write.j2`
- `examples/code_synthesis/templates/writer_system.j2`

### Files modified

- none

### Edits

**`examples/code_synthesis/templates/write.j2`**, the whole new file:

```
Write {{ task }}.
```

**`examples/code_synthesis/templates/writer_system.j2`**, the whole new file:

```
Write ONLY Python code, no prose, no markdown fences.
```

### Content assertions

- `grep -qx "Write {{ task }}." examples/code_synthesis/templates/write.j2`
- `grep -qx "Write ONLY Python code, no prose, no markdown fences." examples/code_synthesis/templates/writer_system.j2`

### Command exit codes

- `test -s examples/code_synthesis/templates/write.j2` returns 0

## observation contract

None; cards 238 and 240 observe the runs that render them.

## rules

- 11: the wording of a prompt is in one file, apart from the code that sends it.

## done criteria

Both files exist. The task "two functions: add(a,b) returning a+b, and mul(a,b) returning a*b" gives the prompt of the old walkthrough.

## notes

None.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
