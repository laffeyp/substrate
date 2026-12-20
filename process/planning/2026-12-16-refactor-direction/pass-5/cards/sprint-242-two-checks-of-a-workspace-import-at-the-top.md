---
id: 242
status: pending
phase: 5
pass_kind: functional
---

# Sprint 242 — two checks of a workspace import at the top

## scope

`assay_container_smoke.py` and `assay_workspace_gate.py` lose the line that changes the path, and import at the top. The gate finds its instance with `find_instance`.

## prerequisites

- 239 (the helpers, and why the line is not needed)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `research/scripts/assay_container_smoke.py`
- `research/scripts/assay_workspace_gate.py`
- `research/scripts/utils.py`, as card 239 makes it

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Each script makes the same checks, prints the same lines and ends with the same exit codes: 0 and 3, and for the gate also 2.

## artifact contract

### Files created

- none

### Files modified

- `research/scripts/assay_container_smoke.py`
- `research/scripts/assay_workspace_gate.py`

### Edits

1. **`research/scripts/assay_container_smoke.py`**. Old:

```python
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from research.swebench.container import ContainerWorkspace  # noqa: E402

IID = "pallets__flask-4045"
```

New:

```python
import sys

from research.swebench.container import ContainerWorkspace

IID = "pallets__flask-4045"
```

2. **`research/scripts/assay_workspace_gate.py`**. Old:

```python
from datasets import load_dataset

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from research.swebench.harness import grade_patch  # noqa: E402
from research.swebench.workspace import host_clone, workspace_diff  # noqa: E402

IID = "pallets__flask-4045"


def main() -> None:
    inst = next(
        x
        for x in load_dataset("princeton-nlp/SWE-bench_Lite", split="test")
        if x["instance_id"] == IID
    )
```

New:

```python
from datasets import load_dataset

from research.scripts.utils import LITE, find_instance
from research.swebench.harness import grade_patch
from research.swebench.workspace import host_clone, workspace_diff

IID = "pallets__flask-4045"


def main() -> None:
    inst = find_instance(load_dataset(LITE, split="test"), IID)
```

Old:

```python
        report_root=Path("process/runs/assays/ws_gate"),
        dataset_name="princeton-nlp/SWE-bench_Lite",
    )
```

New:

```python
        report_root=Path("process/runs/assays/ws_gate"),
        dataset_name=LITE,
    )
```

3. The format:

```
uv run --locked --extra dev --python 3.12 ruff format research/scripts/assay_container_smoke.py research/scripts/assay_workspace_gate.py
```

### Content assertions

- `sh -c '! grep -nE "sys\.path|E402" research/scripts/assay_container_smoke.py research/scripts/assay_workspace_gate.py'`
- Both load, with a stand-in for `datasets`:

```
uv run --locked --extra dev --python 3.12 python -c '
import runpy, sys, types
sys.modules["datasets"] = types.SimpleNamespace(load_dataset=None)
for name in ("assay_container_smoke", "assay_workspace_gate"):
    assert callable(runpy.run_path(f"research/scripts/{name}.py")["main"])
'
```

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check research/scripts` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D104,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,RUF006,ASYNC210,ASYNC230,ASYNC251,PT011 research/scripts/assay_container_smoke.py research/scripts/assay_workspace_gate.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check research/scripts` returns 0

## observation contract

Each script is a check that needs Docker, and belongs to a person. The second content assertion shows that they load.

## rules

- 9: the imports are at the top.
- 12: `find_instance` and `LITE` are shared with two more scripts.

## done criteria

Neither script changes the path.

## notes

Each `main` is one list of checks told in order, and stays as it is.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two files, one concept.
