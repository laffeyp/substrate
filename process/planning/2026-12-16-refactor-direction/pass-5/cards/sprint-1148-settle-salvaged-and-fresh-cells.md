---
id: 1148
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 1148 — settle salvaged and fresh cells

## scope

Finish `research/assay/run.py`: the two cell outcomes have named functions with complete error boundaries, and a TaskGroup owns concurrent cells. Add the caller's `is_salvageable` policy with `Path.exists` as its default. This completes the corrected target of 227.

## prerequisites

- 1147

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `research/assay/run.py`, as 1147 leaves it
- `research/assay/oracle.py`, `research/assay/suite.py`
- `research/tests/assay/test_run_suite_with_salvage.py`
- `research/tests/swebench/test_confirmatory_runner_exception_scope.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- The files under `context_files`.

### Invariants

- All public fields and defaults stay, including both existing dataclasses. The only added argument is `is_salvageable=Path.exists`.
- Completed cells append their outcome and await their hook under one lock before raising a halting error. Hooks run once per completed cell, one at a time; skipped and cancelled unfinished cells have no fabricated outcome.
- Salvage uses zero usage and elapsed time; fresh results keep their own root, usage, elapsed time and reproduction. Both outcome-construction calls stay inside their `Exception` catches. Interrupts and cancellation pass through.
- A halting error leaves the group as the original object with its cause. The group cancels and waits for remaining tasks.

## artifact contract

### Files created

- none

### Files modified

- `research/assay/run.py`

### Edits

Execute every numbered action in order. Fenced commands, content assertions and the regression are all required. Do not extract only bullet commands. Every command must exit 0. Stop at the first failure, restore the last commit and report it.

1. Replace `from collections.abc import Awaitable, Callable, Sequence` with `from collections.abc import Awaitable, Callable, Coroutine, Iterable, Sequence`. Replace `OutcomeHook = Callable[["CellOutcome"], Awaitable[None]]` with `OutcomeHook = Callable[[CellOutcome], Awaitable[None]]`; action 3 puts this alias after its class before checking imports.

2. Replace the whole `run_suite_with_salvage` and the following `_classify_or_halt` function, stopping immediately before `def verdict_for_outcome`, with:

```python
async def run_suite_with_salvage(
    suite: Suite,
    root_dir: Path | str,
    *,
    trials: int = 1,
    concurrency: int = 1,
    salvage_dir: Path | str | None = None,
    is_salvageable: Callable[[Path], bool] = Path.exists,
    budget_for_cell: Callable[[Arm, Case], PerCellBudget] | None = None,
    classify_exception: CellClassifier | None = None,
    on_outcome: OutcomeHook | None = None,
    skip: Callable[[Arm, Case, int], bool] | None = None,
) -> list[CellOutcome]:
    budget_of = budget_for_cell or _default_budget_for_cell
    classify = classify_exception or _halt_on_any_error
    gate = asyncio.Semaphore(max(1, concurrency))
    reporting = asyncio.Lock()
    outcomes: list[CellOutcome] = []

    async def settle(cell: _Cell) -> None:
        async with gate:
            budget = budget_of(cell.arm, cell.case)
            salvaged = Path(salvage_dir) / cell.name if salvage_dir else None
            if salvaged is not None and is_salvageable(salvaged):
                outcome = await _grade_again(cell, salvaged, suite.oracle, budget, classify)
            else:
                root = Path(root_dir) / cell.name
                outcome = await _run_cell(cell, root, suite.oracle, budget, classify)
            async with reporting:
                outcomes.append(outcome)
                if on_outcome is not None:
                    await on_outcome(outcome)
            if outcome.halt and outcome.exception is not None:
                raise outcome.exception

    wanted = [
        cell
        for cell in _cells(suite, trials)
        if skip is None or not skip(cell.arm, cell.case, cell.trial)
    ]
    failure = await first_failure(settle(cell) for cell in wanted)
    if failure is not None:
        raise failure
    return outcomes


def _halt_on_any_error(_error: BaseException) -> tuple[str, bool]:
    return ("unclassified_error", True)


async def first_failure(work: Iterable[Coroutine[None, None, None]]) -> Exception | None:
    try:
        async with asyncio.TaskGroup() as group:
            for piece in work:
                group.create_task(piece)
    except ExceptionGroup as failures:
        return failures.exceptions[0]
    return None


async def _grade_again(
    cell: _Cell, root: Path, oracle: Oracle, budget: PerCellBudget, classify: CellClassifier
) -> CellOutcome:
    try:
        record, result = await asyncio.to_thread(_graded_record, root, cell.case, oracle)
        return CellOutcome(
            arm=cell.arm,
            case=cell.case,
            trial=cell.trial,
            source=CellSource.SALVAGE,
            root=str(root),
            result=result,
            usage=_ZERO_USAGE,
            reproduction=project_reproduction_for_selected(record),
            budget=budget,
        )
    except Exception as error:  # noqa: BLE001 — the cell boundary: any error is classified into the report or halts the sweep
        return _failed_outcome(cell, root, budget, classify, error)


async def _run_cell(
    cell: _Cell, root: Path, oracle: Oracle, budget: PerCellBudget, classify: CellClassifier
) -> CellOutcome:
    try:
        async with asyncio.timeout(budget.time_s):
            run = await run_arm_on_case(cell.arm, cell.case, oracle, root, trial=cell.trial)
        return CellOutcome(
            arm=cell.arm,
            case=cell.case,
            trial=cell.trial,
            source=CellSource.RUN,
            root=run.root,
            result=run.result,
            usage=run.usage,
            elapsed_ms=run.elapsed_ms,
            reproduction=run.reproduction,
            budget=budget,
        )
    except Exception as error:  # noqa: BLE001 — the cell boundary: any error is classified into the report or halts the sweep
        return _failed_outcome(cell, root, budget, classify, error)


def _failed_outcome(
    cell: _Cell, root: Path, budget: PerCellBudget, classify: CellClassifier, error: Exception
) -> CellOutcome:
    reason, is_halting = classify(error)
    return CellOutcome(
        arm=cell.arm,
        case=cell.case,
        trial=cell.trial,
        source=CellSource.ERROR,
        root=str(root),
        exception=error,
        exception_reason=reason,
        halt=is_halting,
        budget=budget,
    )
```

3. Move existing complete definitions without rewriting their bodies into this exact order after the imports: `UsageTotals`, `_ZERO_USAGE`, `CaseResult`, `PerCellBudget`, `CellOutcome`, `CellClassifier`, `OutcomeHook`, `_Cell`, `cell_name`, `run_suite`, `_cells`, `run_arm_on_case`, `_graded_record`, `_sum_usage`, `project_reproduction_for_selected`, `run_suite_with_salvage`, `_default_budget_for_cell`, `_halt_on_any_error`, `first_failure`, `_grade_again`, `_run_cell`, `_failed_outcome`, `verdict_for_outcome`. This is the corrected 227 order; do not leave copies at the old positions.

4. Format before lint or checks:

```sh
uv run --locked --extra dev --python 3.12 ruff format research/assay/run.py
```

5. Run the content assertion:

```sh
sh -c 'test "$(grep -c "except Exception as" research/assay/run.py)" -eq 2 && ! grep -n "gather" research/assay/run.py'
```

6. Check the signature:

```sh
uv run --locked --extra dev --python 3.12 python -c '
import inspect
from research.assay.run import run_suite_with_salvage
assert list(inspect.signature(run_suite_with_salvage).parameters) == [
    "suite", "root_dir", "trials", "concurrency", "salvage_dir", "is_salvageable",
    "budget_for_cell", "classify_exception", "on_outcome", "skip"]
'
```

7. Run the public-interface regression from corrected 227. A malformed selected slot must be classified and reported once under both continue and halt policies:

```sh
uv run --locked --extra dev --python 3.12 python - <<'PY'
import asyncio
import tempfile
from pathlib import Path
from msgspec import Struct
from substrate import Initial, Producer, Topology
from substrate_assays.assay_format import CellSource
from research.assay.oracle import LogProjectionOracle
from research.assay.run import run_suite_with_salvage
from research.assay.suite import Arm, Case, Suite

class SelectedPatch(Struct, frozen=True):
    slot: str

async def selected(given):
    yield SelectedPatch("not-an-integer")

def must_not_run(case):
    raise AssertionError("the existing record must be salvaged")

async def check(root):
    producer = Producer(selected, (SelectedPatch,), deterministic=True)
    topology = Topology(producers=(producer,), initial=(Initial(producer, None),))
    await topology.run(root / "salvage" / "arm__case__t0")
    suite = Suite(
        name="projection", version="1", cases=(Case("case", {}, None),),
        arms=(Arm("arm", must_not_run),),
        oracle=LogProjectionOracle(extract=lambda events: None),
        primary_metric="match", null_rule="none",
    )
    for halt in (False, True):
        reported = []

        async def report(outcome):
            reported.append(outcome)

        try:
            outcomes = await run_suite_with_salvage(
                suite, root / "fresh", salvage_dir=root / "salvage",
                classify_exception=lambda error: ("bad_slot", halt), on_outcome=report,
            )
        except ValueError as error:
            assert halt and reported[0].exception is error
        else:
            assert not halt and outcomes == reported
        assert len(reported) == 1
        assert reported[0].source is CellSource.ERROR
        assert isinstance(reported[0].exception, ValueError)
        assert reported[0].exception_reason == "bad_slot"
        assert reported[0].halt is halt

with tempfile.TemporaryDirectory() as folder:
    asyncio.run(check(Path(folder)))
PY
```

8. Run lint:

```sh
uv run --locked --extra dev --python 3.12 ruff check research/assay
```

9. Run isolated lint:

```sh
uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D104,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,RUF006,ASYNC210,ASYNC230,ASYNC251,PT011 research/assay/run.py
```

10. Run format check:

```sh
uv run --locked --extra dev --python 3.12 ruff format --check research/assay
```

11. Run every affected test and structure check of corrected 227:

```sh
uv run --locked --extra dev --python 3.12 pytest -m "not realmodel and not swebench_harness" research/tests/assay/test_run_suite_with_salvage.py research/tests/assay/test_assay_control_plane.py research/tests/assay/test_assay_report_reproduction.py research/tests/swebench/test_confirmatory_runner_exception_scope.py research/tests/swebench/test_assay_swebench_suite.py tests/test_structure.py
```

12. Commit this card alone. Run these commands separately, in order:

```sh
git add research/assay/run.py
git -c core.hooksPath=.githooks commit -m "pass 5, card 1148: settle salvaged and fresh cells"
```

### Content assertions

- Actions 5 and 6 preserve corrected 227's assertions without weakening them.

### Command exit codes

- Actions 4–12 return 0. The regression in action 7 is mandatory.

## observation contract

Actions 7 and 11 run real Topologies and read records. The malformed-slot regression checks classification, hook delivery and original exception identity under both policies.

## done criteria

The file equals corrected 227 after formatting. All checks pass and this stage has its own commit.

## notes

Rules 12, 14, 19 and 20: reuse `_Cell`, `_graded_record`, `asyncio.timeout`, `TaskGroup` and the existing oracle. `first_failure` is public because 246 uses it to prepare cases. It returns the first error outside its handler so raising it preserves the cause. No full-pass suite or relaxed threshold. The new helpers are defined in this card before any command imports the module.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] Context includes source and immediate interfaces.
- [x] Emits adds no vocabulary.
- [x] All checks from corrected 227 remain, in numbered order after formatting.
- [x] Observation contract is present.
- [x] One file, one concurrent-cell settlement concern.
