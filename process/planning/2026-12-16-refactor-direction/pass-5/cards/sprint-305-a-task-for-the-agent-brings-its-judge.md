---
id: 305
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 305 — a task for the agent brings its judge

## scope

In `scripts/eval_agent_models.py` a task is a prompt with its judge, a judgement is a verdict of an `Enum` with its evidence, and the loop's events are read back by their types. The flags, the three tasks, the rules of the judges and the table stay.

## prerequisites

- 014, 061 (change its imports)
- 178 (makes `ToolLoop`, and renames the function in this file)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `scripts/eval_agent_models.py`, as card 178 leaves it
- `example_topologies/recorded_events.py`
- `example_topologies/tool_loop/events.py`, as card 178 leaves it

## signal contract

### Emits

- none; a script that measures models

### Consumes

- the files under `context_files`

### Invariants

- `--models` and `--tasks` stay, with their defaults; a task name that is not known is passed over.
- The verdicts are PASS, WEAK, REFUSED, FAIL and ERROR, given on the same grounds, and the columns of the table keep their widths.
- A model or a server that fails is a row of the table.

## artifact contract

### Files created

- none

### Files modified

- `scripts/eval_agent_models.py`

### Edits

The docstring, lines 1–13, stays. What follows it becomes:

```python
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

REFUSAL = re.compile(r"can'?t|cannot|unable to|none of the tools|don'?t have a tool|not able to", re.I)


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
```

Last, the format: `uv run --locked --extra dev --python 3.12 ruff format scripts/eval_agent_models.py`.

### Content assertions

- The judges give what they gave:

```
uv run --locked --extra dev --python 3.12 python -c '
import tempfile
from pathlib import Path
from scripts.eval_agent_models import TASKS, Judgement, Verdict
folder = Path(tempfile.mkdtemp())
def verdict(name, answer=""): return TASKS[name].judge(answer, folder)
assert verdict("poem", "I cannot do that") == Judgement(Verdict.REFUSED, "I cannot do that")
assert verdict("poem", "Blue sea").verdict is Verdict.WEAK
assert verdict("poem", "one two three four five six seven eight").verdict is Verdict.PASS
assert verdict("doc") == Judgement(Verdict.FAIL, "(no README.md written)")
(folder / "add.py").write_text("def add(a, b):\n    return a + b\n")
assert verdict("software") == Judgement(Verdict.PASS, "def add(a, b):     return a + b ")
'
```

- `sh -c 'uv run --locked --extra dev --python 3.12 python scripts/eval_agent_models.py --tasks none | grep -q "^MODEL"'`
- `sh -c '! grep -n "type: ignore\|runtime.execution" scripts/eval_agent_models.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check scripts/eval_agent_models.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check scripts/eval_agent_models.py` returns 0

## observation contract

None; the card changes no behavior. Where Ollama runs, `--models llama3.2:1b --tasks poem` gives one row.

## rules

- 12: `recorded` of the example topologies reads the events, and the Topology runs itself.
- 13: the judges are interchangeable, so each task holds its own function (Strategy). Its type was `object`, and the call carried a `type: ignore`.
- 16: the verdicts are an `Enum`, and a task, a judgement and a row are types.
- 19: the one wide `except` is the edge of a row, and keeps its reason.

## done criteria

A new task is one entry of `TASKS` and its judge.

## notes

E5 correction, 2026-12-20: the first stop found three new NamedTuples without visible constructors. They are ordinary classes with explicit constructors and read-only properties. The judgement's value comparison is explicit too, preserving the content assertions. The card's consumers read fields and invoke the task's judge; none uses tuple indexing or unpacking, or a value comparison of Task or Row. Printed results and judge rules are unchanged.

`recorded` also reads an answer too large for the record's own line, which the old reading raised a `KeyError` for.

argparse turns a default that is a string into the type of the argument, so both defaults pass through `_names`.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
