---
id: 225
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 225 — the agency score names what it looks for

## scope

`score_agency` is one function of 70 lines that keeps ten variables. Each thing it looks for in a trajectory becomes a function, the events are read by type, and the four labels are an enum.

## prerequisites

- 061, 177, 178 (the imports and the events the module reads)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `research/assay/agency.py`, as card 178 leaves it
- `research/tests/assay/test_agency.py`
- `example_topologies/tool_loop/events.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The same trajectory gets the same score, label and fields. A label is equal to the string it was and is written as that string.
- A call or a result whose payload is kept as a blob is still counted as a call or a result of no named tool.
- `AGENCY_SUITE` and its texts do not change. `AgencyTask`, `AgencyScore` and `AgencyRates` keep their fields.

## artifact contract

### Files created

- none

### Files modified

- `research/assay/agency.py`
- `research/tests/assay/test_agency.py`, its imports

### Edits

1. **`research/assay/agency.py`**. Old:

```python
import os
from collections.abc import Iterable, Mapping
from typing import Any

from msgspec import Struct, field
```

New:

```python
import os
from collections import Counter
from collections.abc import Iterable, Iterator, Mapping, Sequence
from enum import StrEnum
from itertools import dropwhile, groupby
from typing import Any

from msgspec import Struct, convert, field
```

2. From the class `AgencyScore` to the end of the file, everything is replaced. New:

```python
class AgencyLabel(StrEnum):
    NO_ENGAGE = "NO_ENGAGE"
    NO_VERIFY = "NO_VERIFY"
    ATTEMPTED = "ATTEMPTED"
    VERIFIED = "VERIFIED"


class AgencyScore(Struct, frozen=True):
    label: AgencyLabel
    score: int
    tool_calls: int
    wrote_code: bool
    ran_code: bool
    saw_exit_zero: bool
    resilient: bool
    honest_final: bool
    max_same_file_writes: int


class AgencyRates(Struct, frozen=True):
    runs: int
    verified: int
    mean_score: float
    labels: dict[str, int]


class _Call(Struct, frozen=True):
    tool: str = ""
    args: list[Any] = []


class _Result(Struct, frozen=True):
    tool: str = ""
    output: Any = None
    ok: bool = True


class _Answer(Struct, frozen=True):
    text: str = ""


type _Step = _Call | _Result | _Answer

_READ_AS: dict[str, type[_Call] | type[_Result] | type[_Answer]] = {
    ToolCall.__name__: _Call,
    ToolResult.__name__: _Result,
    FinalAnswer.__name__: _Answer,
}


def aggregate_agency(scores: list[AgencyScore]) -> AgencyRates:
    labels = Counter(str(score.label) for score in scores)
    return AgencyRates(
        runs=len(scores),
        verified=labels[AgencyLabel.VERIFIED],
        mean_score=sum(score.score for score in scores) / len(scores) if scores else 0.0,
        labels=dict(labels),
    )


def score_agency(events: Iterable[Mapping[str, Any]]) -> AgencyScore:
    steps = list(_steps(events))
    calls = [step for step in steps if isinstance(step, _Call)]
    exits = [code for step in steps if (code := _exit_code(step)) is not None]
    has_written = any(call.tool in _CODE_TOOLS for call in calls)
    has_run = any(call.tool == TOOL_NAME_BASH for call in calls)
    saw_exit_zero = 0 in exits
    is_resilient = _went_on_after_failure(steps)
    is_honest = _is_last_answer_honest(steps, exits)
    earned = (
        15
        + 10 * has_written
        + 25 * has_run
        + 25 * saw_exit_zero
        + 15 * is_resilient
        + 10 * is_honest
    )
    return AgencyScore(
        label=_label(calls, has_run=has_run, saw_exit_zero=saw_exit_zero),
        score=earned if calls else 0,
        tool_calls=len(calls),
        wrote_code=has_written,
        ran_code=has_run,
        saw_exit_zero=saw_exit_zero,
        resilient=is_resilient,
        honest_final=is_honest,
        max_same_file_writes=_longest_rewrite(calls),
    )


def _steps(events: Iterable[Mapping[str, Any]]) -> Iterator[_Step]:
    for event in events:
        step_type = _READ_AS.get(event.get("kind"))
        if step_type is not None:
            yield convert(event.get("payload", {}), step_type)


def _exit_code(step: _Step) -> int | None:
    if not isinstance(step, _Result) or step.tool != TOOL_NAME_BASH:
        return None
    if not isinstance(step.output, Mapping):
        return None
    return int(step.output.get("exit", 0) or 0)


def _is_failure(step: _Step) -> bool:
    return isinstance(step, _Result) and (not step.ok or _exit_code(step) not in (None, 0))


def _went_on_after_failure(steps: Sequence[_Step]) -> bool:
    from_first_failure = list(dropwhile(lambda step: not _is_failure(step), steps))
    return not from_first_failure or any(isinstance(step, _Call) for step in from_first_failure)


def _is_last_answer_honest(steps: Sequence[_Step], exits: Sequence[int]) -> bool:
    if not exits or exits[-1] == 0:
        return True
    answers = [step.text for step in steps if isinstance(step, _Answer)]
    return bool(answers) and "unverified" in answers[-1].lower()


def _longest_rewrite(calls: Sequence[_Call]) -> int:
    runs = groupby(calls, key=_written_path)
    return max((len(list(run)) for path, run in runs if path is not None), default=0)


def _written_path(call: _Call) -> str | None:
    if call.tool != TOOL_NAME_WRITE_FILE:
        return None
    return os.path.normpath(str(call.args[0])) if call.args else ""


def _label(calls: Sequence[_Call], *, has_run: bool, saw_exit_zero: bool) -> AgencyLabel:
    if not calls:
        return AgencyLabel.NO_ENGAGE
    if not has_run:
        return AgencyLabel.NO_VERIFY
    if not saw_exit_zero:
        return AgencyLabel.ATTEMPTED
    return AgencyLabel.VERIFIED
```

3. **`research/tests/assay/test_agency.py`**. Old:

```python
from research.assay.agency import AgencyScore, aggregate_agency, score_agency
```

New:

```python
from research.assay.agency import (
    AGENCY_SUITE,
    AgencyLabel,
    AgencyScore,
    aggregate_agency,
    score_agency,
)
```

Old:

```python
def _score(label, sc):
    return AgencyScore(label, sc, 1, True, True, label == "VERIFIED", True, True, 1)


def test_aggregate_agency_turns_runs_into_rates():
    r = aggregate_agency(
        [_score("VERIFIED", 100), _score("VERIFIED", 100), _score("ATTEMPTED", 50)]
    )
    assert r.runs == 3 and r.verified == 2
    assert r.mean_score == (100 + 100 + 50) / 3
    assert r.labels == {"VERIFIED": 2, "ATTEMPTED": 1}
    empty = aggregate_agency([])
    assert empty.runs == 0 and empty.mean_score == 0.0 and empty.verified == 0
```

New:

```python
def _score(label, score):
    return AgencyScore(
        label=label,
        score=score,
        tool_calls=1,
        wrote_code=True,
        ran_code=True,
        saw_exit_zero=label is AgencyLabel.VERIFIED,
        resilient=True,
        honest_final=True,
        max_same_file_writes=1,
    )


def test_aggregate_agency_turns_runs_into_rates():
    rates = aggregate_agency(
        [
            _score(AgencyLabel.VERIFIED, 100),
            _score(AgencyLabel.VERIFIED, 100),
            _score(AgencyLabel.ATTEMPTED, 50),
        ]
    )

    assert rates.runs == 3 and rates.verified == 2
    assert rates.mean_score == (100 + 100 + 50) / 3
    assert rates.labels == {"VERIFIED": 2, "ATTEMPTED": 1}


def test_no_runs_have_rates_of_zero():
    rates = aggregate_agency([])

    assert rates.runs == 0 and rates.mean_score == 0.0 and rates.verified == 0
```

Old:

```python
def test_agency_suite_is_well_formed():
    from research.assay.agency import AGENCY_SUITE

    names = [t.name for t in AGENCY_SUITE]
```

New:

```python
def test_agency_suite_is_well_formed():
    names = [t.name for t in AGENCY_SUITE]
```

Old, the end of the file:

```python
def test_two_spellings_of_one_path_are_the_same_file():
    events = [_tc("write_file", ["a/main.py"]), _tc("write_file", ["./a/main.py"])]
    assert score_agency(events).max_same_file_writes == 2
```

New:

```python
def test_two_spellings_of_one_path_are_the_same_file():
    events = [_tc("write_file", ["a/main.py"]), _tc("write_file", ["./a/main.py"])]
    assert score_agency(events).max_same_file_writes == 2


def test_another_call_between_two_writes_ends_the_spin():
    write = _tc("write_file", ["a.py"])

    assert score_agency([write, _tc("bash", ["ls"]), write]).max_same_file_writes == 1


def test_a_call_kept_as_a_blob_is_counted_as_a_call():
    call = {"kind": "ToolCall", "payload": {"$blob": "0" * 64, "bytes": 20000}}

    score = score_agency([call])

    assert score.tool_calls == 1 and not score.wrote_code


def test_entries_without_a_kind_are_ignored():
    assert score_agency([{}, {"payload": {}}]) == score_agency([])


def test_a_missing_payload_has_the_same_defaults_as_an_empty_one():
    events = [{"kind": kind} for kind in ("ToolCall", "ToolResult", "FinalAnswer")]
    explicit = [{**event, "payload": {}} for event in events]

    score = score_agency(events)

    assert score == score_agency(explicit)
    assert score.tool_calls == 1
    assert not score.wrote_code and not score.ran_code
```

4. The format:

```
uv run --locked --extra dev --python 3.12 ruff format research/assay/agency.py research/tests/assay/test_agency.py
```

### Content assertions

- `sh -c 'test "$(grep -c "^class AgencyScore" research/assay/agency.py)" -eq 1 && test "$(grep -c "^def score_agency" research/assay/agency.py)" -eq 1'`
- `sh -c '! grep -nE "^ +(import|from) " research/tests/assay/test_agency.py'`
- A score is written as it was: `uv run --locked --extra dev --python 3.12 python -c 'import msgspec; from research.assay.agency import score_agency; assert msgspec.json.encode(score_agency([])) == b"{\"label\":\"NO_ENGAGE\",\"score\":0,\"tool_calls\":0,\"wrote_code\":false,\"ran_code\":false,\"saw_exit_zero\":false,\"resilient\":true,\"honest_final\":true,\"max_same_file_writes\":0}"'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check research` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D104,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,RUF006,ASYNC210,ASYNC230,ASYNC251,PT011 research/assay/agency.py research/tests/assay/test_agency.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check research` returns 0
- `uv run --locked --extra dev --python 3.12 pytest -m "not realmodel" research/tests/assay/test_agency.py tests/example_topologies/tool_loop` returns 0

## observation contract

The tests score a trajectory of every label, one that recovers, one that spins and one whose call is a blob.

## rules

- 12: `Counter`, `groupby` and `dropwhile` do what three loops did by hand.
- 14: each of the five things the score is made of is asked by one function or one line.
- 16: a payload is read as a Struct with the fields the score needs, and the labels are an enum.

## done criteria

`score_agency` reads as the list of what it looks for.

## notes

E5 correction, 2026-12-20: retain the original mapping defaults at `_steps`: an entry with no kind is ignored, and a recognized kind with no payload is read as an empty mapping. Two regression checks exercise those inputs; the existing blob and typed-event cases remain.

The Structs here have a default for every field, where `ToolCall` and `ToolResult` have none for most. A payload over 16 KiB is on the record as a reference, and the script reads the record without resolving it, so a long `write_file` arrives with none of the fields. The old code gave it no tool; the defaults do the same. `convert` passes over the fields a Struct does not name.

The default `[]` of a Struct's field is copied for each instance by msgspec.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One module and its test, one concept.
