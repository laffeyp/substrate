---
id: 171
status: pending
phase: 4
pass_kind: architecture
---

# Sprint 171 — what the driver and the navigator are asked

## scope

The two prompts of pair coding are template files. The navigator's renders to the text of the old module. The driver's is new, because its answer is now the code.

## prerequisites

- 008 (creates `examples/prompts.py`)
- 170 (creates the package)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `examples/prompts.py`, as card 008 creates it
- `examples/pair_coding/topology.py`, as card 170 creates it
- `src/substrate/examples/pair_coding.py`, lines 69 and 83

## signal contract

### Emits

- none; the files are text

### Consumes

- the files under `context_files`

### Invariants

- The navigator's text is that of the old module.

## artifact contract

### Files created

- `examples/pair_coding/templates/drive.j2`
- `examples/pair_coding/templates/navigate.j2`

### Files modified

- none

### Edits

**`examples/pair_coding/templates/drive.j2`**, the whole new file:

```
Write {{ file_path }} one part at a time. The task: {{ task }}
{% if chunks %}

The parts so far:
{{ chunks | join("\n") }}
{% endif %}
{% if suggestion %}

Your partner's suggestion: {{ suggestion }}
{% endif %}

Reply with only the code of the next part.
```

**`examples/pair_coding/templates/navigate.j2`**, the whole new file:

```
review chunk: {{ chunk }}
```

### Content assertions

- `grep -q "^review chunk: {{ chunk }}$" examples/pair_coding/templates/navigate.j2`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 python -c "from examples.prompts import prompt_environment as p; e = p('examples.pair_coding'); assert e.get_template('navigate.j2').render(chunk='x = 1') == 'review chunk: x = 1'; e.get_template('drive.j2')"` returns 0

## observation contract

Card 175 compares the driver's prompt with its text.

## rules

- 16: a prompt has one home, the file beside the topology that uses it.

## done criteria

Both templates load from the package.

## notes

The old driver's prompt was `continue <file> given suggestion=<a dict>`. It named neither the task nor the code so far, so no model could have answered it with the next part.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] A later card holds the observation.
- [x] Two files, one concept.
