---
id: 162
status: pending
phase: 4
pass_kind: architecture
---

# Sprint 162 — what the writer of the adversarial pair is asked

## scope

The two prompts of the writer, the first and the revision, are template files. Each renders to the text the old module builds.

## prerequisites

- 008 (creates `examples/prompts.py`)
- 161 (creates the package)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `examples/prompts.py`, as card 008 creates it
- `src/substrate/examples/adversarial_pair.py`, lines 54–61

## signal contract

### Emits

- none; the files are text

### Consumes

- the files under `context_files`

### Invariants

- The text of both prompts is that of the old module.

## artifact contract

### Files created

- `examples/adversarial_pair/templates/write.j2`
- `examples/adversarial_pair/templates/revise.j2`

### Files modified

- none

### Edits

**`examples/adversarial_pair/templates/write.j2`**, the whole new file:

```
Write a short artifact (a few sentences).
```

**`examples/adversarial_pair/templates/revise.j2`**, the whole new file:

```
Here is an artifact:
{{ artifact }}

A reviewer found this flaw: {{ flaw }}
Revise the artifact to fix it; reply with only the revised artifact.
```

### Content assertions

- `grep -q "A reviewer found this flaw: {{ flaw }}" examples/adversarial_pair/templates/revise.j2`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 python -c "from examples.prompts import prompt_environment as p; e = p('examples.adversarial_pair'); assert e.get_template('write.j2').render() == 'Write a short artifact (a few sentences).'; e.get_template('revise.j2')"` returns 0

## observation contract

Card 168 compares the revision with its text.

## rules

- 16: a prompt has one home, the file beside the topology that uses it.

## done criteria

Both templates load from the package.

## notes

None.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] A later card holds the observation.
- [x] Two files, one concept.
