---
id: 108
status: pending
phase: 4
pass_kind: functional
---

# Sprint 108 — the two prompts of a turn are templates

## scope

`examples/conversation/templates/` is created with `open.j2`, the prompt of the first turn, and `next_turn.j2`, the prompt of every later one. The four conversation examples share them.

## prerequisites

- 008 (creates `examples/prompts.py`)
- 102 (creates the package `examples/conversation/`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-4/DECK-shared.md`, "`examples/prompts.py`"
- `src/substrate/examples/conversation/engine.py`, `_speaker_factory`

## signal contract

### Emits

- none

### Consumes

- the files under `context_files`

### Invariants

- Each prompt renders to the text the old engine wrote.

## artifact contract

### Files created

- `examples/conversation/templates/open.j2`
- `examples/conversation/templates/next_turn.j2`

### Files modified

- none

### Edits

**`examples/conversation/templates/open.j2`**, the whole new file, one line and its newline:

```jinja
You are speaker {{ speaker }}. Open the conversation.
```

**`examples/conversation/templates/next_turn.j2`**, the whole new file:

```jinja
You are speaker {{ speaker }}. The conversation so far:

{% for turn in turns %}
S{{ turn.speaker }}: {{ turn.text }}
{% endfor %}

Write speaker {{ speaker }}'s NEXT turn now — advance your own position and respond to what was just said. Do not repeat or copy an earlier turn.{% if common_ground +%}
COMMON GROUND SO FAR: {{ common_ground }}{% endif %}{% if repair_note +%}
REQUIRES REPAIR: {{ repair_note }}{% endif %}
```

### Content assertions

- `uv run --locked --extra dev --python 3.12 python -c "from examples.prompts import prompt_environment as p; e = p('examples.conversation'); assert e.get_template('open.j2').render(speaker=1) == 'You are speaker 1. Open the conversation.'"`
- `uv run --locked --extra dev --python 3.12 python -c "from examples.prompts import prompt_environment as p; t = p('examples.conversation').get_template('next_turn.j2').render(speaker=2, turns=[{'speaker': 1, 'text': 'a'}], common_ground=['S1: a'], repair_note='fix'); assert t.startswith('You are speaker 2. The conversation so far:\n\nS1: a\n\nWrite speaker 2') and t.endswith('an earlier turn.\nCOMMON GROUND SO FAR: [\'S1: a\']\nREQUIRES REPAIR: fix'), t"`
- `uv run --locked --extra dev --python 3.12 python -c "from examples.prompts import prompt_environment as p; t = p('examples.conversation').get_template('next_turn.j2').render(speaker=2, turns=[{'speaker': 1, 'text': 'a'}], common_ground=[], repair_note=''); assert t.endswith('an earlier turn.'), t"`

### Command exit codes

- the three assertions above each return 0

## observation contract

### Input fixtures

- A first turn, and a second turn with and without common ground and a repair note.

### Expected output

- The texts of the assertions, which are those of the old `_speaker_factory`.

## rules

- 11: how a prompt is worded is in the template, and the engine gives it values.
- 16: both templates stand once and are shared by the four examples.

## done criteria

`prompt_environment` finds both templates in the package, and they render as before.

## notes

`+%}` keeps the newline after a block tag that `trim_blocks` would take, so each optional line begins on a new line, and a prompt without them ends at "an earlier turn." with no newline.

The old opening prompt could also end with common ground and a repair note. No Turn stands before it, so neither was ever there, and `open.j2` has no place for them.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two files, one concept.
