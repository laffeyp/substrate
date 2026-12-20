---
id: 189
status: pending
phase: 4
pass_kind: architecture
---

# Sprint 189 — what the mutating model is asked

## scope

The prompt of code evolution is a template file. It renders to the text the old module builds, with parents and without.

## prerequisites

- 008 (creates `examples/prompts.py`)
- 188 (creates the class that renders it)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `examples/prompts.py`, as card 008 creates it
- `src/substrate/examples/code_evolution.py`, lines 123–129

## signal contract

### Emits

- none; the file is text

### Consumes

- the files under `context_files`

### Invariants

- The text is that of the old module.

## artifact contract

### Files created

- `examples/code_evolution/templates/mutate.j2`

### Files modified

- none

### Edits

**`examples/code_evolution/templates/mutate.j2`**, the whole new file, six lines, of which the second, the third and the fifth are empty:

```
{{ spec }}{% if parents %}


Here are the best correct programs found so far (lower cost is better). Produce a NEW, still-correct program with STRICTLY LOWER cost — a simpler or more efficient approach, not a cosmetic edit:

{{ parents | join("\n\n---\n\n") }}{% endif %}
```

### Content assertions

- The two prompts are those of the old module:

```
uv run --locked --extra dev --python 3.12 python -c '
from examples.prompts import prompt_environment
template = prompt_environment("examples.code_evolution").get_template("mutate.j2")
assert template.render(spec="Write f.\n", parents=[]) == "Write f.\n"
assert template.render(spec="Write f.\n", parents=["a", "b"]) == (
    "Write f.\n\n\nHere are the best correct programs found so far (lower cost is better). Produce a "
    "NEW, still-correct program with STRICTLY LOWER cost — a simpler or more efficient "
    "approach, not a cosmetic edit:\n\na\n\n---\n\nb"
)
'
```

### Command exit codes

- `uv run --locked --extra dev --python 3.12 python -c "from examples.prompts import prompt_environment as p; p('examples.code_evolution').get_template('mutate.j2')"` returns 0

## observation contract

None beyond the assertion above, which renders both prompts.

## rules

- 16: a prompt has one home, the file beside the topology that uses it.

## done criteria

The template renders to the old prompts.

## notes

The tags stand at the ends of lines and not on lines of their own, so that a prompt without parents ends where the spec ends. A probe on a small template of this shape showed that the newline after `{% if %}` is dropped and the two empty lines are kept.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
