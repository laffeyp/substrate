---
id: 280
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 280 — a case is prepared in named steps

## scope

`prepare_swebench_case` and the cache of cloned repositories name their steps. The cache is a public function, `mother_clone`, which is handed the folder of the cache, so a test gives it one. The text of the null rule, written twice, is one constant.

## prerequisites

- 262 (writes the fixture `boundary_events`)
- 263 (writes `BoundaryEvents` and `added_files`)
- 267 (changes the runner)
- 269 (changes `oracles.py`)

## context_files

- `../standards/python-form.md`, rules 9, 12, 14, 18 and 21
- `../sdd-kit-3/AGENTS.md`
- `research/swebench/suite.py`, `research/swebench/utils.py`
- `research/swebench/solver/docker_test_runner.py`, `select_execution.py`, `select_regression.py`
- `research/tests/swebench/test_repo_clone_events.py`

## signal contract

### Emits

- none — behavior-preserving. The four events of the stderr log, `RepoCloneRequested`, `RepoCloneCached`, `RepoCloned` and `RepoCloneFailed`, keep their fields.

### Consumes

- the files under `context_files`

### Invariants

- `prepare_swebench_case`, `swebench_suite` and `swebench_solve_and_grade_suite` keep their parameters, defaults and texts. `PreparedPayload` keeps its keys.
- Two processes that want one repository clone it once: the second waits for the lock and finds the clone.

## artifact contract

### Files created

- none

### Files modified

- `research/swebench/suite.py`
- `research/tests/swebench/test_repo_clone_events.py`

### Edits

1. **`research/swebench/suite.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Prepares a SWE-bench instance as an assay Case and builds the SWE-bench Suites."""

from __future__ import annotations

import fcntl
import subprocess
import tempfile
import time
from collections.abc import Sequence
from pathlib import Path
from typing import Any, NotRequired, TypedDict

from research.assay.suite import Arm, Case, Suite
from research.swebench.oracles import swebench_log_projection_oracle, swebench_record_oracle
from research.swebench.solver.docker_test_runner import (
    DockerTestRunner,
    build_regression_command,
    instance_image,
    repo_test_spec,
)
from research.swebench.solver.select_execution import passed_tests
from research.swebench.solver.select_regression import discover_test_modules
from research.swebench.utils import BoundaryEvents, added_files, milliseconds_since

MOTHER_CACHE_ROOT = Path.home() / ".cache" / "substrate" / "swe-mothers"

_NULL_RULE = (
    "the primary endpoint is instances resolved (held-out FAIL_TO_PASS + PASS_TO_PASS all pass, "
    "all-or-nothing). A control Arm must appear on the log; equivalence is claimed only if the paired "
    "delta CI sits inside the pre-registered margin, never from non-significance alone."
)


class PreparedPayload(TypedDict):
    base_checkout: str
    repo_skeleton: str
    known_files: list[str]
    regression_files: list[str]
    exclude: list[str]
    spec: dict[str, Any]
    passed_at_base: list[str]
    image: str
    issue: str
    skip_base_pytest: NotRequired[bool]


def safe_case_id(instance_id: str) -> str:
    return instance_id.replace("__", "_1776_")


def mother_clone(repo: str, cache_root: Path = MOTHER_CACHE_ROOT) -> Path:
    events = BoundaryEvents("repo_clone", repo=repo)
    events.write("RepoCloneRequested")
    cache_root.mkdir(parents=True, exist_ok=True)
    name = repo.replace("/", "__")
    mother = cache_root / f"{name}.git"
    if not mother.exists():
        with (cache_root / f"{name}.lock").open("w") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            if not mother.exists():
                _fetch(repo, mother, events)
                return mother
    events.write_timed("RepoCloneCached", mother_path=str(mother))
    return mother


def _fetch(repo: str, mother: Path, events: BoundaryEvents) -> None:
    started = time.monotonic()
    command = ["git", "clone", "--bare", "--quiet", f"https://github.com/{repo}", str(mother)]
    try:
        subprocess.run(command, check=True)
    except subprocess.CalledProcessError as error:
        events.write_timed(
            "RepoCloneFailed", error=f"git clone --bare failed rc={error.returncode}"
        )
        raise
    events.write_timed("RepoCloned", mother_path=str(mother), fetch_ms=milliseconds_since(started))


def _clone_at(repo: str, base_commit: str) -> str:
    mother = mother_clone(repo)
    clone = tempfile.mkdtemp(prefix="assay-swe-")
    subprocess.run(["git", "clone", "--quiet", "--local", str(mother), clone], check=True)
    subprocess.run(["git", "-C", clone, "checkout", "--quiet", base_commit], check=True)
    subprocess.run(
        ["git", "-C", clone, "remote", "remove", "origin"], capture_output=True, check=False
    )
    return clone


def prepare_swebench_case(
    instance: dict[str, Any],
    *,
    namespace: str = "swebench",
    timeout: int = 1800,
    skip_base_pytest: bool = False,
) -> Case:
    instance_id = instance["instance_id"]
    checkout = _clone_at(instance["repo"], instance["base_commit"])
    files = subprocess.run(
        ["git", "-C", checkout, "ls-files"], capture_output=True, text=True
    ).stdout.split()
    tests = discover_test_modules(files)
    exclude = sorted(added_files(instance["test_patch"]))
    spec = dict(repo_test_spec(instance["repo"], instance["version"]))
    image = instance_image(instance_id, namespace=namespace)
    passed_at_base: list[str] = []
    if not skip_base_pytest:
        command = build_regression_command(spec, [test for test in tests if test not in exclude])
        _returncode, output = DockerTestRunner(image, timeout=timeout).run("", command)
        passed_at_base = sorted(passed_tests(output))
    payload = PreparedPayload(
        base_checkout=checkout,
        repo_skeleton="\n".join(files),
        known_files=files,
        regression_files=tests,
        exclude=exclude,
        spec=spec,
        passed_at_base=passed_at_base,
        image=image,
        issue=instance["problem_statement"],
        skip_base_pytest=skip_base_pytest,
    )
    return Case(case_id=safe_case_id(instance_id), payload=dict(payload), ground_truth=instance)


def swebench_suite(
    cases: Sequence[Case],
    arms: Sequence[Arm],
    *,
    report_root: Path | str,
    dataset_name: str,
    control_arm: str | None = None,
    name: str = "swebench",
    version: str = "0.1",
    primary_metric: str = "resolved",
    null_rule: str = _NULL_RULE,
    equivalence_margin: float = 0.1,
    pass_k: int = 1,
) -> Suite:
    return Suite(
        name=name,
        version=version,
        cases=tuple(cases),
        arms=tuple(arms),
        oracle=swebench_record_oracle(report_root=report_root, dataset_name=dataset_name),
        control_arm=control_arm,
        primary_metric=primary_metric,
        null_rule=null_rule,
        equivalence_margin=equivalence_margin,
        pass_k=pass_k,
    )


def swebench_solve_and_grade_suite(
    cases: Sequence[Case],
    arms: Sequence[Arm],
    *,
    control_arm: str | None = None,
    name: str = "swebench",
    version: str = "0.1",
    primary_metric: str = "resolved",
    null_rule: str = _NULL_RULE,
    equivalence_margin: float = 0.1,
    pass_k: int = 1,
) -> Suite:
    return Suite(
        name=name,
        version=version,
        cases=tuple(cases),
        arms=tuple(arms),
        oracle=swebench_log_projection_oracle(),
        control_arm=control_arm,
        primary_metric=primary_metric,
        null_rule=null_rule,
        equivalence_margin=equivalence_margin,
        pass_k=pass_k,
    )


__all__ = [
    "MOTHER_CACHE_ROOT",
    "PreparedPayload",
    "mother_clone",
    "safe_case_id",
    "prepare_swebench_case",
    "swebench_suite",
    "swebench_solve_and_grade_suite",
]
```

2. **`research/tests/swebench/test_repo_clone_events.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the events the repository clone cache writes to stderr on a hit, a clone and a failure."""

from __future__ import annotations

import subprocess
from pathlib import Path

import pytest

from research.swebench.suite import mother_clone


def test_cache_hit_emits_requested_and_cached(tmp_path, boundary_events):
    cached = tmp_path / "octocat__hello.git"
    cached.mkdir()

    assert mother_clone("octocat/hello", tmp_path) == cached

    requested, found = boundary_events("repo_clone")
    assert [requested["kind"], found["kind"]] == ["RepoCloneRequested", "RepoCloneCached"]
    assert requested["payload"] == {"repo": "octocat/hello"}
    assert found["payload"]["mother_path"] == str(cached)
    assert found["payload"]["wall_ms"] >= 0


def test_cache_miss_clones_the_repository_once(tmp_path, monkeypatch, boundary_events):
    commands = []

    def git(command, **_options):
        commands.append(command)
        Path(command[-1]).mkdir()
        return subprocess.CompletedProcess(command, 0)

    monkeypatch.setattr(subprocess, "run", git)

    assert mother_clone("octocat/hello", tmp_path) == tmp_path / "octocat__hello.git"
    assert mother_clone("octocat/hello", tmp_path) == tmp_path / "octocat__hello.git"

    assert len(commands) == 1
    assert commands[0][:4] == ["git", "clone", "--bare", "--quiet"]
    assert "https://github.com/octocat/hello" in commands[0]
    _requested, cloned, _requested_again, _found = boundary_events("repo_clone")
    assert cloned["kind"] == "RepoCloned"
    assert cloned["payload"]["fetch_ms"] >= 0


def test_cache_miss_failure_emits_requested_and_failed(tmp_path, monkeypatch, boundary_events):
    def git(command, **_options):
        raise subprocess.CalledProcessError(128, command)

    monkeypatch.setattr(subprocess, "run", git)

    with pytest.raises(subprocess.CalledProcessError):
        mother_clone("nonexistent/nope-nope", tmp_path)

    requested, failed = boundary_events("repo_clone")
    assert [requested["kind"], failed["kind"]] == ["RepoCloneRequested", "RepoCloneFailed"]
    assert failed["payload"]["error"] == "git clone --bare failed rc=128"
    assert failed["payload"]["wall_ms"] >= 0
```

### Content assertions

- `sh -c '! git grep -nE "_emit_repo_clone_event|_mother_clone" -- research'`
- `sh -c 'test "$(grep -c "the primary endpoint is" research/swebench/suite.py)" -eq 1'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check research/swebench/suite.py research/tests/swebench/test_repo_clone_events.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check research/swebench/suite.py research/tests/swebench/test_repo_clone_events.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D104,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,RUF006,ASYNC210,ASYNC230,ASYNC251,PT011 research/swebench/suite.py research/tests/swebench/test_repo_clone_events.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest research/tests/swebench` returns 0

## observation contract

The tests ask the cache for a repository it holds, one it clones and one it cannot clone, with a stand-in for `git`, and read the events from stderr.

## rules

- 9: no import waits inside a function.
- 12: the events and the files of a diff come from `utils.py`, and the rule's text is written once.
- 14: the look into the cache, the fetch, the checkout and the case are each one function.
- 18, 21: the cache is handed its folder, where the tests replaced a private name of the module.

## done criteria

The tests of the cache use its public function alone.

## notes

Closing the lock's file frees the lock, so nothing frees it by hand.

`PreparedPayload` stays a `TypedDict`: `Case.payload` is a dict, which `research/assay/` and the sidecar of cases read by its keys.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One module and its test, one concept.
