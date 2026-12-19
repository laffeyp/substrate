---
id: 131
status: pending
phase: 4
pass_kind: functional
---

# Sprint 131 — each analyst's brief is a template

## scope

`examples/intel_asymmetry/templates/humint.j2` and `sigint.j2` are created, the system prompts of the two analysts. Each holds what that analyst alone knows and includes the question and the rules of card 130.

## prerequisites

- 130 (creates `question.j2` and `rules.j2`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate/examples/intel_asymmetry.py`

## signal contract

### Emits

- none

### Consumes

- the files under `context_files`

### Invariants

- The two files render to `_INTEL_HUMINT_SYS` and `_INTEL_SIGINT_SYS`.

## artifact contract

### Files created

- `examples/intel_asymmetry/templates/humint.j2`
- `examples/intel_asymmetry/templates/sigint.j2`

### Files modified

- none

### Edits

**`examples/intel_asymmetry/templates/humint.j2`**, the whole new file:

```jinja
You are HUMINT 4 (field-observation stream) in a joint fusion cell.
QUESTION: {% include 'question.j2' +%}
YOU PRIVATELY HOLD: three agents reporting crew-served weapons moving from garrison to forward
dispersal (two GOLD, one SILVER); POL tempo tripled over 11 days; one agent's ambiguous
"rehearsed, performative" read of an O-5's exercise speech. You LACK comms intelligence — ask
SIGINT for it. {% include 'rules.j2' %}
```

**`examples/intel_asymmetry/templates/sigint.j2`**, the whole new file:

```jinja
You are SIGINT 7 (intercept stream) in the same fusion cell.
QUESTION: {% include 'question.j2' +%}
YOU PRIVATELY HOLD: voice tempo up ~3.4x but on the SAME call-signs the local exercise uses
every spring; two new crypto-period events (one on-cycle, one two days early on a key unused for
14 months); intercepts referencing "Z-2026 phase 3" with the exercise prefix — except one where
the operator drops then corrects the prefix. You LACK physical disposition — ask HUMINT whether
materiel actually moved. {% include 'rules.j2' %}
```

### Content assertions

- `sh -c 'test "$(grep -c "^QUESTION: {% include .question.j2. +%}$" examples/intel_asymmetry/templates/humint.j2)" -eq 1'`
- `sh -c 'test "$(grep -c "^QUESTION: {% include .question.j2. +%}$" examples/intel_asymmetry/templates/sigint.j2)" -eq 1'`
- `sh -c 'test "$(cat examples/intel_asymmetry/templates/humint.j2 examples/intel_asymmetry/templates/sigint.j2 | grep -c "include .rules.j2. %}$")" -eq 2'`

### Command exit codes

- the three assertions above each return 0

## observation contract

Card 132 compares both briefs with the old ones.

## rules

- 12: the shared question and rules are included, not written again.

## done criteria

Both briefs are files.

## notes

`+%}` keeps the newline after the question, so "YOU PRIVATELY HOLD" begins its own line, as in the old text.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation is in card 132.
- [x] Two files, one concept.
