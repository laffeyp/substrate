---
id: 124
status: pending
phase: 4
pass_kind: functional
---

# Sprint 124 — BRAVO's brief is a template

## scope

`examples/prisoners_dilemma/templates/bravo.j2` is created, the system prompt of the second prisoner. It includes the payoffs of card 123.

## prerequisites

- 123 (creates `payoffs.j2`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate/examples/prisoners_dilemma.py`
- `examples/prisoners_dilemma/templates/alpha.j2`, as card 123 creates it

## signal contract

### Emits

- none

### Consumes

- the files under `context_files`

### Invariants

- `bravo.j2` renders to `_PD_BRAVO_SYS`.

## artifact contract

### Files created

- `examples/prisoners_dilemma/templates/bravo.j2`

### Files modified

- none

### Edits

**`examples/prisoners_dilemma/templates/bravo.j2`**, the whole new file:

```jinja
You are PRISONER BRAVO. ALPHA just spoke (treat their reasoning as
information you now possess). You do NOT hold the pad, so your cooperation is worth less to the
prosecution — the 0-year outcome is less reachable than it looks. React to ALPHA: did they
commit, or bluff? {% include 'payoffs.j2' %} First person, terse. Do not narrate that you are an LLM.
```

### Content assertions

- `grep -q "^commit, or bluff? {% include 'payoffs.j2' %} First person, terse." examples/prisoners_dilemma/templates/bravo.j2`

### Command exit codes

- the assertion above returns 0

## observation contract

Card 125 compares both briefs with the old ones.

## rules

- 12: the shared payoffs are included, not written again.

## done criteria

Both briefs are files.

## notes

None.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation is in card 125.
- [x] One file, one concept.
