---
id: 250
status: pending
phase: 4
pass_kind: observation
---

# Sprint 250 — the fan-out review is tested by its record

## scope

`tests/examples/fanout_review/test_fanout_review.py` is created. It checks that the changes are on the record, that every reviewer is shown them, that the included code review reaches a verdict, also with two reviewers, and that its end cancels the slow ones. It keeps the behavior that substrate-ui's tests of the old module check.

## prerequisites

- 018 (adds `Remembers` to `tests/support/model_call_stubs.py`)
- 101 (creates `recorded`)
- 249 (creates the subject and the stand-ins)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `examples/fanout_review/topology.py` and `examples/fanout_review/ci_configuration.py`, as cards 248 and 249 create them
- `tests/support/model_call_stubs.py`
- `../substrate-ui/tests/orchestration/applications/test_fanout_review.py`

## signal contract

### Emits

- no tag of the vocabulary; the events are those of `FanoutReview`

### Consumes

- the files under `context_files`

### Invariants

- No file of substrate-ui changes.

## artifact contract

### Files created

- `tests/examples/fanout_review/test_fanout_review.py`

### Files modified

- none

### Edits

**`tests/examples/fanout_review/test_fanout_review.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that the changes are recorded, shown to every reviewer, and judged."""

import asyncio

from examples.fanout_review import FanoutReview, ReviewSubject
from examples.fanout_review.ci_configuration import SUBJECT, stand_in_judge, stand_in_reviewers
from substrate.event.lifecycle import ProducerCancelled
from substrate.topologies.code_review import DEFAULT_ROLES
from substrate.topologies.code_review.topology import CritiquePosted, VerdictRendered
from tests.support.model_call_stubs import Remembers, Says
from tests.support.recorded_events import recorded


class SaysLate(Says):
    async def respond(self, request):
        await asyncio.sleep(5)
        return await super().respond(request)


def _review(reviewers=None, **settings):
    return FanoutReview(
        SUBJECT, reviewers=reviewers or stand_in_reviewers(), judge=stand_in_judge(), **settings
    )


async def test_the_changes_under_review_are_on_the_record(tmp_path):
    await _review().run(tmp_path)

    assert recorded(tmp_path, ReviewSubject) == [SUBJECT]


async def test_every_role_criticizes_and_a_judge_decides(tmp_path):
    result = await _review().run(tmp_path)

    roles = {critique.role for critique in recorded(tmp_path, CritiquePosted)}
    (verdict,) = recorded(tmp_path, VerdictRendered)
    assert roles == set(DEFAULT_ROLES)
    assert verdict.n_critiques >= 3
    assert result.status == "finalised"


async def test_each_reviewer_is_shown_the_changes(tmp_path):
    reviewers = {"security": Remembers("looks fine"), "clarity": Remembers("looks fine")}

    await _review(reviewers).run(tmp_path)

    asked = [request for reviewer in reviewers.values() for request in reviewer.requests]
    assert len(asked) == 2
    assert all(SUBJECT.content in request.prompt for request in asked)


async def test_two_reviewers_are_enough_for_a_verdict(tmp_path):
    await _review({"security": Says("a"), "clarity": Says("b")}, quorum=3).run(tmp_path)

    (verdict,) = recorded(tmp_path, VerdictRendered)
    assert verdict.cited_roles == ("security", "clarity")


async def test_a_reviewer_still_at_work_is_cancelled_after_the_verdict(tmp_path):
    await _review({**stand_in_reviewers(), "clarity": SaysLate("fine")}).run(tmp_path)

    (cancelled,) = recorded(tmp_path, ProducerCancelled)
    assert cancelled.producer.kind == "reviewer-clarity"
```

### Content assertions

- `sh -c 'test "$(grep -c "^async def test_" tests/examples/fanout_review/test_fanout_review.py)" -eq 5'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/examples/fanout_review/test_fanout_review.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/examples/fanout_review/test_fanout_review.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/examples/fanout_review/test_fanout_review.py` returns 0

## observation contract

### Input fixtures

- The change of the CI configuration, the five stand-in reviewers, and panels of two.

### Expected runtime signals

- One `ReviewSubject` with the change, a `CritiquePosted` for each role and one `VerdictRendered`.
- `substrate.ProducerCancelled` for the one reviewer that waits five seconds.

## rules

- 12: `Says` and `Remembers` are the shared stand-ins. `Remembers` keeps what it was asked, because a critique on the record is cut at 200 characters and does not show it. `SaysLate` adds only the wait.
- 21: the Topology runs whole, and only the models are replaced.

## done criteria

The five tests pass.

## notes

The roles that `CritiquePosted` names are those of the included Topology, so the second test is also the one that shows the included part ran (`CHUNKS.md`, "New forms only").

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One file, one concept.
