---
id: 240
status: pending
phase: 5
pass_kind: functional
---

# Sprint 240 — two backends are scored by one loop

## scope

`assay_container_run.py` and `assay_host_run.py` are the same script but for the function that solves. Each keeps its command and calls `across_repos`, `solve_and_grade_each` and `print_score`.

## prerequisites

- 014 (changes the imports), 239 (the helpers)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `research/scripts/assay_container_run.py`, `research/scripts/assay_host_run.py`
- `research/scripts/utils.py`, as card 239 makes it

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Each script takes its arguments by place, in the same order and with the same defaults, prints the same lines, and leaves its reports in the same folder.

## artifact contract

### Files created

- none

### Files modified

- `research/scripts/assay_container_run.py`
- `research/scripts/assay_host_run.py`

### Edits

1. **`research/scripts/assay_container_run.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Solves SWE-bench Lite instances with the container agent and prints how many resolve.

Usage:
    uv run python research/scripts/assay_container_run.py [n] [model] [max_steps]

The defaults are 5 instances, qwen3-coder:480b-cloud and 8 steps.
Needs the `swebench` extra, Docker and an Ollama server.

Environment:
    OLLAMA_BASE_URL  the Ollama server (default http://localhost:11434)
"""

from __future__ import annotations

import argparse
from pathlib import Path

from datasets import load_dataset

from research.scripts.utils import (
    LITE,
    Instance,
    across_repos,
    print_score,
    solve_and_grade_each,
)
from research.swebench.container_agent import solve_in_container
from substrate_language_models.ollama.responder import OllamaResponder


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("n", nargs="?", type=int, default=5)
    parser.add_argument("model", nargs="?", default="qwen3-coder:480b-cloud")
    parser.add_argument("max_steps", nargs="?", type=int, default=8)
    arguments = parser.parse_args()

    chosen = across_repos(load_dataset(LITE, split="test"), arguments.n)
    settings = f"model={arguments.model} max_steps={arguments.max_steps}"
    repos = sorted({instance["repo"] for instance in chosen})
    print(f"{len(chosen)} instances across {repos} | {settings}", flush=True)
    responder = OllamaResponder(arguments.model, max_tokens=2048)

    def solve(instance: Instance) -> str:
        return solve_in_container(instance, responder, max_steps=arguments.max_steps)

    score = solve_and_grade_each(chosen, solve, Path("process/runs/assays/container"))
    print_score("CONTAINER-BACKEND SCORE", settings, len(chosen), score)


if __name__ == "__main__":
    main()
```

2. **`research/scripts/assay_host_run.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Solves SWE-bench Lite instances with the host backend and prints how many resolve.

Usage:
    uv run python research/scripts/assay_host_run.py [n_instances] [model]

The defaults are 5 instances and qwen3-coder:480b-cloud.
Needs the `swebench` extra, git, Docker and an Ollama server.

Environment:
    OLLAMA_BASE_URL  the Ollama server (default http://localhost:11434)
"""

from __future__ import annotations

import argparse
from pathlib import Path

from datasets import load_dataset

from research.scripts.utils import (
    LITE,
    Instance,
    across_repos,
    print_score,
    solve_and_grade_each,
)
from research.swebench.host import solve_on_host
from substrate_language_models.ollama.responder import OllamaResponder


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("n_instances", nargs="?", type=int, default=5)
    parser.add_argument("model", nargs="?", default="qwen3-coder:480b-cloud")
    arguments = parser.parse_args()

    chosen = across_repos(load_dataset(LITE, split="test"), arguments.n_instances)
    settings = f"model={arguments.model}"
    repos = sorted({instance["repo"] for instance in chosen})
    print(f"{len(chosen)} instances across {repos} | {settings}", flush=True)
    responder = OllamaResponder(arguments.model, max_tokens=2048)

    def solve(instance: Instance) -> str:
        return solve_on_host(instance, responder)

    score = solve_and_grade_each(chosen, solve, Path("process/runs/assays/host"))
    print_score("HOST-BACKEND SCORE", settings, len(chosen), score)


if __name__ == "__main__":
    main()
```

3. The format:

```
uv run --locked --extra dev --python 3.12 ruff format research/scripts/assay_container_run.py research/scripts/assay_host_run.py
```

### Content assertions

- Both load and say their usage, with a stand-in for `datasets`, which only the extra `swebench` installs:

```
uv run --locked --extra dev --python 3.12 python -c '
import runpy, sys, types
sys.modules["datasets"] = types.SimpleNamespace(load_dataset=None)
for name in ("assay_container_run", "assay_host_run"):
    sys.argv = [name, "--help"]
    try:
        runpy.run_path(f"research/scripts/{name}.py", run_name="__main__")
    except SystemExit as ended:
        assert ended.code == 0
'
```

- With no instance to solve each prints its first line and its score:

```
uv run --locked --extra dev --python 3.12 python -c '
import contextlib, io, runpy, sys, types
sys.modules["datasets"] = types.SimpleNamespace(load_dataset=lambda name, split: [])
for name, first, title in (
    ("assay_container_run", "0 instances across [] | model=m max_steps=8", "CONTAINER-BACKEND SCORE"),
    ("assay_host_run", "0 instances across [] | model=m", "HOST-BACKEND SCORE"),
):
    sys.argv, printed = [name, "2", "m"], io.StringIO()
    with contextlib.redirect_stdout(printed):
        runpy.run_path(f"research/scripts/{name}.py", run_name="__main__")
    assert printed.getvalue().startswith(first + "\n") and title in printed.getvalue()
'
```

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check research/scripts` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D104,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,RUF006,ASYNC210,ASYNC230,ASYNC251,PT011 research/scripts/assay_container_run.py research/scripts/assay_host_run.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check research/scripts` returns 0
- `uv run --locked --extra dev --python 3.12 pytest research/tests/scripts` returns 0

## observation contract

The content assertions run both scripts with an empty dataset. A run with a model and Docker belongs to a person.

## rules

- 9: the imports are at the top, and `E402` is broken by nothing.
- 12: `argparse` reads the arguments that three lines of `sys.argv` read in each script.
- 18: the arguments are read in `main`, where they were read when the module loaded.

## done criteria

The two scripts differ in their usage and in the function that solves.

## notes

`argparse` adds `--help`, and refuses an argument that is no number, or one too many, with the usage. Before, the first was a traceback and the second was passed over.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two files, one concept.
