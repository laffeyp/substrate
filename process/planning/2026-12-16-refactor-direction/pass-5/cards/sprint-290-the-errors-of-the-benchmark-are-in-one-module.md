---
id: 290
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 290 — the errors of the benchmark are in one module

## scope

`research/swebench/errors.py` becomes `research/swebench/exceptions.py`, and `FirewallViolationError` comes into it from `solver/firewall.py`. Every importer follows in the same commit, and nothing stays at either old place.

## prerequisites

- 261, 266 (name the errors, and add one)
- 265, 274, 278, 281 (leave the importers as this card quotes them)
- 289 (the last card before this one; this card runs last of the group)

## context_files

- `../standards/python-form.md`, rule 6
- `../sdd-kit-3/AGENTS.md`
- `research/swebench/errors.py`, as card 266 leaves it
- `research/swebench/solver/firewall.py`, as card 265 leaves it
- `research/swebench/confirmatory.py`, as card 281 leaves it
- `research/tests/swebench/solver/test_swebench_firewall_parser.py`, as card 286 leaves it

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Every class keeps its name, its base, its reason and its text.
- `firewall_check` and `refuse_unscreened` stay in `solver/firewall.py`, where the scripts find `firewall_check`.

## artifact contract

### Files created

- `research/swebench/exceptions.py`, by `git mv` from `research/swebench/errors.py`

### Files modified

- `research/swebench/solver/firewall.py`, `research/swebench/confirmatory.py`
- `research/tests/swebench/solver/test_swebench_firewall_parser.py`
- by the commands of step 1: `research/swebench/solver/applier.py`, `research/tests/swebench/solver/test_swebench_solver.py` and `research/tests/swebench/test_assay_swebench_matrix.py`

### Edits

1. The move and the imports, from the root of the repository:

```
git mv research/swebench/errors.py research/swebench/exceptions.py
git grep -lz 'research\.swebench\.errors' -- '*.py' |
  xargs -0 perl -pi -e 's/\bresearch\.swebench\.errors\b/research.swebench.exceptions/g'
perl -pi -e 's/^from research\.swebench\.solver\.firewall import FirewallViolationError$/from research.swebench.exceptions import FirewallViolationError/' research/tests/swebench/solver/test_swebench_solver.py research/tests/swebench/test_assay_swebench_matrix.py
```

2. **`research/swebench/exceptions.py`**. Old:

```python
"""Exception types for Docker, git and harness failures, each with the reason a report gives."""
```

New:

```python
"""The errors of the SWE-bench run: failures with a report's reason, and what is refused."""
```

Old:

```python
class RefusedEditError(Exception):
    pass


__all__ = [
    "ContainerCrashedError",
    "DockerDaemonError",
    "GitOperationFailedError",
```

New:

```python
class RefusedEditError(Exception):
    pass


class FirewallViolationError(ValueError):
    def __init__(self, instance_id: str, reason: str) -> None:
        super().__init__(f"instance {instance_id} fails the firewall: {reason}")
        self.instance_id = instance_id
        self.reason = reason


__all__ = [
    "ContainerCrashedError",
    "DockerDaemonError",
    "FirewallViolationError",
    "GitOperationFailedError",
```

3. **`research/swebench/solver/firewall.py`**. Old:

```python
from research.swebench.utils import added_files
```

New:

```python
from research.swebench.exceptions import FirewallViolationError
from research.swebench.utils import added_files
```

The class goes, with the two empty lines after it:

```python
class FirewallViolationError(ValueError):
    def __init__(self, instance_id: str, reason: str) -> None:
        super().__init__(f"instance {instance_id} fails the firewall: {reason}")
        self.instance_id = instance_id
        self.reason = reason


```

Old:

```python
__all__ = ["FirewallViolationError", "firewall_check", "refuse_unscreened"]
```

New:

```python
__all__ = ["firewall_check", "refuse_unscreened"]
```

4. **`research/swebench/confirmatory.py`**, as step 1 leaves it. Old:

```python
from research.swebench.exceptions import SwebenchRunnerError
```

New:

```python
from research.swebench.exceptions import FirewallViolationError, SwebenchRunnerError
```

The line goes:

```python
from research.swebench.solver.firewall import FirewallViolationError
```

5. **`research/tests/swebench/solver/test_swebench_firewall_parser.py`**. Old:

```python
from research.swebench.solver.firewall import (
    FirewallViolationError,
    firewall_check,
    refuse_unscreened,
)
```

New:

```python
from research.swebench.exceptions import FirewallViolationError
from research.swebench.solver.firewall import firewall_check, refuse_unscreened
```

### Content assertions

- `test ! -e research/swebench/errors.py`
- `sh -c '! git grep -nE "swebench[./]errors" -- "*.py" "*.md" "*.toml" ":(exclude)process"'`
- Every error of the package is defined in its one module:

```
uv run --locked --extra dev --python 3.12 python -c '
import ast
from pathlib import Path
from research.swebench import exceptions
from research.swebench.solver import firewall
defined = {
    path.name
    for path in Path("research/swebench").rglob("*.py")
    for node in ast.walk(ast.parse(path.read_text()))
    if isinstance(node, ast.ClassDef) and node.name.endswith("Error")
}
assert defined == {"exceptions.py"}, defined
assert "FirewallViolationError" in exceptions.__all__
assert "FirewallViolationError" not in firewall.__all__
'
```

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check research` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check research` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D104,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,RUF006,ASYNC210,ASYNC230,ASYNC251,PT011 research/swebench/exceptions.py research/swebench/solver/firewall.py research/swebench/solver/applier.py research/tests/swebench` returns 0
- `uv run --locked --extra dev --python 3.12 pytest research/tests/swebench` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 6: the errors of a package live in its `exceptions.py`.

## done criteria

No module of `research/swebench/` but `exceptions.py` defines an error.

## notes

No document names either old path. `docs/swebench/swebench-close-the-loop-roadmap.md` names the class `FirewallViolation` at places the code left long ago; it is a dated plan and stays.

`solver/` has one error, and it is raised for two modules of the package and read by a third outside `solver/`, so it stands in the package's module and not in one of `solver/`.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One module moves with the one class that stood outside it, one concept.
