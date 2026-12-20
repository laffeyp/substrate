---
id: 163
status: pending
phase: 4
pass_kind: architecture
---

# Sprint 163 — what the finder of the adversarial pair is asked

## scope

The finder's prompt and its system prompt are template files, with the text of the old module.

## prerequisites

- 008 (creates `examples/prompts.py`)
- 161 (creates the package)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `examples/prompts.py`, as card 008 creates it
- `src/substrate/examples/adversarial_pair.py`, lines 75 and 99

## signal contract

### Emits

- none; the files are text

### Consumes

- the files under `context_files`

### Invariants

- The text of both prompts is that of the old module.

## artifact contract

### Files created

- `examples/adversarial_pair/templates/find.j2`
- `examples/adversarial_pair/templates/finder_system.j2`

### Files modified

- none

### Edits

**`examples/adversarial_pair/templates/find.j2`**, the whole new file:

```
Name the single worst flaw in this artifact in one short sentence:
{{ artifact }}
```

**`examples/adversarial_pair/templates/finder_system.j2`**, the whole new file:

```
You find one flaw.
```

### Content assertions

- `grep -q "^{{ artifact }}$" examples/adversarial_pair/templates/find.j2`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 python -c "from examples.prompts import prompt_environment as p; e = p('examples.adversarial_pair'); assert e.get_template('finder_system.j2').render() == 'You find one flaw.'; e.get_template('find.j2')"` returns 0

## observation contract

Card 168 compares the finder's prompt with its text.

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
