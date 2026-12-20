---
id: 178
status: pending
phase: 4
pass_kind: architecture
---

# Sprint 178 — what the solver of recursive decomposition is asked

## scope

The solver's prompt is a template file, with the text of the old module.

## prerequisites

- 008 (creates `examples/prompts.py`)
- 177 (creates the package)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `examples/prompts.py`, as card 008 creates it
- `src/substrate/examples/recursive_decomposition.py`, line 79

## signal contract

### Emits

- none; the file is text

### Consumes

- the files under `context_files`

### Invariants

- The text is that of the old module.

## artifact contract

### Files created

- `examples/recursive_decomposition/templates/solve.j2`

### Files modified

- none

### Edits

**`examples/recursive_decomposition/templates/solve.j2`**, the whole new file:

```
solve: {{ task }}
```

### Content assertions

- `grep -q "^solve: {{ task }}$" examples/recursive_decomposition/templates/solve.j2`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 python -c "from examples.prompts import prompt_environment as p; assert p('examples.recursive_decomposition').get_template('solve.j2').render(task='sort') == 'solve: sort'"` returns 0

## observation contract

None beyond the command above, which renders the prompt.

## rules

- 16: a prompt has one home, the file beside the topology that uses it.

## done criteria

The template renders to the old prompt.

## notes

The texts `:: part 0` and `/ sub 0` are names of subtasks and not prompts, so they stay in `topology.py`.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
