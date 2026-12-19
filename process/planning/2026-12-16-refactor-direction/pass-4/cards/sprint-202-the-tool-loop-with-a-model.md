---
id: 202
status: pending
phase: 4
pass_kind: observation
---

# Sprint 202 — the command of the tool loop is tested, and the loop with a real model

## scope

Two test files are created in `tests/examples/tool_loop/`: one runs the command with its flags, the other runs the loop on a live model and reads from the record that the tools gave the answer.

## prerequisites

- 010 (creates `model_responder`)
- 016 (creates `require_models`)
- 101 (creates `recorded`)
- 200 (creates the command)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `examples/tool_loop/command_line.py`, as card 200 creates it
- `tests/support/ollama_models.py`, as card 016 creates it
- `tests/support/recorded_events.py`, as card 101 creates it

## signal contract

### Emits

- none of its own; the events are the library's

### Consumes

- the files under `context_files`

### Invariants

- The second test replaces nothing of the project.

## artifact contract

### Files created

- `tests/examples/tool_loop/test_command_line.py`
- `tests/examples/tool_loop/test_real_model.py`

### Files modified

- none

### Edits

**`tests/examples/tool_loop/test_command_line.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that the command of the tool loop makes no more tool calls than it is given steps."""

import pytest

from examples.tool_loop.command_line import main
from substrate.topologies.tool_loop import ToolCall
from tests.support.recorded_events import recorded


@pytest.mark.parametrize(("max_steps", "tools"), [(1, ["add"]), (4, ["add", "mul"])])
def test_the_command_calls_tools_for_the_steps_it_is_given(tmp_path, max_steps, tools):
    exit_code = main(["--root", str(tmp_path), "--max-steps", str(max_steps)])

    assert exit_code == 0
    assert [call.tool for call in recorded(tmp_path, ToolCall)] == tools
```

**`tests/examples/tool_loop/test_real_model.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that a live model works out a sum with the calculator's tools."""

import pytest

from examples.responders import model_responder
from examples.tool_loop import ToolLoop
from examples.tool_loop.ci_configuration import TASK
from substrate.topologies.tool_loop import FinalAnswer, ToolResult
from tests.support.ollama_models import require_models
from tests.support.recorded_events import recorded

pytestmark = pytest.mark.realmodel

_MODEL = "qwen2.5:7b-instruct"


@pytest.mark.timeout(180)
async def test_the_model_answers_with_what_its_tools_gave(tmp_path):
    require_models(_MODEL)

    await ToolLoop(TASK, model=model_responder(_MODEL, seed=0)).run(tmp_path)

    results = [(result.tool, result.output) for result in recorded(tmp_path, ToolResult)]
    answers = recorded(tmp_path, FinalAnswer)
    assert ("mul", 20) in results
    assert len(answers) == 1
    assert "20" in answers[0].text
```

### Content assertions

- `grep -q "pytest.mark.realmodel" tests/examples/tool_loop/test_real_model.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/examples/tool_loop` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/examples/tool_loop` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/examples/tool_loop/test_command_line.py tests/examples/tool_loop/test_real_model.py` returns 0

## observation contract

### Input fixtures

- The command with one step and with four, and the model `qwen2.5:7b-instruct` in Ollama.

### Expected runtime signals

- `add` alone, then `add` and `mul`; from the model, a `mul` that gives 20 and a `FinalAnswer` that says so.

## rules

- 21: the one test calls `main` as `__main__.py` does; both read the record.

## done criteria

Both tests pass where the model is present, and the second is skipped, with its reason, where it is not.

## notes

The old example had no test with a real model, and the plan's gate asks for one. A probe of the library's loop on this model, seed and task gave 5, 20 and an answer that names 20. `llama3.2:1b` passed the tool a schema in place of a number, so the test does not use it.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two files, one concept.
