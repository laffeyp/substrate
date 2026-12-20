---
id: 278
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 278 — a backend is a named class

## scope

The two functions of `matrix.py` that return a Topology become the classes `Backend` and `BackendWithGrade`, with every parameter they take. The models of an arm are made by one function, `ollama_responders`, and the repair of a prepared case by another, `repair_from_payload`; `arms.py` takes both in card 279. The quota of a tier is read from a table.

## prerequisites

- 014 (changes the imports of these files)
- 265 (writes `refuse_unscreened`)
- 274 (writes `SwebenchRepair`)
- 276 (changes `grade_producer.py`)

## context_files

- `../standards/python-form.md`, rules 12, 13, 15 and 21
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/RUNBOOK.md`, "How a Topology is written"
- `research/swebench/matrix.py`, as card 274 leaves it
- `research/swebench/grade_producer.py`, `research/swebench/suite.py`, `research/swebench/utils.py`
- `research/assay/suite.py`
- `research/tests/swebench/test_assay_swebench_matrix.py`
- `research/tests/swebench/test_container_solve_and_grade_arm.py`, `test_container_solve_and_grade_arm_e2e.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `host_arm`, `container_arm`, `container_solve_and_grade_arm`, `swebench_repair_arm`, `swebench_matrix_suite`, `ollama_quota_from_environment` and `wrap_ollama` keep their parameters and defaults. `repro_k` is taken and changes nothing, as today.
- `Backend` takes `solve`. `BackendWithGrade` takes `solve`, `instance_id`, `dataset_name`, `model_name`, `run_id`, `report_dir`, `grade_timeout_seconds`, `split` and `namespace`, with the defaults of the function.
- The Producers `solve` and `grader`, the Trigger `grade` and the ends stay.
- A repair arm refuses a leaking instance first, and then a case that was not prepared.

## artifact contract

### Files created

- none

### Files modified

- `research/swebench/matrix.py`
- `research/tests/swebench/test_assay_swebench_matrix.py`
- the two tests of the container arm, by the command of step 2

### Edits

1. **`research/swebench/matrix.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Builds the host, container and repair arms and the suite that compares them on SWE-bench."""

from __future__ import annotations

import asyncio
import os
from collections.abc import AsyncIterator, Callable, Sequence
from enum import StrEnum
from pathlib import Path
from typing import Any, cast

from research.assay.suite import Arm, Case, Suite
from research.swebench.container_agent import solve_in_container
from research.swebench.grade_producer import grade_piece
from research.swebench.host import solve_on_host
from research.swebench.oracles import swebench_record_oracle
from research.swebench.solver.assemble import SwebenchRepair
from research.swebench.solver.firewall import refuse_unscreened
from research.swebench.solver.records import GradeResult, SelectedPatch
from research.swebench.suite import PreparedPayload, safe_case_id
from research.swebench.utils import instance_id_of
from substrate import Initial, Producer, Topology, any_of, quiescence, threshold_count
from substrate_language_models.model_call import Responder
from substrate_language_models.ollama.responder import OllamaResponder
from substrate_language_models.rate_limit import (
    OllamaQuota,
    ProviderQuota,
    RateLimitedResponder,
    SemaphorePool,
)

_QUOTAS: dict[str, Callable[[], ProviderQuota]] = {
    "free": OllamaQuota.free,
    "pro": OllamaQuota.pro,
    "max": OllamaQuota.max_tier,
    "local": OllamaQuota.local,
}


class _BackendKind(StrEnum):
    SOLVE = "solve"


class Backend(Topology):
    def __init__(self, solve: Callable[[], str]) -> None:
        solver = _solve_producer(solve)
        super().__init__(
            producers=(solver,),
            initial=(Initial(solver, None),),
            termination=any_of(threshold_count(SelectedPatch.__name__, 1), quiescence()),
        )


class BackendWithGrade(Topology):
    def __init__(
        self,
        solve: Callable[[], str],
        *,
        instance_id: str,
        dataset_name: str,
        model_name: str,
        run_id: str,
        report_dir: Path | str,
        grade_timeout_seconds: int,
        split: str = "test",
        namespace: str = "swebench",
    ) -> None:
        solver = _solve_producer(solve)
        grader, grade = grade_piece(
            instance_id=instance_id,
            dataset_name=dataset_name,
            model_name=model_name,
            run_id=run_id,
            report_dir=report_dir,
            timeout_seconds=grade_timeout_seconds,
            split=split,
            namespace=namespace,
        )
        super().__init__(
            producers=(solver, grader),
            triggers=(grade,),
            initial=(Initial(solver, None),),
            termination=any_of(threshold_count(GradeResult.__name__, 1), quiescence()),
        )


def _solve_producer(solve: Callable[[], str]) -> Producer[Any, Any]:
    async def solve_body(_given: None) -> AsyncIterator[SelectedPatch]:
        patch = await asyncio.to_thread(solve)
        yield SelectedPatch(slot=0, model_patch=patch, reason="backend")

    return Producer(solve_body, (SelectedPatch,), name=_BackendKind.SOLVE, deterministic=False)


def ollama_quota_from_environment() -> ProviderQuota:
    tier = os.environ.get("SWEBENCH_OLLAMA_TIER", "local").lower()
    if tier not in _QUOTAS:
        raise SystemExit(
            f"SWEBENCH_OLLAMA_TIER={tier!r} unknown — must be one of free | pro | max | local."
        )
    return _QUOTAS[tier]()


def wrap_ollama(
    model: str, quota: ProviderQuota, max_tokens: int, gates: SemaphorePool
) -> Responder:
    inner = OllamaResponder(model, max_tokens=max_tokens, wait_when_busy=False)
    return RateLimitedResponder(inner, key=f"ollama:{model}", quota=quota, gates=gates)


def ollama_responders(
    models: Sequence[str], n: int, *, max_tokens: int, gates: SemaphorePool
) -> list[Responder]:
    quota = ollama_quota_from_environment()
    return [wrap_ollama(models[slot % len(models)], quota, max_tokens, gates) for slot in range(n)]


def host_arm(name: str, role: str, *, model: str, max_tokens: int = 2048) -> Arm:
    def build(case: Case) -> Topology:
        responder = OllamaResponder(model, max_tokens=max_tokens)
        return Backend(lambda: solve_on_host(case.ground_truth, responder))

    return Arm(name=name, role=role, build=build)


def container_arm(
    name: str, role: str, *, model: str, max_steps: int = 8, max_tokens: int = 2048
) -> Arm:
    def build(case: Case) -> Topology:
        responder = OllamaResponder(model, max_tokens=max_tokens)
        return Backend(
            lambda: solve_in_container(case.ground_truth, responder, max_steps=max_steps)
        )

    return Arm(name=name, role=role, build=build)


def container_solve_and_grade_arm(
    name: str,
    role: str,
    *,
    model: str,
    report_root: Path | str,
    dataset_name: str,
    model_name: str = "substrate",
    grade_timeout_seconds: int = 1800,
    max_steps: int = 8,
    max_tokens: int = 2048,
    split: str = "test",
    namespace: str = "swebench",
) -> Arm:
    def build(case: Case) -> Topology:
        responder = OllamaResponder(model, max_tokens=max_tokens)
        instance_id = instance_id_of(case.ground_truth)
        return BackendWithGrade(
            lambda: solve_in_container(case.ground_truth, responder, max_steps=max_steps),
            instance_id=instance_id,
            dataset_name=dataset_name,
            model_name=model_name,
            run_id=f"{name}-{safe_case_id(instance_id)}",
            report_dir=report_root,
            grade_timeout_seconds=grade_timeout_seconds,
            split=split,
            namespace=namespace,
        )

    return Arm(name=name, role=role, build=build)


def swebench_repair_arm(
    name: str,
    *,
    models: Sequence[str],
    n: int,
    max_rounds: int,
    role: str = "full",
    max_tokens: int = 2048,
    repro_k: int = 1,
    gates: SemaphorePool | None = None,
) -> Arm:
    if n < 1:
        raise ValueError(f"n must be >= 1; got {n}")
    pool = SemaphorePool() if gates is None else gates

    def build(case: Case) -> Topology:
        refuse_unscreened(case.ground_truth)
        payload = _prepared_payload(case)
        responders = ollama_responders(models, n, max_tokens=max_tokens, gates=pool)
        return repair_from_payload(payload, responders, n=n, max_rounds=max_rounds)

    return Arm(name=name, role=role, build=build)


def _prepared_payload(case: Case) -> PreparedPayload:
    if "base_checkout" not in case.payload:
        raise ValueError(
            f"matrix arm on case {case.case_id!r}: `case.payload` is empty. Cases fed into a "
            " matrix arm must go through `prepare_swebench_case` upstream so the "
            "PreparedPayload is populated (image, spec, regression_files, passed_at_base, ...)."
        )
    return cast(PreparedPayload, case.payload)


def repair_from_payload(
    payload: PreparedPayload, responders: Sequence[Responder], *, n: int, max_rounds: int
) -> SwebenchRepair:
    return SwebenchRepair(
        responders=responders,
        base_checkout=payload["base_checkout"],
        issue=payload["issue"],
        repo_skeleton=payload["repo_skeleton"],
        known_files=set(payload["known_files"]),
        n=n,
        max_rounds=max_rounds,
    )


def swebench_matrix_suite(
    instances: Sequence[dict[str, Any]],
    arms: Sequence[Arm],
    *,
    report_root: str,
    dataset_name: str,
    control_arm: str,
    name: str = "swebench-matrix",
    version: str = "0.1",
    equivalence_margin: float = 0.2,
    pass_k: int = 1,
) -> Suite:
    cases = tuple(
        Case(case_id=safe_case_id(instance["instance_id"]), payload={}, ground_truth=instance)
        for instance in instances
    )
    return Suite(
        name=name,
        version=version,
        cases=cases,
        arms=tuple(arms),
        oracle=swebench_record_oracle(report_root=report_root, dataset_name=dataset_name),
        control_arm=control_arm,
        primary_metric="resolved",
        null_rule=(
            "primary endpoint = instances resolved (official held-out grade). A non-control Arm is "
            "compared to the control by paired McNemar + a two-level bootstrap on Delta-pass^k; "
            "'equivalent' requires the CI inside +/-margin AND n at the power floor (~90 at margin .20) — "
            "below it the verdict is 'underpowered', never read as equivalence."
        ),
        equivalence_margin=equivalence_margin,
        pass_k=pass_k,
    )


__all__ = [
    "Backend",
    "BackendWithGrade",
    "container_arm",
    "container_solve_and_grade_arm",
    "host_arm",
    "ollama_quota_from_environment",
    "ollama_responders",
    "repair_from_payload",
    "swebench_matrix_suite",
    "swebench_repair_arm",
    "wrap_ollama",
]
```

2. The tests that name the function, from the root of the repository:

```
git grep -lz '_backend_topology_with_grade' -- research/tests |
  xargs -0 perl -pi -e 's/(?<!test)_backend_topology_with_grade\b/BackendWithGrade/g'
git diff HEAD --name-only -z --diff-filter=AM -- '*.py' | xargs -0 uv run --locked --extra dev --python 3.12 ruff format
```

3. **`research/tests/swebench/test_assay_swebench_matrix.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The SWE-bench matrix wiring — suite assembly + arm topology build (no Docker, no model)."""

import inspect

import pytest

from example_topologies.recorded_events import recorded
from research.assay.suite import BASELINE, FULL, Case
from research.swebench.matrix import (
    Backend,
    BackendWithGrade,
    container_arm,
    host_arm,
    ollama_quota_from_environment,
    swebench_matrix_suite,
    swebench_repair_arm,
)
from research.swebench.solver.assemble import SwebenchRepair
from research.swebench.solver.firewall import FirewallViolationError
from research.swebench.solver.records import GradeResult, SelectedPatch

_INSTANCE = {
    "instance_id": "pallets__flask-4045",
    "repo": "pallets/flask",
    "base_commit": "abc",
    "problem_statement": "fix the bug",
    "test_patch": "",
    "patch": "",
    "FAIL_TO_PASS": "[]",
}

_PAYLOAD = {
    "base_checkout": "/tmp/does-not-exist",
    "issue": "test issue",
    "repo_skeleton": "",
    "known_files": [],
    "image": "img",
    "spec": {},
    "regression_files": [],
    "passed_at_base": [],
    "exclude": [],
    "skip_base_pytest": True,
}


def _case(payload=_PAYLOAD, **instance):
    return Case(
        case_id="pallets_1776_flask-4045",
        payload=payload,
        ground_truth={**_INSTANCE, **instance},
    )


def _matrix_arms():
    return [
        swebench_repair_arm("single", models=["m"], n=1, max_rounds=1, role="baseline"),
        swebench_repair_arm("no_correction", models=["m"], n=3, max_rounds=1, role="ablation"),
        swebench_repair_arm("ensemble", models=["m1", "m2", "m3"], n=3, max_rounds=2, role="full"),
        swebench_repair_arm("matched", models=["m_strong"], n=9, max_rounds=1, role="baseline"),
    ]


def test_matrix_suite_assembles_with_both_arms(tmp_path):
    arms = [host_arm("host", BASELINE, model="m"), container_arm("container", FULL, model="m")]

    suite = swebench_matrix_suite(
        [_INSTANCE], arms, report_root=str(tmp_path), dataset_name="d", control_arm="host"
    )

    assert [arm.name for arm in suite.arms] == ["host", "container"]
    assert suite.control_arm == "host" and suite.equivalence_margin == 0.2
    assert suite.cases[0].case_id == "pallets_1776_flask-4045"
    assert suite.cases[0].ground_truth["instance_id"] == "pallets__flask-4045"


def test_a_host_arm_builds_a_backend_without_io():
    assert isinstance(host_arm("host", BASELINE, model="m").build(_case()), Backend)


def test_the_repair_arms_keep_their_names_and_roles():
    arms = _matrix_arms()

    assert [arm.name for arm in arms] == ["single", "no_correction", "ensemble", "matched"]
    assert [arm.role for arm in arms] == ["baseline", "ablation", "full", "baseline"]


def test_swebench_repair_arm_rejects_zero_n():
    with pytest.raises(ValueError, match="n must be >= 1"):
        swebench_repair_arm("bad", models=["m"], n=0, max_rounds=1)


def test_swebench_repair_arm_default_role_is_full():
    assert swebench_repair_arm("x", models=["m"], n=1, max_rounds=1).role == "full"


def test_a_repair_arm_builds_the_repair_and_no_selection_by_tests():
    for arm in _matrix_arms():
        repair = arm.build(_case())

        assert isinstance(repair, SwebenchRepair)
        assert "select_exec" not in [producer.kind for producer in repair.producers]


def test_a_repair_arm_refuses_a_leaking_instance():
    (arm, *_others) = _matrix_arms()

    with pytest.raises(FirewallViolationError, match="pallets__flask-4045"):
        arm.build(_case(FAIL_TO_PASS=["tests/test_x.py::test_y"]))


def test_a_repair_arm_refuses_a_case_that_was_not_prepared():
    (arm, *_others) = _matrix_arms()

    with pytest.raises(ValueError, match="`case.payload` is empty"):
        arm.build(_case(payload={}))


def test_container_arm_declares_only_the_solver():
    arm = container_arm("tool_loop_container", role="ablation", model="m", max_steps=8)

    assert [producer.kind for producer in arm.build(_case()).producers] == ["solve"]


def test_include_test_selection_parameter_retired():
    assert "include_test_selection" not in inspect.signature(swebench_repair_arm).parameters


async def test_a_backend_records_the_patch_it_is_given(tmp_path):
    await Backend(lambda: "diff").run(tmp_path)

    assert recorded(tmp_path, SelectedPatch) == [
        SelectedPatch(slot=0, model_patch="diff", reason="backend")
    ]


async def test_a_backend_with_a_grade_ends_on_the_grade(tmp_path):
    backend = BackendWithGrade(
        lambda: "",
        instance_id="pallets__flask-4045",
        dataset_name="d",
        model_name="substrate",
        run_id="test-run",
        report_dir=tmp_path / "reports",
        grade_timeout_seconds=60,
    )

    await backend.run(tmp_path / "run")

    assert recorded(tmp_path / "run", GradeResult) == [
        GradeResult(instance_id="pallets__flask-4045", verdict="fail", reason="")
    ]


@pytest.mark.parametrize(("tier", "at_once"), [("free", 1), ("pro", 3), ("MAX", 10), ("local", 16)])
def test_a_tier_of_ollama_has_its_quota(monkeypatch, tier, at_once):
    monkeypatch.setenv("SWEBENCH_OLLAMA_TIER", tier)

    assert ollama_quota_from_environment().max_concurrent_per_model == at_once


def test_an_unknown_tier_of_ollama_stops_the_run(monkeypatch):
    monkeypatch.setenv("SWEBENCH_OLLAMA_TIER", "gold")

    with pytest.raises(SystemExit, match="must be one of free"):
        ollama_quota_from_environment()
```

### Content assertions

- `sh -c '! git grep -nE "(^|[^t])_backend_topology" -- research'`
- The classes take what the functions took:

```
uv run --locked --extra dev --python 3.12 python -c '
import inspect
from research.swebench.matrix import Backend, BackendWithGrade
taken = {name: given.default for name, given in inspect.signature(BackendWithGrade).parameters.items()}
empty = inspect.Parameter.empty
assert list(inspect.signature(Backend).parameters) == ["solve"]
assert taken == {"solve": empty, "instance_id": empty, "dataset_name": empty, "model_name": empty,
                 "run_id": empty, "report_dir": empty, "grade_timeout_seconds": empty,
                 "split": "test", "namespace": "swebench"}
'
```

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check research/swebench research/tests/swebench` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check research/swebench research/tests/swebench` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D104,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,RUF006,ASYNC210,ASYNC230,ASYNC251,PT011 research/swebench/matrix.py research/tests/swebench/test_assay_swebench_matrix.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest research/tests/swebench` returns 0

## observation contract

Both topologies run on a patch the test gives, and their records are read. The patch given to the grader is empty, so no harness starts.

## rules

- 12: the models of an arm were listed in three places, and the repair of a payload in two.
- 13: the tier is a table of functions, as the example of the rule is.
- 15: the two classes show their own `__init__`.
- 21: the arms are asked for what they build. The test of a private function's parameters asks the public one.

## done criteria

No function of `matrix.py` builds a Topology by hand.

## notes

The names are those of the functions without the word `topology`, and they are public because a test and `arms.py` use the module. `_build_solver_arm_from_payload` goes: its steps are those of `build` in `swebench_repair_arm`.

`sprint_159` and the number of a review leave the names and texts of the tests.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One module, its test and a rename made by one command, one concept.
