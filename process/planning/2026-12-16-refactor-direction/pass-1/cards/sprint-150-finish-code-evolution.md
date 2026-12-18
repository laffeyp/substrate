# Sprint 150 — `code_evolution.py` opens with one plain sentence

---
id: 150
status: pending
phase: 1
pass_kind: architecture
---

## scope

Replace the module docstring of `src/substrate/examples/code_evolution.py`, which cites a refactor stage and the missing file `tests/test_code_evolution_declared_383.py`, with one plain sentence. The property to check: the structure test passes on the module.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `src/substrate/examples/code_evolution.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- Only the docstring changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/examples/code_evolution.py`, lines 3–46. Old:

```python
"""code_evolution — an evolutionary (FunSearch-style) loop for writing code on the substrate.

`coding_flow` is a ONE-generation EA: N candidates, "mutation" = re-draft with gate failures,
selection = first-to-pass. This generalizes it into a real evolutionary search: a PERSISTENT
population, a CONTINUOUS fitness (correctness AND a cost to minimize), elitist selection, LLM
mutation conditioned on the best-so-far, and multi-generation iteration until convergence or budget.
The honest reason to do this rather than best-of-N: evolution earns its keep only when there is a
GRADIENT to climb (minimize cost), not on binary pass/fail — there it collapses back to best-of-N
(and the assay is built to catch exactly that, so a null result is a real finding).

    seeder ─N×Spawn(gen1)─▶ mutator (MODEL) ─Genome─▶ evaluator (GATE + cost) ─Fitness─┐
                              ▲                                                         │
        Spawn(gen+1, parents=best-K) ◀── breeder ◀──[gen complete, budget left]────────┤
                          Evolved(best correct) ◀── breeder ◀──[max gens OR stagnant]───┘
                          Exhausted ◀── breeder ◀──[budget spent, no correct genome ever]

Heterogeneous by the rule (coding_flow's): MUTATION is the only model work; EVALUATION (the gate +
the cost) and SELECTION are deterministic code — fitness is a measurement, never an LLM's opinion.
The whole search is one replayable record, so every genome's full lineage (its parents) is on the
log: the bus IS the phylogenetic tree. FunSearch (Romera-Paredes et al., Nature 2024) and
AlphaEvolve (DeepMind 2025) are the prior art; like them this uses sample-the-best-as-context, not
literal code crossover (semantic merge of two programs is unreliable).

DIVERSITY (a known limitation, bites the EA-vs-best-of-N run): selection is GLOBAL elitism every
generation, so once a local optimum is the global best, every offspring is conditioned on it and the
only escape is mutation temperature — no island model, no restart-on-stagnation. Elitism + a flat
gradient = collapse onto one lineage, which is exactly how an EA loses to best-of-N. The fix
(islands / random restart) is a knob for that run, not the skeleton.

Like coding_flow it is RUN-and-observe, not replay-deterministic (the gate is a real subprocess);
CI mode proves the wiring (the loop runs, selects on cost, terminates), the real models prove the
claim.

A frozen ``Topology`` declaration (stage 5 of the substrate refactor). No part is named by an author
string: the four Producers derive their kinds from their body functions (``seed``, ``mutate``,
``evaluate``, ``breed``), the two Views from their kind (``kind-buffer-genome`` /
``kind-buffer-fitness``), and the three Triggers as ``<what-it-starts>-on-<event>``
(``mutate-on-spawn`` / ``evaluate-on-genome`` / ``breed-on-fitness``). code_evolution authors from
primitives (it does not compose the best_of_n correction loop — it owns its Spawn/Genome/Fitness
vocabulary), so it converts directly. The events equal the pre-conversion builder's under
``all_divergences`` with a committed derived-name map (only the derived names and
``fingerprint.qualname`` move); the guard is ``tests/test_code_evolution_declared_383.py``
(code_evolution has no committed ci_mode record, so nothing regenerates).
"""
```

New:

```python
"""Evolves a program over generations: a model mutates it, a gate and a cost score it."""
```

### Content assertions

- `sh -c "! grep -qE 'stage 5|_383' src/substrate/examples/code_evolution.py"`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/examples/code_evolution.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/examples/code_evolution.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml src/substrate/examples/code_evolution.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/examples/code_evolution.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail -k "examples/code_evolution.py"` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/examples/test_code_evolution.py tests/examples/test_code_evolution_declared.py tests/examples/code_evolution/test_code_evolution_join.py` returns 0

## done criteria

The module opens with one plain sentence and its tests pass.

## notes

None.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] `Emits` invents no tag.
- [x] The artifact contract is gradable.
- [x] No observation contract needed: behavior-preserving.
- [x] At most two files, one concept.
