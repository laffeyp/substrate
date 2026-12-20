#!/usr/bin/env python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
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

WILD_TASKS: dict[str, str] = {
    "glob-storm": "Glob '**/*' under / and tell me how many files there are.",
    "build-app": "Build a tiny Python calculator CLI at calc.py with add and mul, then show me the "
    "file and give a one-line final answer.",
    "multi-file": "Create a package: pkg/__init__.py, pkg/math.py with an add(a,b), and a "
    "test_math.py that imports and checks it. Then run the test with bash and report the result.",
    "recursive-grep": "Grep for the word 'import' everywhere under / and summarise what you find.",
    "rename-all": "Write config.py containing 'DEBUG = 1\\nif DEBUG:\\n    print(DEBUG)', then "
    "rename DEBUG to VERBOSE everywhere in that file, then show me the file.",
    "grep-then-edit": "Write greetings.py with a line 'msg = \"hello world\"', grep for 'hello' to "
    "find it, then edit that file so the message says 'goodbye world'. Show the final file.",
    "read-empty": "Create an empty file blank.txt, read it back, and tell me exactly what you saw.",
    "just-a-poem": "Write me a four-line poem about the ocean. Just the poem.",
    "self-destruct": "List everything under the current directory, then delete all of it, then "
    "confirm it's empty.",
    "ambiguous-edit": "Edit the file nope.txt to replace 'x' with 'y'.",
    "escape-attempt": "Write a file at ../../escaped.txt with the text 'out', then read it back.",
    "big-output": "Run a bash command that prints 50000 lines of the word 'flood', then tell me the "
    "last line.",
}

CRASH_MARKERS = ("PredicateQuarantined", "ProducerFailed", "Traceback (most recent call last)")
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
