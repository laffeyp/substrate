---
id: 391
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 391 — the tests of the session name no tool loop

## scope

`test_session_record_turns.py` takes `FinalAnswer` from `topologies.session.events`. `test_session_declared.py` loses the test that asked whether the imports from the tool loop still resolve, because the session has none left.

## prerequisites

- 384 (the reader of a turn takes `FinalAnswer` there)
- 388 (the session uses no `tool_runner`, and the committed record is written again)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `tests/orchestration/session/test_session_record_turns.py`
- `tests/orchestration/session/test_session_declared.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Every other test of the two files stays as it is.

## artifact contract

### Files created

- none

### Files modified

- `tests/orchestration/session/test_session_record_turns.py`
- `tests/orchestration/session/test_session_declared.py`

### Edits

Line numbers are those of `c8944615`.

**`tests/orchestration/session/test_session_record_turns.py`**, line 33. Old:

```python
from topologies.session.events import ModelReply
```

New:

```python
from topologies.session.events import FinalAnswer
from topologies.session.events import ModelReply
```

Lines 43–46. Old:

```python
from topologies.session.session_vocabulary.kinds import StopReason
from substrate.topologies.tool_loop.events import FinalAnswer

_FIXTURES = Path(__file__).resolve().parents[1] / "fixtures"
```

New:

```python
from topologies.session.session_vocabulary.kinds import StopReason

_FIXTURES = Path(__file__).resolve().parents[1] / "fixtures"
```

**`tests/orchestration/session/test_session_declared.py`**, lines 30–33. Old:

```python
from support.ci_session import calculator_ci_session
from substrate.topologies.tool_loop.events import FinalAnswer, ToolCall, ToolResult
from substrate.topologies.tool_loop.tool_runner import tool_runner
from substrate.testing_support.calculator import CALCULATOR
```

New:

```python
from support.ci_session import calculator_ci_session
from substrate.testing_support.calculator import CALCULATOR
```

Lines 122–132. Old:

```python
def test_tool_loop_imports_still_resolve() -> None:
    assert callable(tool_runner)
    assert callable(tool_runner({}))
    assert (ToolCall.__name__, ToolResult.__name__, FinalAnswer.__name__) == (
        "ToolCall",
        "ToolResult",
        "FinalAnswer",
    )


async def test_declaration_equals_committed_record_under_name_map(tmp_path: Path) -> None:
```

New:

```python
async def test_declaration_equals_committed_record_under_name_map(tmp_path: Path) -> None:
```

### Content assertions

- `sh -c '! grep -nE "tool_loop|tool_runner" tests/orchestration/session/test_session_record_turns.py tests/orchestration/session/test_session_declared.py'`

### Command exit codes

- `uv run --project . ruff check tests/orchestration/session/test_session_record_turns.py tests/orchestration/session/test_session_declared.py` returns 0
- `uv run --project . ruff format --check tests/orchestration/session/test_session_record_turns.py tests/orchestration/session/test_session_declared.py` returns 0
- `uv run --project . python -m pytest tests/orchestration/session/test_session_record_turns.py tests/orchestration/session/test_session_declared.py tests/orchestration/session/test_kind_names.py -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 11: code nobody uses is deleted.
- 21: a test that asks whether an import resolves tests no behavior.

## done criteria

No file under `tests/orchestration/session/` names the old runner.

## notes

One test goes (C12). `test_tool_loop_imports_still_resolve` names `tool_runner`, the path card 388 moves the session off. Its three names are asserted elsewhere: `"ToolCall"` and `"ToolResult"` as the kinds two Triggers listen to in `test_session_topology_order.py`, and `"FinalAnswer"` as the kind a slice asks for in `test_session_producers.py`.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
