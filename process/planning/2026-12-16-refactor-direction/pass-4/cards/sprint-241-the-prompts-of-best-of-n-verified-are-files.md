---
id: 241
status: pending
phase: 4
pass_kind: architecture
---

# Sprint 241 — the prompts of best-of-N verified are files

## scope

`examples/best_of_n_verified/templates/` is created with the drafter's prompt and the verifier's prompt. Both render to the text that `best_of_n_verified.py` builds today.

## prerequisites

- 008 (creates `examples/prompts.py`, whose settings decide how a `.j2` file renders)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-4/DECK-shared.md`, "`examples/prompts.py`"
- `src/substrate/examples/best_of_n_verified.py`, lines 43–63

## signal contract

### Emits

- none; no Topology runs

### Consumes

- the files under `context_files`

### Invariants

- Neither prompt changes its text.

## artifact contract

### Files created

- `examples/best_of_n_verified/templates/draft.j2`
- `examples/best_of_n_verified/templates/verify.j2`

### Files modified

- none

### Edits

**`examples/best_of_n_verified/templates/draft.j2`**, the whole new file. The two empty lines belong to it:

```
{{ task }}{% if context %}


A PRIOR attempt was REJECTED. Address the feedback and answer again:
{{ context }}{% endif %}
```

**`examples/best_of_n_verified/templates/verify.j2`**, the whole new file:

```
You are an independent verifier — you did NOT write the answer below. Judge whether it correctly and completely satisfies the task. Reply with 'PASS' on the first line if it does, or 'FAIL' on the first line if it does not, then one sentence of reason.

TASK:
{{ task }}

ANSWER:
{{ response }}
```

### Content assertions

- Both prompts render to the text the old module builds:

```
uv run --locked --extra dev --python 3.12 python -c '
from pathlib import Path
from jinja2 import Environment, StrictUndefined
from substrate.examples.best_of_n_verified import _verify_prompt
prompts = Environment(undefined=StrictUndefined, trim_blocks=True, lstrip_blocks=True)
def render(name, **values):
    text = Path("examples/best_of_n_verified/templates", name).read_text()
    return prompts.from_string(text).render(**values)
assert render("draft.j2", task="T", context="") == "T"
assert render("draft.j2", task="T", context="C") == (
    "T\n\nA PRIOR attempt was REJECTED. Address the feedback and answer again:\nC"
)
assert render("verify.j2", task="T", response="R") == _verify_prompt("T", "R")
'
```

### Command exit codes

- `test -s examples/best_of_n_verified/templates/draft.j2` returns 0

## observation contract

None; card 245 observes the runs that render them.

## rules

- 11: the wording of a prompt is in one file, apart from the code that sends it.

## done criteria

Both files exist and render as the old code does.

## notes

Jinja2 drops the newline after `{% if context %}`, so the two empty lines give the one empty line of the old text.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
