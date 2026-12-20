---
id: 144
status: pending
phase: 4
pass_kind: observation
---

# Sprint 144 — a real model converses with the instruments and without

## scope

`tests/examples/natural_conversation/test_real_model.py` is created. It runs the conversation through `main()` on a live Ollama model twice, with the instruments and with `--bare`, and reads from the two records which holds their events.

## prerequisites

- 016 (creates `tests/support/ollama_models.py`)
- 101 (creates `tests/support/recorded_events.py`)
- 141 (creates the command line)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `tests/examples/test_real_model_demos.py`, `test_instrument_ablation_delta`
- `tests/support/ollama_models.py`, as card 016 creates it

## signal contract

### Emits

- none; the events are those of the conversations the test runs

### Consumes

- the files under `context_files`

### Invariants

- The test skips itself when Ollama or the model is absent.

## artifact contract

### Files created

- `tests/examples/natural_conversation/test_real_model.py`

### Files modified

- none

### Edits

**`tests/examples/natural_conversation/test_real_model.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests on a live model that the instruments record events only in the run they listen to."""

import pytest

from examples.conversation import Turn
from examples.conversation.instruments import CommonGround, Grade, Repair
from examples.natural_conversation.command_line import main
from tests.support.ollama_models import require_models
from tests.support.recorded_events import recorded

MODEL = "llama3.2:1b"


@pytest.mark.realmodel
@pytest.mark.timeout(600)
def test_only_the_run_with_instruments_holds_their_events(tmp_path):
    require_models(MODEL)
    flags = ["--model", MODEL, "--rounds", "3"]

    assert main(["--root", str(tmp_path / "with"), *flags]) == 0
    assert main(["--root", str(tmp_path / "bare"), *flags, "--bare"]) == 0

    for finding in (CommonGround, Repair, Grade):
        assert recorded(tmp_path / "with", finding)
        assert recorded(tmp_path / "bare", finding) == []
    for run in ("with", "bare"):
        turns = recorded(tmp_path / run, Turn)
        assert len(turns) == 6
        assert not any(turn.text.startswith("stub[") for turn in turns)
```

### Content assertions

- `grep -q "pytest.mark.realmodel" tests/examples/natural_conversation/test_real_model.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/examples/natural_conversation/test_real_model.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/examples/natural_conversation/test_real_model.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/examples/natural_conversation/test_real_model.py` returns 0

## observation contract

### Input fixtures

- `llama3.2:1b` in the local Ollama.

### Expected runtime signals

- `CommonGround`, `Repair` and `Grade` in the first record, and none of them in the second.
- Six `Turn` in each record, none of them a stand-in's.

## rules

- 21: the model is asked through the example's own command line, and the claim is read from the records.

## done criteria

The test passes where the model is, and skips with its reason where it is not.

## notes

Every text of the example's stand-ins begins `stub[`, so the last assertion fails when `--model` is not obeyed. That the Responder asks the model it was given the name of is tested in card 145.

The old test asked that any one of the three events be in the first record; this one asks for each. This is the example's real-model walkthrough. The old test stands until the closing group removes its file.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One file, one concept.
