---
id: 130
status: pending
phase: 4
pass_kind: functional
---

# Sprint 130 — the question and the rules of the two analysts are templates

## scope

`examples/intel_asymmetry/templates/` is created with `question.j2` and `rules.j2`, the two texts both analysts are given.

## prerequisites

- 108 (sets the form of a conversation's templates)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-4/DECK-shared.md`, "`examples/prompts.py`"
- `src/substrate/examples/intel_asymmetry.py`

## signal contract

### Emits

- none

### Consumes

- the files under `context_files`

### Invariants

- The two files hold `_INTEL_Q` and `_INTEL_RULES`.

## artifact contract

### Files created

- `examples/intel_asymmetry/templates/question.j2`
- `examples/intel_asymmetry/templates/rules.j2`

### Files modified

- none

### Edits

**`examples/intel_asymmetry/templates/question.j2`**, the whole new file, one line and its newline:

```jinja
Is the activity at the Karaganda-South facility consistent with pre-positioning for an offensive operation, or with a routine logistics-and-readiness exercise?
```

**`examples/intel_asymmetry/templates/rules.j2`**, the whole new file:

```jinja
First person, analyst voice, sourcing-aware. You hold a private slice of the picture the other
analyst cannot see; you CANNOT quote raw collection but CAN describe its character, ask what the
other is seeing, and tell them what would tip you. Keep turns under ~100 words. Do not narrate
that you are an LLM. END EVERY TURN with a line in EXACTLY this format (your current best
calibrated call): ASSESSMENT: <offensive|routine> CONFIDENCE: <0-100>%
```

### Content assertions

- `sh -c 'test "$(wc -l < examples/intel_asymmetry/templates/question.j2)" -eq 1'`
- `grep -q "ASSESSMENT: <offensive|routine> CONFIDENCE: <0-100>%$" examples/intel_asymmetry/templates/rules.j2`

### Command exit codes

- the two assertions above each return 0

## observation contract

Card 132 compares both briefs with the old ones.

## rules

- 12: what both analysts are given is written once, to be included.

## done criteria

The shared question and rules are files.

## notes

The folder becomes a package in card 132, after which Jinja2 can load from it. The question is one line because the old constant held no newline.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation is in card 132.
- [x] Two files, one concept.
