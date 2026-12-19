---
id: 138
status: pending
phase: 4
pass_kind: functional
---

# Sprint 138 — the brief of the natural conversation is a template

## scope

`examples/natural_conversation/templates/speaker.j2` is created, the one system prompt both speakers are given, each with its own number.

## prerequisites

- 108 (sets the form of a conversation's templates)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-4/DECK-shared.md`, "`examples/prompts.py`"
- `src/substrate/examples/natural_conversation.py`

## signal contract

### Emits

- none

### Consumes

- the files under `context_files`

### Invariants

- With the old topic, the template renders to the text of `_NC_THIN` for each speaker.

## artifact contract

### Files created

- `examples/natural_conversation/templates/speaker.j2`

### Files modified

- none

### Edits

**`examples/natural_conversation/templates/speaker.j2`**, the whole new file, one line and its newline:

```jinja
You are SPEAKER {{ speaker }} in a conversation about: {{ topic }} Develop your position incrementally (one thought per turn); speak directly, no preamble; do not narrate that you are an LLM.
```

### Content assertions

- `sh -c 'test "$(wc -l < examples/natural_conversation/templates/speaker.j2)" -eq 1'`
- `grep -q "^You are SPEAKER {{ speaker }} in a conversation about: {{ topic }} Develop" examples/natural_conversation/templates/speaker.j2`

### Command exit codes

- the two assertions above each return 0

## observation contract

Card 139 compares the brief with the old one.

## rules

- 16: the number and the topic are values, stated by the class of card 139.

## done criteria

The brief of both speakers is one file.

## notes

The file is one line because the old constant held no newline. The folder becomes a package in card 139.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation is in card 139.
- [x] One file, one concept.
