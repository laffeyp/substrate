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
