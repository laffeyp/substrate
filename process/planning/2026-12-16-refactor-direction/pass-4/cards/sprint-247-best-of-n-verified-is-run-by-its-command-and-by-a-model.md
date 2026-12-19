---
id: 247
status: pending
phase: 4
pass_kind: observation
---

# Sprint 247 — best-of-N verified is run by its command, and by a live model

## scope

Two tests of the whole example are created. `test_command_line.py` runs `main()` with the stand-in. `test_real_model.py` runs it with a live Ollama model that drafts and verifies, which the example has had no test for.

## prerequisites

- 016 (creates `require_models`)
- 101 (creates `recorded`)
- 246 (creates `examples/best_of_n_verified/command_line.py`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `examples/best_of_n_verified/command_line.py`, as card 246 creates it
- `tests/support/ollama_models.py`, as card 016 creates it

## signal contract

### Emits

- no tag of the vocabulary; the events are those of `BestOfNVerified`

### Consumes

- the files under `context_files`

### Invariants

- The tests write into `tmp_path` and nowhere else.

## artifact contract

### Files created

- `tests/examples/best_of_n_verified/test_command_line.py`
- `tests/examples/best_of_n_verified/test_real_model.py`

### Files modified

- none

### Edits

**`tests/examples/best_of_n_verified/test_command_line.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that the command of best-of-N verified drafts as many answers as its flags say."""

import pytest

from examples.best_of_n_verified.command_line import main
from substrate.topologies.best_of_n import Candidate, Verdict
from tests.support.recorded_events import recorded


def test_the_flags_set_the_number_of_drafts(tmp_path):
    assert main(["--candidates", "4", "--rounds", "1", "--root", str(tmp_path)]) == 0

    assert len(recorded(tmp_path, Candidate)) == 4
    assert {verdict.source for verdict in recorded(tmp_path, Verdict)} == {"check"}


def test_no_candidates_is_a_usage_error(tmp_path, capsys):
    with pytest.raises(SystemExit):
        main(["--candidates", "0", "--root", str(tmp_path)])

    assert "n must be >= 1, got 0" in capsys.readouterr().err
```

**`tests/examples/best_of_n_verified/test_real_model.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests on a live model that its drafts are verified by the model, and the run is decided."""

import pytest

from examples.best_of_n_verified.command_line import main
from substrate.models.model_call import ModelUsage
from substrate.topologies.best_of_n import Exhausted, Solved, Verdict
from tests.support.ollama_models import require_models
from tests.support.recorded_events import recorded

MODEL = "qwen2.5:7b-instruct"


@pytest.mark.realmodel
@pytest.mark.timeout(240)
def test_a_model_drafts_and_verifies_until_the_run_is_decided(tmp_path):
    require_models(MODEL)
    task = ["--task", "Name one prime number between 10 and 20."]

    main(["--model", MODEL, "--candidates", "2", *task, "--root", str(tmp_path / "run")])

    verdicts = recorded(tmp_path / "run", Verdict)
    solved, exhausted = recorded(tmp_path / "run", Solved), recorded(tmp_path / "run", Exhausted)
    assert {verdict.source for verdict in verdicts} == {"model"}
    assert not any("verify failed" in verdict.summary for verdict in verdicts)
    assert {usage.model for usage in recorded(tmp_path / "run", ModelUsage)} == {MODEL}
    assert len(solved) + len(exhausted) == 1
```

### Content assertions

- `grep -q "pytest.mark.realmodel" tests/examples/best_of_n_verified/test_real_model.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/examples/best_of_n_verified` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/examples/best_of_n_verified` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/examples/best_of_n_verified` returns 0

## observation contract

### Input fixtures

- The default task with four candidates, and a question about a prime number for `qwen2.5:7b-instruct`.

### Expected runtime signals

- Four `Candidate`, each verified by the check.
- From the live model verdicts whose source is "model", its usage, and one `Solved` or `Exhausted`.

### Expected log substrings

- `n must be >= 1, got 0` on standard error.

## rules

- 12: `require_models` skips where the model is absent.
- 21: the tests call `main` and read the record.

## done criteria

The three tests pass; on a machine without the model the live one is skipped with its reason.

## notes

The live test claims that the run is decided, not which way, because the verdict is the model's.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two files, one concept.
