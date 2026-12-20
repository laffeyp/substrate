---
id: 188
status: pending
phase: 4
pass_kind: architecture
---

# Sprint 188 — code evolution is a named Topology

## scope

`examples/code_evolution/topology.py` is created. It holds the class `CodeEvolution`, its events and its Producers' bodies. The package's face names the class and its events. Its template comes in card 189, and it first runs in card 190.

## prerequisites

- 004 (installs Jinja2 with `dev`)
- 185, 187 (the cost and the selection)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "The examples"
- `src/substrate/examples/code_evolution.py`, the old form
- `examples/code_evolution/__init__.py`, as card 185 leaves it
- `examples/code_evolution/cost.py` and `selection.py`, as cards 185 and 187 create them
- `src/substrate/topologies/coding_flow/gate.py` and `task.py`
- `src/substrate/topology/join.py`

## signal contract

### Emits

- `Spawn` (gen, slot, parents), `ModelUsage`, `Genome` (gen, slot, code, parent_ids), `Fitness` (gen, slot, cost), `Evolved` (gen, slot, cost), `Exhausted` (gens), when the class is run

### Consumes

- the files under `context_files`

### Invariants

- The old module is unchanged and works.
- The kinds of the Producers are still `seed`, `mutate`, `evaluate` and `breed`.

## artifact contract

### Files created

- `examples/code_evolution/topology.py`

### Files modified

- `examples/code_evolution/__init__.py`

### Edits

**`examples/code_evolution/topology.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Evolves a program over generations: a model mutates it, a gate and a cost score it."""

from __future__ import annotations

import asyncio
from collections.abc import AsyncIterator, Callable, Sequence

from jinja2 import Environment
from msgspec import Struct

from substrate import (
    Ctx,
    Initial,
    Join,
    Predicate,
    Producer,
    Topology,
    Trigger,
    any_of,
    kind_buffer,
    quiescence,
    threshold_count,
)
from substrate.models.model_call import ModelRequest, ModelUsage, Responder
from substrate.topologies.coding_flow.gate import (
    parse_artifacts,
    run_gate,
    sanitize_candidate_artifacts,
)
from substrate.topologies.coding_flow.task import CodingTask

from .cost import syntax_cost
from .selection import Program, Selection, best


class Spawn(Struct, frozen=True):
    gen: int
    slot: int
    parents: tuple[Program, ...] = ()


class Genome(Struct, frozen=True):
    gen: int
    slot: int
    code: str
    parent_ids: tuple[tuple[int, int], ...] = ()


class Fitness(Struct, frozen=True):
    gen: int
    slot: int
    cost: int | None


class Evolved(Struct, frozen=True):
    gen: int
    slot: int
    cost: int


class Exhausted(Struct, frozen=True):
    gens: int


class Generation(Struct, frozen=True):
    gen: int
    programs: tuple[Program, ...]


_GENOMES = kind_buffer(Genome)
_FITNESS = kind_buffer(Fitness)


class CodeEvolution(Topology):
    def __init__(
        self,
        task: CodingTask,
        *,
        responders: Sequence[Responder],
        prompts: Environment,
        selection: Selection,
        candidates: int = 4,
        deterministic: bool = False,
    ) -> None:
        if candidates < 1:
            raise ValueError(f"candidates must be >= 1, got {candidates}")
        seed = Producer(_seeder(candidates), (Spawn,), deterministic=deterministic)
        mutate = Producer(
            _mutator(task, responders, prompts), (Genome, ModelUsage), deterministic=deterministic
        )
        evaluate = Producer(_evaluator(task), (Fitness,), deterministic=deterministic)
        breed = Producer(
            _breeder(selection, candidates),
            (Spawn, Evolved, Exhausted),
            deterministic=deterministic,
        )
        generation = Join(
            on=Fitness, view=_FITNESS, key=lambda fitness: fitness["gen"], count=candidates
        )
        super().__init__(
            producers=(seed, mutate, evaluate, breed),
            views=(_GENOMES, _FITNESS),
            triggers=(
                Trigger(on=Spawn, start=mutate, input=lambda context: context.event),
                Trigger(on=Genome, start=evaluate, input=lambda context: context.event),
                Trigger(
                    on=Fitness,
                    start=breed,
                    when=Predicate(generation.ready),
                    input=_finished_generation,
                ),
            ),
            initial=(Initial(seed, None),),
            termination=any_of(
                threshold_count(Evolved.__name__, 1),
                threshold_count(Exhausted.__name__, 1),
                quiescence(),
            ),
        )


def _finished_generation(context: Ctx[Fitness]) -> Generation:
    return Generation(
        gen=context.event.gen, programs=_passed_programs(context[_GENOMES], context[_FITNESS])
    )


def _passed_programs(genomes: Sequence[Genome], scores: Sequence[Fitness]) -> tuple[Program, ...]:
    code = {(genome.gen, genome.slot): genome.code for genome in genomes}
    return tuple(
        Program(gen=score.gen, slot=score.slot, code=code[score.gen, score.slot], cost=score.cost)
        for score in scores
        if score.cost is not None
    )


def _seeder(candidates: int) -> Callable[[None], AsyncIterator[Spawn]]:

    async def seed(_input: None) -> AsyncIterator[Spawn]:
        for slot in range(candidates):
            yield Spawn(gen=1, slot=slot)

    return seed


def _mutator(
    task: CodingTask, responders: Sequence[Responder], prompts: Environment
) -> Callable[[Spawn], AsyncIterator[ModelUsage | Genome]]:

    async def mutate(spawn: Spawn) -> AsyncIterator[ModelUsage | Genome]:
        prompt = prompts.get_template("mutate.j2").render(
            spec=task.spec, parents=[parent.code for parent in spawn.parents]
        )
        responder = responders[spawn.slot % len(responders)]
        reply = await responder.respond(ModelRequest(prompt=prompt))
        yield reply.usage
        yield Genome(
            gen=spawn.gen,
            slot=spawn.slot,
            code=reply.text,
            parent_ids=tuple((parent.gen, parent.slot) for parent in spawn.parents),
        )

    return mutate


def _evaluator(task: CodingTask) -> Callable[[Genome], AsyncIterator[Fitness]]:

    async def evaluate(genome: Genome) -> AsyncIterator[Fitness]:
        files = sanitize_candidate_artifacts(parse_artifacts(genome.code))
        result = await asyncio.to_thread(run_gate, {**files, **task.fixtures}, task.gate)
        cost = syntax_cost(files) if result.passed else None
        yield Fitness(gen=genome.gen, slot=genome.slot, cost=cost)

    return evaluate


def _breeder(
    selection: Selection, candidates: int
) -> Callable[[Generation], AsyncIterator[Spawn | Evolved | Exhausted]]:

    async def breed(generation: Generation) -> AsyncIterator[Spawn | Evolved | Exhausted]:
        if selection.is_over(generation.programs, generation.gen):
            yield _outcome(generation)
            return
        parents = selection.elite(generation.programs)
        for slot in range(candidates):
            yield Spawn(gen=generation.gen + 1, slot=slot, parents=parents)

    return breed


def _outcome(generation: Generation) -> Evolved | Exhausted:
    winner = best(generation.programs)
    if winner is None:
        return Exhausted(gens=generation.gen)
    return Evolved(gen=winner.gen, slot=winner.slot, cost=winner.cost)
```

**`examples/code_evolution/__init__.py`**, the last three lines, as card 185 leaves them. Old:

```python
from .cost import syntax_cost

__all__ = ["syntax_cost"]
```

New:

```python
from .topology import CodeEvolution, Evolved, Exhausted, Fitness, Genome, Spawn

__all__ = ["CodeEvolution", "Evolved", "Exhausted", "Fitness", "Genome", "Spawn"]
```

### Content assertions

- `uv run --locked --extra dev --python 3.12 python -c "from examples.code_evolution import CodeEvolution, Evolved, Exhausted, Fitness, Genome, Spawn"`
- `sh -c '! grep -rn "syntax_cost" examples/code_evolution/__init__.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check examples/code_evolution` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check examples/code_evolution` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select ANN401,SLF001,FBT001 examples/code_evolution` returns 0
- `uv run --locked --extra dev --python 3.12 mypy examples/code_evolution` returns 0

## observation contract

Cards 190, 191, 193 and 195 observe the class.

## rules

- 11: what nobody passed is deleted: the parameters `timeout`, `environment` and `cost_fn`.
- 12: `Join`, `kind_buffer`, `Predicate` and the termination recipes; the gate and the task of `coding_flow`.
- 16: an input is a Struct or the event itself. `Fitness.cost` is `None` for a program that failed its gate or cannot be measured. Neither is bred from, so `correct` is not stored beside it.
- 18: the one program this module runs is the gate, which the form allows its evaluator.
- 19: fewer than one candidate is refused before anything runs.

## done criteria

The class builds its parts from typed parameters, and the selection and the cost are handed over or imported, not written here.

## notes

`Spawn.parents` holds the parent programs, where the old event held their code and their ids in two tuples. `Exhausted.best_cost` is gone: a search that ends so has no program with a cost, so it was always 1,000,000,000.

One outcome differs from the old module. A program that passes its gate and holds no Python that can be read has no cost, so a search that finds only such programs ends in `Exhausted`, where the old one ended in `Evolved` at 1,000,000,000. No task of the example reaches this: each gate imports the candidate's Python.

The Triggers are `mutate-on-spawn`, `evaluate-on-genome` and `breed-ready-on-fitness`. The last was `breed-on-fitness`; it now carries the name of its Predicate.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names the example's own events and `ModelUsage`, the library's.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] Later cards hold the observation.
- [x] Two files, one concept.
