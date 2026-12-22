---
id: 262
status: pending
phase: 6
pass_kind: architecture
---

# Sprint 262 — resume CLI takes only Initial

## scope

`src/substrate_command_line/resume.py` resumes only through `topology.resume` with an `Initial`. A value that is not an `Initial` raises `click.ClickException`. The `--input` help no longer names an external event. `Runtime.resume(..., resume_event=)` is gone from this file.

## prerequisites

- none

This card lands before src 010. `Runtime.resume(..., resume_event=)` still exists; this file stops calling it so whole-tree mypy (which includes `src/substrate_command_line`) stays green when 010 deletes the method.

## context_files

- `/Users/peterlaffey/Documents/Claude/Projects/Agent Orchestration/standards/python-form.md`
- `/Users/peterlaffey/Documents/Claude/Projects/Agent Orchestration/sdd-kit-3/AGENTS.md`
- `src/substrate/topology/topology.py` (`resume`)
- `src/substrate_command_line/utils.py` (`ClickException` → `EXIT_CONFIG`)
- `src/substrate_command_line/resume.py`
- `pass-6/cards/sprint-263-resume-cli-tests-drop-approval-event.md` (pytest of this file; do not run it here)

## signal contract

### Emits

- none — behavior-preserving for the `Initial` path

### Consumes

- the files under `context_files`

### Invariants

- `--input` is still required and still loads a zero-argument factory.
- `topology.resume(record_root, given)` is the only resume call.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate_command_line/resume.py`

### Edits

**Imports.** Remove:

```python
from substrate.topology.runtime import Runtime
```

Keep `Initial`, `Topology`, `RunResult`, and the rest.

**`_resume`.** Replace:

```python
def _resume(topology: Topology, record_root: Path, given: object) -> Coroutine[Any, Any, RunResult]:
    if isinstance(given, Initial):
        return topology.resume(record_root, given)
    return Runtime(record_root, persistent=True).resume(topology, resume_event=given)
```

with:

```python
def _resume(topology: Topology, record_root: Path, given: object) -> Coroutine[Any, Any, RunResult]:
    if isinstance(given, Initial):
        return topology.resume(record_root, given)
    raise click.ClickException(f"{type(given).__qualname__} is not an Initial")
```

**`--input` help.** Replace:

```python
    help="path/to/module.py:function, with no arguments: it returns the Initial to go on with, "
    "or, in the deprecated form, an external event",
```

with:

```python
    help="path/to/module.py:function, with no arguments: it returns the Initial to go on with",
```

### Content assertions

- `sh -c '! git grep -n resume_event= -- src/substrate_command_line/resume.py'`
- `sh -c '! git grep -n Runtime -- src/substrate_command_line/resume.py'`
- `sh -c '! git grep -n "deprecated form" -- src/substrate_command_line/resume.py'`
- `grep -q 'is not an Initial' src/substrate_command_line/resume.py`

C11a on today's tree: `git grep -n 'resume_event=' -- src/substrate_command_line/resume.py` exits 0 (line 42). The first assertion therefore fails today and passes after the edit.

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate_command_line/resume.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate_command_line/resume.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy` returns 0
- `uv run --locked --extra dev --python 3.12 python scripts/strip_comments.py --check` returns 0

Do not run `pytest tests/substrate_command_line/test_resume.py` on this card: that file still parametrizes `approval_event` until card 263.

## observation contract

None.

## rules

- 12: `Topology.resume` is the stay form (`T0.md`; card 010).
- 16: `ClickException` is the same refusal as `_make_input` when the factory is not a function.

## done criteria

The command takes an `Initial` or raises; it names no `Runtime` and no `resume_event`.

## notes

S4 overflow. Neither this file nor `test_resume.py` is on `CHUNKS.md`. Coverage R2: after card 010 the `resume_event=` branch raises.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] Signal contract: none — behavior-preserving for the Initial path.
- [x] Artifact contract is gradable.
- [x] One file, one concept.
