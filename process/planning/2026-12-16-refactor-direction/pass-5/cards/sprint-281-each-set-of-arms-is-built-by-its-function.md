---
id: 281
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 281 — each set of arms is built by its function

## scope

`build_arms_for_mode` finds the builder of a mode in a table, and each mode has its function, where one function of 160 lines held all four. A row of the report is made in one place. A test reads the rows and the arms, where none did.

## prerequisites

- 013, 014 (change the imports of this file)
- 1148 (changes `research/assay/run.py`, whose types this card reads)
- 261, 265 (name and move `FirewallViolationError`)
- 278, 279 (change the arms)

## context_files

- `../standards/python-form.md`, rules 9, 12, 13, 14, 16 and 19
- `../sdd-kit-3/AGENTS.md`
- `research/swebench/confirmatory.py`, as card 261 leaves it
- `research/swebench/arms.py`, `research/swebench/matrix.py`, `research/swebench/errors.py`
- `research/assay/run.py`, `research/assay/suite.py`
- `research/scripts/assay_swebench_confirmatory.py`, the caller

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `build_arms_for_mode`, `classify_cell_error`, `shape_row`, `write_cases_sidecar`, `preflight_models` and `interleave_by_repo` keep their parameters and what they give. The script calls all six.
- Each mode has the arms it has today, in their order, with their names, roles, models, drafts and rounds, and the same `parameters`, from which a pre-registration is hashed.
- A row keeps its 21 keys, in their order. A cell that was not run has no time and no tokens.
- Every refusal has the same text. The models are checked before `SWEBENCH_K`.

## artifact contract

### Files created

- `research/tests/swebench/test_confirmatory.py`

### Files modified

- `research/swebench/confirmatory.py`

### Edits

1. **`research/swebench/confirmatory.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Helpers of the confirmatory SWE-bench run: error reasons, cell rows, arm sets, model checks."""

from __future__ import annotations

import json
import os
import subprocess
from collections import defaultdict
from collections.abc import Callable
from itertools import zip_longest
from pathlib import Path
from typing import Any, NamedTuple

from msgspec import Struct
from msgspec.structs import asdict

from research.assay.run import CellOutcome, UsageTotals
from research.assay.suite import Arm, Case
from research.swebench.arms import swebench_solve_and_grade_arm, swebench_solver_arm
from research.swebench.errors import SwebenchRunnerError
from research.swebench.matrix import (
    container_arm,
    container_solve_and_grade_arm,
    swebench_repair_arm,
)
from research.swebench.solver.firewall import FirewallViolationError
from substrate_assays.assay_format import (
    REASON_FIREWALL_VIOLATION,
    REASON_HARNESS_ERROR,
    REASON_RATE_LIMITED,
    REASON_TIMED_OUT,
    CellSource,
    Verdict,
    classify_reason_string,
)
from substrate_language_models.exceptions import ProviderRateLimitedError
from substrate_language_models.rate_limit import SemaphorePool

_ERROR_UNCLASSIFIED = "unclassified_error"
_KNOWN_EDGES = ("docker", "container", "git")
_NO_USAGE = UsageTotals(0, 0, 0, 0, False)
_PREFLIGHT_URL = "http://127.0.0.1:11434/api/chat"
_PREFLIGHT_SECONDS = 30.0

type ArmSet = tuple[list[Arm], dict[str, dict[str, object]], str]


def classify_cell_error(exc: BaseException) -> tuple[str, bool]:
    if isinstance(exc, SwebenchRunnerError):
        return (exc.reason, False)
    if isinstance(exc, ProviderRateLimitedError):
        return (REASON_RATE_LIMITED, False)
    if isinstance(exc, FirewallViolationError):
        return (f"{REASON_FIREWALL_VIOLATION}:{exc.reason}", False)
    if isinstance(exc, TimeoutError):
        return (REASON_TIMED_OUT, False)
    message = repr(exc).lower()
    reason = classify_reason_string(message)
    is_known = (
        isinstance(exc, subprocess.CalledProcessError)
        or reason != REASON_HARNESS_ERROR
        or any(edge in message for edge in _KNOWN_EDGES)
    )
    return (reason, False) if is_known else (_ERROR_UNCLASSIFIED, True)


class _Judged(NamedTuple):
    verdict: Verdict
    reason: str
    detail: str
    reproduction: str = ""
    recall_at_k: float | None = None
    full_recall_at_k: bool | None = None


def shape_row(
    outcome: CellOutcome, config_fingerprint: str, run_identifier: str
) -> dict[str, object]:
    judged = _judged_error(outcome) if outcome.source is CellSource.ERROR else _judged(outcome)
    is_measured = outcome.source is CellSource.RUN
    usage = outcome.usage or _NO_USAGE
    return {
        "arm": outcome.arm.name,
        "role": outcome.arm.role,
        "case_id": outcome.case.case_id,
        "trial": outcome.trial,
        "verdict": judged.verdict.value,
        "reason": judged.reason,
        "passed": judged.verdict is Verdict.PASS,
        "source": outcome.source.value,
        "detail": judged.detail,
        "elapsed_ms": outcome.elapsed_ms if is_measured else None,
        "root": outcome.root,
        "config_fp": config_fingerprint,
        "run_id": run_identifier,
        "prompt_tokens": usage.prompt_tokens if is_measured else None,
        "completion_tokens": usage.completion_tokens if is_measured else None,
        "inference_ms": usage.inference_ms if is_measured else None,
        "model_calls": usage.model_calls if is_measured else None,
        "estimated": usage.estimated,
        "reproduction": judged.reproduction,
        "recall_at_k": judged.recall_at_k,
        "full_recall_at_k": judged.full_recall_at_k,
    }


def _judged_error(outcome: CellOutcome) -> _Judged:
    if outcome.exception is None:
        raise ValueError(f"the cell {outcome.root} ended in an error and carries none")
    reason = outcome.exception_reason
    error = f"{type(outcome.exception).__name__}: {str(outcome.exception)[:280]}"
    is_refused = reason.startswith(REASON_FIREWALL_VIOLATION)
    return _Judged(
        verdict=Verdict.NO_VERDICT,
        reason=REASON_FIREWALL_VIOLATION if is_refused else reason,
        detail=f"{reason}: {error}",
    )


def _judged(outcome: CellOutcome) -> _Judged:
    result = outcome.result
    if result is None:
        raise ValueError(f"the cell {outcome.root} has no result")
    unexplained = result.verdict is Verdict.NO_VERDICT and not result.reason
    return _Judged(
        verdict=result.verdict,
        reason=_reason_from_detail(result.detail) if unexplained else result.reason,
        detail=result.detail,
        reproduction=outcome.reproduction,
        recall_at_k=result.recall_at_k,
        full_recall_at_k=result.full_recall_at_k,
    )


def _reason_from_detail(detail: str) -> str:
    _before, marker, reason = detail.rpartition(" reason=")
    return reason.strip() if marker else REASON_HARNESS_ERROR


def write_cases_sidecar(cases: list[tuple[Case, dict[str, object]]], cells_path: Path) -> None:
    path = cells_path.parent / f"{cells_path.stem}.cases.json"
    entries = [
        {
            "case_id": case.case_id,
            "instance_id": str(instance["instance_id"]),
            "repo": instance.get("repo"),
            "base_commit": instance.get("base_commit"),
            "version": instance.get("version"),
            "image": case.payload["image"],
            "regression_files": case.payload["regression_files"],
            "exclude": case.payload["exclude"],
            "passed_at_base": case.payload["passed_at_base"],
        }
        for case, instance in cases
    ]
    path.write_text(json.dumps(entries, indent=2, sort_keys=True))


class _Asked(Struct, frozen=True):
    models: list[str]
    arms_mode: str
    arm_name: str
    role: str
    draft_count: int
    ensemble: list[str]
    matched_compute_calls: int
    reproduction_count: int
    scratch: Path
    dataset: str
    control_arm: str


class _Drafts(Struct, frozen=True):
    models: list[str]
    n: int
    max_rounds: int


def build_arms_for_mode(
    *,
    models: list[str],
    arms_mode: str,
    arm_name: str,
    role: str,
    draft_count: int,
    ensemble: list[str],
    matched_compute_calls: int,
    reproduction_count: int,
    scratch: Path,
    dataset: str,
    control_arm: str,
) -> ArmSet:
    if arms_mode not in _BUILDERS:
        raise SystemExit(
            f"SWEBENCH_ARMS={arms_mode!r} unknown — one of solver | pass1 | matrix | solve_and_grade"
        )
    asked = _Asked(
        models=models,
        arms_mode=arms_mode,
        arm_name=arm_name,
        role=role,
        draft_count=draft_count,
        ensemble=ensemble,
        matched_compute_calls=matched_compute_calls,
        reproduction_count=reproduction_count,
        scratch=scratch,
        dataset=dataset,
        control_arm=control_arm,
    )
    return _BUILDERS[arms_mode](asked)


def _solver_arms(asked: _Asked) -> ArmSet:
    drafts = _Drafts(models=asked.models, n=asked.draft_count, max_rounds=2)
    arm = swebench_solver_arm(
        name=asked.arm_name, role=asked.role, models=drafts.models, n=drafts.n
    )
    return [arm], {arm.name: asdict(drafts)}, asked.control_arm


def _pass1_arms(asked: _Asked) -> ArmSet:
    if not asked.ensemble:
        raise SystemExit("SWEBENCH_ARMS=pass1 requires SWEBENCH_ENSEMBLE=<comma-sep models>.")
    drafts = _Drafts(models=asked.ensemble, n=len(asked.ensemble), max_rounds=2)
    arm = swebench_repair_arm(
        "n_drafts_repair_ensemble",
        models=drafts.models,
        n=drafts.n,
        max_rounds=drafts.max_rounds,
        role="full",
    )
    return [arm], {arm.name: asdict(drafts)}, arm.name


def _matrix_arms(asked: _Asked) -> ArmSet:
    _refuse_incomplete_matrix(asked)
    strong = asked.models[0]
    one = [strong]
    drafted = asked.draft_count
    gates = SemaphorePool()
    repairs = [
        ("single_draft_baseline", "baseline", _Drafts(one, 1, 1)),
        ("n_drafts_no_correction", "ablation", _Drafts(one, drafted, 1)),
        ("n_drafts_repair", "full", _Drafts(one, drafted, 2)),
        ("n_drafts_repair_ensemble", "full", _Drafts(asked.ensemble, len(asked.ensemble), 2)),
        ("baseline_matched_compute", "baseline", _Drafts(one, asked.matched_compute_calls, 1)),
    ]
    max_steps = int(os.environ.get("SWEBENCH_TOOL_STEPS", "8"))
    arms = [_drafting_arm(asked, name, role, drafts, gates) for name, role, drafts in repairs]
    arms.append(_tool_loop_arm(asked, strong, max_steps))
    parameters = {name: asdict(drafts) for name, _role, drafts in repairs}
    parameters["tool_loop_container"] = {"models": one, "max_steps": max_steps}
    is_named = asked.control_arm != asked.arm_name
    return arms, parameters, asked.control_arm if is_named else "single_draft_baseline"


def _refuse_incomplete_matrix(asked: _Asked) -> None:
    if not asked.ensemble:
        raise SystemExit(f"SWEBENCH_ARMS={asked.arms_mode} requires SWEBENCH_ENSEMBLE=...")
    if asked.matched_compute_calls <= 0:
        raise SystemExit(f"SWEBENCH_ARMS={asked.arms_mode} requires SWEBENCH_K=<int>.")


def _drafting_arm(
    asked: _Asked, name: str, role: str, drafts: _Drafts, gates: SemaphorePool
) -> Arm:
    if asked.arms_mode == "solve_and_grade":
        return swebench_solve_and_grade_arm(
            name,
            role=role,
            models=drafts.models,
            report_root=asked.scratch / "grade",
            dataset_name=asked.dataset,
            n=drafts.n,
            max_rounds=drafts.max_rounds,
            gates=gates,
        )
    return swebench_repair_arm(
        name,
        models=drafts.models,
        n=drafts.n,
        max_rounds=drafts.max_rounds,
        role=role,
        repro_k=asked.reproduction_count,
        gates=gates,
    )


def _tool_loop_arm(asked: _Asked, model: str, max_steps: int) -> Arm:
    if asked.arms_mode == "solve_and_grade":
        return container_solve_and_grade_arm(
            "tool_loop_container",
            role="ablation",
            model=model,
            report_root=asked.scratch / "grade",
            dataset_name=asked.dataset,
            max_steps=max_steps,
        )
    return container_arm("tool_loop_container", role="ablation", model=model, max_steps=max_steps)


_BUILDERS: dict[str, Callable[[_Asked], ArmSet]] = {
    "solver": _solver_arms,
    "pass1": _pass1_arms,
    "matrix": _matrix_arms,
    "solve_and_grade": _matrix_arms,
}


def preflight_models(models: list[str]) -> None:
    if not models or os.environ.get("SWEBENCH_SKIP_MODEL_PREFLIGHT", "0") == "1":
        return
    print(f"model pre-flight: pinging {len(models)} declared model(s)...", flush=True)
    dead: list[tuple[str, int | str]] = []
    for model in models:
        fault = _fault_of(model)
        if fault is None:
            print(f"  {model}: ok", flush=True)
            continue
        dead.append((model, fault))
        told = f"HTTP {fault}" if isinstance(fault, int) else fault
        print(f"  {model}: {told} — DEAD", flush=True)
    if dead:
        raise SystemExit(
            f"model pre-flight FAILED: {len(dead)} dead model(s): {dead}. "
            "Set SWEBENCH_SKIP_MODEL_PREFLIGHT=1 to override."
        )


def _fault_of(model: str) -> int | str | None:
    import httpx

    question = {"model": model, "messages": [{"role": "user", "content": "ok"}], "stream": False}
    try:
        answer = httpx.post(_PREFLIGHT_URL, json=question, timeout=_PREFLIGHT_SECONDS)
    except httpx.HTTPError as error:
        return repr(error)
    return None if answer.status_code == 200 else answer.status_code


def interleave_by_repo(ds: list[dict[str, Any]]) -> list[dict[str, Any]]:
    by_repo: defaultdict[str, list[dict[str, Any]]] = defaultdict(list)
    for instance in ds:
        by_repo[str(instance["repo"])].append(instance)
    rounds = zip_longest(*(by_repo[repo] for repo in sorted(by_repo)))
    return [instance for of_each in rounds for instance in of_each if instance is not None]
```

2. **`research/tests/swebench/test_confirmatory.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the rows, the sets of arms, the order of instances and the check of the models."""

from __future__ import annotations

import httpx
import pytest

from research.assay.oracle import EXTERNAL_GRADER, Result
from research.assay.run import CellOutcome, UsageTotals
from research.assay.suite import Arm, Case
from research.swebench.confirmatory import (
    build_arms_for_mode,
    interleave_by_repo,
    preflight_models,
    shape_row,
)
from substrate_assays.assay_format import CellSource, Verdict

_USAGE = UsageTotals(10, 5, 7, 2, True)


def _outcome(source, **fields):
    arm = Arm(name="full", build=lambda case: None, role="full")
    case = Case(case_id="a_1776_a-1", payload={}, ground_truth={"instance_id": "a__a-1"})
    return CellOutcome(arm=arm, case=case, trial=0, source=source, root="records/x", **fields)


def _result(verdict, **fields):
    return Result(
        score=0.0,
        metric="resolved",
        oracle_class=EXTERNAL_GRADER,
        replayable=False,
        verdict=verdict,
        **fields,
    )


def _arms(tmp_path, mode, **options):
    asked = {
        "models": ["strong"],
        "arm_name": "swebench_solver",
        "role": "full",
        "draft_count": 3,
        "ensemble": ["a", "b"],
        "matched_compute_calls": 9,
        "reproduction_count": 1,
        "scratch": tmp_path,
        "dataset": "d",
        "control_arm": "swebench_solver",
    }
    return build_arms_for_mode(arms_mode=mode, **{**asked, **options})


def test_the_row_of_a_run_holds_its_verdict_and_its_cost():
    result = _result(Verdict.PASS, detail="resolved", recall_at_k=0.5, full_recall_at_k=False)

    row = shape_row(
        _outcome(CellSource.RUN, result=result, usage=_USAGE, elapsed_ms=40, reproduction="other"),
        "fp",
        "run-1",
    )

    assert list(row.items()) == [
        ("arm", "full"),
        ("role", "full"),
        ("case_id", "a_1776_a-1"),
        ("trial", 0),
        ("verdict", "pass"),
        ("reason", ""),
        ("passed", True),
        ("source", "run"),
        ("detail", "resolved"),
        ("elapsed_ms", 40),
        ("root", "records/x"),
        ("config_fp", "fp"),
        ("run_id", "run-1"),
        ("prompt_tokens", 10),
        ("completion_tokens", 5),
        ("inference_ms", 7),
        ("model_calls", 2),
        ("estimated", True),
        ("reproduction", "other"),
        ("recall_at_k", 0.5),
        ("full_recall_at_k", False),
    ]


def test_the_row_of_an_old_record_holds_no_cost():
    row = shape_row(_outcome(CellSource.SALVAGE, result=_result(Verdict.FAIL)), "fp", "run-1")

    assert (row["source"], row["verdict"]) == ("salvage", "fail")
    cost = ("elapsed_ms", "prompt_tokens", "completion_tokens", "inference_ms", "model_calls")
    assert [row[key] for key in cost] == [None] * 5


@pytest.mark.parametrize(
    ("result", "reason"),
    [
        (_result(Verdict.NO_VERDICT, reason="timed_out"), "timed_out"),
        (_result(Verdict.NO_VERDICT, detail="grade reason=docker_error"), "docker_error"),
        (_result(Verdict.NO_VERDICT, detail="nothing said"), "harness_error"),
        (_result(Verdict.FAIL, detail="nothing said"), ""),
    ],
)
def test_a_cell_without_a_verdict_says_why(result, reason):
    row = shape_row(_outcome(CellSource.RUN, result=result, usage=_USAGE), "fp", "run-1")

    assert row["reason"] == reason


def test_the_row_of_a_refused_cell_names_the_firewall():
    refused = _outcome(
        CellSource.ERROR,
        exception=ValueError("shares files"),
        exception_reason="firewall_violation:grade leak",
    )

    row = shape_row(refused, "fp", "run-1")

    assert (row["verdict"], row["reason"]) == ("no_verdict", "firewall_violation")
    assert row["detail"] == "firewall_violation:grade leak: ValueError: shares files"
    assert row["estimated"] is False


def test_the_solver_mode_has_one_arm(tmp_path):
    arms, parameters, control = _arms(tmp_path, "solver")

    assert [(arm.name, arm.role) for arm in arms] == [("swebench_solver", "full")]
    assert parameters == {"swebench_solver": {"models": ["strong"], "n": 3, "max_rounds": 2}}
    assert control == "swebench_solver"


def test_the_first_pass_has_the_ensemble(tmp_path):
    arms, parameters, control = _arms(tmp_path, "pass1")

    assert [(arm.name, arm.role) for arm in arms] == [("n_drafts_repair_ensemble", "full")]
    assert parameters == {
        "n_drafts_repair_ensemble": {"models": ["a", "b"], "n": 2, "max_rounds": 2}
    }
    assert control == "n_drafts_repair_ensemble"


@pytest.mark.parametrize("mode", ["matrix", "solve_and_grade"])
def test_the_matrix_has_six_arms(tmp_path, mode):
    arms, parameters, control = _arms(tmp_path, mode)

    assert [(arm.name, arm.role) for arm in arms] == [
        ("single_draft_baseline", "baseline"),
        ("n_drafts_no_correction", "ablation"),
        ("n_drafts_repair", "full"),
        ("n_drafts_repair_ensemble", "full"),
        ("baseline_matched_compute", "baseline"),
        ("tool_loop_container", "ablation"),
    ]
    assert parameters == {
        "single_draft_baseline": {"models": ["strong"], "n": 1, "max_rounds": 1},
        "n_drafts_no_correction": {"models": ["strong"], "n": 3, "max_rounds": 1},
        "n_drafts_repair": {"models": ["strong"], "n": 3, "max_rounds": 2},
        "n_drafts_repair_ensemble": {"models": ["a", "b"], "n": 2, "max_rounds": 2},
        "baseline_matched_compute": {"models": ["strong"], "n": 9, "max_rounds": 1},
        "tool_loop_container": {"models": ["strong"], "max_steps": 8},
    }
    assert control == "single_draft_baseline"


def test_the_matrix_takes_the_control_it_is_given(tmp_path):
    _arms_built, _parameters, control = _arms(tmp_path, "matrix", control_arm="n_drafts_repair")

    assert control == "n_drafts_repair"


@pytest.mark.parametrize(
    ("mode", "options", "refusal"),
    [
        ("pass1", {"ensemble": []}, "SWEBENCH_ENSEMBLE=<comma-sep models>"),
        ("matrix", {"ensemble": []}, "SWEBENCH_ARMS=matrix requires SWEBENCH_ENSEMBLE"),
        ("matrix", {"matched_compute_calls": 0}, "SWEBENCH_ARMS=matrix requires SWEBENCH_K"),
        ("heavy", {}, "'heavy' unknown — one of solver"),
    ],
)
def test_a_mode_that_lacks_what_it_needs_stops_the_run(tmp_path, mode, options, refusal):
    with pytest.raises(SystemExit, match=refusal):
        _arms(tmp_path, mode, **options)


def test_the_instances_take_turns_by_repository():
    instances = [{"repo": repo, "id": number} for number, repo in enumerate(["b", "b", "b", "a"])]

    ordered = interleave_by_repo(instances)

    assert [instance["id"] for instance in ordered] == [3, 0, 1, 2]


def test_a_dead_model_stops_the_run_before_it_starts(monkeypatch, capsys):
    monkeypatch.delenv("SWEBENCH_SKIP_MODEL_PREFLIGHT", raising=False)

    def post(_url, json, timeout):
        if json["model"] == "gone":
            raise httpx.ConnectError("refused")
        return httpx.Response(200 if json["model"] == "well" else 404)

    monkeypatch.setattr(httpx, "post", post)

    with pytest.raises(SystemExit, match=r"2 dead model\(s\)"):
        preflight_models(["well", "absent", "gone"])

    assert capsys.readouterr().out.splitlines() == [
        "model pre-flight: pinging 3 declared model(s)...",
        "  well: ok",
        "  absent: HTTP 404 — DEAD",
        "  gone: ConnectError('refused') — DEAD",
    ]
```

### Content assertions

- `sh -c '! grep -nE "cast\(|assert " research/swebench/confirmatory.py'`
- The one import inside a function is that of the optional extra: `sh -c 'test "$(grep -cE "^ +(from|import) " research/swebench/confirmatory.py)" -eq 1'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check research/swebench/confirmatory.py research/tests/swebench/test_confirmatory.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check research/swebench/confirmatory.py research/tests/swebench/test_confirmatory.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D104,D400,E402,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,RUF006,ASYNC210,ASYNC230,ASYNC251,PT011 research/swebench/confirmatory.py research/tests/swebench/test_confirmatory.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest research/tests/swebench` returns 0

## observation contract

The tests build each mode's arms and read their names, roles and parameters, and read a whole row of each kind.

## rules

- 9: `httpx` is an optional extra, and is imported where it is used.
- 12: `zip_longest` takes one instance of each repository in turn, where positions were counted by hand.
- 13: the mode is a table of functions.
- 14: the row took 16 values, one of them a positional boolean.
- 16: an arm's settings have a type, and are written out by `asdict`; nothing is cast back from `object`.
- 19: a cell without its error or its result raises a `ValueError` that names it, where an `assert` stood.

## done criteria

No function of the module holds more than one mode.

## notes

`asyncio.TimeoutError` is `TimeoutError` since Python 3.11.

The test of the models replaces `httpx.post`, the outside world.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One module and its test, one concept.
