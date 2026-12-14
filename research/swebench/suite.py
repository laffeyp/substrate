# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The SWE-bench Adapter + Suite — wire substrate topologies as Arms over real SWE-bench instances.

The assay harness (suite.py / run.py / report.py / oracle.py) is generic and already proven by the
firewalled coding benchmark (coding.py). This is the SWE-bench analog: a `Case` per instance, an Arm
matrix of topologies, and the record-grading `swebench_record_oracle`. The Adapter does the per-case
setup the session's `research/scripts/solve_instance.py` did by hand — clone the repo at
base_commit, discover the canonical test modules, build the firewall-clean regression command, and
run the base suite ONCE for the passed-at-base set — and packs PRIMITIVES into `Case.payload` so
each Arm's `build(case)` reconstructs the runner + regression planner without redoing the I/O. Every
Arm on a Case consumes the IDENTICAL payload (the Wave-0-carry discipline); the firewall lives here
(the held-out test_patch/FAIL_TO_PASS never enter the payload — `exclude` carries only test_patch
FILE PATHS, used to drop issue-related tests, disclosed).
"""

from __future__ import annotations

import subprocess
import tempfile
from collections.abc import Sequence
from pathlib import Path
from typing import Any, NotRequired, TypedDict

from research.assay.suite import Arm, Case, Suite
from research.swebench.oracles import swebench_record_oracle
from research.swebench.solver.docker_test_runner import (
    DockerTestRunner,
    build_regression_command,
    instance_image,
    repo_test_spec,
)
from research.swebench.solver.select_execution import passed_tests
from research.swebench.solver.select_regression import discover_test_modules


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


def _added_files(diff: str) -> set[str]:
    return {ln[6:] for ln in diff.splitlines() if ln.startswith("+++ b/") and ln[6:] != "dev/null"}


_MOTHER_CACHE_ROOT = Path.home() / ".cache" / "substrate" / "swe-mothers"


def _emit_repo_clone_event(kind: str, payload: dict[str, Any]) -> None:
    import json
    import sys
    import time

    line = json.dumps(
        {"t": time.time(), "kind": kind, "boundary": "repo_clone", "payload": payload},
        sort_keys=True,
        separators=(",", ":"),
    )
    print(line, file=sys.stderr, flush=True)


def _mother_clone(repo: str) -> Path:
    import fcntl
    import time

    _MOTHER_CACHE_ROOT.mkdir(parents=True, exist_ok=True)
    safe = repo.replace("/", "__")
    mother = _MOTHER_CACHE_ROOT / f"{safe}.git"
    lock_path = _MOTHER_CACHE_ROOT / f"{safe}.lock"

    started = time.monotonic()
    _emit_repo_clone_event("RepoCloneRequested", {"repo": repo})
    if mother.exists():
        _emit_repo_clone_event(
            "RepoCloneCached",
            {
                "repo": repo,
                "mother_path": str(mother),
                "wall_ms": int((time.monotonic() - started) * 1000),
            },
        )
        return mother

    with open(lock_path, "w") as lf:
        fcntl.flock(lf.fileno(), fcntl.LOCK_EX)
        try:
            if mother.exists():
                _emit_repo_clone_event(
                    "RepoCloneCached",
                    {
                        "repo": repo,
                        "mother_path": str(mother),
                        "wall_ms": int((time.monotonic() - started) * 1000),
                    },
                )
                return mother
            fetch_started = time.monotonic()
            try:
                subprocess.run(
                    [
                        "git",
                        "clone",
                        "--bare",
                        "--quiet",
                        f"https://github.com/{repo}",
                        str(mother),
                    ],
                    check=True,
                )
            except subprocess.CalledProcessError as exc:
                _emit_repo_clone_event(
                    "RepoCloneFailed",
                    {
                        "repo": repo,
                        "error": f"git clone --bare failed rc={exc.returncode}",
                        "wall_ms": int((time.monotonic() - started) * 1000),
                    },
                )
                raise
            _emit_repo_clone_event(
                "RepoCloned",
                {
                    "repo": repo,
                    "mother_path": str(mother),
                    "fetch_ms": int((time.monotonic() - fetch_started) * 1000),
                    "wall_ms": int((time.monotonic() - started) * 1000),
                },
            )
        finally:
            fcntl.flock(lf.fileno(), fcntl.LOCK_UN)
    return mother


def _clone_at(repo: str, base_commit: str) -> str:
    mother = _mother_clone(repo)
    d = tempfile.mkdtemp(prefix="assay-swe-")
    subprocess.run(["git", "clone", "--quiet", "--local", str(mother), d], check=True)
    subprocess.run(["git", "-C", d, "checkout", "--quiet", base_commit], check=True)
    subprocess.run(["git", "-C", d, "remote", "remove", "origin"], capture_output=True, check=False)
    return d


def prepare_swebench_case(
    instance: dict[str, Any],
    *,
    namespace: str = "swebench",
    timeout: int = 1800,
    skip_base_pytest: bool = False,
) -> Case:
    base = _clone_at(instance["repo"], instance["base_commit"])
    repo_files = subprocess.run(
        ["git", "-C", base, "ls-files"], capture_output=True, text=True
    ).stdout.split()
    repo_tests = discover_test_modules(repo_files)
    exclude = _added_files(instance["test_patch"])
    spec = dict(repo_test_spec(instance["repo"], instance["version"]))

    image = instance_image(instance["instance_id"], namespace=namespace)
    if skip_base_pytest:
        passed_at_base: list[str] = []
    else:
        runner = DockerTestRunner(image, timeout=timeout)
        full_reg = build_regression_command(spec, [t for t in repo_tests if t not in exclude])
        _, base_out = runner.run("", full_reg)
        passed_at_base = sorted(passed_tests(base_out))

    payload: PreparedPayload = {
        "base_checkout": base,
        "repo_skeleton": "\n".join(repo_files),
        "known_files": repo_files,
        "regression_files": repo_tests,
        "exclude": sorted(exclude),
        "spec": spec,
        "passed_at_base": passed_at_base,
        "image": image,
        "issue": instance["problem_statement"],
        "skip_base_pytest": skip_base_pytest,
    }
    return Case(
        case_id=safe_case_id(instance["instance_id"]), payload=dict(payload), ground_truth=instance
    )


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
    null_rule: str = (
        "the primary endpoint is instances resolved (held-out FAIL_TO_PASS + PASS_TO_PASS all pass, "
        "all-or-nothing). A control Arm must appear on the log; equivalence is claimed only if the paired "
        "delta CI sits inside the pre-registered margin, never from non-significance alone."
    ),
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
    null_rule: str = (
        "the primary endpoint is instances resolved (held-out FAIL_TO_PASS + PASS_TO_PASS all pass, "
        "all-or-nothing). A control Arm must appear on the log; equivalence is claimed only if the paired "
        "delta CI sits inside the pre-registered margin, never from non-significance alone."
    ),
    equivalence_margin: float = 0.1,
    pass_k: int = 1,
) -> Suite:
    from research.swebench.oracles import swebench_log_projection_oracle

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
    "safe_case_id",
    "prepare_swebench_case",
    "swebench_suite",
    "swebench_solve_and_grade_suite",
]
