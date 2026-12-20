# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Runs the tool-using agent on small tasks across Ollama models and prints how each one did.

Usage, with Ollama running and the models pulled:
    uv run python scripts/eval_agent_models.py
    uv run python scripts/eval_agent_models.py --models llama3.2:1b,qwen2.5-coder:7b
    uv run python scripts/eval_agent_models.py --models qwen3-coder:480b-cloud --tasks poem

--models  comma-separated Ollama models
          (default llama3.2:1b,qwen2.5-coder:7b,qwen3-coder:480b-cloud)
--tasks   comma-separated tasks out of poem, doc and software (default all three)
"""

from __future__ import annotations

import argparse
import asyncio
import re
import tempfile
from collections.abc import Callable
from enum import StrEnum
from pathlib import Path

from example_topologies.recorded_events import recorded
from example_topologies.tool_loop import FinalAnswer, ToolCall, ToolLoop
from example_topologies.tool_loop.model_step import model_step
from substrate_language_models.ollama.responder import OllamaResponder
from substrate_tools.background_tasks import TaskTable
from substrate_tools.suite import file_and_shell_suite

REFUSAL = re.compile(
    r"can'?t|cannot|unable to|none of the tools|don'?t have a tool|not able to", re.I
)


class Verdict(StrEnum):
    PASS = "PASS"  # noqa: S105 — a verdict word, not a credential
    WEAK = "WEAK"
    REFUSED = "REFUSED"
    FAIL = "FAIL"
    ERROR = "ERROR"


class Judgement:
    def __init__(self, verdict: Verdict, evidence: str) -> None:
        self._verdict = verdict
        self._evidence = evidence

    @property
    def verdict(self) -> Verdict:
        return self._verdict

    @property
    def evidence(self) -> str:
        return self._evidence

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Judgement):
            return False
        return (self.verdict, self.evidence) == (other.verdict, other.evidence)


class Task:
    def __init__(self, prompt: str, judge: Callable[[str, Path], Judgement]) -> None:
        self._prompt = prompt
        self._judge = judge

    @property
    def prompt(self) -> str:
        return self._prompt

    @property
    def judge(self) -> Callable[[str, Path], Judgement]:
        return self._judge


class Row:
    def __init__(self, verdict: Verdict, calls: int, evidence: str) -> None:
        self._verdict = verdict
        self._calls = calls
        self._evidence = evidence

    @property
    def verdict(self) -> Verdict:
        return self._verdict

    @property
    def calls(self) -> int:
        return self._calls

    @property
    def evidence(self) -> str:
        return self._evidence


def _judge_poem(answer: str, _folder: Path) -> Judgement:
    evidence = answer.replace("\n", " ").strip()[:80]
    if REFUSAL.search(answer):
        return Judgement(Verdict.REFUSED, evidence)
    return Judgement(Verdict.PASS if len(answer.split()) >= 8 else Verdict.WEAK, evidence)


def _judge_description(_answer: str, folder: Path) -> Judgement:
    text = _text_of(folder / "README.md")
    if len(text) > 20:
        return _passed(text)
    return Judgement(Verdict.FAIL, "(no README.md written)")


def _judge_code(_answer: str, folder: Path) -> Judgement:
    text = _text_of(folder / "add.py")
    if "def add" in text:
        return _passed(text)
    return Judgement(Verdict.FAIL, "(no add.py with def add)")


def _text_of(file: Path) -> str:
    return file.read_text(encoding="utf-8") if file.exists() else ""


def _passed(text: str) -> Judgement:
    return Judgement(Verdict.PASS, text[:60].replace("\n", " "))


TASKS = {
    "poem": Task(
        "Write a short 4-line poem about the ocean. Just write the poem itself.", _judge_poem
    ),
    "doc": Task(
        "Create a file at {wd}/README.md with a one-paragraph description of a to-do app.",
        _judge_description,
    ),
    "software": Task(
        "Create a file at {wd}/add.py with a Python function add(a, b) that returns a + b.",
        _judge_code,
    ),
}


async def _run_agent(model: str, prompt: str, folder: Path) -> Path:
    suite = file_and_shell_suite(
        folder,
        owner=str(folder.resolve()),
        tasks=TaskTable(folder / "tasks"),
        environment_exclusions=frozenset(),
    )
    loop = ToolLoop(
        model_step=model_step(OllamaResponder(model), suite, prompt),
        tools=suite,
        deterministic=False,
        max_steps=6,
    )
    return Path((await loop.run(folder / "run")).record_root)


async def _evaluate(model: str, task: Task) -> Row:
    folder = Path(tempfile.mkdtemp(prefix="eval-"))
    record = await _run_agent(model, task.prompt.format(wd=folder), folder)
    answers = recorded(record, FinalAnswer)
    judgement = task.judge(answers[-1].text if answers else "", folder)
    return Row(judgement.verdict, len(recorded(record, ToolCall)), judgement.evidence)


async def main(models: list[str], task_names: list[str]) -> None:
    print(f"\n{'MODEL':<26}{'TASK':<10}{'RESULT':<9}{'CALLS':<7}EVIDENCE")
    print("-" * 100)
    for model in models:
        for name in task_names:
            try:
                row = await _evaluate(model, TASKS[name])
            except Exception as error:  # noqa: BLE001 — a failed model or server is a row
                row = Row(Verdict.ERROR, 0, f"{type(error).__name__}: {error}"[:60])
            print(f"{model:<26}{name:<10}{row.verdict:<9}{row.calls:<7}{row.evidence}")
    print()


def _arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Eval the tool-using agent's capability across Ollama model tiers."
    )
    parser.add_argument(
        "--models",
        type=_names,
        default="llama3.2:1b,qwen2.5-coder:7b,qwen3-coder:480b-cloud",
        help="comma-separated Ollama models (small -> big tiers)",
    )
    parser.add_argument(
        "--tasks",
        type=_names,
        default="poem,doc,software",
        help="comma-separated: " + ",".join(TASKS),
    )
    return parser.parse_args()


def _names(text: str) -> list[str]:
    return [name.strip() for name in text.split(",") if name.strip()]


if __name__ == "__main__":
    arguments = _arguments()
    chosen = [name for name in arguments.tasks if name in TASKS]
    asyncio.run(main(arguments.models, chosen))
