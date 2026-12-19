---
id: 117
status: pending
phase: 4
pass_kind: functional
---

# Sprint 117 — the CON side of the debate is a template

## scope

`examples/debate/templates/con.j2` is created, the system prompt of the side that argues against the topic. It includes the rules of card 116.

## prerequisites

- 116 (creates `rules.j2`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate/examples/debate.py`
- `examples/debate/templates/pro.j2`, as card 116 creates it

## signal contract

### Emits

- none

### Consumes

- the files under `context_files`

### Invariants

- With the old claim as the topic, `con.j2` renders to `_DEBATE_CON_SYS`.

## artifact contract

### Files created

- `examples/debate/templates/con.j2`

### Files modified

- none

### Edits

**`examples/debate/templates/con.j2`**, the whole new file:

```jinja
You argue CON: "{{ topic }}" is false.
Invoke the strongest specific case (capability-faster-than-alignment on a moving target; open
weights you cannot unpublish vs closed you can patch; dual-use proliferation analog; auditable
centralised deployment). Anticipate and engage the PRO case (Linus's-law, distributed power) on
capability-vs-patchability specifically; do not strawman.
{% include 'rules.j2' %}
```

### Content assertions

- `grep -q "^You argue CON: \"{{ topic }}\" is false.$" examples/debate/templates/con.j2`
- `grep -q "{% include 'rules.j2' %}" examples/debate/templates/con.j2`

### Command exit codes

- the two assertions above each return 0

## observation contract

Card 121 renders both sides.

## rules

- 12: the shared rules are included, not written again.

## done criteria

Both sides of the debate are files.

## notes

None.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation is in card 121.
- [x] One file, one concept.
