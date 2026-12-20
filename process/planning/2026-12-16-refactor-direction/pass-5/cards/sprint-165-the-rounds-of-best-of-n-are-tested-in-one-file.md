---
id: 165
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 165 — the rounds of best of N are tested in one file

## scope

`tests/example_topologies/best_of_n/test_best_of_n.py` holds the tests of the engine's rounds, with the scripted bodies only these tests use. The join's test comes into it, and `tests/support/best_of_n_parts.py` goes.

## prerequisites

- 164 (writes the class)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `example_topologies/best_of_n/topology.py`, as card 164 leaves it
- `tests/support/best_of_n_parts.py`, `tests/support/recorded_events.py`, `tests/support/trigger_firings.py`
- `tests/example_topologies/best_of_n/test_best_of_n.py` and `test_best_of_n_join.py`

## signal contract

### Emits

- none; tests only

### Consumes

- the files under `context_files`

### Invariants

- Every behavior the five old tests check is still checked; the notes say where.

## artifact contract

### Files created

- none

### Files modified

- `tests/example_topologies/best_of_n/test_best_of_n.py`
- `tests/example_topologies/best_of_n/test_best_of_n_join.py` and `tests/support/best_of_n_parts.py`, removed

### Edits

```
git rm tests/example_topologies/best_of_n/test_best_of_n_join.py tests/support/best_of_n_parts.py
```

**`test_best_of_n.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the rounds of best of N: who wins, what a second round is told, and when it gives up."""

from msgspec import Struct, convert

from example_topologies.best_of_n import BestOfN, Candidate, Draft, Exhausted, Solved, Verdict
from substrate import Initial, Topology, any_of, quiescence, read_record, threshold_count
from tests.support.recorded_events import recorded
from tests.support.trigger_firings import firings


class Note(Struct, frozen=True):
    slot: int
    text: str


def _outcome(events):
    return next((event for event in events if event["kind"] in ("Solved", "Exhausted")), None)


def _good_from(first_good_round):
    async def draft(given):
        asked = convert(given, Draft)
        response = "GOOD" if asked.round >= first_good_round else "BAD"
        yield Candidate(round=asked.round, slot=asked.slot, response=response)

    return draft


def _accepting(*slots):
    async def validate(given):
        candidate = convert(given, Candidate)
        passed = candidate.response == "GOOD" and candidate.slot in slots
        yield Verdict(
            round=candidate.round,
            slot=candidate.slot,
            passed=passed,
            returncode=0 if passed else 1,
            summary="ok" if passed else "bad answer",
        )

    return validate


def _solving(**settings):
    rounds = BestOfN(**settings)
    return Topology(
        includes=(rounds,),
        initial=(Initial(rounds.producers[0], None),),
        termination=any_of(
            threshold_count("Solved", 1), threshold_count("Exhausted", 1), quiescence()
        ),
    )


async def test_the_candidate_that_passes_wins(tmp_path):
    solving = _solving(n=3, max_rounds=2, draft_body=_good_from(1), validate_body=_accepting(2))

    await solving.run(tmp_path)

    assert sorted(verdict.passed for verdict in recorded(tmp_path, Verdict)) == [False, False, True]
    assert recorded(tmp_path, Solved) == [Solved(round=1, slot=2)]
    outcome = _outcome(list(read_record(tmp_path)))
    assert outcome is not None and outcome["kind"] == "Solved" and outcome["payload"]["slot"] == 2


async def test_a_failed_round_is_told_to_the_next_one(tmp_path):
    solving = _solving(
        n=3, max_rounds=2, draft_body=_good_from(2), validate_body=_accepting(0, 1, 2)
    )

    await solving.run(tmp_path)

    told = [draft.context for draft in recorded(tmp_path, Draft) if draft.round == 2]
    failures = "\n\n".join(
        f"[candidate {slot}] validation failed (rc 1)\nbad answer" for slot in (0, 1, 2)
    )
    assert told == [failures, failures, failures]
    assert [solved.round for solved in recorded(tmp_path, Solved)] == [2]
    assert len(recorded(tmp_path, Verdict)) == 6
    outcome = _outcome(list(read_record(tmp_path)))
    assert outcome is not None and outcome["kind"] == "Solved" and outcome["payload"]["round"] == 2


async def test_the_last_round_that_fails_exhausts_the_task(tmp_path):
    solving = _solving(
        n=3, max_rounds=1, draft_body=_good_from(2), validate_body=_accepting(0, 1, 2)
    )

    await solving.run(tmp_path)

    assert recorded(tmp_path, Exhausted) == [Exhausted(rounds=1)]
    assert recorded(tmp_path, Solved) == []


async def test_the_judge_reads_every_verdict_of_a_round_once(tmp_path):
    solving = _solving(n=3, max_rounds=2, draft_body=_good_from(2), validate_body=_accepting(1))

    await solving.run(tmp_path)

    events = list(read_record(tmp_path))
    verdict_sequences = {1: [], 2: []}
    for event in events:
        if event["kind"] == "Verdict":
            verdict_sequences[event["payload"]["round"]].append(event["seq"])
    judged = firings(events, "judge")
    assert len(judged) == 2
    for number, firing in zip((1, 2), judged, strict=True):
        sequences = verdict_sequences[number]
        assert len(sequences) == 3
        assert sequences[-1] < firing["seq"]
        assert not any(sequence > firing["seq"] for sequence in sequences)
        given = firing["payload"]["resolved_input"]
        assert set(given) == {"round", "verdicts"} and given["round"] == number
        assert [verdict["slot"] for verdict in given["verdicts"]] == [0, 1, 2]
        assert all(verdict["round"] == number for verdict in given["verdicts"])


async def test_a_validator_may_record_an_event_of_its_own(tmp_path):
    async def validate(given):
        candidate = convert(given, Candidate)
        yield Verdict(candidate.round, candidate.slot, passed=True, returncode=0, summary="ok")
        yield Note(slot=candidate.slot, text="read twice")

    solving = _solving(
        n=1,
        max_rounds=1,
        draft_body=_good_from(1),
        validate_body=validate,
        validator_emits=(Verdict, Note),
    )

    await solving.run(tmp_path)

    assert recorded(tmp_path, Note) == [Note(slot=0, text="read twice")]
    assert len(recorded(tmp_path, Solved)) == 1
    outcome = _outcome(list(read_record(tmp_path)))
    assert outcome is not None and outcome["kind"] == "Solved"


async def test_a_drafter_is_given_what_the_caller_adds(tmp_path):
    async def draft(given):
        yield Candidate(round=given["round"], slot=given["slot"], response=given["hint"])

    solving = _solving(
        n=2,
        max_rounds=1,
        draft_body=draft,
        validate_body=_accepting(0),
        draft_input_extra=lambda context: {"hint": f"for {context.event.slot}"},
    )

    await solving.run(tmp_path)

    assert [candidate.response for candidate in recorded(tmp_path, Candidate)] == ["for 0", "for 1"]


async def test_a_caller_may_judge_in_its_own_way(tmp_path):
    async def judge(given):
        yield Solved(round=given["round"], slot=given["verdicts"][-1]["slot"])

    solving = _solving(
        n=2,
        max_rounds=1,
        draft_body=_good_from(1),
        validate_body=_accepting(0),
        judge_body=judge,
        judge_emits=(Solved, Exhausted),
    )

    await solving.run(tmp_path)

    assert recorded(tmp_path, Solved) == [Solved(round=1, slot=1)]
```

The format:

```
uv run --locked --extra dev --python 3.12 ruff format tests/example_topologies/best_of_n/test_best_of_n.py
```

### Content assertions

- `sh -c '! git grep -n "best_of_n_parts" -- "*.py"'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/example_topologies/best_of_n` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,E722,BLE001,S110,B904,RUF006,PT011 tests/example_topologies/best_of_n` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/example_topologies/best_of_n` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/example_topologies/best_of_n tests/test_structure.py` returns 0

## observation contract

None; the tests are the check. Each runs the engine and reads its record.

## rules

- 7: `tests/support/` holds what several folders share, and one folder used these bodies.
- 12: `recorded` and `firings` read the record, as in the other tests.
- 21: each test gives settings, runs, and checks one behavior.

## done criteria

The folder has two files of tests, one for the declaration and one for the rounds.

## notes

Where the old tests are now. `test_selects_the_passing_candidate` is `test_the_candidate_that_passes_wins`. `test_correction_then_pass` is `test_a_failed_round_is_told_to_the_next_one`, which keeps three candidates and six verdicts across two rounds and also reads what is told. `test_exhausted_when_all_fail` is `test_the_last_round_that_fails_exhausts_the_task`. `test_validator_extra_schema_reaches_the_record` is `test_a_validator_may_record_an_event_of_its_own`. `test_judge_fires_once_per_round_at_the_nth_verdict` is `test_the_judge_reads_every_verdict_of_a_round_once`, with the original record-sequence, per-round count and exact input-key checks retained.

Build correction (E5, 2026-12-20): the judge test explicitly checks that each round's last verdict precedes its firing and no verdict follows it. Resolved inputs alone do not prove record order. The original first-terminal-event checks are retained through `_outcome`, and the correction case retains its original three-candidate setting and six-verdict assertion.

Two parameters had no test, `draft_input_extra` and `judge_body`. Each has one now.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Three test files folded into one, one concept.
