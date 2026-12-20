---
id: 193
status: pending
phase: 4
pass_kind: observation
---

# Sprint 193 — the generations of code evolution are tested

## scope

`tests/examples/code_evolution/test_topology.py` is created. With the tests of cards 186 and 187 it takes the place of `tests/examples/test_code_evolution.py`, which is removed.

## prerequisites

- 008 (creates `examples/prompts.py`)
- 101 (creates `recorded`)
- 186, 187 (the tests of the cost and the selection)
- 188, 189 (the class and its template)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `examples/code_evolution/topology.py`, as card 188 creates it
- `tests/examples/test_code_evolution.py`
- `tests/examples/test_code_evolution_declared.py`
- `tests/examples/code_evolution/test_code_evolution_join.py`
- `tests/examples/code_evolution_task.py`
- `src/substrate/testing_support/time_budget.py`
- `tests/support/trigger_firings.py`
- `tests/support/recorded_events.py`, as card 101 creates it

## signal contract

### Emits

- none of its own; the events are the example's

### Consumes

- the files under `context_files`

### Invariants

- Every behavior the old file checked is checked in a new one.

## artifact contract

### Files created

- `tests/examples/code_evolution/test_topology.py`

### Files modified

- `tests/examples/test_code_evolution.py`, removed

### Edits

**`tests/examples/code_evolution/test_topology.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that each generation breeds once, from programs that passed the gate, to the cheapest."""

from examples.code_evolution import CodeEvolution, Evolved, Exhausted, Fitness, Genome
from examples.code_evolution.cost import syntax_cost
from examples.code_evolution.selection import Selection
from examples.prompts import prompt_environment
from substrate.event.lifecycle import ProducerFailed, ProducerStarted
from substrate.models.deterministic_responder import DeterministicResponder
from substrate.models.model_call import ModelUsage
from substrate.testing_support.time_budget import run_as_recorded
from substrate.topologies.coding_flow.task import CodingTask
from tests.support.recorded_events import recorded
from tests.support.trigger_firings import firings

_PROGRAM = "def f(x: int) -> int:\n    return x + 1"
_GOOD = f"# path: inc.py\n```python\n{_PROGRAM}\n```\n"
_WRONG = _GOOD.replace("x + 1", "x + 2")
_TASK = CodingTask(
    name="inc",
    spec="Write `def f(x: int) -> int` in inc.py.",
    gate="ruff check . && mypy --strict . && python -m pytest -c /dev/null -q",
    fixtures={
        "test_dev.py": "from inc import f\n\n\ndef test_inc() -> None:\n    assert f(1) == 2\n"
    },
    ci_good="",
    ci_bad="",
)


def _evolution(*replies, generations):
    return CodeEvolution(
        _TASK,
        responders=[DeterministicResponder(menu=[reply]) for reply in replies],
        prompts=prompt_environment("examples.code_evolution"),
        selection=Selection(max_generations=generations, patience=5),
        candidates=len(replies),
        deterministic=True,
    )


def test_the_names_of_the_parts_are_fixed():
    evolution = _evolution(_GOOD, generations=1)

    assert [producer.kind for producer in evolution.producers] == [
        "seed",
        "mutate",
        "evaluate",
        "breed",
    ]
    assert [trigger.id for trigger in evolution.triggers] == [
        "mutate-on-spawn",
        "evaluate-on-genome",
        "breed-ready-on-fitness",
    ]
    assert [view.wire_name for view in evolution.views] == [
        "kind-buffer-genome",
        "kind-buffer-fitness",
    ]


async def test_the_search_ends_on_the_cheapest_program_at_its_cost(tmp_path):
    await run_as_recorded(tmp_path, lambda: _evolution(_GOOD, generations=2))

    cost = syntax_cost({"inc.py": _PROGRAM})
    started = {start.producer.kind for start in recorded(tmp_path, ProducerStarted)}
    assert recorded(tmp_path, Evolved) == [Evolved(gen=1, slot=0, cost=cost)]
    assert len(recorded(tmp_path, ModelUsage)) == 2
    assert started == {"seed", "mutate", "evaluate", "breed"}


async def test_a_program_that_fails_the_gate_is_no_parent(tmp_path):
    await run_as_recorded(tmp_path, lambda: _evolution(_WRONG, _GOOD, generations=2))

    genomes = recorded(tmp_path, Genome)
    assert Fitness(gen=1, slot=0, cost=None) in recorded(tmp_path, Fitness)
    assert [genome.parent_ids for genome in genomes if genome.gen == 1] == [(), ()]
    assert [genome.parent_ids for genome in genomes if genome.gen == 2] == [((1, 1),), ((1, 1),)]


async def test_a_search_in_which_nothing_passes_is_exhausted(tmp_path):
    await run_as_recorded(tmp_path, lambda: _evolution("No code.", generations=2))

    assert recorded(tmp_path, Exhausted) == [Exhausted(gens=2)]
    assert recorded(tmp_path, Evolved) == []


async def test_a_generation_breeds_once_after_its_last_fitness(tmp_path):
    events = await run_as_recorded(tmp_path, lambda: _evolution(_GOOD, _GOOD, generations=3))

    fired = firings(events, "breed-ready-on-fitness")
    last_fitness = {
        event["payload"]["gen"]: event["seq"] for event in events if event["kind"] == "Fitness"
    }
    assert recorded(tmp_path, ProducerFailed) == []
    assert [firing["payload"]["resolved_input"]["gen"] for firing in fired] == [1, 2, 3]
    assert len(recorded(tmp_path, Fitness)) == 6
    assert all(
        firing["seq"] > seq for firing, seq in zip(fired, last_fitness.values(), strict=True)
    )
```

**`tests/examples/test_code_evolution.py`**: `git rm tests/examples/test_code_evolution.py`.

### Content assertions

- `sh -c 'test ! -e tests/examples/test_code_evolution.py'`
- `sh -c 'test "$(grep -cE "^(async )?def test_" tests/examples/code_evolution/test_topology.py)" -eq 5'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/examples/code_evolution/test_topology.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/examples/code_evolution/test_topology.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/examples/code_evolution tests/test_structure.py` returns 0

## observation contract

### Input fixtures

- A task of one function, a program that passes its gate, one that fails its test, and a reply that holds no code.

### Expected runtime signals

- `Evolved` at the cost of the program, or `Exhausted` after the last generation; one firing of the breeder for each generation, after its last `Fitness`.

## rules

- 12: the gate, the stand-in, `run_as_recorded` and `firings` exist; `recorded`, of card 101, reads the events. The last test still reads the frames, for the order of events of two kinds.
- 21: the gate is run and not replaced; the model, the outside world, is.

## done criteria

The five tests pass, and the old file is gone.

## notes

C12, the old checks and their new places: the five of `_decide` are in `test_selection.py`, the AST cost in `test_cost.py`. Of the run of two generations, the one `Evolved` and its cost and the usage of the model are in the second test, and the parents of each generation in the third.

The first, second and fifth tests also take over `test_code_evolution_declared.py` and `test_code_evolution_join.py`, which cards 194 and 195 remove.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two files, one concept.
