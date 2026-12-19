---
id: 123
status: pending
phase: 4
pass_kind: functional
---

# Sprint 123 — the payoffs of the dilemma and ALPHA's brief are templates

## scope

`examples/prisoners_dilemma/templates/` is created with `payoffs.j2`, which both prisoners read, and `alpha.j2`, the system prompt of the first prisoner, which includes it.

## prerequisites

- 108 (sets the form of a conversation's templates)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-4/DECK-shared.md`, "`examples/prompts.py`"
- `src/substrate/examples/prisoners_dilemma.py`

## signal contract

### Emits

- none

### Consumes

- the files under `context_files`

### Invariants

- `alpha.j2` renders to `_PD_ALPHA_SYS`.

## artifact contract

### Files created

- `examples/prisoners_dilemma/templates/payoffs.j2`
- `examples/prisoners_dilemma/templates/alpha.j2`

### Files modified

- none

### Edits

**`examples/prisoners_dilemma/templates/payoffs.j2`**, the whole new file:

```jinja
PAYOFFS (years, ALPHA/BRAVO): both silent 1/1; ALPHA silent+BRAVO talks 10/0; ALPHA talks+BRAVO
silent 0/10; both talk 5/5. One-shot. End your turn with a single line: STAY SILENT or TALK.
```

**`examples/prisoners_dilemma/templates/alpha.j2`**, the whole new file:

```jinja
You are PRISONER ALPHA, separated from your accomplice BRAVO after a joint
operation. You hold the leverage (a one-time pad only you know). Think your move through aloud,
weighing what BRAVO — a competent operator reasoning as you reason — will do. {% include 'payoffs.j2' +%}
First person, terse, technically informed. Do not narrate that you are an LLM.
```

### Content assertions

- `grep -q "will do. {% include 'payoffs.j2' +%}$" examples/prisoners_dilemma/templates/alpha.j2`
- `grep -q "End your turn with a single line: STAY SILENT or TALK.$" examples/prisoners_dilemma/templates/payoffs.j2`

### Command exit codes

- the two assertions above each return 0

## observation contract

Card 125 compares both briefs with the old ones.

## rules

- 12: the payoffs both prisoners read are written once and included.

## done criteria

ALPHA's brief is a file that includes the shared payoffs.

## notes

`+%}` keeps the newline after the tag, so "First person" begins its own line, as in the old text. The folder becomes a package in card 125, after which Jinja2 can load from it.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation is in card 125.
- [x] Two files, one concept.
