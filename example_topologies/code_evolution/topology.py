# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Evolves a program over generations: a model mutates it, a gate and a cost score it."""

from __future__ import annotations

import asyncio
from collections.abc import AsyncIterator, Callable, Mapping, Sequence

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
from substrate_language_models.model_call import ModelRequest, ModelUsage, Responder
from example_topologies.coding_flow.gate import (
    parse_artifacts,
    run_gate,
    sanitize_candidate_artifacts,
)
from example_topologies.coding_flow.task import CodingTask, kvstore_task

from .cost import NO_COST, syntax_cost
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
    correct: bool
    cost: int


class Evolved(Struct, frozen=True):
    gen: int
    slot: int
    cost: int


class Exhausted(Struct, frozen=True):
    gens: int
    best_cost: int


class Generation(Struct, frozen=True):
    gen: int
    programs: tuple[Program, ...]


_GENOMES = kind_buffer(Genome)
_FITNESS = kind_buffer(Fitness)


class CodeEvolution(Topology):
    def __init__(
        self,
        task: CodingTask | None = None,
        *,
        responders: Sequence[Responder],
        prompts: Environment,
        selection: Selection = Selection(),
        candidates: int = 4,
        cost: Callable[[Mapping[str, str]], int] = syntax_cost,
        timeout: float = 60.0,
        environment: Mapping[str, str] | None = None,
        deterministic: bool = False,
    ) -> None:
        if candidates < 1:
            raise ValueError(f"candidates must be >= 1, got {candidates}")
        job = kvstore_task() if task is None else task
        seed = Producer(_seeder(candidates), (Spawn,), deterministic=deterministic)
        mutate = Producer(
            _mutator(job, responders, prompts), (Genome, ModelUsage), deterministic=deterministic
        )
        evaluate = Producer(
            _evaluator(job, cost, timeout=timeout, environment=environment),
            (Fitness,),
            deterministic=deterministic,
        )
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
        if score.correct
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


def _evaluator(
    task: CodingTask,
    cost: Callable[[Mapping[str, str]], int],
    *,
    timeout: float,
    environment: Mapping[str, str] | None,
) -> Callable[[Genome], AsyncIterator[Fitness]]:

    async def evaluate(genome: Genome) -> AsyncIterator[Fitness]:
        files = sanitize_candidate_artifacts(parse_artifacts(genome.code))
        result = await asyncio.to_thread(
            run_gate,
            {**files, **task.fixtures},
            task.gate,
            timeout=timeout,
            environment=environment,
        )
        yield Fitness(
            gen=genome.gen,
            slot=genome.slot,
            correct=result.passed,
            cost=cost(files) if result.passed else NO_COST,
        )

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
        return Exhausted(gens=generation.gen, best_cost=NO_COST)
    return Evolved(gen=winner.gen, slot=winner.slot, cost=winner.cost)
