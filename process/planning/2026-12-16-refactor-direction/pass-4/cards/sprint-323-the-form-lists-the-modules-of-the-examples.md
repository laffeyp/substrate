---
id: 323
status: pending
phase: 4
pass_kind: docs
---

# Sprint 323 — the form lists every module of the examples

## scope

In `FORM-substrate.md`, "The examples" has one tree that names every folder and module of `examples/`, in the form of the library's tree, so that the structure test can read it.

## prerequisites

- 321 and every card it names (create the folders)
- 322 (creates `examples/README.md`)
- the cards that create the modules the tree names: 110, 145, 185, 187, 235, 242, 281 and 294, with the `ci_configuration.py`, `command_line.py` and `__main__.py` of each example

## context_files

- `../standards/python-form.md`, "The structure test"
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`
- `process/planning/2026-12-16-refactor-direction/pass-4/DECK-loops.md`, `DECK-references.md` and `DECK-no-model.md`, the modules cut from a `topology.py`

## signal contract

### Emits

- none — documentation

### Consumes

- the files under `context_files`

### Invariants

- No module changes its place; the tree says where each one is.
- "The target tree" of the library does not change.

## artifact contract

### Files created

- none

### Files modified

- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`

### Edits

**`FORM-substrate.md`**, under "## The examples", from its first paragraph to the end of the block of `conversation/`. Old:

````markdown
The top-level `examples/` folder of the repository: a package that is not installed, run as `python -m examples.<name>` from the repository's root. One folder for each example, and the modules several of them call beside them.

```
examples/
  README.md
  __init__.py
  command_line.py
  prompts.py
  responders.py
  adversarial_pair/
  best_of_n_verified/
  code_evolution/
  code_synthesis/
  conversation/
  debate/
  ensemble/
  fanout_review/
  game_of_life/
  intel_asymmetry/
  k_means/
  natural_conversation/
  pair_coding/
  pipeline/
  prisoners_dilemma/
  recursive_decomposition/
  research_sweep/
  tool_loop/
  word_count/
```

Every folder but `conversation/` is one example and holds:
````

New:

````markdown
The top-level `examples/` folder of the repository: a package that is not installed, run as `python -m examples.<name>` from the repository's root. One folder for each example, and the modules several of them call beside them. The structure test reads this block; `records/` and `templates/` are listed without their files.

```
examples/
  README.md
  __init__.py
  command_line.py
  prompts.py
  responders.py
  adversarial_pair/
    __init__.py
    __main__.py
    ci_configuration.py
    command_line.py
    topology.py
    records/
    templates/
  best_of_n_verified/
    __init__.py
    __main__.py
    ci_configuration.py
    command_line.py
    topology.py
    verification.py
    records/
    templates/
  code_evolution/
    __init__.py
    __main__.py
    ci_configuration.py
    command_line.py
    cost.py
    selection.py
    topology.py
    records/
    templates/
  code_synthesis/
    __init__.py
    __main__.py
    ci_configuration.py
    command_line.py
    topology.py
    writing.py
    records/
    templates/
  conversation/
    __init__.py
    events.py
    responders.py
    score.py
    topology.py
    instruments/
      __init__.py
      common_ground.py
      exceptions.py
      grader.py
      repair.py
      scoring.py
    templates/
  debate/
    __init__.py
    __main__.py
    ci_configuration.py
    command_line.py
    topology.py
    records/
    templates/
  ensemble/
    __init__.py
    __main__.py
    ci_configuration.py
    command_line.py
    topology.py
    records/
    templates/
  fanout_review/
    __init__.py
    __main__.py
    ci_configuration.py
    command_line.py
    topology.py
    records/
  game_of_life/
    __init__.py
    __main__.py
    ci_configuration.py
    command_line.py
    grid.py
    topology.py
    records/
  intel_asymmetry/
    __init__.py
    __main__.py
    ci_configuration.py
    command_line.py
    topology.py
    records/
    templates/
  k_means/
    __init__.py
    __main__.py
    ci_configuration.py
    command_line.py
    lloyd.py
    topology.py
    records/
  natural_conversation/
    __init__.py
    __main__.py
    ci_configuration.py
    command_line.py
    topology.py
    records/
    templates/
  pair_coding/
    __init__.py
    __main__.py
    ci_configuration.py
    command_line.py
    topology.py
    records/
    templates/
  pipeline/
    __init__.py
    __main__.py
    ci_configuration.py
    command_line.py
    topology.py
    records/
    templates/
  prisoners_dilemma/
    __init__.py
    __main__.py
    ci_configuration.py
    command_line.py
    topology.py
    records/
    templates/
  recursive_decomposition/
    __init__.py
    __main__.py
    ci_configuration.py
    command_line.py
    topology.py
    records/
    templates/
  research_sweep/
    __init__.py
    __main__.py
    ci_configuration.py
    command_line.py
    topology.py
    records/
    templates/
  tool_loop/
    __init__.py
    __main__.py
    ci_configuration.py
    command_line.py
    topology.py
    records/
  word_count/
    __init__.py
    __main__.py
    ci_configuration.py
    command_line.py
    topology.py
    records/
```

Every folder but `conversation/` is one example and holds:
````

**`FORM-substrate.md`**, the paragraph after the block of `<name>/`, its first sentence, a part of the line. Old:

```markdown
A `topology.py` that holds more than one decision is cut into modules named for what each holds (rule 11), and the deck names them.
```

New:

```markdown
A `topology.py` that holds more than one decision is cut into modules named for what each holds (rule 11): `verification.py`, `cost.py` and `selection.py`, `writing.py`, `grid.py`, `lloyd.py`.
```

**`FORM-substrate.md`**, the paragraph on `conversation/` and the block after it. Old:

````markdown
`conversation/` is the engine that `debate/`, `intel_asymmetry/`, `natural_conversation/` and `prisoners_dilemma/` configure. It is not run, but for the score of a record:

```
conversation/
  __init__.py
  events.py              Turn and the engine's other events, which the instruments also read
  topology.py
  responders.py          the two sides' Responders: the stand-ins, or one model for both
  score.py
  templates/             the turn templates the four share
  instruments/
    __init__.py
    common_ground.py
    exceptions.py
    grader.py
    repair.py
    scoring.py
```
````

New:

````markdown
`conversation/` is the engine that `debate/`, `intel_asymmetry/`, `natural_conversation/` and `prisoners_dilemma/` configure. It is not run, but for the score of a record, `score.py`. Its `events.py` holds `Turn` and the View of every Turn, which the instruments also read, its `responders.py` the two sides' Responders, the stand-ins or one model for both, and its `templates/` the turn templates the four share.
````

### Content assertions

- `sh -c 'f=process/planning/2026-12-16-refactor-direction/FORM-substrate.md; test "$(grep -cE "^    __main__[.]py$" "$f")" -eq 18'`
- `sh -c 'f=process/planning/2026-12-16-refactor-direction/FORM-substrate.md; test "$(grep -c "^conversation/$" "$f")" -eq 0'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py` returns 0

## observation contract

None; card 324 compares the tree with the folder.

## rules

- 4: one folder for each area, one module for each concern.
- 16: a module's place is stated once; the second tree of `conversation/` goes.

## done criteria

The tree names every module of `examples/`.

## notes

`python-form.md` asks for a target tree "written out in full …, every folder and module by name", which the structure test reads. The tree of the form named the folders, and gave their modules by a pattern. The six modules the pattern does not give are those the decks name.

The prompts and the records are data. `records/` is checked by card 325 and the prompts by the examples' own tests.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
