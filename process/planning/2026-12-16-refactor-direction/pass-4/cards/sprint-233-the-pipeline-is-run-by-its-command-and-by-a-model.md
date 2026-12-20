---
id: 233
status: pending
phase: 4
pass_kind: observation
---

# Sprint 233 — the pipeline is run by its command, and by a live model

## scope

Two tests of the whole example are created. `test_command_line.py` runs `main()` to the pause and resumes it. `test_real_model.py` does the same with a live Ollama model, which the pipeline has had no test for.

## prerequisites

- 016 (creates `require_models`)
- 101 (creates `recorded`)
- 232 (creates `examples/pipeline/command_line.py`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `examples/pipeline/command_line.py`, as card 232 creates it
- `tests/support/ollama_models.py`, as card 016 creates it

## signal contract

### Emits

- no tag of the vocabulary; the events are those of `Pipeline`

### Consumes

- the files under `context_files`

### Invariants

- The tests write into `tmp_path` and nowhere else.

## artifact contract

### Files created

- `tests/examples/pipeline/test_command_line.py`
- `tests/examples/pipeline/test_real_model.py`

### Files modified

- none

### Edits

**`tests/examples/pipeline/test_command_line.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that the command of the pipeline pauses, resumes, and refuses to resume nothing."""

import pytest

from examples.pipeline import Recovered, Row
from examples.pipeline.command_line import main
from substrate import read_record
from tests.support.recorded_events import recorded


def test_the_command_pauses_and_a_second_one_recovers_the_row(tmp_path):
    root = ["--root", str(tmp_path / "run")]

    assert main(root) == 2
    assert main([*root, "--override", "2"]) == 0

    assert recorded(tmp_path / "run", Recovered) == [Recovered(row=2, by="operator")]


def test_the_rows_are_those_the_flag_names(tmp_path):
    main(["--rows", "one", "--root", str(tmp_path)])

    assert recorded(tmp_path, Row) == [Row(row=0, raw="one")]


@pytest.mark.parametrize(
    ("earlier", "row"),
    [
        ([], "2"),
        ([["--rows", "one"]], "0"),
        ([[], ["--override", "2"]], "2"),
        ([[]], "0"),
    ],
    ids=["an empty folder", "a run without a fault", "a resumed run", "a sound row"],
)
def test_an_override_that_no_run_waits_for_is_a_usage_error(tmp_path, capsys, earlier, row):
    root = ["--root", str(tmp_path)]
    for arguments in earlier:
        main([*arguments, *root])
    before = list(read_record(tmp_path))

    with pytest.raises(SystemExit):
        main(["--override", row, *root])

    assert f"holds no run that paused for row {row}" in capsys.readouterr().err
    assert list(read_record(tmp_path)) == before
```

**`tests/examples/pipeline/test_real_model.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests on a live model that its answers are recorded before the pause, and the run goes on."""

import pytest

from examples.pipeline import Recovered, Transformed
from examples.pipeline.command_line import main
from substrate.models.model_call import ModelUsage
from tests.support.ollama_models import require_models
from tests.support.recorded_events import recorded

MODEL = "llama3.2:1b"


@pytest.mark.realmodel
@pytest.mark.timeout(120)
def test_a_model_transforms_the_sound_rows_and_the_operator_recovers_the_other(tmp_path):
    require_models(MODEL)
    command = ["--model", MODEL, "--root", str(tmp_path / "run")]

    paused, resumed = main(command), main([*command, "--override", "2"])

    transformed = recorded(tmp_path / "run", Transformed)
    assert (paused, resumed) == (2, 0)
    assert {row.row for row in transformed} == {0, 1}
    assert all(row.out.strip() for row in transformed)
    assert [usage.model for usage in recorded(tmp_path / "run", ModelUsage)] == [MODEL] * 2
    assert recorded(tmp_path / "run", Recovered) == [Recovered(row=2, by="operator")]
```

### Content assertions

- `grep -q "pytest.mark.realmodel" tests/examples/pipeline/test_real_model.py`
- `sh -c 'test "$(grep -c "^def test_" tests/examples/pipeline/test_command_line.py)" -eq 3'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/examples/pipeline` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/examples/pipeline` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/examples/pipeline` returns 0

## observation contract

### Input fixtures

- The four rows of the CI configuration, one row of the flag's own, and the model `llama3.2:1b`.

### Expected runtime signals

- Exit code 2 for the pause and 0 for the resumption, with one `Recovered` for row 2.
- From the live model a `Transformed` with some text for the rows 0 and 1.

### Expected log substrings

- `holds no run that paused for row` on standard error, for an empty folder, a run without a fault, a run already resumed and a row that was sound; the record does not change.

## rules

- 12: `require_models` skips where the model is absent.
- 21: both tests call `main` as the command does and read the record.

## done criteria

The four tests pass; on a machine without the model the live one is skipped with its reason.

## notes

`test_pipeline_cascade_halt_and_resume` in `test_real_model_demos.py` calls no model: its Responder is a stand-in that uppercases. Card 231 checks what it checks. The live test here does not ask that the answer be the word in capitals, because the small model answered "TRANSFORM" in the recorded walkthrough; what it claims is that the model's answers are on the record.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two files, one concept.
