---
id: 263
status: pending
phase: 6
pass_kind: architecture
---

# Sprint 263 — resume CLI tests drop approval_event

## scope

`tests/substrate_command_line/test_resume.py` drives resume only with `approval` (`Initial`). The `approval_event` factory (a bare `ApprovalGranted`) is a refusal case, not a second success path.

## prerequisites

- 262 (`resume.py` raises `ClickException` when the factory return is not an `Initial`).
- 081 (`tests.support.pause_resume` exports `approver`; `pause_resume_topology` already holds it).

## context_files

- `/Users/peterlaffey/Documents/Claude/Projects/Agent Orchestration/standards/python-form.md`
- `/Users/peterlaffey/Documents/Claude/Projects/Agent Orchestration/sdd-kit-3/AGENTS.md`
- `src/substrate_command_line/resume.py` as card 262 leaves it
- `tests/substrate_command_line/test_resume.py`

## signal contract

### Emits

- none — behavior-preserving for the `Initial` path

### Consumes

- the files under `context_files`

### Invariants

- `test_a_paused_run_goes_on_to_its_end_with_what_it_is_given` still reaches `RUN_FINALISED` with the same application events.
- `test_a_tailed_resume_prints_the_event_it_is_given`, `test_an_input_that_is_no_function_is_refused`, and `test_a_resume_without_an_input_is_refused` are unchanged.

## artifact contract

### Files created

- none

### Files modified

- `tests/substrate_command_line/test_resume.py`

### Edits

**Use `approver` from 081.** After 081, a second `input_producer(ApprovalGranted)` plus `includes=(pause_resume_topology,)` raises `ValueError` (two Producers, one kind). Replace the module-level topology:

Old:

```python
from tests.support.pause_resume import ApprovalGranted, pause_resume_topology

_APPROVER = input_producer(ApprovalGranted)
stages = Topology(
    producers=(_APPROVER,),
    initial=pause_resume_topology.initial,
    termination=pause_resume_topology.termination,
    includes=(pause_resume_topology,),
)
```

New:

```python
from tests.support.pause_resume import ApprovalGranted, approver, pause_resume_topology

stages = pause_resume_topology
```

Drop the unused `input_producer` and `Topology` imports if ruff reports them unused. Replace `approval()`:

Old:

```python
def approval() -> Initial[ApprovalGranted]:
    return Initial(_APPROVER, ApprovalGranted(approved=True))
```

New:

```python
def approval() -> Initial[ApprovalGranted]:
    return Initial(approver, ApprovalGranted(approved=True))
```

**Drop the success parametrize.** Replace:

```python
def approval_event() -> ApprovalGranted:
    return ApprovalGranted(approved=True)


@pytest.fixture
```

with:

```python
def not_an_initial() -> ApprovalGranted:
    return ApprovalGranted(approved=True)


@pytest.fixture
```

Replace:

```python
@pytest.mark.parametrize("given", ["approval", "approval_event"])
def test_a_paused_run_goes_on_to_its_end_with_what_it_is_given(paused: Path, given: str) -> None:
    result = _resume(paused, "--input", f"{__file__}:{given}")
```

with:

```python
def test_a_paused_run_goes_on_to_its_end_with_what_it_is_given(paused: Path) -> None:
    result = _resume(paused, "--input", f"{__file__}:approval")
```

Keep the body of that test (frames, exit, events, seq).

**C12.** The `approval_event` success case named `Runtime.resume(..., resume_event=)`, which card 262 removes. It does not go without a replacement: add after `test_an_input_that_is_no_function_is_refused`:

```python
def test_an_input_that_is_not_an_initial_is_refused(paused: Path) -> None:
    result = _resume(paused, "--input", f"{__file__}:not_an_initial")

    assert result.exit_code == EXIT_CONFIG
    assert result.stdout == f"{paused}\n"
    assert "is not an Initial" in result.stderr
```

### Content assertions

- `sh -c '! git grep -n approval_event -- tests/substrate_command_line/test_resume.py'`
- `grep -q not_an_initial tests/substrate_command_line/test_resume.py`
- `grep -q 'is not an Initial' tests/substrate_command_line/test_resume.py`

C11a on today's tree: `git grep -n approval_event -- tests/substrate_command_line/test_resume.py` exits 0 (lines 32 and 57). The first assertion therefore fails today and passes after the edit.

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/substrate_command_line/test_resume.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/substrate_command_line/test_resume.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy` returns 0
- `uv run --locked --extra dev --python 3.12 python scripts/strip_comments.py --check` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/substrate_command_line/test_resume.py -q` returns 0

## observation contract

None.

## rules

- 21: the remaining success test still runs `substrate resume` through `CliRunner` and reads the record.
- C12: the dropped parametrize case named the deleted `resume_event=` path; the new test covers the refusal card 262 added.

## done criteria

The file names no `approval_event`; resume with an `Initial` still finalises; a bare event is `EXIT_CONFIG`.

## notes

S4 overflow. Quotes `resume.py` as card 262 leaves it.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] Signal contract: none — behavior-preserving for the Initial path.
- [x] Artifact contract is gradable.
- [x] One file, one concept.
