---
id: 228
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 228 — the report is built from an arm's cells

## scope

`build_report` is one function of 230 lines, which fills a class `Mid` and copies it into `ArmReport`. `arm_measures.py` gets the class `ArmCells`, which knows the cells of one arm and answers what the report asks of them. `report.py` compares two of them, and builds each `ArmReport` once.

## prerequisites

- 013 (moves the formats), 224 (`DeltaCI` and its verdicts), 1148 (`CaseResult`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `research/assay/arm_measures.py` and `research/assay/report.py`, as card 013 leaves them
- `research/assay/statistics.py`, as card 224 leaves it
- `research/assay/control_check.py`, `research/assay/suite.py`
- `research/tests/assay/test_assay_report_reproduction.py`, `test_assay_report_arm_fields.py`, `test_assay_report_unpublishable.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `ArmReport`, `RunUnpublishable` and `Report` keep their fields, in their order, so a report file is the same.
- The eight reports kept under `process/runs/assays/` are built again from their cells without a difference.
- `build_report` and `exact_mcnemar_p` take what they take today. `repro_aggregate` still gives three values in the same order.
- The bootstrap is given the same trials in the same order, with seed 0.

## artifact contract

### Files created

- none

### Files modified

- `research/assay/arm_measures.py`
- `research/assay/report.py`

### Edits

1. **`research/assay/arm_measures.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""What a report measures of one arm: its cells' verdicts, its rates and its reproductions."""

from __future__ import annotations

from collections import Counter, defaultdict
from collections.abc import Iterator, Sequence

from research.assay.run import CaseResult
from substrate_assays.assay_format import REASON_HARNESS_ERROR, Verdict

NOT_RUN = "not_run"

_REPRODUCED = "reproduced"
_RESOLVED = "resolved"
_REASON_MARKER = " reason="


class ReproductionAgreement:
    def __init__(
        self, table: dict[str, int] | None, kappa: float | None, rate: float | None
    ) -> None:
        self._table = table
        self._kappa = kappa
        self._rate = rate

    @property
    def table(self) -> dict[str, int] | None:
        return self._table

    @property
    def kappa(self) -> float | None:
        return self._kappa

    @property
    def rate(self) -> float | None:
        return self._rate

    def __iter__(self) -> Iterator[dict[str, int] | float | None]:
        return iter((self.table, self.kappa, self.rate))

    def __eq__(self, other: object) -> bool:
        if isinstance(other, ReproductionAgreement):
            return tuple(self) == tuple(other)
        return tuple(self) == other


class ArmCells:
    def __init__(self, case_ids: Sequence[str], results: Sequence[CaseResult]) -> None:
        trials: defaultdict[str, list[CaseResult]] = defaultdict(list)
        for result in results:
            trials[result.case_id].append(result)
        self.case_ids = tuple(case_ids)
        self.results = tuple(results)
        self._trials = {case_id: tuple(trials[case_id]) for case_id in case_ids}
        self._verdicts = {case_id: _cell_verdict(self._trials[case_id]) for case_id in case_ids}

    def passed(self, case_id: str) -> bool | None:
        verdict = self._verdicts[case_id]
        return verdict == Verdict.PASS if verdict in (Verdict.PASS, Verdict.FAIL) else None

    @property
    def graded(self) -> list[bool]:
        answers = [self.passed(case_id) for case_id in self.case_ids]
        return [answer for answer in answers if answer is not None]

    @property
    def verdict_counts(self) -> dict[str, int]:
        return dict(Counter(self._verdicts[case_id] for case_id in self.case_ids))

    @property
    def reason_counts(self) -> dict[str, int]:
        return dict(
            Counter(
                _failure_reason(trial)
                for case_id in self.case_ids
                for trial in self._trials[case_id]
                if trial.result.verdict is Verdict.NO_VERDICT
            )
        )

    @property
    def pass_at_1(self) -> float:
        if not self.results:
            return 0.0
        return sum(result.result.passed for result in self.results) / len(self.results)

    @property
    def mean_recall(self) -> float | None:
        return _mean(
            [
                result.result.recall_at_k
                for result in self.results
                if result.result.recall_at_k is not None
            ]
        )

    @property
    def full_recall_rate(self) -> float | None:
        return _mean(
            [
                result.result.full_recall_at_k
                for result in self.results
                if result.result.full_recall_at_k is not None
            ]
        )

    def does_meet_floor(self, floor: float) -> bool:
        return len(self.graded) / len(self.case_ids) >= floor

    def trial_passes(self) -> dict[str, list[bool]]:
        return {
            case_id: [
                trial.result.passed for trial in sorted(trials, key=lambda trial: trial.trial)
            ]
            for case_id, trials in self._trials.items()
            if trials
        }


def _cell_verdict(trials: Sequence[CaseResult]) -> str:
    if not trials:
        return NOT_RUN
    if any(trial.result.verdict is Verdict.NO_VERDICT for trial in trials):
        return Verdict.NO_VERDICT.value
    if all(trial.result.passed for trial in trials):
        return Verdict.PASS.value
    return Verdict.FAIL.value


def _failure_reason(trial: CaseResult) -> str:
    if trial.result.reason:
        return trial.result.reason
    _, marker, told = trial.result.detail.rpartition(_REASON_MARKER)
    return (told.strip() if marker else "") or REASON_HARNESS_ERROR


def _mean(values: Sequence[float]) -> float | None:
    return sum(values) / len(values) if values else None


def repro_aggregate(results: Sequence[CaseResult]) -> ReproductionAgreement:
    counts = Counter((result.reproduction, result.result.passed) for result in results)
    both = counts[_RESOLVED, True]
    resolved_only = counts[_RESOLVED, False]
    passed_only = counts[_REPRODUCED, True]
    neither = counts[_REPRODUCED, False]
    total = both + resolved_only + passed_only + neither
    if total == 0:
        return ReproductionAgreement(None, None, None)
    table = {
        "resolved_and_passed": both,
        "resolved_and_failed": resolved_only,
        "reproduced_and_passed": passed_only,
        "reproduced_and_failed": neither,
    }
    rate = (both + neither) / total
    by_chance = (
        (both + resolved_only) * (both + passed_only)
        + (passed_only + neither) * (resolved_only + neither)
    ) / (total * total)
    if abs(1.0 - by_chance) < 1e-12:
        return ReproductionAgreement(table, None, rate)
    return ReproductionAgreement(table, (rate - by_chance) / (1.0 - by_chance), rate)
```

2. **`research/assay/report.py`**. Everything above the class `ArmReport`. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Builds a suite's per-arm report: pass rates, usage, and paired statistics against control."""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field

from research.assay.arm_measures import ArmCells, repro_aggregate
from research.assay.control_check import PASS, ControlRanCheck, check_control_ran
from research.assay.run import CaseResult
from research.assay.statistics import DeltaCI, benjamini_hochberg, bootstrap_delta_pass_k
from research.assay.suite import Arm, Suite
from substrate_assays.assay_format import Verdict


def exact_mcnemar_p(b: int, c: int) -> float:
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    tail = sum(math.comb(n, i) for i in range(k + 1)) * (0.5**n)
    return min(1.0, 2.0 * tail)


```

3. The three classes `ArmReport`, `RunUnpublishable` and `Report` stay as they are. From `def build_report(` to the end of the file, everything is replaced. New:

```python
class _Comparison:
    def __init__(
        self, control_only: int, arm_only: int, n_paired: int, interval: DeltaCI
    ) -> None:
        self._control_only = control_only
        self._arm_only = arm_only
        self._n_paired = n_paired
        self._interval = interval

    @property
    def control_only(self) -> int:
        return self._control_only

    @property
    def arm_only(self) -> int:
        return self._arm_only

    @property
    def n_paired(self) -> int:
        return self._n_paired

    @property
    def interval(self) -> DeltaCI:
        return self._interval


def build_report(
    suite: Suite,
    results: Sequence[CaseResult],
    *,
    model_ensemble_id: str = "",
    split_id: str = "",
    graded_rate_floor: float | None = None,
) -> Report:
    floor = None if graded_rate_floor is None else float(graded_rate_floor)
    check = check_control_ran(results, suite)
    case_ids = [case.case_id for case in suite.cases]
    cells = {
        arm.name: ArmCells(case_ids, [result for result in results if result.arm == arm.name])
        for arm in suite.arms
    }
    comparisons = (
        _comparisons(suite, cells, floor=1.0 if floor is None else floor)
        if check.state == PASS
        else {}
    )
    significant = _significant_arms(comparisons)
    arms = tuple(
        _arm_report(
            arm,
            cells[arm.name],
            comparisons.get(arm.name),
            is_significant=arm.name in significant,
            model_ensemble_id=model_ensemble_id,
            split_id=split_id,
        )
        for arm in suite.arms
    )
    return Report(
        suite=suite.name,
        version=suite.version,
        primary_metric=suite.primary_metric,
        control_arm=suite.control_arm,
        null_rule=suite.null_rule,
        control_check=check,
        arms=arms,
        unpublishable=() if floor is None else _below_floor(arms, floor),
    )


def _comparisons(
    suite: Suite, cells: Mapping[str, ArmCells], *, floor: float
) -> dict[str, _Comparison]:
    if suite.control_arm is None or not cells[suite.control_arm].does_meet_floor(floor):
        return {}
    control = cells[suite.control_arm]
    return {
        name: _compare(arm, control, suite)
        for name, arm in cells.items()
        if name != suite.control_arm and arm.does_meet_floor(floor)
    }


def _compare(arm: ArmCells, control: ArmCells, suite: Suite) -> _Comparison:
    answers = [(control.passed(case_id), arm.passed(case_id)) for case_id in arm.case_ids]
    return _Comparison(
        control_only=answers.count((True, False)),
        arm_only=answers.count((False, True)),
        n_paired=sum(1 for answer in answers if None not in answer),
        interval=bootstrap_delta_pass_k(
            arm.trial_passes(),
            control.trial_passes(),
            k=suite.pass_k,
            margin=suite.equivalence_margin,
            seed=0,
        ),
    )


def _significant_arms(comparisons: Mapping[str, _Comparison]) -> set[str]:
    rejected = benjamini_hochberg(
        [comparison.interval.p_two_sided for comparison in comparisons.values()], alpha=0.05
    )
    return {name for name, is_rejected in zip(comparisons, rejected, strict=True) if is_rejected}


def _arm_report(
    arm: Arm,
    cells: ArmCells,
    comparison: _Comparison | None,
    *,
    is_significant: bool,
    model_ensemble_id: str,
    split_id: str,
) -> ArmReport:
    graded = cells.graded
    passes = sum(graded)
    n_attempted = len(cells.case_ids)
    n_no_verdict = cells.verdict_counts.get(Verdict.NO_VERDICT, 0)
    usages = [result.usage for result in cells.results]
    model_calls = sum(usage.model_calls for usage in usages)
    reproduction = repro_aggregate(cells.results)
    paired = comparison if comparison is not None and comparison.n_paired else None
    interval = comparison.interval if comparison is not None else None
    return ArmReport(
        arm=arm.name,
        role=arm.role,
        n_cases=len(graded),
        passes=passes,
        pass_rate=passes / len(graded) if graded else 0.0,
        pass_at_1=cells.pass_at_1,
        complete=len(graded) == n_attempted,
        delta_vs_control=(paired.arm_only - paired.control_only) / paired.n_paired
        if paired
        else None,
        discordant_control_only=paired.control_only if paired else None,
        discordant_arm_only=paired.arm_only if paired else None,
        p_value=exact_mcnemar_p(paired.control_only, paired.arm_only) if paired else None,
        delta_pass_k=interval.delta if interval else None,
        ci_low=interval.ci_low if interval else None,
        ci_high=interval.ci_high if interval else None,
        bootstrap_p=interval.p_two_sided if interval else None,
        equivalence=interval.verdict if interval else None,
        fdr_significant=is_significant if interval else None,
        completion_tokens=sum(usage.completion_tokens for usage in usages),
        elapsed_ms=sum(result.elapsed_ms for result in cells.results),
        inference_ms=sum(usage.inference_ms for usage in usages),
        model_calls=model_calls,
        estimated_usage=any(usage.estimated for usage in usages),
        model_ensemble_id=model_ensemble_id,
        split_id=split_id,
        repro_2x2=reproduction.table,
        repro_kappa=reproduction.kappa,
        repro_agreement_rate=reproduction.rate,
        resolve_per_call=passes / model_calls if model_calls > 0 else None,
        mean_recall_at_k=cells.mean_recall,
        full_recall_at_k_rate=cells.full_recall_rate,
        n_attempted=n_attempted,
        n_no_verdict=n_no_verdict,
        graded_rate=(n_attempted - n_no_verdict) / n_attempted,
        verdict_counts=cells.verdict_counts,
        reason_counts=cells.reason_counts,
    )


def _below_floor(arms: Sequence[ArmReport], floor: float) -> tuple[RunUnpublishable, ...]:
    return tuple(
        RunUnpublishable(
            arm=arm.arm,
            graded_rate=arm.graded_rate,
            threshold=floor,
            reason=(
                f"graded {arm.n_attempted - arm.n_no_verdict} of {arm.n_attempted} attempted "
                f"cells ({arm.graded_rate:.3f}) below pre-registered floor "
                f"{floor:.3f} — {arm.n_no_verdict} cells carried NO_VERDICT; run is not "
                "confirmatory."
            ),
        )
        for arm in arms
        if arm.graded_rate < floor
    )
```

4. The format:

```
uv run --locked --extra dev --python 3.12 ruff format research/assay/arm_measures.py research/assay/report.py
```

### Content assertions

- The explicit agreement type retains three-value unpacking and value equality: `uv run --locked --extra dev --python 3.12 python -c 'from research.assay.arm_measures import ReproductionAgreement; value = ReproductionAgreement(None, None, None); table, kappa, rate = value; assert (table, kappa, rate) == (None, None, None); assert value == ReproductionAgreement(None, None, None); assert value == (None, None, None)'`
- `sh -c '! git grep -nwE "Mid|cell_passed|arm_trial_bools|extract_reason" -- research'`
- Every report that is kept is built again without a difference:

```
uv run --locked --extra dev --python 3.12 python -c '
import json
from pathlib import Path
import msgspec
from research.assay.cells import report_from_cells
kept = sorted(Path("process/runs/assays").glob("*/report.json"))
assert len(kept) == 8
for path in kept:
    report, meta = report_from_cells(path.with_name("cells.jsonl"))
    stored = json.loads(path.read_text())
    assert json.dumps(msgspec.to_builtins(report)) == json.dumps(stored["report"]), path
    assert meta == stored["meta"], path
'
```

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check research/assay` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D104,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,RUF006,ASYNC210,ASYNC230,ASYNC251,PT011 research/assay/arm_measures.py research/assay/report.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check research/assay` returns 0
- `uv run --locked --extra dev --python 3.12 pytest -m "not realmodel and not swebench_harness" research/tests/assay/test_assay_report_reproduction.py research/tests/assay/test_assay_report_arm_fields.py research/tests/assay/test_assay_report_unpublishable.py research/tests/assay/test_assay_control_plane.py research/tests/assay/test_assay_cells.py research/tests/assay/test_assay_grader_error_and_qualifiers.py research/tests/assay/test_assay_stats.py research/tests/swebench/test_assay_swebench_matrix.py tests/test_structure.py` returns 0

## observation contract

The second content assertion builds the reports of eight real runs, two of them with six arms over 300 cases, and compares each with the file the run left, key for key and in order. In all eight the control's records are gone, so none holds a delta. The tests give the deltas, with McNemar's p, the interval and the verdict.

## rules

- 11: which trials make a cell, and what a cell's verdict is, is known to `ArmCells` alone.
- 14: comparing, correcting for many comparisons, reporting an arm and naming the arms below the floor are each one function.
- 15: `ArmCells` is complete when it is built, and joins an arm's results with what is asked of them.
- 16: `Mid` held every fact of `ArmReport` a second time. The delta is worked out from the pairs that differ, where four counters were kept.

## done criteria

`build_report` names its steps, and no fact of an arm is held twice.

## notes

E5 correction, 2026-12-20: the new agreement and internal comparison have explicit constructors and read-only properties. Agreement iteration preserves existing callers' three-value unpacking; its explicit equality preserves the later reproduction tests and old tuple-value comparison. `_Comparison` is internal working state, not a serialized record, and no consumer needs Struct behavior. The existing report records and all checks remain unchanged.

`cell_passed`, `arm_trial_bools`, `extract_reason` and `Mid` were steps of `build_report`, and nothing else called them.

The delta is `(arm_only - control_only) / n_paired`: a pair on which both agree adds the same to each side.

The floor is made a float once, because a meta file may hold a whole number, and the report writes it as a float. Card 233 tests it.

`graded_rate` counts a cell that never ran among the graded ones, because only `NO_VERDICT` is taken away. It does so today, and the reports that are kept were written so.

The three report classes keep their `@dataclass` until the annotations come out, after pass 6.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two files, one concept.
