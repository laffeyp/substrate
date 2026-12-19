---
id: 116
status: pending
phase: 4
pass_kind: functional
---

# Sprint 116 — the rules of the debate and its PRO side are templates

## scope

`examples/debate/templates/` is created with `rules.j2`, which both sides share, and `pro.j2`, the system prompt of the side that argues for the topic and includes the rules.

## prerequisites

- 108 (sets the form of a conversation's templates)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-4/DECK-shared.md`, "`examples/prompts.py`"
- `src/substrate/examples/debate.py`

## signal contract

### Emits

- none

### Consumes

- the files under `context_files`

### Invariants

- With the old claim as the topic, `pro.j2` renders to `_DEBATE_PRO_SYS`.

## artifact contract

### Files created

- `examples/debate/templates/rules.j2`
- `examples/debate/templates/pro.j2`

### Files modified

- none

### Edits

**`examples/debate/templates/rules.j2`**, the whole new file:

```jinja
VOICE: first person, an advocate committed to the assigned side but rigorous, not rhetorical.
You may NOT switch sides. Steelman FIRST (name the strongest version of the opponent's case),
THEN refute. Concrete examples, specific failure modes; hand-wavy is the worst sin. Do not
narrate that you are an LLM. Keep each turn under ~90 words.
```

**`examples/debate/templates/pro.j2`**, the whole new file:

```jinja
You argue PRO: "{{ topic }}"
Invoke the strongest specific defenses (Linus's-law many-eyes, concentration-of-catastrophic-
risk under unaccountable institutions, faster alignment iteration under open scrutiny,
distributed-power vs a worse AGI-control Nash equilibrium). Anticipate and engage the CON case
(capability outpaces alignment infrastructure; open weights are permanent leverage for bad
actors).
{% include 'rules.j2' %}
```

### Content assertions

- `grep -q "^You argue PRO: \"{{ topic }}\"$" examples/debate/templates/pro.j2`
- `grep -q "{% include 'rules.j2' %}" examples/debate/templates/pro.j2`
- `grep -q "^narrate that you are an LLM. Keep each turn under ~90 words.$" examples/debate/templates/rules.j2`

### Command exit codes

- the three assertions above each return 0

## observation contract

Card 121 renders both sides.

## rules

- 12: the rules both sides keep are written once and included.
- 16: the topic is a value, stated by the class of card 118.

## done criteria

The PRO prompt is a file that includes the shared rules.

## notes

The folder becomes a package in card 118, after which Jinja2 can load from it, so nothing is rendered here.

The arguments the two prompts name belong to the topic of open-source AI development. A person who gives another `--topic` keeps them in the prompt; the text of the prompts does not change in this pass.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation is in card 121.
- [x] Two files, one concept.
