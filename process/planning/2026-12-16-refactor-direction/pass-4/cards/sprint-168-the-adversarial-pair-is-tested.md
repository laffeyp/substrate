---
id: 168
status: pending
phase: 4
pass_kind: observation
---

# Sprint 168 — the refinement loop of the adversarial pair is tested

## scope

`tests/examples/adversarial_pair/test_topology.py` takes the place of `tests/examples/test_adversarial_pair.py`, whose example it replaces.

## prerequisites

- 008 (creates `examples/prompts.py`)
- 101 (creates `recorded`)
- 161, 162, 163 (the class and its templates)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `examples/adversarial_pair/topology.py`, as card 161 creates it
- `tests/examples/test_adversarial_pair.py`
- `src/substrate/testing_support/time_budget.py`
- `tests/support/trigger_firings.py`
- `tests/support/recorded_events.py`, as card 101 creates it

## signal contract

### Emits

- none of its own; the events are the example's

### Consumes

- the files under `context_files`

### Invariants

- Every behavior the old file checked is checked in the new one.

## artifact contract

### Files created

- `tests/examples/adversarial_pair/test_topology.py`

### Files modified

- `tests/examples/test_adversarial_pair.py`, removed

### Edits

**`tests/examples/adversarial_pair/test_topology.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that the writer revises once for each attempt, on the flaw the finder named."""

import msgspec

from examples.adversarial_pair import AdversarialPair, Artifact, Challenge
from examples.adversarial_pair.topology import Assignment
from examples.prompts import prompt_environment
from substrate import all_divergences
from substrate.event.kinds import RUN_FINALISED
from substrate.event.lifecycle import InjectionApplied
from substrate.models.deterministic_responder import DeterministicResponder
from substrate.models.model_call import ModelUsage
from substrate.testing_support.time_budget import run_as_recorded
from tests.support.recorded_events import recorded
from tests.support.trigger_firings import firings

_PROMPTS = prompt_environment("examples.adversarial_pair")


def _pair(max_attempts):
    return AdversarialPair(
        writer=DeterministicResponder(seed=1),
        finder=DeterministicResponder(seed=2),
        prompts=_PROMPTS,
        max_attempts=max_attempts,
        deterministic=True,
    )


async def test_the_writer_revises_once_for_each_attempt(tmp_path):
    events = await run_as_recorded(tmp_path, lambda: _pair(max_attempts=3))

    assert [artifact.version for artifact in recorded(tmp_path, Artifact)] == [0, 1, 2, 3]
    assert [challenge.version for challenge in recorded(tmp_path, Challenge)] == [0, 1, 2, 3]
    assert len(recorded(tmp_path, ModelUsage)) == 8
    assert len(firings(events, "refine")) == 3
    assert events[-1]["kind"] == RUN_FINALISED


async def test_a_revision_is_given_the_artifact_and_the_flaw_found_in_it(tmp_path):
    events = await run_as_recorded(tmp_path, lambda: _pair(max_attempts=2))

    given = [
        msgspec.convert(firing["payload"]["resolved_input"], Assignment)
        for firing in firings(events, "refine")
    ]
    assert [revision.prior for revision in given] == recorded(tmp_path, Artifact)[:2]
    assert [revision.challenge for revision in given] == recorded(tmp_path, Challenge)[:2]
    assert len(recorded(tmp_path, InjectionApplied)) == 3


async def test_two_runs_write_the_same_events(tmp_path):
    first = await run_as_recorded(tmp_path / "first", lambda: _pair(max_attempts=4))
    second = await run_as_recorded(tmp_path / "second", lambda: _pair(max_attempts=4))

    assert all_divergences(first, second) == []


async def test_a_finder_that_says_nothing_finds_no_flaw(tmp_path):
    silent = AdversarialPair(
        writer=DeterministicResponder(seed=1),
        finder=DeterministicResponder(menu=[" \n"]),
        prompts=_PROMPTS,
        max_attempts=0,
    )

    await run_as_recorded(tmp_path, lambda: silent)

    assert recorded(tmp_path, Challenge) == [Challenge(issue="no flaw found", version=0)]


def test_the_revision_prompt_quotes_the_artifact_and_the_flaw():
    prompt = _PROMPTS.get_template("revise.j2").render(artifact="Tides rise.", flaw="Too short.")

    assert prompt == (
        "Here is an artifact:\nTides rise.\n\nA reviewer found this flaw: Too short.\n"
        "Revise the artifact to fix it; reply with only the revised artifact."
    )


def test_the_finders_prompt_ends_with_the_artifact():
    prompt = _PROMPTS.get_template("find.j2").render(artifact="Tides rise.")

    assert prompt == (
        "Name the single worst flaw in this artifact in one short sentence:\nTides rise."
    )
```

**`tests/examples/test_adversarial_pair.py`**: `git rm tests/examples/test_adversarial_pair.py`.

### Content assertions

- `sh -c 'test ! -e tests/examples/test_adversarial_pair.py'`
- `sh -c 'test "$(grep -cE "^(async )?def test_" tests/examples/adversarial_pair/test_topology.py)" -eq 6'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/examples/adversarial_pair/test_topology.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/examples/adversarial_pair/test_topology.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/examples/adversarial_pair/test_topology.py tests/test_structure.py` returns 0

## observation contract

### Input fixtures

- The pair on two stand-ins, with 0, 2, 3 and 4 attempts.

### Expected runtime signals

- One more `Artifact` than there are attempts, a `Challenge` for each, a `ModelUsage` before every one of them, and `substrate.RunFinalised` last.

## rules

- 12: `run_as_recorded` and `firings` exist; `recorded`, of card 101, reads the events.
- 21: each test reads the record, as a reader of a run would.

## done criteria

The six tests pass, and the old file is gone.

## notes

C12, the old checks and their new places: the bounded loop, its three firings and its end are in the first test; the Route and the challenge in each firing in the second; the repeated run in the third.

The old example stays, without this test, until the closing group removes it. `test_golden_master.py` still compares it with its record.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two files, one concept.
