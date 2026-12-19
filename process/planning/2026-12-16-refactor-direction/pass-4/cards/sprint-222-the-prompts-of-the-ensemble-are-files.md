---
id: 222
status: pending
phase: 4
pass_kind: architecture
---

# Sprint 222 — the prompts of the ensemble are files

## scope

`examples/ensemble/templates/` is created with the adjudicator's prompt and the system prompt of a member. The adjudicator's prompt renders to the text that `ensemble.py` builds today.

## prerequisites

- 008 (creates `examples/prompts.py`, whose settings decide how a `.j2` file renders)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-4/DECK-shared.md`, "`examples/prompts.py`"
- `src/substrate/examples/spec_references/ensemble.py`, lines 59–63
- `src/substrate/examples/spec_references/walkthrough.py`, lines 43–67

## signal contract

### Emits

- none; no Topology runs

### Consumes

- the files under `context_files`

### Invariants

- The prompt's text does not change.

## artifact contract

### Files created

- `examples/ensemble/templates/adjudicate.j2`
- `examples/ensemble/templates/member_system.j2`

### Files modified

- none

### Edits

**`examples/ensemble/templates/adjudicate.j2`**, the whole new file:

```
Question: {{ question }}
Candidate answers:
{% for candidate in candidates %}
{{ candidate.member }}: {{ candidate.answer }}
{% endfor %}
Which member is best? Reply with just the member name.
```

**`examples/ensemble/templates/member_system.j2`**, the whole new file:

```
Answer with ONE short word. No explanation.
```

### Content assertions

- The prompt renders to the old text:

```
uv run --locked --extra dev --python 3.12 python -c '
from pathlib import Path
from jinja2 import Environment, StrictUndefined
prompts = Environment(undefined=StrictUndefined, trim_blocks=True, lstrip_blocks=True)
text = Path("examples/ensemble/templates/adjudicate.j2").read_text()
answers = [{"member": "m0", "answer": "Paris"}, {"member": "m1", "answer": "Lyon"}]
assert prompts.from_string(text).render(question="Q?", candidates=answers) == (
    "Question: Q?\nCandidate answers:\nm0: Paris\nm1: Lyon\n"
    "Which member is best? Reply with just the member name."
)
'
```

### Command exit codes

- `grep -q "ONE short word" examples/ensemble/templates/member_system.j2` returns 0

## observation contract

None; card 225 observes the run that renders the prompt.

## rules

- 11: the wording of a prompt is in one file, apart from the code that sends it.

## done criteria

Both files exist, and the adjudicator's prompt renders as it does today.

## notes

The old walkthrough also gave its adjudicator a system prompt that asked for "JUST the member id". The prompt itself already says so in its last line, so that second copy does not come along (rule 16).

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
