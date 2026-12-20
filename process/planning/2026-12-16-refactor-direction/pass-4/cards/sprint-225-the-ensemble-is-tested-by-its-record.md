---
id: 225
status: pending
phase: 4
pass_kind: observation
---

# Sprint 225 — the ensemble is tested by its record

## scope

`tests/examples/ensemble/test_ensemble.py` is created. It checks when the adjudicator starts, what its verdict holds, whom its end cancels and that the record replays. It checks what the two `r1` tests of `test_reference_topologies.py` check.

## prerequisites

- 101 (creates `recorded`)
- 224 (creates the stand-in Responders)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `examples/ensemble/topology.py` and `examples/ensemble/ci_configuration.py`, as cards 223 and 224 create them
- `tests/examples/spec_references/test_reference_topologies.py`, lines 16–80
- `tests/support/trigger_firings.py`

## signal contract

### Emits

- no tag of the vocabulary; the events are those of `Ensemble`

### Consumes

- the files under `context_files`

### Invariants

- The old test file does not change here; card 261 removes it.

## artifact contract

### Files created

- `tests/examples/ensemble/test_ensemble.py`

### Files modified

- none

### Edits

**`tests/examples/ensemble/test_ensemble.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests when the ensemble's adjudicator starts, what it picks, and whom its end cancels."""

import pytest

from examples.ensemble import Candidate, Ensemble, Verdict
from examples.ensemble.ci_configuration import QUESTION, stand_in_adjudicator, stand_in_members
from examples.prompts import prompt_environment
from substrate import assert_replayable, read_record
from substrate.event.kinds import RUN_FINALISED
from substrate.event.lifecycle import (
    ProducerCancelled,
    ProducerCompleted,
    RunStarted,
    TerminationMatched,
)
from tests.support.recorded_events import recorded
from tests.support.trigger_firings import firings


def _ensemble(**settings):
    return Ensemble(
        QUESTION,
        members=stand_in_members(),
        adjudicator=stand_in_adjudicator(),
        prompts=prompt_environment("examples.ensemble"),
        deterministic=True,
        **settings,
    )


def _producers(root, event_type):
    return sorted(event.producer.kind for event in recorded(root, event_type))


async def test_the_adjudicator_starts_once_when_a_quorum_has_answered(tmp_path):
    await _ensemble(quorum=3).run(tmp_path)

    events = list(read_record(tmp_path))
    (fired,) = firings(events, "adjudicate-ready-on-candidate")
    answered = [e for e in events if e["kind"] == "Candidate" and e["seq"] < fired["seq"]]
    assert len(answered) >= 3


async def test_the_verdict_is_the_answer_of_one_member(tmp_path):
    result = await _ensemble().run(tmp_path)

    (verdict,) = recorded(tmp_path, Verdict)
    assert Candidate(verdict.chosen, verdict.answer) in recorded(tmp_path, Candidate)
    assert result.status == "finalised"
    assert list(read_record(tmp_path))[-1]["kind"] == RUN_FINALISED


async def test_the_members_still_at_work_are_cancelled_after_the_verdict(tmp_path):
    result = await _ensemble(slow_members=frozenset({"m3", "m4"}), linger_seconds=5.0).run(tmp_path)

    assert _producers(tmp_path, ProducerCancelled) == ["answer-m3", "answer-m4"]
    assert _producers(tmp_path, ProducerCompleted).count("adjudicate") == 1
    assert len(recorded(tmp_path, Verdict)) == 1
    matched = recorded(tmp_path, TerminationMatched)
    assert "cancel-others" in {termination.decision for termination in matched}
    assert result.status == "finalised"


async def test_the_record_replays_its_decisions(tmp_path):
    await _ensemble().run(tmp_path)

    assert recorded(tmp_path, RunStarted)[0].config["replay_ceiling"] == "3a"
    assert assert_replayable(tmp_path, "2").decisions_verified > 0


def test_a_quorum_of_more_than_the_members_is_refused():
    with pytest.raises(ValueError, match="quorum must be <= 5 members, got 6"):
        _ensemble(quorum=6)
```

### Content assertions

- `sh -c 'test "$(grep -cE "^(async )?def test_" tests/examples/ensemble/test_ensemble.py)" -eq 5'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/examples/ensemble/test_ensemble.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/examples/ensemble/test_ensemble.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/examples/ensemble/test_ensemble.py` returns 0

## observation contract

### Input fixtures

- The stand-ins of the CI configuration; in one test two members wait five seconds.

### Expected runtime signals

- One firing of `adjudicate-ready-on-candidate`, after at least three `Candidate`.
- One `Verdict`, whose answer is that of the member it names.
- `substrate.ProducerCancelled` for the two slow members and for no other Producer.

## rules

- 10: the tests of an example are in `tests/examples/<name>/`.
- 12: `firings` and `assert_replayable` exist.
- 21: each test reads the record, which is what a user of the example reads.

## done criteria

The five tests pass.

## notes

None.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One file, one concept.
