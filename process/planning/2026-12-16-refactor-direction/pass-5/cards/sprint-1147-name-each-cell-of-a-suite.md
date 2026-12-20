---
id: 1147
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 1147 — name each cell of a suite

## scope

Give each arm/case/trial combination a `_Cell` with a visible constructor and read-only properties. `run_suite` uses those named fields and `cell_name`. The salvage runner stays working in its old form until 1148.

## prerequisites

- 1146

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `research/assay/run.py`, as 1146 leaves it
- `research/assay/suite.py`
- `research/tests/assay/test_assay_control_plane.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- The files under `context_files`.

### Invariants

- `run_suite` keeps its signature and arm/case/trial order. Folder names stay `arm__case__tN`.
- `UsageTotals`, `CaseResult`, `CellOutcome` and `PerCellBudget` keep all fields and defaults. No dataclass is added or removed.

## artifact contract

### Files created

- none

### Files modified

- `research/assay/run.py`

### Edits

Execute every numbered action in order, including fenced commands. Every command must exit 0. Stop at a failure, restore the last commit and report it.

1. Immediately before `async def run_suite`, insert:

```python
class _Cell:
    def __init__(self, arm: Arm, case: Case, trial: int) -> None:
        self._arm = arm
        self._case = case
        self._trial = trial

    @property
    def arm(self) -> Arm:
        return self._arm

    @property
    def case(self) -> Case:
        return self._case

    @property
    def trial(self) -> int:
        return self._trial

    @property
    def name(self) -> str:
        return cell_name(self.arm.name, self.case.case_id, self.trial)


def cell_name(arm: str, case_id: str, trial: int) -> str:
    return f"{arm}__{case_id}__t{trial}"
```

2. Replace the whole old `run_suite` (its `base`, `results`, three nested loops and final `return results`) with:

```python
async def run_suite(suite: Suite, root_dir: Path | str, *, trials: int = 1) -> list[CaseResult]:
    base = Path(root_dir)
    return [
        await run_arm_on_case(
            cell.arm, cell.case, suite.oracle, base / cell.name, trial=cell.trial
        )
        for cell in _cells(suite, trials)
    ]


def _cells(suite: Suite, trials: int) -> list[_Cell]:
    return [
        _Cell(arm, case, trial)
        for arm in suite.arms
        for case in suite.cases
        for trial in range(trials)
    ]
```

3. Format before checking:

```sh
uv run --locked --extra dev --python 3.12 ruff format research/assay/run.py
```

4. Run the content assertion:

```sh
uv run --locked --extra dev --python 3.12 python -c 'from research.assay.run import cell_name; assert cell_name("arm", "case", 2) == "arm__case__t2"'
```

5. Run lint:

```sh
uv run --locked --extra dev --python 3.12 ruff check research/assay/run.py
```

6. Run format check:

```sh
uv run --locked --extra dev --python 3.12 ruff format --check research/assay/run.py
```

7. Run affected tests:

```sh
uv run --locked --extra dev --python 3.12 pytest -m "not realmodel and not swebench_harness" research/tests/assay/test_assay_control_plane.py research/tests/assay/test_run_suite_with_salvage.py research/tests/assay/test_assay_report_reproduction.py research/tests/swebench/test_assay_swebench_suite.py
```

8. Commit this card alone; run these two commands separately, in order:

```sh
git add research/assay/run.py
git -c core.hooksPath=.githooks commit -m "pass 5, card 1147: name each cell of a suite"
```

### Content assertions

- Action 4 checks the public folder-name function.

### Command exit codes

- Actions 3–8 return 0.

## observation contract

Action 7 runs the deterministic paired suite and checks its results, usage and report. The salvage runner's tests still pass before its separate change.

## done criteria

The sequential suite uses named cell fields and keeps the same results and paths. Checks pass and this stage has its own commit.

## notes

Rules 12, 15, 16 and 17: `_Cell` binds the existing `Arm`, `Case` and trial; `name` is derived rather than stored. No tuple unpacking or generated constructor. The old salvage runner still has its local variable `cell_name`; it does not call the new public function until 1148 replaces that runner. No transition alias is needed.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] Context includes source and immediate interfaces.
- [x] Emits adds no vocabulary.
- [x] Assertions and commands are concrete, ordered, and require exit 0.
- [x] Observation contract is present.
- [x] One file, one cell-description concern.
