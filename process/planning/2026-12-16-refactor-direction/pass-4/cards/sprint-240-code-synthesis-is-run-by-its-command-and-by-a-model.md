---
id: 240
status: pending
phase: 4
pass_kind: observation
---

# Sprint 240 — code synthesis is run by its command, and by a live model

## scope

Two tests of the whole example are created. `test_command_line.py` runs `main()` with the stand-in writer. `test_real_model.py` runs it with a live Ollama model and takes the place of `test_codesynth_concurrent_checker_isolation`.

## prerequisites

- 016 (creates `require_models`)
- 101 (creates `recorded`)
- 239 (creates `examples/code_synthesis/command_line.py`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `examples/code_synthesis/command_line.py`, as card 239 creates it
- `tests/support/ollama_models.py`, as card 016 creates it
- `tests/examples/test_real_model_demos.py`, lines 284–311

## signal contract

### Emits

- no tag of the vocabulary; the events are those of the example

### Consumes

- the files under `context_files`

### Invariants

- `tests/examples/test_real_model_demos.py` does not change; the closing group removes it.

## artifact contract

### Files created

- `tests/examples/code_synthesis/test_command_line.py`
- `tests/examples/code_synthesis/test_real_model.py`

### Files modified

- none

### Edits

**`tests/examples/code_synthesis/test_command_line.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that the command of code synthesis leaves the artifact and the code in two records."""

from examples.code_synthesis import CodeChunk, OuterArtifact
from examples.code_synthesis.ci_configuration import CODE
from examples.code_synthesis.command_line import main
from tests.support.recorded_events import recorded


def test_the_command_leaves_two_records_side_by_side(tmp_path):
    assert main(["--root", str(tmp_path / "run")]) == 0

    written = recorded(tmp_path / "run_inner", CodeChunk)
    assert "".join(chunk.text for chunk in written) == CODE
    assert recorded(tmp_path / "run", OuterArtifact) == [OuterArtifact(declarations=2)]
```

**`tests/examples/code_synthesis/test_real_model.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests on a live model that its code is checked in the inner run and only the artifact leaves."""

import pytest

from examples.code_synthesis import Declaration, OuterArtifact
from examples.code_synthesis.command_line import main
from substrate import read_record
from substrate.models.model_call import ModelUsage
from tests.support.ollama_models import require_models
from tests.support.recorded_events import recorded

MODEL = "qwen2.5:7b-instruct"


@pytest.mark.realmodel
@pytest.mark.timeout(180)
def test_a_model_writes_two_functions_and_the_artifact_leaves(tmp_path):
    require_models(MODEL)

    main(["--model", MODEL, "--root", str(tmp_path / "run")])

    declarations = recorded(tmp_path / "run_inner", Declaration)
    (artifact,) = recorded(tmp_path / "run", OuterArtifact)
    (usage,) = recorded(tmp_path / "run_inner", ModelUsage)
    kinds = {event["kind"] for event in read_record(tmp_path / "run")}
    assert len(declarations) >= 2
    assert artifact.declarations == len(declarations)
    assert not kinds & {"CodeChunk", "Declaration", "DeclarationChecked"}
    assert usage.model == MODEL
```

### Content assertions

- `grep -q "pytest.mark.realmodel" tests/examples/code_synthesis/test_real_model.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/examples/code_synthesis` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/examples/code_synthesis` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/examples/code_synthesis` returns 0

## observation contract

### Input fixtures

- `main()` with no flag but `--root`, and with `--model qwen2.5:7b-instruct`.

### Expected runtime signals

- Two records; the outer one holds one `OuterArtifact` and no event of the writing.
- From the live model at least two `Declaration`, all valid, an artifact that counts them, and a `ModelUsage` that names the model.

## rules

- 12: `require_models` skips where the model is absent.
- 21: both tests call `main` and read the records.

## done criteria

Both tests pass; on a machine without the model the live one is skipped with its reason.

## notes

None.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two files, one concept.
