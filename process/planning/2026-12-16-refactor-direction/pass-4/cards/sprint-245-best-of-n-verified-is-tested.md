---
id: 245
status: pending
phase: 4
pass_kind: observation
---

# Sprint 245 — best-of-N verified is tested

## scope

Two tests are created. `test_verification.py` checks what each way to verify yields for a pass, a failure and an error. `test_best_of_n_verified.py` checks the runs: solved, corrected, exhausted, and with a model that fails. They keep the behavior that substrate-ui's tests of the old module check.

## prerequisites

- 101 (creates `recorded`)
- 221 (creates `Echoes`)
- 243 (creates `BestOfNVerified`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `examples/best_of_n_verified/verification.py` and `examples/best_of_n_verified/topology.py`, as cards 242 and 243 create them
- `tests/support/model_call_stubs.py`
- `../substrate-ui/tests/orchestration/applications/test_best_of_n_verified.py` and `test_best_of_n_verified_failure.py` beside it

## signal contract

### Emits

- no tag of the vocabulary; the events are those of `BestOfNVerified`

### Consumes

- the files under `context_files`

### Invariants

- No file of substrate-ui changes.

## artifact contract

### Files created

- `tests/examples/best_of_n_verified/test_verification.py`
- `tests/examples/best_of_n_verified/test_best_of_n_verified.py`

### Files modified

- none

### Edits

**`tests/examples/best_of_n_verified/test_verification.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests what a check and a model say of a candidate, and what is recorded when either fails."""

import pytest

from examples.best_of_n_verified import read_verdict, verify_by_check, verify_by_model
from examples.prompts import prompt_environment
from substrate.topologies.best_of_n import Verdict
from tests.support.model_call_stubs import USAGE, Raises, Says, drain

CANDIDATE = {"round": 3, "slot": 2, "response": "x"}


def _verdict(*, passed, summary, source):
    return Verdict(
        round=3,
        slot=2,
        passed=passed,
        returncode=0 if passed else 1,
        summary=summary,
        source=source,
    )


def _model_body(verifier):
    return verify_by_model(verifier, prompt_environment("examples.best_of_n_verified"))("t")


@pytest.mark.parametrize(
    ("reply", "passed"),
    [
        ("Sure, my verdict: PASS. It is correct.", True),
        ("FAIL — the answer is wrong", False),
        ("PASS on correctness, though it could FAIL on style", True),
        ("This would FAIL; only later could it PASS", False),
        ("I am not sure about this one", False),
    ],
)
def test_the_first_verdict_word_decides_and_none_fails(reply, passed):
    assert read_verdict(reply)[0] is passed


def test_a_reply_without_a_verdict_word_says_so():
    assert "unparseable" in read_verdict("I am not sure about this one")[1]


def test_a_check_gives_one_verdict_with_its_reason():
    body = verify_by_check(lambda response: (response == "y", "nope"))("t")

    assert drain(body, CANDIDATE) == [_verdict(passed=False, summary="nope", source="check")]


def test_a_check_that_raises_fails_the_candidate():
    def check(response):
        raise ValueError("bad check")

    failed = _verdict(passed=False, summary="(verify failed: ValueError)", source="check")
    assert drain(verify_by_check(check)("t"), CANDIDATE) == [failed]


def test_a_model_gives_its_usage_and_then_a_verdict():
    passed = _verdict(passed=True, summary="PASS fine", source="model")

    assert drain(_model_body(Says("PASS fine")), CANDIDATE) == [USAGE, passed]


def test_a_model_that_raises_fails_the_candidate_without_a_usage():
    failed = _verdict(passed=False, summary="(verify failed: RuntimeError)", source="model")

    assert drain(_model_body(Raises()), CANDIDATE) == [failed]
```

**`tests/examples/best_of_n_verified/test_best_of_n_verified.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that drafts are verified, corrected with the feedback, and end solved or exhausted."""

import pytest

from examples.best_of_n_verified import BestOfNVerified, verify_by_check, verify_by_model
from examples.prompts import prompt_environment
from substrate.event.lifecycle import ProducerCompleted
from substrate.models.model_call import ModelUsage
from substrate.topologies.best_of_n import Candidate, Exhausted, Solved, Verdict
from tests.support.echoing_model import Echoes
from tests.support.model_call_stubs import Raises, Says
from tests.support.recorded_events import recorded

PROMPTS = prompt_environment("examples.best_of_n_verified")
TASK = "name a prime number"


def _accept(response):
    return True, "accepted"


def _reject(response):
    return False, "not a prime"


def _best(drafter, check, **numbers):
    return BestOfNVerified(
        TASK, drafter=drafter, verify=verify_by_check(check), prompts=PROMPTS, **numbers
    )


async def test_a_candidate_that_passes_solves_the_task(tmp_path):
    result = await _best(Says("7"), _accept, n=3).run(tmp_path)

    assert [verdict.passed for verdict in recorded(tmp_path, Verdict)] == [True] * 3
    assert len(recorded(tmp_path, Solved)) == 1
    assert recorded(tmp_path, Exhausted) == []
    assert result.status == "finalised"


async def test_the_included_loop_runs_each_of_its_producers(tmp_path):
    await _best(Says("7"), _accept, n=1).run(tmp_path)

    ended = {completed.producer.kind for completed in recorded(tmp_path, ProducerCompleted)}
    assert {"seeder", "drafter", "validator"} <= ended


async def test_rejected_candidates_are_drafted_again_until_the_rounds_end(tmp_path):
    result = await _best(Says("8"), _reject, n=2, max_rounds=2).run(tmp_path)

    rounds = [candidate.round for candidate in recorded(tmp_path, Candidate)]
    assert rounds == [1, 1, 2, 2]
    assert recorded(tmp_path, Exhausted) == [Exhausted(rounds=2)]
    assert result.status == "finalised"


async def test_a_second_draft_is_asked_for_with_the_feedback_on_the_first(tmp_path):
    await _best(Echoes(), _reject, n=1, max_rounds=2).run(tmp_path)

    first, second = [candidate.response for candidate in recorded(tmp_path, Candidate)]
    assert first == TASK
    assert second.startswith(f"{TASK}\n\nA PRIOR attempt was REJECTED.")
    assert "not a prime" in second


async def test_the_verifier_is_shown_the_task_and_the_candidate(tmp_path):
    best = BestOfNVerified(
        TASK, drafter=Says("7"), verify=verify_by_model(Echoes(), PROMPTS), prompts=PROMPTS
    )

    await best.run(tmp_path)

    asked = recorded(tmp_path, Verdict)[0].summary
    assert f"TASK:\n{TASK}\n\nANSWER:\n7" in asked


async def test_a_drafter_that_fails_gives_a_candidate_that_says_so(tmp_path):
    result = await _best(Raises(), _reject, n=2, max_rounds=1).run(tmp_path)

    drafted = [candidate.response for candidate in recorded(tmp_path, Candidate)]
    assert drafted == ["(draft failed: RuntimeError)"] * 2
    assert recorded(tmp_path, ModelUsage) == []
    assert result.status == "finalised"


def test_fewer_than_one_candidate_is_refused():
    with pytest.raises(ValueError, match="n must be >= 1, got 0"):
        _best(Says("7"), _accept, n=0)
```

### Content assertions

- `sh -c 'test "$(grep -cE "^(async )?def test_" tests/examples/best_of_n_verified/test_verification.py)" -eq 6'`
- `sh -c 'test "$(grep -cE "^(async )?def test_" tests/examples/best_of_n_verified/test_best_of_n_verified.py)" -eq 7'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/examples/best_of_n_verified` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/examples/best_of_n_verified` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/examples/best_of_n_verified` returns 0

## observation contract

### Input fixtures

- Stand-ins that answer one text, give back their prompt or raise, and checks that accept or reject everything.

### Expected runtime signals

- One `Solved` where a candidate passes; `Exhausted` after two rounds of two where none does.
- A failed model leaves a `Candidate` or a `Verdict` that names the error, and no `ModelUsage`.

## rules

- 12: `Raises`, `Says`, `USAGE` and `drain` exist.
- 21: the bodies are public functions of the example and are tested as such; the runs are read from their records.

## done criteria

The thirteen tests, seventeen cases in all, pass.

## notes

The loop finalises at `Solved`, so the judge that emitted it need not have completed; the second test of the runs asks for the other three.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two files, one concept.
