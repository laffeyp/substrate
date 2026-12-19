---
id: 329
status: pending
phase: 4
pass_kind: functional
---

# Sprint 329 — the code review's failures, quorums and replay are tested in its own folder

## scope

`tests/topologies/code_review/test_code_review_quorum.py` is created. It holds what `test_topology_pressure.py` and `test_topology_replay.py` check of `code_review`: failed reviewers, the smallest and the largest quorum, two equal runs, and the replay and reading of its record.

## prerequisites

- 101 (creates `recorded`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `tests/examples/test_topology_pressure.py` and `tests/examples/test_topology_replay.py`
- `tests/topologies/code_review/test_code_review.py`
- `src/substrate/topologies/code_review/topology.py`
- `tests/support/model_call_stubs.py` and `tests/support/recorded_events.py`

## signal contract

### Emits

- no tag of the vocabulary; the test reads records

### Consumes

- the files under `context_files`

### Invariants

- `code_review` does not change.

## artifact contract

### Files created

- `tests/topologies/code_review/test_code_review_quorum.py`

### Files modified

- none

### Edits

**`tests/topologies/code_review/test_code_review_quorum.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that a code review reaches its end at any quorum, also when reviewers fail."""

import pytest
from click.testing import CliRunner

from substrate import RunStatus, assert_replayable, first_divergence
from substrate.cli import main
from substrate.cli.utils import EXIT_OK
from substrate.event.lifecycle import ProducerFailed
from substrate.models.deterministic_responder import DeterministicResponder
from substrate.topologies.code_review import DEFAULT_ROLES, RECORD, code_review_topology
from substrate.topologies.code_review.topology import VerdictRendered
from tests.support.model_call_stubs import Raises
from tests.support.recorded_events import recorded


def _review(*, quorum=3, failing=()):
    reviewers = {
        role: Raises() if role in failing else DeterministicResponder(seed=seed)
        for seed, role in enumerate(DEFAULT_ROLES)
    }
    return code_review_topology(
        "def f(x):\n    return x / 0\n",
        responders=reviewers,
        judge=DeterministicResponder(seed=99),
        quorum=quorum,
    )


def _failed_reviewers(root):
    return sorted(event.producer.kind for event in recorded(root, ProducerFailed))


async def test_a_review_that_misses_its_quorum_ends_without_a_verdict(tmp_path):
    failing = [role for role in DEFAULT_ROLES if role != "security"]

    result = await _review(failing=failing).run(tmp_path)

    assert result.status is RunStatus.FINALISED
    assert _failed_reviewers(tmp_path) == sorted(f"reviewer-{role}" for role in failing)
    assert recorded(tmp_path, VerdictRendered) == []


async def test_one_failed_reviewer_does_not_stop_the_verdict(tmp_path):
    result = await _review(failing=["security"]).run(tmp_path)

    assert result.status is RunStatus.FINALISED
    assert _failed_reviewers(tmp_path) == ["reviewer-security"]
    assert len(recorded(tmp_path, VerdictRendered)) == 1


@pytest.mark.parametrize("quorum", [1, 5])
async def test_the_verdict_rests_on_at_least_a_quorum_of_critiques(tmp_path, quorum):
    result = await _review(quorum=quorum).run(tmp_path)

    assert result.status is RunStatus.FINALISED
    (verdict,) = recorded(tmp_path, VerdictRendered)
    assert verdict.n_critiques >= quorum


async def test_two_reviews_write_the_same_events(tmp_path):
    await _review().run(tmp_path / "first")
    await _review().run(tmp_path / "second")

    assert first_divergence(tmp_path / "first", tmp_path / "second") is None


async def test_the_decisions_of_a_review_replay(tmp_path):
    await _review().run(tmp_path)

    assert assert_replayable(tmp_path, "2").decisions_verified > 0


@pytest.mark.parametrize(
    ("command", "shown"),
    [
        (["tail"], "substrate.RunFinalised"),
        (["replay", "--level", "2"], "[OK] Level 2 replay successful."),
    ],
)
def test_the_command_line_reads_the_committed_record(command, shown):
    result = CliRunner().invoke(main, [*command, str(RECORD)])

    assert result.exit_code == EXIT_OK, result.output
    assert shown in result.output
```

### Content assertions

- `sh -c 'test "$(grep -cE "^(async )?def test_" tests/topologies/code_review/test_code_review_quorum.py)" -eq 6'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/topologies/code_review/test_code_review_quorum.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/topologies/code_review/test_code_review_quorum.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/topologies/code_review/test_code_review_quorum.py` returns 0

## observation contract

### Input fixtures

- A review of two lines of code with five stand-in reviewers, of which none, one or four raise.

### Expected runtime signals

- With four failures: four `substrate.ProducerFailed`, no `VerdictRendered`, and a finalised run. With one or none: one `VerdictRendered`.

## rules

- 10: the tests of `code_review` are in its folder.
- 12: uses `Raises` of `model_call_stubs.py` in the place of a third stub that raises, and `recorded`.
- 21: each test runs the topology and reads its record.

## done criteria

The eight cases pass.

## notes

`CHUNKS.md`, "closing", gives these tests their place. Card 330 removes the two old files. That Level 3b is refused is checked in `tests/record/test_replay.py`, `test_level3b_is_deferred_not_faked`.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One file, one concept.
