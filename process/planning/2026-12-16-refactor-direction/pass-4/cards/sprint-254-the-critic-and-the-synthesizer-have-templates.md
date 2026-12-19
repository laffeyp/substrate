---
id: 254
status: pending
phase: 4
pass_kind: architecture
---

# Sprint 254 — the critic's and the synthesizer's prompts are files

## scope

The prompts of the critic and of the synthesizer are added to `examples/research_sweep/templates/`. Each includes the shared list of findings and renders to the text that `research_sweep.py` builds today.

## prerequisites

- 008 (creates `examples/prompts.py`, whose settings decide how a `.j2` file renders)
- 253 (creates `findings.j2`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-4/DECK-shared.md`, "`examples/prompts.py`"
- `src/substrate/examples/research_sweep.py`, lines 116–149
- `examples/research_sweep/templates/findings.j2`, as card 253 creates it

## signal contract

### Emits

- none; no Topology runs

### Consumes

- the files under `context_files`

### Invariants

- Neither text changes.

## artifact contract

### Files created

- `examples/research_sweep/templates/critique.j2`
- `examples/research_sweep/templates/synthesize.j2`

### Files modified

- none

### Edits

**`examples/research_sweep/templates/critique.j2`**, the whole new file:

```
Research question: {{ question }}

Here are the findings gathered so far:
{% include 'findings.j2' %}

In one or two sentences, name what is still MISSING to answer the question well — the gaps these findings do not cover.
```

**`examples/research_sweep/templates/synthesize.j2`**, the whole new file:

```
Research question: {{ question }}

Findings:
{% include 'findings.j2' %}

Known gaps: {{ gaps }}

Write a concise answer to the question grounded in these findings; note where the gaps limit the answer.
```

### Content assertions

- Both render to the text the old module builds:

```
uv run --locked --extra dev --python 3.12 python -c '
from jinja2 import Environment, FileSystemLoader, StrictUndefined
prompts = Environment(
    loader=FileSystemLoader("examples/research_sweep/templates"),
    undefined=StrictUndefined, trim_blocks=True, lstrip_blocks=True,
)
findings = [{"source": "a", "note": "n"}, {"source": "b", "note": "m"}]
critique = prompts.get_template("critique.j2").render(question="Q", findings=findings)
assert critique == (
    "Research question: Q\n\nHere are the findings gathered so far:\n- a: n\n- b: m\n\n"
    "In one or two sentences, name what is still MISSING to answer the question well — the "
    "gaps these findings do not cover."
)
synthesis = prompts.get_template("synthesize.j2").render(question="Q", findings=findings, gaps="G")
assert synthesis == (
    "Research question: Q\n\nFindings:\n- a: n\n- b: m\n\nKnown gaps: G\n\n"
    "Write a concise answer to the question grounded in these findings; note where the gaps "
    "limit the answer."
)
'
```

### Command exit codes

- `test -s examples/research_sweep/templates/synthesize.j2` returns 0

## observation contract

None; card 257 observes the runs that render them.

## rules

- 11: the wording of a prompt is in one file, apart from the code that sends it.
- 12: the findings are included, as the plan says of shared parts.

## done criteria

Both files exist and render as the old code does.

## notes

None.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
