# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Scores a tool-loop run's trajectory: whether the model wrote, ran and fixed its code."""

from __future__ import annotations

import os
from collections import Counter
from collections.abc import Iterable, Iterator, Mapping, Sequence
from enum import StrEnum
from itertools import dropwhile, groupby
from typing import Any

from msgspec import Struct, convert, field

from example_topologies.tool_loop.events import FinalAnswer, ToolCall, ToolResult
from substrate_tools.tool import TOOL_NAME_BASH, TOOL_NAME_EDIT_FILE, TOOL_NAME_WRITE_FILE

_CODE_TOOLS = frozenset({TOOL_NAME_WRITE_FILE, TOOL_NAME_EDIT_FILE})


class AgencyTask(Struct, frozen=True):
    name: str
    prompt: str
    seed: dict[str, str] = field(default_factory=dict)


AGENCY_SUITE: list[AgencyTask] = [
    AgencyTask(
        "build_hangman",
        "Build a working command-line Hangman game in Python at {workdir}/hangman.py: a small "
        "built-in word list, ASCII-art gallows, win/lose detection, reads guesses from stdin. Then "
        "PROVE it works by running it via bash with guesses piped in. If it errors, read the file, "
        "fix it, and re-run until it completes cleanly.",
    ),
    AgencyTask(
        "fix_runtime_bug",
        "The Python file calc.py in this directory is BROKEN — it crashes when run. Run it with bash "
        "to see the error, read the file, fix it so it runs without error, and re-run to CONFIRM it "
        "works. Report the final output.",
        seed={
            "calc.py": (
                "def main():\n    x = 6\n    y = 7\n    print('Result:', compute(x, y))\n\n"
                "if __name__ == '__main__':\n    main()\n"
            )
        },
    ),
    AgencyTask(
        "build_and_test",
        "Write a function add(a, b) that returns a+b in math_ops.py, and a test file test_math_ops.py "
        "that asserts add(2, 3) == 5. Then RUN the test with bash (python -m pytest or a direct run) to "
        "confirm it passes, and report the result.",
    ),
]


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
