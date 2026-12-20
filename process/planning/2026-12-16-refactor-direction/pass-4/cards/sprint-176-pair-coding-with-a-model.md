---
id: 176
status: pending
phase: 4
pass_kind: observation
---

# Sprint 176 — the command of pair coding is tested, and the pair with a real model

## scope

Two test files are created in `tests/examples/pair_coding/`: one runs the command with its flags, the other runs it with `--model` on a live model and reads from the record that this model answered, and the claim.

## prerequisites

- 016 (creates `require_models`)
- 101 (creates `recorded`)
- 174 (creates the command)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `examples/pair_coding/command_line.py`, as card 174 creates it
- `tests/support/ollama_models.py`, as card 016 creates it
- `tests/support/trigger_firings.py`
- `tests/support/recorded_events.py`, as card 101 creates it
- `tests/examples/test_real_model_demos.py`, lines 177–196

## signal contract

### Emits

- none of its own; the events are the example's

### Consumes

- the files under `context_files`

### Invariants

- `tests/examples/test_real_model_demos.py` does not change; the closing group removes it.

## artifact contract

### Files created

- `tests/examples/pair_coding/test_command_line.py`
- `tests/examples/pair_coding/test_real_model.py`

### Files modified

- none

### Edits

**`tests/examples/pair_coding/test_command_line.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that the command of pair coding writes the file and the chunks it is given."""

import pytest

from examples.pair_coding import CodeChunk
from examples.pair_coding.command_line import main
from tests.support.recorded_events import recorded


def test_the_command_writes_the_chunks_of_the_file_it_is_given(tmp_path):
    exit_code = main(["--root", str(tmp_path), "--chunks", "2", "--file", "sum.py"])

    chunks = [(chunk.file_path, chunk.chunk_index) for chunk in recorded(tmp_path, CodeChunk)]
    assert exit_code == 0
    assert chunks == [("sum.py", 0), ("sum.py", 1)]


def test_no_chunks_is_a_usage_error(tmp_path, capsys):
    with pytest.raises(SystemExit):
        main(["--root", str(tmp_path), "--chunks", "0"])

    assert "chunks must be >= 1, got 0" in capsys.readouterr().err
```

**`tests/examples/pair_coding/test_real_model.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that a live navigator's suggestion is carried to the live driver's next chunk."""

import msgspec
import pytest

from examples.pair_coding import CodeChunk, Suggestion
from examples.pair_coding.command_line import main
from examples.pair_coding.topology import DriverTurn
from substrate import read_record
from substrate.models.model_call import ModelUsage
from tests.support.ollama_models import require_models
from tests.support.recorded_events import recorded
from tests.support.trigger_firings import firings

pytestmark = pytest.mark.realmodel

_MODEL = "qwen2.5:7b-instruct"


@pytest.mark.timeout(180)
def test_the_suggestion_of_the_model_reaches_the_driver(tmp_path):
    require_models(_MODEL)

    exit_code = main(["--root", str(tmp_path), "--model", _MODEL, "--chunks", "2"])

    assert exit_code == 0
    assert {usage.model for usage in recorded(tmp_path, ModelUsage)} == {_MODEL}
    suggestions = recorded(tmp_path, Suggestion)
    [next_chunk] = firings(list(read_record(tmp_path)), "next-chunk")
    turn = msgspec.convert(next_chunk["payload"]["resolved_input"], DriverTurn)
    assert all(chunk.text for chunk in recorded(tmp_path, CodeChunk))
    assert len(suggestions) == 2
    assert suggestions[0].rationale
    assert turn.suggestion == suggestions[0]
```

### Content assertions

- `grep -q "pytest.mark.realmodel" tests/examples/pair_coding/test_real_model.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/examples/pair_coding` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/examples/pair_coding` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/examples/pair_coding/test_command_line.py tests/examples/pair_coding/test_real_model.py` returns 0

## observation contract

### Input fixtures

- The flags `--root`, `--chunks` with 2 and 0, and `--file sum.py`, and the model `qwen2.5:7b-instruct` in Ollama.

### Expected runtime signals

- Two chunks from each run; no chunks is a usage error. In the model's run the input of the second chunk holds the first `Suggestion`, and every `ModelUsage` names the model.

## rules

- 21: the test replaces nothing of the project; both files call `main` as `__main__.py` does.

## done criteria

All tests pass where the model is present, and the live one is skipped, with its reason, where it is not.

## notes

The live test is `test_pair_coding_route_carries_suggestion`. It goes through the command, so that a `--model` that does nothing fails it. It runs two chunks and not three, because the driver now writes with the model, and one carried suggestion shows the claim. It asks `qwen2.5:7b-instruct` and not `llama3.2:1b`, the old test's model: in a probe of the tool loop the small model once answered with 126,066 bytes, and a chunk of that size is recorded as a blob and not as text.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two files, one concept.
