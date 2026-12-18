# Sprint 252 — finish the command-line and failure-surfacing tests

---
id: 252
status: pending
phase: 1
pass_kind: architecture
---

## scope

Bring `tests/command_line/test_command_line.py` and `tests/command_line/test_failure_surfacing.py` to the form: each imports the exit codes from `substrate.cli.utils` in place of `substrate.cli._common`, and each opens with one plain sentence.

## prerequisites

- The cli-tools card (101–140) that turns `src/substrate/cli/_common.py` into `src/substrate/cli/utils.py`.

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, sections "Imports of `_support` outside the library" and "Docstrings (rule 8)"
- `src/substrate/cli/utils.py`
- `tests/command_line/test_command_line.py`
- `tests/command_line/test_failure_surfacing.py`

## signal contract

### Emits

none — behavior-preserving

### Consumes

- the context files

### Invariants

- No test is added, removed, skipped or weakened.
- The function `_common` inside the string `_VALIDATE_MODULE` (line 360 of `test_command_line.py`) stays.

## artifact contract

### Files created

none

### Files modified

- `tests/command_line/test_command_line.py`
- `tests/command_line/test_failure_surfacing.py`

### Edits

1. `tests/command_line/test_command_line.py`, lines 3–4. Old:

```python
"""CLI tests (design §5; F-CLI-1..6): the commands run end to end over a real run record through
Click's CliRunner, asserting the documented output shapes and exit codes (§5.1)."""
```

New:

```python
"""Tests the substrate command line end to end over real run records through Click's CliRunner."""
```

2. `tests/command_line/test_command_line.py`, line 14. Old:

```python
from substrate.cli._common import (
```

New:

```python
from substrate.cli.utils import (
```

3. `tests/command_line/test_failure_surfacing.py`, lines 3–8. Old:

```python
"""CLI surfaces authoring failures + clean inspect errors (review #19 DX-1, CLI-1).

A run that finalises while Producers/inputs/predicates failed must LOOK broken to the author
(a WARNING line, and a nonzero exit under --strict); a bad inspect ref must be a clean [config]
error, not a raw traceback.
"""
```

New:

```python
"""Tests that the CLI flags a run with failures and reports a bad inspect reference cleanly."""
```

4. `tests/command_line/test_failure_surfacing.py`, line 20. Old:

```python
from substrate.cli._common import EXIT_FAILED, EXIT_OK
```

New:

```python
from substrate.cli.utils import EXIT_FAILED, EXIT_OK
```

### Content assertions

Each line exits 0.

```sh
grep -Fq '"""Tests the substrate command line end to end over real run records through' tests/command_line/test_command_line.py
grep -Fxq 'from substrate.cli.utils import (' tests/command_line/test_command_line.py
grep -Fxq '"""Tests that the CLI flags a run with failures and reports a bad inspect reference cleanly."""' tests/command_line/test_failure_surfacing.py
grep -Fxq 'from substrate.cli.utils import EXIT_FAILED, EXIT_OK' tests/command_line/test_failure_surfacing.py
sh -c '! grep -q "substrate\.cli\._common" tests/command_line/test_command_line.py tests/command_line/test_failure_surfacing.py'
```

### Command exit codes

Each line exits 0.

```sh
uv run --locked --extra dev --python 3.12 ruff check tests/command_line/test_command_line.py tests/command_line/test_failure_surfacing.py
uv run --locked --extra dev --python 3.12 ruff format --check tests/command_line/test_command_line.py tests/command_line/test_failure_surfacing.py
uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml tests/command_line/test_command_line.py tests/command_line/test_failure_surfacing.py
uv run --locked --extra dev --python 3.12 pytest tests/command_line/test_command_line.py tests/command_line/test_failure_surfacing.py
```

## done criteria

Neither file names `substrate.cli._common`, each opens with its sentence, and both pass.

## notes

`test_command_line.py` imports `EXIT_CONFIG`, `EXIT_FAILED`, `EXIT_OK` and `EXIT_PAUSED`; lines 15–19 do not change.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] No signal tag is named.
- [x] Assertions and commands run as written.
- [x] Not a functional or observation card; no observation contract is needed.
- [x] At most two files, one concept.
