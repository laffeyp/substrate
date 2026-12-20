---
id: 229
status: pending
phase: 5
pass_kind: functional
---

# Sprint 229 — a suite is rebuilt from its cells in named steps

## scope

`_suite_from_meta_swebench` finds the arms, finds the cases and builds the suite in one body. The first two become functions.

## prerequisites

- 013 (changes the module's import), 228 (builds the report the module asks for)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `research/assay/cells.py`, as card 013 leaves it
- `research/tests/assay/test_assay_cells.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The same meta, rows and sidecar give the same suite: the arms in the order the rows name them, with the control last when no row names it, and the cases of the sidecar, or else those of the rows in their order.
- Every row written before `verdict`, `recall_at_k` or `reproduction` existed still reads.

## artifact contract

### Files created

- none

### Files modified

- `research/assay/cells.py`

### Edits

1. **`research/assay/cells.py`**. Old:

```python
    control_arm = str(meta.get("control_arm") or meta.get("arm_name") or "swebench_solver")

    observed_arms: dict[str, str] = {}
    for row in rows:
        name = str(row.get("arm", ""))
        if name and name not in observed_arms:
            observed_arms[name] = str(row.get("role", "full"))
    if control_arm not in observed_arms:
        observed_arms[control_arm] = str(meta.get("role", "full"))

    if cases_sidecar:
        cases: tuple[Case, ...] = tuple(
            Case(
                case_id=str(entry["case_id"]),
                payload={},
                ground_truth={"instance_id": str(entry.get("instance_id", entry["case_id"]))},
            )
            for entry in cases_sidecar
        )
    else:
        seen: dict[str, None] = {}
        for row in rows:
            cid = str(row.get("case_id", ""))
            if cid and cid not in seen:
                seen[cid] = None
        cases = tuple(
            Case(case_id=cid, payload={}, ground_truth={"instance_id": cid}) for cid in seen
        )
    if not cases:
        raise ValueError(
            "cannot reconstruct a SWE-bench Suite: neither .cases.json nor rows carry any case_id"
        )

    arms = tuple(Arm(name=n, role=r, build=_stub_arm_build) for n, r in observed_arms.items())
    return Suite(
        name=str(meta.get("name", "swebench")),
        version=str(meta.get("version", "0.1")),
        cases=cases,
        arms=arms,
        oracle=_stub_oracle(),
```

New:

```python
    control_arm = str(meta.get("control_arm") or meta.get("arm_name") or "swebench_solver")
    roles = _roles_by_arm(rows)
    roles.setdefault(control_arm, str(meta.get("role", "full")))
    cases = _cases_of_sidecar(cases_sidecar) or _cases_of_rows(rows)
    if not cases:
        raise ValueError(
            "cannot reconstruct a SWE-bench Suite: neither .cases.json nor rows carry any case_id"
        )
    return Suite(
        name=str(meta.get("name", "swebench")),
        version=str(meta.get("version", "0.1")),
        cases=cases,
        arms=tuple(Arm(name, _stub_arm_build, role=role) for name, role in roles.items()),
        oracle=_stub_oracle(),
```

Old:

```python
def suite_from_meta(
    meta: dict[str, Any],
```

New:

```python
def _roles_by_arm(rows: list[dict[str, Any]]) -> dict[str, str]:
    roles: dict[str, str] = {}
    for row in rows:
        name = str(row.get("arm", ""))
        if name and name not in roles:
            roles[name] = str(row.get("role", "full"))
    return roles


def _cases_of_sidecar(entries: list[dict[str, Any]]) -> tuple[Case, ...]:
    return tuple(
        _reported_case(str(entry["case_id"]), str(entry.get("instance_id", entry["case_id"])))
        for entry in entries
    )


def _cases_of_rows(rows: list[dict[str, Any]]) -> tuple[Case, ...]:
    case_ids = dict.fromkeys(
        case_id for row in rows if (case_id := str(row.get("case_id", "")))
    )
    return tuple(_reported_case(case_id, case_id) for case_id in case_ids)


def _reported_case(case_id: str, instance_id: str) -> Case:
    return Case(case_id=case_id, payload={}, ground_truth={"instance_id": instance_id})


def suite_from_meta(
    meta: dict[str, Any],
```

2. The format:

```
uv run --locked --extra dev --python 3.12 ruff format research/assay/cells.py
```

### Content assertions

- Names are converted before empty-string filtering, as in the original reader:

```sh
uv run --locked --extra dev --python 3.12 python - <<'PY'
from research.assay.cells import suite_from_meta
from substrate_assays.assay_format import SWEBENCH_ASSAY_KIND
rows = [{"arm": value, "case_id": value} for value in (0, False, None)]
rows += [{}, {"arm": "", "case_id": ""}]
suite = suite_from_meta({"assay_kind": SWEBENCH_ASSAY_KIND}, rows=rows)
assert [arm.name for arm in suite.arms] == ["0", "False", "None", "swebench_solver"]
assert [case.case_id for case in suite.cases] == ["0", "False", "None"]
assert [case.ground_truth for case in suite.cases] == [
    {"instance_id": name} for name in ("0", "False", "None")
]
PY
```

- `sh -c '! grep -nE "observed_arms|seen:" research/assay/cells.py'`
- The eight reports that are kept are still built without a difference:

```
uv run --locked --extra dev --python 3.12 python -c '
import json
from pathlib import Path
import msgspec
from research.assay.cells import report_from_cells
for path in sorted(Path("process/runs/assays").glob("*/report.json")):
    report, _ = report_from_cells(path.with_name("cells.jsonl"))
    assert json.dumps(msgspec.to_builtins(report)) == json.dumps(json.loads(path.read_text())["report"]), path
'
```

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check research/assay` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D104,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,RUF006,ASYNC210,ASYNC230,ASYNC251,PT011 research/assay` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check research/assay` returns 0
- `uv run --locked --extra dev --python 3.12 pytest research/tests/assay/test_assay_cells.py tests/test_structure.py` returns 0

## observation contract

The second content assertion reads the cells, the meta and the sidecars of eight real runs.

## rules

- 12: `dict.fromkeys` keeps the first case id, and the arm mapping keeps its first role.
- 14: the arms, the cases of a sidecar and the cases of rows are each found by one function.

## done criteria

`research/assay/` breaks no code of the standard, which the second lint command shows for the whole folder.

## notes

E5 correction, 2026-12-20: preserve conversion before filtering in both row helpers. Numeric zero, false and null were accepted as the nonempty strings `0`, `False` and `None`; only a missing key or empty string was omitted. A public `suite_from_meta` assertion covers those values and ordering, with the fallback control last.

The meta and the rows stay dicts. They are what `substrate_assays.assay_format` reads, and their keys differ with the assay and the age of the run. `caseresult_from_row` is the place where a row becomes a `CaseResult`.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One file, one concept.
