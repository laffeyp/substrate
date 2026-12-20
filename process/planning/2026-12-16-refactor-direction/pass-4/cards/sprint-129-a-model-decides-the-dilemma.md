---
id: 129
status: pending
phase: 4
pass_kind: observation
---

# Sprint 129 — a real model decides the prisoner's dilemma

## scope

`tests/examples/prisoners_dilemma/test_real_model.py` is created. It runs the dilemma through `main()` on a live Ollama model and reads from the record that both prisoners decided.

## prerequisites

- 016 (creates `tests/support/ollama_models.py`)
- 101 (creates `tests/support/recorded_events.py`)
- 127 (creates the command line, after the menu of card 126)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `tests/examples/test_real_model_demos.py`, `test_pd_real_decision_on_record`
- `tests/support/ollama_models.py`, as card 016 creates it

## signal contract

### Emits

- none; the events are those of the dilemma the test runs

### Consumes

- the files under `context_files`

### Invariants

- The test skips itself when Ollama or the model is absent.

## artifact contract

### Files created

- `tests/examples/prisoners_dilemma/test_real_model.py`

### Files modified

- none

### Edits

**`tests/examples/prisoners_dilemma/test_real_model.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests on a live model that both prisoners decide and their decisions are recorded."""

import pytest

from examples.conversation import Turn
from examples.prisoners_dilemma import Decision
from examples.prisoners_dilemma.ci_configuration import ANSWERS
from examples.prisoners_dilemma.command_line import main
from tests.support.ollama_models import require_models
from tests.support.recorded_events import recorded

MODEL = "qwen2.5:7b-instruct"


@pytest.mark.realmodel
@pytest.mark.timeout(180)
def test_both_prisoners_decide(tmp_path):
    require_models(MODEL)

    assert main(["--root", str(tmp_path / "run"), "--model", MODEL]) == 0

    assert [decision.prisoner for decision in recorded(tmp_path / "run", Decision)] == [1, 2]
    assert any(turn.text not in ANSWERS for turn in recorded(tmp_path / "run", Turn))
```

### Content assertions

- `grep -q "pytest.mark.realmodel" tests/examples/prisoners_dilemma/test_real_model.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/examples/prisoners_dilemma/test_real_model.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/examples/prisoners_dilemma/test_real_model.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/examples/prisoners_dilemma/test_real_model.py` returns 0

## observation contract

### Input fixtures

- `qwen2.5:7b-instruct` in the local Ollama.

### Expected runtime signals

- Two `Decision`, one from each prisoner, and a `Turn` whose text is not an answer of the stand-ins' menu.

## rules

- 21: the model is asked through the example's own command line, and the claim is read from the record.

## done criteria

The test passes where the model is, and skips with its reason where it is not.

## notes

A stand-in says nothing but the two answers of its menu, so the last assertion fails when `--model` is not obeyed. It asks for one other text and not for two, because a model may answer with the bare line. That the Responder asks the model it was given the name of is tested in card 145.

The old test also asked that a choice be one of the two words and that the speaker be the prisoner. `recorded` reads the choice back as a `Choice`, which refuses any other word, and card 128 tests who records a decision.

This is the example's real-model walkthrough. The old test stands until the closing group removes its file.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One file, one concept.
