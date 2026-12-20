---
id: 122
status: pending
phase: 4
pass_kind: observation
---

# Sprint 122 — a real model argues both sides of the debate

## scope

`tests/examples/debate/test_real_model.py` is created. It runs the debate through `main()` on a live Ollama model and reads from the record that both sides spoke and that no turn repeats another.

## prerequisites

- 016 (creates `tests/support/ollama_models.py`)
- 101 (creates `tests/support/recorded_events.py`)
- 120 (creates the command line)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `tests/examples/test_real_model_demos.py`, `test_debate_progresses_without_echo`
- `tests/support/ollama_models.py`, as card 016 creates it

## signal contract

### Emits

- none; the events are those of the debate the test runs

### Consumes

- the files under `context_files`

### Invariants

- The test skips itself when Ollama or the model is absent.

## artifact contract

### Files created

- `tests/examples/debate/test_real_model.py`

### Files modified

- none

### Edits

**`tests/examples/debate/test_real_model.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests on a live model that both sides of the debate speak and no turn repeats another."""

import pytest

from examples.conversation import Turn
from examples.debate.command_line import main
from tests.support.ollama_models import require_models
from tests.support.recorded_events import recorded

MODEL = "qwen2.5:7b-instruct"


@pytest.mark.realmodel
@pytest.mark.timeout(240)
def test_the_debate_moves_on_without_echo(tmp_path):
    require_models(MODEL)

    assert main(["--root", str(tmp_path / "run"), "--model", MODEL, "--rounds", "2"]) == 0

    turns = recorded(tmp_path / "run", Turn)
    assert [turn.speaker for turn in turns] == [1, 2, 1, 2]
    assert len({turn.text for turn in turns}) == len(turns)
    assert not any(turn.text.startswith("stub[") for turn in turns)
```

### Content assertions

- `grep -q "pytest.mark.realmodel" tests/examples/debate/test_real_model.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/examples/debate/test_real_model.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/examples/debate/test_real_model.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/examples/debate/test_real_model.py` returns 0

## observation contract

### Input fixtures

- `qwen2.5:7b-instruct` in the local Ollama.

### Expected runtime signals

- Four `Turn`, speakers 1, 2, 1, 2, with four different texts, none of them a stand-in's.

## rules

- 21: the model is asked through the example's own command line, and the claim is read from the record.

## done criteria

The test passes where the model is, and skips with its reason where it is not.

## notes

Every text of the debate's stand-ins begins `stub[`, so the last assertion fails when `--model` is not obeyed. That the Responder asks the model it was given the name of is tested in card 145.

This is the debate's real-model walkthrough, which the plan's gate asks for. The old test in `test_real_model_demos.py` stands until the closing group removes the file.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One file, one concept.
