---
id: 175
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 175 — a code review is tested by what it records

## scope

The tests of `CodeReview` stand in `test_code_review.py` and `test_real_model.py`, and read the record as its events. The comparison with the committed record is made once, by `test_committed_records.py`, for this example topology as for every other.

## prerequisites

- 172 (writes the class)
- 173 (makes the folder runnable, so `test_committed_records.py` and `test_examples_as_commands.py` read its record)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `example_topologies/code_review/topology.py` and `ci_configuration.py`
- `tests/example_topologies/code_review/`, its six older tests
- `tests/example_topologies/test_committed_records.py` and `test_examples_as_commands.py`
- `tests/support/model_call_stubs.py`, `recorded_events.py` and `trigger_firings.py`

## signal contract

### Emits

- none; tests only

### Consumes

- the files under `context_files`

### Invariants

- Every behavior the old tests check is still checked; the notes say where.

## artifact contract

### Files created

- `tests/example_topologies/code_review/test_real_model.py`, by `git mv` from `test_code_review_real_model.py`

### Files modified

- `tests/example_topologies/code_review/test_code_review.py`
- removed: `test_code_review_declared.py`, `test_code_review_golden_master.py`, `test_code_review_join.py` and `test_code_review_quorum.py` of the same folder, and `tests/golden/name_map_code_review_379.json`

### Edits

```
git mv tests/example_topologies/code_review/test_code_review_real_model.py tests/example_topologies/code_review/test_real_model.py
git rm tests/example_topologies/code_review/test_code_review_declared.py tests/example_topologies/code_review/test_code_review_golden_master.py tests/example_topologies/code_review/test_code_review_join.py tests/example_topologies/code_review/test_code_review_quorum.py tests/golden/name_map_code_review_379.json
```

**`test_code_review.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the code review: its quorum, its verdict, and what becomes of slow and failed reviewers."""

import pytest

from example_topologies.code_review import (
    DEFAULT_ROLES,
    CodeReview,
    CritiquePosted,
    VerdictRendered,
)
from example_topologies.code_review.ci_configuration import (
    CODE,
    stand_in_judge,
    stand_in_reviewers,
)
from substrate import RunStatus, assert_replayable, first_divergence, read_record
from substrate.event.lifecycle import ProducerCancelled, ProducerFailed, TerminationMatched
from substrate_language_models.model_call import ModelUsage
from tests.support.model_call_stubs import Raises, Remembers, Says
from tests.support.recorded_events import recorded
from tests.support.trigger_firings import firings


def _review(*, failing=(), judge=None, **settings):
    reviewers = stand_in_reviewers() | {role: Raises() for role in failing}
    return CodeReview(CODE, responders=reviewers, judge=judge or stand_in_judge(), **settings)


def _failed_reviewers(root):
    return sorted(failed.producer.kind for failed in recorded(root, ProducerFailed))


@pytest.mark.timeout(15)
async def test_the_judge_starts_once_with_the_critiques_there_are(tmp_path):
    result = await _review(quorum=3).run(tmp_path)

    (firing,) = firings(list(read_record(tmp_path)), "adjudicate")
    before = [
        frame["payload"]
        for frame in read_record(tmp_path)
        if frame["kind"] == "CritiquePosted" and frame["seq"] < firing["seq"]
    ]
    assert firing["payload"]["resolved_input"] == {"critiques": before}
    assert len(before) >= 3
    assert result.status is RunStatus.FINALISED
    assert len(recorded(tmp_path, VerdictRendered)) == 1
    assert list(read_record(tmp_path))[-1]["kind"] == "substrate.RunFinalised"


@pytest.mark.timeout(15)
async def test_the_verdict_cites_the_roles_it_rests_on(tmp_path):
    result = await _review().run(tmp_path)

    (verdict,) = recorded(tmp_path, VerdictRendered)
    assert result.status is RunStatus.FINALISED
    assert set(verdict.cited_roles) <= set(DEFAULT_ROLES)
    assert len(verdict.cited_roles) == verdict.n_critiques >= 3
    assert verdict.decision in {"approve", "request-changes", "block"}


@pytest.mark.parametrize("quorum", [1, 5])
async def test_the_verdict_rests_on_at_least_a_quorum_of_critiques(tmp_path, quorum):
    result = await _review(quorum=quorum).run(tmp_path)

    assert result.status is RunStatus.FINALISED
    (verdict,) = recorded(tmp_path, VerdictRendered)
    assert verdict.n_critiques >= quorum


async def test_each_reviewer_is_asked_for_its_own_role(tmp_path):
    reviewers = {role: Remembers("looks fine") for role in ("security", "style")}

    await CodeReview(
        CODE, responders=reviewers, judge=Says("approve"), roles=("security", "style"), quorum=2
    ).run(tmp_path)

    asked = {role: reviewer.requests[0].prompt for role, reviewer in reviewers.items()}
    assert asked["style"] == (
        "You are the STYLE reviewer. Review this code for style problems ONLY and name the single "
        f"most important style issue in one sentence; ignore issues outside style.\n{CODE}"
    )
    assert asked["security"] == asked["style"].replace("STYLE", "SECURITY").replace(
        "style", "security"
    )


@pytest.mark.timeout(15)
@pytest.mark.parametrize(
    ("reply", "decision"),
    [
        ("The injection is the most serious. Verdict: block", "block"),
        ("Nothing here would block a merge; approve", "approve"),
        ("Style nits only, but not approve as is: request-changes", "request-changes"),
    ],
)
async def test_the_judge_decides_by_the_last_verdict_word_of_its_reply(tmp_path, reply, decision):
    await _review(judge=Says(reply)).run(tmp_path)

    (verdict,) = recorded(tmp_path, VerdictRendered)
    assert verdict.decision == decision


@pytest.mark.parametrize(
    ("summary", "decision"), [("e", "request-changes"), ("d", "approve"), ("c", "block")]
)
async def test_a_judge_without_a_verdict_word_decides_by_the_severity(tmp_path, summary, decision):
    reviewers = {"style": Says(summary)}

    await CodeReview(
        CODE, responders=reviewers, judge=Says("hard to say"), roles=("style",), quorum=1
    ).run(tmp_path)

    (critique,) = recorded(tmp_path, CritiquePosted)
    (verdict,) = recorded(tmp_path, VerdictRendered)
    assert critique.severity == ord(summary) % 5 + 1
    assert verdict.decision == decision


async def test_a_review_without_a_judge_decides_by_the_severity(tmp_path):
    await CodeReview(
        CODE, responders={"style": Says("c")}, judge=None, roles=("style",), quorum=1
    ).run(tmp_path)

    (verdict,) = recorded(tmp_path, VerdictRendered)
    assert verdict.decision == "block"
    assert len(recorded(tmp_path, ModelUsage)) == 1


@pytest.mark.timeout(15)
async def test_the_reviewers_still_at_work_are_cancelled_after_the_verdict(tmp_path):
    slow = frozenset({"correctness", "clarity"})

    result = await _review(slow_roles=slow, linger_seconds=5.0).run(tmp_path)

    cancelled = sorted(event.producer.kind for event in recorded(tmp_path, ProducerCancelled))
    decisions = [matched.decision for matched in recorded(tmp_path, TerminationMatched)]
    assert result.status is RunStatus.FINALISED
    assert cancelled == ["reviewer-clarity", "reviewer-correctness"]
    assert "cancel-others" in decisions
    assert list(read_record(tmp_path))[-1]["kind"] == "substrate.RunFinalised"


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


async def test_two_reviews_write_the_same_events(tmp_path):
    await _review().run(tmp_path / "first")
    await _review().run(tmp_path / "second")

    assert first_divergence(tmp_path / "first", tmp_path / "second") is None


async def test_the_decisions_of_a_review_replay(tmp_path):
    await _review().run(tmp_path)

    assert read_record(tmp_path).__next__()["payload"]["config"]["replay_ceiling"] == "3a"
    assert assert_replayable(tmp_path, "2").decisions_verified > 0
```

**`test_real_model.py`**. Old:

```python
from example_topologies.code_review import DEFAULT_ROLES, CodeReview
from example_topologies.code_review.topology import CritiquePosted, VerdictRendered
```

New:

```python
from example_topologies.code_review import (
    DEFAULT_ROLES,
    CodeReview,
    CritiquePosted,
    VerdictRendered,
)
```

The format:

```
uv run --locked --extra dev --python 3.12 ruff format tests/example_topologies/code_review
```

### Content assertions

- `sh -c 'test "$(ls tests/example_topologies/code_review/test_*.py | wc -l)" -eq 3'`
- `sh -c '! git grep -n "name_map_code_review" -- "*.py"'`
- `sh -c 'uv run --locked --extra dev --python 3.12 pytest --collect-only -q tests/example_topologies/test_committed_records.py tests/example_topologies/test_examples_as_commands.py | grep -c code_review | grep -qx 5'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/example_topologies/code_review` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,E722,BLE001,S110,B904,RUF006,PT011 tests/example_topologies/code_review` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/example_topologies/code_review` returns 0
- `uv run --locked --extra dev --python 3.12 pytest -m "not realmodel" tests/example_topologies/code_review tests/test_structure.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/example_topologies/test_committed_records.py tests/example_topologies/test_examples_as_commands.py -k code_review` returns 0

## observation contract

The tests run the review and read its record. With Ollama and `qwen2.5:7b-instruct` on the machine, `test_real_model.py` runs it on a live model.

## rules

- 12: the stand-ins come from the CI configuration, and the events are read by `recorded`.
- 21: each test checks one behavior; the insides of a stand-in are no longer replaced.

## done criteria

No test of the folder repeats what the tests of every example topology check.

## notes

E5 correction, 2026-12-20: the first build stop found preservation checks missing from the replacement. The judge-at-quorum, grounded-verdict, cancellation and three model-reply cases retain their 15-second limits. The quorum-start and cancellation cases retain the final `RunFinalised` frame check; the former also retains finalised status and exactly one verdict. The grounded verdict retains its allowed decision values, and both parametrized quorum cases retain finalised status.

Where the old tests are now. `test_judge_fires_once_at_quorum` and `test_code_review_judge_fires_once_at_the_quorum_critique` are `test_the_judge_starts_once_with_the_critiques_there_are`. `test_verdict_grounded_in_critiques` is `test_the_verdict_cites_the_roles_it_rests_on`. `test_cancel_others_records_cancellation` is `test_the_reviewers_still_at_work_are_cancelled_after_the_verdict`. `test_judge_decision_comes_from_the_model_reply` is `test_the_judge_decides_by_the_last_verdict_word_of_its_reply`. The six of `test_code_review_quorum.py` keep their names, but for the one that read the committed record from the command line: `test_examples_as_commands.py` does that, with `tail` and `replay --level 2`, for every record. The replay ceiling is read in `test_the_decisions_of_a_review_replay`.

Two go because they name a record by a path the cards moved (C12), and what they check is checked elsewhere: `test_code_review_declaration_equals_committed_record` and `test_fresh_ci_run_matches_committed_record` both compare a fresh run with the committed record, as `test_a_fresh_run_writes_the_committed_records[code_review]` does. The first did it under a map of old names to new ones. The record has held the new names since pass 4, so the map changed nothing, and the six Producers it asked for are in the record that is compared.

Tested for the first time: the prompt of a role, the decision by severity, and a review without a judge.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] The tests of one folder, one concept.
