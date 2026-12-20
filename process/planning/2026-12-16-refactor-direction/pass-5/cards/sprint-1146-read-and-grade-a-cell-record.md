---
id: 1146
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 1146 — read and grade a cell record

## scope

Extract `_graded_record` in `research/assay/run.py` and use the existing `Envelope` type for its records. The fresh run reads and grades in a worker thread. The salvage branch stays intact until 1148. This is the first working stage replacing 227.

## prerequisites

- 013, 223; G's source at `3f959162` includes both.

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `research/assay/run.py`, `research/assay/oracle.py`, `research/assay/suite.py`
- `research/tests/assay/test_run_suite_with_salvage.py`
- `research/tests/assay/test_assay_report_reproduction.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- The files under `context_files`.

### Invariants

- All public signatures, defaults, result fields, token sums and reproduction selection stay unchanged.
- Existing dataclasses stay. Both salvage error handlers still cover outcome construction and reproduction projection.

## artifact contract

### Files created

- none

### Files modified

- `research/assay/run.py`

### Edits

Run every numbered action in order, including fenced commands. No command extractor replaces this sequence. Every command must exit 0. Stop on the first failure, restore the last commit and report it; do not repair source outside the card.

1. Replace the import `from collections.abc import Awaitable, Callable, Mapping, Sequence` with `from collections.abc import Awaitable, Callable, Sequence`. Remove `from typing import Any`. Replace `from research.assay.oracle import Oracle, Result` with `from research.assay.oracle import Envelope, Oracle, Result`.

2. Replace the whole `_sum_usage` function with:

```python
def _sum_usage(record: Sequence[Envelope]) -> UsageTotals:
    usages = [event["payload"] for event in record if event["kind"] == "ModelUsage"]
    return UsageTotals(
        prompt_tokens=sum(int(usage["prompt_tokens"]) for usage in usages),
        completion_tokens=sum(int(usage["completion_tokens"]) for usage in usages),
        inference_ms=sum(int(usage["wall_ms"]) for usage in usages),
        model_calls=len(usages),
        estimated=any(bool(usage.get("estimated", False)) for usage in usages),
    )
```

3. Replace the whole `project_reproduction_for_selected` function with:

```python
def project_reproduction_for_selected(record: Sequence[Envelope]) -> str:
    selected = [event["payload"] for event in record if event["kind"] == "SelectedPatch"]
    if not selected:
        return ""
    slot = int(selected[-1].get("slot", -1))
    matching = [
        event["payload"]
        for event in record
        if event["kind"] == "TestResults" and int(event["payload"].get("slot", -2)) == slot
    ]
    return str(matching[-1].get("reproduction", "")) if matching else ""
```

4. In `run_arm_on_case`, replace:

```python
    record: list[Mapping[str, Any]] = list(read_record(root))
    result = await asyncio.to_thread(oracle.grade, record, case.ground_truth)
```

with:

```python
    record, result = await asyncio.to_thread(_graded_record, root, case, oracle)
```

Insert this function immediately after `run_arm_on_case`:

```python
def _graded_record(root: Path | str, case: Case, oracle: Oracle) -> tuple[list[Envelope], Result]:
    record: list[Envelope] = list(read_record(root))
    return record, oracle.grade(record, case.ground_truth)
```

5. In the old salvage branch, replace only `events: list[Mapping[str, Any]] = list(read_record(salv))` with `events: list[Envelope] = list(read_record(salv))`.

6. Format before any lint or format check:

```sh
uv run --locked --extra dev --python 3.12 ruff format research/assay/run.py
```

7. Run the content assertion:

```sh
grep -n 'def _graded_record' research/assay/run.py
```

8. Run lint:

```sh
uv run --locked --extra dev --python 3.12 ruff check research/assay/run.py
```

9. Run format check:

```sh
uv run --locked --extra dev --python 3.12 ruff format --check research/assay/run.py
```

10. Run affected tests:

```sh
uv run --locked --extra dev --python 3.12 pytest -m "not realmodel and not swebench_harness" research/tests/assay/test_run_suite_with_salvage.py research/tests/assay/test_assay_control_plane.py research/tests/assay/test_assay_report_reproduction.py research/tests/swebench/test_confirmatory_runner_exception_scope.py research/tests/swebench/test_assay_swebench_suite.py
```

11. Commit this card alone through the normal hook:

```sh
git add research/assay/run.py
git -c core.hooksPath=.githooks commit -m "pass 5, card 1146: read and grade a cell record"
```

### Content assertions

- Action 7 finds the extracted function; it is called by `run_arm_on_case`.

### Command exit codes

- Actions 6–11 return 0; run both commands in action 11 separately and in order.

## observation contract

Action 10 runs real Topologies, grades their records and checks salvage, budgets, hooks, reproduction and the report's usage totals.

## done criteria

Record reading and grading have one callable boundary used by fresh runs. All checks pass and this stage has its own commit.

## notes

Rules 12, 14 and 18: reuse `Envelope`, `read_record`, the oracle and `asyncio.to_thread`. No new class or new dependency. 1147 consumes cell descriptions; 1148 finishes this file and supplies the isolated lint and structure checks. No full-pass suite runs here.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] Context includes source and immediate interfaces.
- [x] Emits adds no vocabulary.
- [x] Assertions and commands are concrete, ordered, and require exit 0.
- [x] Observation contract is present.
- [x] One file, one record-grading concern.
