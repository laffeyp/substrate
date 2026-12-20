---
id: 344
status: pending
phase: 4
pass_kind: docs
---

# Sprint 344 — the UI handoff and the research directions name the examples as they are

## scope

`docs/design/ui-design-handoff.md` gives the score command its new place and says that the examples are run by their own commands. `docs/research/topology-research-directions.md` lists the examples there are, without the two records it counted as topologies, and names the forms and modules that exist.

## prerequisites

- 110 (the score command)
- 321, 322 (every example, and their guide)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `docs/design/ui-design-handoff.md`
- `docs/research/topology-research-directions.md`
- `examples/README.md`, as card 322 creates it
- `src/substrate/models/ensemble_responder.py`

## signal contract

### Emits

- none — documentation

### Consumes

- the files under `context_files`

### Invariants

- No research direction and no constraint on the design changes.

## artifact contract

### Files created

- none

### Files modified

- `docs/design/ui-design-handoff.md`
- `docs/research/topology-research-directions.md`

### Edits

Line numbers are those of the files at `2a33cd0b`.

**`docs/design/ui-design-handoff.md`**, line 354. Old:

```markdown
(There are several other bundled topologies the designer can run for variety: a turn-taking
debate,
```

New:

```markdown
(There are several example topologies the designer can run for variety, each with
`python -m examples.<name>` from a checkout of the substrate repository: a turn-taking debate,
```

The next line of the file then begins `a driver/navigator pair writing code,`; the old text takes the word `debate,` and the space after it from its front.

**`docs/design/ui-design-handoff.md`**, line 409. Old:

```markdown
- `python -m substrate.examples.conversation.score` — score a run's calibration-style outputs (the conversation examples').
```

New:

```markdown
- `python -m examples.conversation.score RECORD`, from a checkout — score the grades that the
  natural conversation's grader left on a record.
```

**`docs/research/topology-research-directions.md`**, line 5, a part of the line. Old:

```markdown
*The bundled catalogue as of 2026-08 covers about half
```

New:

```markdown
*The examples and the ready-made topologies as of 2026-08 cover about half
```

**`docs/research/topology-research-directions.md`**, line 467, a part of the line. Old:

```markdown
all in categories the bundled catalogue does not yet cover,
```

New:

```markdown
all in categories the examples do not yet cover,
```

**`docs/research/topology-research-directions.md`**, line 474, a part of the line. Old:

```markdown
no bundled topology exercises them.
```

New:

```markdown
no example exercises them.
```

**`docs/research/topology-research-directions.md`**, line 483, a part of the line. Old:

```markdown
The bundled catalogue as of 2026-08 covers about half of what substrate is architecturally capable of expressing; the other half is here.
```

New:

```markdown
The examples and the ready-made topologies as of 2026-08 cover about half of what substrate is architecturally capable of expressing; the other half is here.
```

**`docs/research/topology-research-directions.md`**, lines 23–28. Old:

```markdown
- **Measurement / graded competition.** `swebench_solver`. One benchmark, one solver. Application-shaped, not a general instrument.
- **Composition.** `debate`, `adversarial_pair`, `code_review`, `pair_coding`, `natural_conversation`, `natural_conversation_bare`.
- **Search / decomposition.** `recursive_decomposition`.
- **Discipline / correction.** `best_of_n`, `coding_flow`, `code_evolution`.
- **Simulation / multi-agent dynamics.** `prisoners_dilemma`, `intel_asymmetry`, `game_of_life`, `game_of_life_glider`.
- **Tool use.** `tool_loop`.
```

New:

```markdown
- **Measurement / graded competition.** The SWE-bench solver, in `research/swebench/solver/`. One benchmark, one solver. Application-shaped, not a general instrument.
- **Composition.** `ensemble`, `debate`, `adversarial_pair`, `code_review`, `fanout_review`, `pair_coding`, `natural_conversation`, `research_sweep`, `code_synthesis`.
- **Search / decomposition.** `recursive_decomposition`, `code_evolution`.
- **Discipline / correction.** `best_of_n`, `best_of_n_verified`, `coding_flow`, `pipeline`.
- **Simulation / multi-agent dynamics.** `prisoners_dilemma`, `intel_asymmetry`, `game_of_life`.
- **Tool use.** `tool_loop`.
- **No model at all.** `word_count`, `k_means`, and `game_of_life` again.

`best_of_n`, `code_review`, `coding_flow` and `tool_loop` are ready-made topologies of the library, in `src/substrate/topologies/`. The others are examples, in `examples/`.
```

**`docs/research/topology-research-directions.md`**, line 30, a part of the line. Old:

```markdown
one specific application (`swebench_solver`) and zero general instruments.
```

New:

```markdown
one specific application (the SWE-bench solver) and zero general instruments.
```

**`docs/research/topology-research-directions.md`**, line 312, a part of the line. Old:

```markdown
Measure whether composing topology A with topology B (via `embedded_substrate`) produces
```

New:

```markdown
Measure whether composing topology A with topology B (via `topology_producer`) produces
```

**`docs/research/topology-research-directions.md`**, line 314, a part of the line. Old:

```markdown
Empirically grounds the composition claim substrate's `embedded_substrate` primitive makes.
```

New:

```markdown
Empirically grounds the composition claim substrate's `topology_producer` makes.
```

**`docs/research/topology-research-directions.md`**, line 361, a part of the line. Old:

```markdown
Substrate already has `prisoners_dilemma`, `intel_asymmetry`, `game_of_life`, `game_of_life_glider`. These are the same class. What follows adds axes the existing four do not cover.
```

New:

```markdown
Substrate already has `prisoners_dilemma`, `intel_asymmetry` and `game_of_life`. These are the same class. What follows adds axes the existing three do not cover.
```

**`docs/research/topology-research-directions.md`**, line 432, a part of the line. Old:

```markdown
Spawn sub-topologies per subgoal (via `embedded_substrate`).
```

New:

```markdown
Spawn sub-topologies per subgoal (via `topology_producer`).
```

**`docs/research/topology-research-directions.md`**, line 452, a part of the line. Old:

```markdown
`adapters/ensemble.py` (sprint 157) is the seed;
```

New:

```markdown
`EnsembleResponder`, in `src/substrate/models/ensemble_responder.py`, is the seed;
```

### Content assertions

- `sh -c '! grep -nE "substrate[.]examples|game_of_life_glider|natural_conversation_bare|embedded_substrate|adapters/ensemble|swebench_solver" docs/design/ui-design-handoff.md docs/research/topology-research-directions.md'`
- `sh -c 'for n in ensemble debate adversarial_pair fanout_review pair_coding natural_conversation research_sweep code_synthesis recursive_decomposition code_evolution best_of_n_verified pipeline prisoners_dilemma intel_asymmetry game_of_life word_count k_means; do test -d "examples/$n" || exit 1; done; for n in best_of_n code_review coding_flow tool_loop; do test -d "src/substrate/topologies/$n" || exit 1; done; test -d research/swebench/solver'`

- `sh -c '! grep -n "bundled" docs/research/topology-research-directions.md'`

### Command exit codes

- `git diff --check -- docs/design/ui-design-handoff.md docs/research/topology-research-directions.md` returns 0

## observation contract

None; documentation.

## rules

- 17: an example has one name; a record of it is not another example.

## done criteria

Every topology and command the two pages call shipped exists.

## notes

The handoff speaks of launching "a bundled topology" in two other lines, 193 and 243. They describe a control of the design and name nothing, so they stay.

The names of the research directions, such as `sensitivity_probe`, are of topologies that are not built, as the page says.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
