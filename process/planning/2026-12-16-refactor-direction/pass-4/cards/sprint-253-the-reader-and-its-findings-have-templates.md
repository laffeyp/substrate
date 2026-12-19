---
id: 253
status: pending
phase: 4
pass_kind: architecture
---

# Sprint 253 — the reader's prompt and the list of findings are files

## scope

`examples/research_sweep/templates/` is created with the reader's prompt and the list of findings that the critic's and the synthesizer's prompts share. Both render to the text that `research_sweep.py` builds today.

## prerequisites

- 008 (creates `examples/prompts.py`, whose settings decide how a `.j2` file renders)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-4/DECK-shared.md`, "`examples/prompts.py`"
- `src/substrate/examples/research_sweep.py`, lines 91–149

## signal contract

### Emits

- none; no Topology runs

### Consumes

- the files under `context_files`

### Invariants

- Neither text changes.

## artifact contract

### Files created

- `examples/research_sweep/templates/read.j2`
- `examples/research_sweep/templates/findings.j2`

### Files modified

- none

### Edits

**`examples/research_sweep/templates/read.j2`**, the whole new file:

```
Research question: {{ question }}

Read this source and state, in one or two sentences, only what it contributes to the question (or that it contributes nothing).

SOURCE {{ source }}:
{{ content }}
```

**`examples/research_sweep/templates/findings.j2`**, the whole new file:

```
{% for finding in findings %}
- {{ finding.source }}: {{ finding.note }}
{% endfor %}
```

### Content assertions

- Both render to the text the old module builds:

```
uv run --locked --extra dev --python 3.12 python -c '
from pathlib import Path
from jinja2 import Environment, StrictUndefined
prompts = Environment(undefined=StrictUndefined, trim_blocks=True, lstrip_blocks=True)
def render(name, **values):
    text = Path("examples/research_sweep/templates", name).read_text()
    return prompts.from_string(text).render(**values)
assert render("read.j2", question="Q", source="a.md", content="C") == (
    "Research question: Q\n\nRead this source and state, in one or two sentences, "
    "only what it contributes to the question (or that it contributes nothing).\n\n"
    "SOURCE a.md:\nC"
)
findings = [{"source": "a", "note": "n"}, {"source": "b", "note": "m"}]
assert render("findings.j2", findings=findings) == "- a: n\n- b: m\n"
'
```

### Command exit codes

- `test -s examples/research_sweep/templates/findings.j2` returns 0

## observation contract

None; card 257 observes the runs that render them.

## rules

- 11: the wording of a prompt is in one file, apart from the code that sends it.
- 12: the line of a finding is written once; the old module wrote it twice.

## done criteria

Both files exist and render as the old code does.

## notes

The list ends with a newline, which the two prompts of card 254 count on.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
