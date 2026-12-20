---
id: 164
status: pending
phase: 4
pass_kind: architecture
---

# Sprint 164 — who the writer of the adversarial pair is told it is

## scope

The writer's system prompt is a template file, with the text of the old module.

## prerequisites

- 008 (creates `examples/prompts.py`)
- 161 (creates the package)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate/examples/adversarial_pair.py`, line 97

## signal contract

### Emits

- none; the file is text

### Consumes

- the files under `context_files`

### Invariants

- The text is that of the old module.

## artifact contract

### Files created

- `examples/adversarial_pair/templates/writer_system.j2`

### Files modified

- none

### Edits

**`examples/adversarial_pair/templates/writer_system.j2`**, the whole new file:

```
You write a short artifact.
```

### Content assertions

- `grep -q "^You write a short artifact\.$" examples/adversarial_pair/templates/writer_system.j2`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 python -c "from examples.prompts import prompt_environment as p; p('examples.adversarial_pair').get_template('writer_system.j2')"` returns 0

## observation contract

None; the model is told it in the test of card 169.

## rules

- 16: a prompt has one home, the file beside the topology that uses it.

## done criteria

The template loads from the package.

## notes

It is a card of its own because the example has five templates and a card changes two files at most.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
