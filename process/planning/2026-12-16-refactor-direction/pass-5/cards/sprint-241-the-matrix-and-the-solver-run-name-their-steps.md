---
id: 241
status: pending
phase: 5
pass_kind: functional
---

# Sprint 241 — the matrix run and the solver run name their steps

## scope

`assay_matrix_run.py` and `assay_swebench_run.py` take their instances from `across_repos` and read their arguments in `main`. The matrix prints its leaderboard in a function. The solver run tries one instance in a function.

## prerequisites

- 014 (changes an import), 1148, 228 (the run and the report), 239 (the helpers)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `research/scripts/assay_matrix_run.py`
- `research/scripts/assay_swebench_run.py`, as card 014 leaves it
- `research/scripts/utils.py`, as card 239 makes it
- `research/assay/run.py`, `research/assay/report.py`
- `research/swebench/arms.py`, `research/swebench/matrix.py`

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

- `research/scripts/assay_matrix_run.py`
- `research/scripts/assay_swebench_run.py`

### Edits

1. **`research/scripts/assay_matrix_run.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Runs the host and container arms over SWE-bench Lite instances and prints the leaderboard.

Usage:
    uv run python research/scripts/assay_matrix_run.py [n] [model] [trials]

The defaults are 5 instances, qwen3-coder:480b-cloud and 1 trial.
Needs the `swebench` extra, git, Docker and an Ollama server.

Environment:
    OLLAMA_BASE_URL  the Ollama server (default http://localhost:11434)
"""

from __future__ import annotations

import argparse
import asyncio
import tempfile
from pathlib import Path

from datasets import load_dataset

from research.assay.report import ArmReport, Report, build_report
from research.assay.run import run_suite
from research.assay.suite import BASELINE, FULL
from research.scripts.utils import LITE, across_repos
from research.swebench.matrix import container_arm, host_arm, swebench_matrix_suite


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("n", nargs="?", type=int, default=5)
    parser.add_argument("model", nargs="?", default="qwen3-coder:480b-cloud")
    parser.add_argument("trials", nargs="?", type=int, default=1)
    arguments = parser.parse_args()

    chosen = across_repos(load_dataset(LITE, split="test"), arguments.n)
    print(
        f"matrix: {len(chosen)} cases x 2 arms x {arguments.trials} trials | "
        f"model={arguments.model}",
        flush=True,
    )
    suite = swebench_matrix_suite(
        chosen,
        [
            host_arm("host", BASELINE, model=arguments.model),
            container_arm("container", FULL, model=arguments.model),
        ],
        report_root="process/runs/assays/matrix",
        dataset_name=LITE,
        control_arm="host",
    )
    records = Path(tempfile.mkdtemp(prefix="matrix-")) / "run"
    print("running the matrix (each cell = a real solve + official grade; slow)...", flush=True)
    results = asyncio.run(run_suite(suite, records, trials=arguments.trials))
    _print_leaderboard(build_report(suite, results))


def _print_leaderboard(report: Report) -> None:
    print("\n==================== SWE-BENCH MATRIX LEADERBOARD ====================", flush=True)
    print(
        f"suite={report.suite} v{report.version} | control={report.control_arm} | "
        f"control_check={report.control_check.state}",
        flush=True,
    )
    print(
        f"{'arm':<12} {'role':<9} {'pass':<7} {'rate':<6} {'Δ-vs-ctrl':<10} {'verdict':<13} "
        f"{'wall_ms':<9}",
        flush=True,
    )
    for arm in report.arms:
        print(_leaderboard_line(arm, is_control=arm.arm == report.control_arm), flush=True)
    print(f"\nnull rule: {report.null_rule}", flush=True)


def _leaderboard_line(arm: ArmReport, *, is_control: bool) -> str:
    delta = "-" if arm.delta_pass_k is None else f"{arm.delta_pass_k:+.2f}"
    verdict = arm.equivalence or ("control" if is_control else "-")
    return (
        f"{arm.arm:<12} {arm.role:<9} {arm.passes}/{arm.n_cases:<5} {arm.pass_rate:<6.2f} "
        f"{delta:<10} {verdict:<13} {arm.elapsed_ms:<9}"
    )


if __name__ == "__main__":
    main()
```

2. **`research/scripts/assay_swebench_run.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Runs the solver arm on SWE-bench Lite instances across repos and prints which resolve.

Usage:
    uv run python research/scripts/assay_swebench_run.py [n_instances] [model]

The defaults are 8 instances and qwen3-coder:480b-cloud.
Needs the `swebench` extra, git, Docker and an Ollama server.

Environment:
    OLLAMA_BASE_URL  the Ollama server (default http://localhost:11434)
"""

from __future__ import annotations

import argparse
import asyncio
import tempfile
from pathlib import Path
from typing import NamedTuple, cast

from datasets import load_dataset

from research.assay.oracle import Oracle
from research.assay.run import run_arm_on_case
from research.assay.suite import FULL, Arm, Case, Topology
from research.scripts.utils import LITE, Instance, across_repos
from research.swebench.arms import solver_topology_from_payload
from research.swebench.oracles import swebench_record_oracle
from research.swebench.suite import PreparedPayload, prepare_swebench_case
from substrate_language_models.ollama.responder import OllamaResponder

N_DRAFTS = 2


class Attempts(NamedTuple):
    attempted: list[str]
    resolved: list[str]
    skipped: list[tuple[str, str]]


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("n_instances", nargs="?", type=int, default=8)
    parser.add_argument("model", nargs="?", default="qwen3-coder:480b-cloud")
    arguments = parser.parse_args()

    chosen = across_repos(load_dataset(LITE, split="test"), arguments.n_instances)
    print(
        f"chosen {len(chosen)} instances across repos: "
        f"{sorted({instance['repo'] for instance in chosen})}",
        flush=True,
    )
    arm = _solver_arm(arguments.model)
    oracle = swebench_record_oracle(
        report_root=Path("process/runs/assays/run"), dataset_name=LITE
    )
    records = Path(tempfile.mkdtemp(prefix="assay-run-"))
    attempts = Attempts(attempted=[], resolved=[], skipped=[])
    for instance in chosen:
        _attempt(instance, arm, oracle, records, attempts)
    _print_attempts(arguments.model, len(chosen), attempts)


def _solver_arm(model: str) -> Arm:
    def build(case: Case) -> Topology:
        responders = [OllamaResponder(model, max_tokens=2048) for _ in range(N_DRAFTS)]
        payload = cast(PreparedPayload, case.payload)
        return solver_topology_from_payload(payload, responders, n=N_DRAFTS, max_rounds=2)

    return Arm(name="solver", role=FULL, build=build)


def _attempt(
    instance: Instance, arm: Arm, oracle: Oracle, records: Path, attempts: Attempts
) -> None:
    instance_id = instance["instance_id"]
    print(f"\n--- {instance_id} ({instance['repo']}) ---", flush=True)
    try:
        case = prepare_swebench_case(instance)
    except Exception as error:  # noqa: BLE001 — one instance's boundary: a repository that cannot be set up is data
        name, message = type(error).__name__, str(error)
        print(f"  SKIPPED (setup failed): {name}: {message[:160]}", flush=True)
        attempts.skipped.append((instance_id, f"{name}: {message[:120]}"))
        return
    try:
        run = asyncio.run(run_arm_on_case(arm, case, oracle, records / case.case_id))
    except Exception as error:  # noqa: BLE001 — one instance's boundary: a run that fails is data
        name, message = type(error).__name__, str(error)
        print(f"  RUN FAILED: {name}: {message[:160]}", flush=True)
        attempts.skipped.append((instance_id, f"run: {name}: {message[:110]}"))
        return
    attempts.attempted.append(instance_id)
    if run.result.passed:
        attempts.resolved.append(instance_id)
    print(
        f"  resolved={run.result.passed} | {run.result.detail} | "
        f"calls={run.usage.model_calls} elapsed_ms={run.elapsed_ms}",
        flush=True,
    )


def _print_attempts(model: str, n_chosen: int, attempts: Attempts) -> None:
    n_attempted, n_resolved = len(attempts.attempted), len(attempts.resolved)
    print("\n==================== REAL RUN RESULT ====================", flush=True)
    print(f"model: {model}  (n_drafts={N_DRAFTS})", flush=True)
    print(
        f"chosen: {n_chosen} | attempted: {n_attempted} | "
        f"could-not-attempt: {len(attempts.skipped)}",
        flush=True,
    )
    print(
        f"RESOLVED: {n_resolved}/{n_attempted} attempted "
        f"({n_resolved}/{n_chosen} of chosen) -> {attempts.resolved}",
        flush=True,
    )
    if attempts.skipped:
        print("\ncould-not-attempt (the multi-repo work that's NOT done):", flush=True)
        for instance_id, reason in attempts.skipped:
            print(f"  {instance_id}: {reason}", flush=True)


if __name__ == "__main__":
    main()
```

3. The format:

```
uv run --locked --extra dev --python 3.12 ruff format research/scripts/assay_matrix_run.py research/scripts/assay_swebench_run.py
```

### Content assertions

- The solver run with no instance prints its result, and both say their usage:

```
uv run --locked --extra dev --python 3.12 python -c '
import contextlib, io, runpy, sys, types
sys.modules["datasets"] = types.SimpleNamespace(load_dataset=lambda name, split: [])
sys.argv, printed = ["run", "2", "m"], io.StringIO()
with contextlib.redirect_stdout(printed):
    runpy.run_path("research/scripts/assay_swebench_run.py", run_name="__main__")
assert "RESOLVED: 0/0 attempted (0/0 of chosen) -> []" in printed.getvalue()
for name in ("assay_matrix_run", "assay_swebench_run"):
    sys.argv = [name, "--help"]
    try:
        runpy.run_path(f"research/scripts/{name}.py", run_name="__main__")
    except SystemExit as ended:
        assert ended.code == 0
'
```

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check research/scripts` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D104,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,RUF006,ASYNC210,ASYNC230,ASYNC251,PT011 research/scripts/assay_matrix_run.py research/scripts/assay_swebench_run.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check research/scripts` returns 0

## observation contract

The content assertion runs the solver script with an empty dataset. The matrix refuses an empty suite, so it is only asked for its usage; a run with a model and Docker belongs to a person.

## rules

- 12: the choice of instances is `across_repos`.
- 14: `main` names the steps; trying one instance and printing the result are each one function.
- 18: the arguments are read in `main`.

## done criteria

No script of the folder defines `_pick_spanning_repos`.

## notes

`argparse` adds `--help`, and refuses an argument that is no number, or one too many, with the usage, as in card 240.

`load_dataset` gives a `Dataset`, which is read as an iterable of dicts. The old scripts made a list of it first, which `across_repos` does not need.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two files, one concept.
