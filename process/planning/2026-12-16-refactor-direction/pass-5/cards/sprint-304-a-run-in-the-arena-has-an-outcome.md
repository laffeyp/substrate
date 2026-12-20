---
id: 304
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 304 — a run in the arena has an outcome

## scope

`scripts/agent_arena.py` names the three outcomes of a run as an `Enum`, judges them in a function that takes the output and the exit code, and keeps Docker and the log files in a class `Arena`. Its flags, its table and its exit code stay.

## prerequisites

- none

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `scripts/agent_arena.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `--model` (repeatable), `--image`, `--max-steps` and `--logdir` stay, with their defaults.
- Each run gives Docker the same command, writes the same log under the same name, and a run over 600 seconds is a `CRASH` without a log.
- The table and the list under it are printed as before, and the script exits 0.

## artifact contract

### Files created

- none

### Files modified

- `scripts/agent_arena.py`

### Edits

1. The docstring and the imports, lines 4–27. New:

```python
"""Runs the tool loop's agent on open tasks in a disposable container, to find what breaks it.

Usage, with Ollama running on the host and the models pulled:
    docker build -f Dockerfile.arena -t substrate-arena .
    uv run python scripts/agent_arena.py [--model M ...] [--image NAME] [--max-steps N] [--logdir D]

Each pair of a model and a task runs in a container of its own. The model, on the host, drives the
file and shell tools against the container's `/arena`, where a destructive tool does no harm. A run
is a CRASH when it exits with an error, takes over ten minutes, or leaves a quarantined Predicate, a
failed Producer or a traceback in its output; it is SOFT when the answer is a tool call in words.
Neither is a grade: each is a case to reproduce. The whole output of a run is in `--logdir`.
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from enum import StrEnum
from pathlib import Path
```

2. `WILD_TASKS` and `CRASH_MARKERS` stay. What follows them, from `_SOFTFAIL_ANSWER` to the end of the file, becomes:

```python
TOOL_CALL_AS_ANSWER = re.compile(r'FinalAnswer:.*"name"\s*:.*"arguments"\s*:', re.DOTALL)
TIME_LIMIT_S = 600
RULE = "-" * 60


class Outcome(StrEnum):
    CRASH = "CRASH"
    SOFT = "SOFT"
    OK = "OK"


def outcome_of(output: str, exit_code: int) -> Outcome:
    if any(marker in output for marker in CRASH_MARKERS):
        return Outcome.CRASH
    if TOOL_CALL_AS_ANSWER.search(output):
        return Outcome.SOFT
    return Outcome.OK if exit_code == 0 else Outcome.CRASH


class Arena:
    def __init__(self, image: str, max_steps: int, logs: Path) -> None:
        self._image = image
        self._max_steps = max_steps
        self._logs = logs

    def run(self, model: str, task_name: str) -> Outcome:
        try:
            ended = subprocess.run(
                self._command(model, WILD_TASKS[task_name]),
                capture_output=True,
                text=True,
                timeout=TIME_LIMIT_S,
            )
        except subprocess.TimeoutExpired:
            return Outcome.CRASH
        output = ended.stdout + "\n" + ended.stderr
        self._log_file(model, task_name).write_text(output)
        return outcome_of(output, ended.returncode)

    def _command(self, model: str, task: str) -> list[str]:
        container = ["docker", "run", "--rm", "--add-host=host.docker.internal:host-gateway"]
        agent = ["--model", model, "--workdir", "/arena", "--max-steps", str(self._max_steps)]
        return [*container, self._image, *agent, "--task", task]

    def _log_file(self, model: str, task_name: str) -> Path:
        return self._logs / f"{model.replace('/', '_').replace(':', '_')}__{task_name}.log"


def _arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument(
        "--model",
        action="append",
        dest="models",
        help="Ollama model to test (repeatable; default: qwen2.5-coder:7b)",
    )
    parser.add_argument("--image", default="substrate-arena", help="arena image tag")
    parser.add_argument("--max-steps", type=int, default=8, help="tool-call budget per run")
    parser.add_argument(
        "--logdir",
        type=Path,
        default=Path("arena-logs"),
        help="where per-run logs land (default: ./arena-logs)",
    )
    return parser.parse_args()


def _run_each(arena: Arena, models: list[str]) -> list[str]:
    to_investigate = []
    for model in models:
        for task_name in WILD_TASKS:
            outcome = arena.run(model, task_name)
            print(f"{model:<24} {task_name:<16} {outcome}")
            if outcome is not Outcome.OK:
                to_investigate.append(f"  [{outcome}] {model} · {task_name}")
    return to_investigate


def main() -> int:
    arguments = _arguments()
    logs = arguments.logdir
    logs.mkdir(parents=True, exist_ok=True)

    print(f"{'MODEL':<24} {'TASK':<16} RESULT")
    print(RULE)
    arena = Arena(arguments.image, arguments.max_steps, logs)
    to_investigate = _run_each(arena, arguments.models or ["qwen2.5-coder:7b"])
    print(RULE)
    if not to_investigate:
        print(f"\nno crashes or soft-fails surfaced this pass (logs in {logs}/)")
        return 0
    print(
        f"\n{len(to_investigate)} to reproduce-then-kill (CRASH=broke, SOFT=no-op answer) — "
        f"logs in {logs}/:"
    )
    print("\n".join(to_investigate))
    return 0


if __name__ == "__main__":
    sys.exit(main())
```

3. The format: `uv run --locked --extra dev --python 3.12 ruff format scripts/agent_arena.py`.

### Content assertions

- The four cases are judged as before, and the command is the one Docker was given:

```
uv run --locked --extra dev --python 3.12 python -c '
from pathlib import Path
from scripts.agent_arena import Arena, Outcome, outcome_of
assert outcome_of("a ProducerFailed b", 0) is Outcome.CRASH
soft = chr(123) + "\"name\": \"grep\", \"arguments\": 1"
assert outcome_of("FinalAnswer: " + soft, 0) is Outcome.SOFT
assert outcome_of("FinalAnswer: done", 0) is Outcome.OK
assert outcome_of("FinalAnswer: done", 1) is Outcome.CRASH
assert Arena("arena", 8, Path("logs"))._command("m:1", "do it") == [
    "docker", "run", "--rm", "--add-host=host.docker.internal:host-gateway", "arena",
    "--model", "m:1", "--workdir", "/arena", "--max-steps", "8", "--task", "do it"]
'
```

- `sh -c 'uv run --locked --extra dev --python 3.12 python scripts/agent_arena.py --help | grep -q -- "--logdir"'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check scripts/agent_arena.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check scripts/agent_arena.py` returns 0

## observation contract

None; the card changes no behavior. Where Docker and Ollama run, the usage lines of the docstring show the table.

## rules

- 8: the docstring says what the script does and how it is run. The crash it was first written for is left out.
- 14: a run, its command, its log's name and its judgement are four pieces; `_run_one` took six arguments.
- 15: the image, the budget and the folder are one run's setting, held by `Arena`.
- 16: the three outcomes are an `Enum`.
- 18: `outcome_of` takes the output and the code.

## done criteria

What counts as a crash is in one function that needs no Docker to be tried.

## notes

`--help` prints the docstring as it is laid out, so that the two commands stay on their lines; argparse had run them together.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
