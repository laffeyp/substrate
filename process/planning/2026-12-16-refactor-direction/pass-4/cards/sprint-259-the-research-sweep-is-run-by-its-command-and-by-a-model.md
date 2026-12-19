---
id: 259
status: pending
phase: 4
pass_kind: observation
---

# Sprint 259 — the research sweep is run by its command, and by a live model

## scope

Two tests are created. `test_command_line.py` checks how a document is read and that `main()` sweeps the files it is given. `test_real_model.py` runs the sweep with a live Ollama model, which the example has had no test for.

## prerequisites

- 016 (creates `require_models`)
- 101 (creates `recorded`)
- 258 (creates `examples/research_sweep/command_line.py`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `examples/research_sweep/command_line.py`, as card 258 creates it
- `tests/support/ollama_models.py`, as card 016 creates it
- `../substrate-ui/tests/orchestration/applications/test_research_sweep.py`, the tests of `gather`

## signal contract

### Emits

- no tag of the vocabulary; the events are those of `ResearchSweep`

### Consumes

- the files under `context_files`

### Invariants

- The tests write into `tmp_path` and nowhere else.

## artifact contract

### Files created

- `tests/examples/research_sweep/test_command_line.py`
- `tests/examples/research_sweep/test_real_model.py`

### Files modified

- none

### Edits

**`tests/examples/research_sweep/test_command_line.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests how the research sweep reads a document, and that its command sweeps the files named."""

import pytest

from examples.research_sweep import Document, ReadRequest, Synthesis
from examples.research_sweep.ci_configuration import DOCUMENTS
from examples.research_sweep.command_line import MAX_DOCUMENT_CHARS, main, read_document
from tests.support.recorded_events import recorded


def test_a_document_is_the_name_and_the_text_of_its_file(tmp_path):
    path = tmp_path / "sky.md"
    path.write_text("the sky is blue")

    assert read_document(path) == Document(source="sky.md", content="the sky is blue")


def test_a_long_document_is_cut_and_says_so(tmp_path):
    path = tmp_path / "big.md"
    path.write_text("x" * 2 * MAX_DOCUMENT_CHARS)

    content = read_document(path).content

    assert len(content) < MAX_DOCUMENT_CHARS + 100
    assert content.endswith(f"[big.md truncated at {MAX_DOCUMENT_CHARS} chars]")


def test_a_document_that_does_not_exist_is_an_error(tmp_path):
    with pytest.raises(FileNotFoundError):
        read_document(tmp_path / "nowhere.md")


def test_the_command_sweeps_the_files_it_is_given(tmp_path):
    path = tmp_path / "sky.md"
    path.write_text("the sky is blue")

    assert main(["--question", "which color?", "--root", str(tmp_path / "run"), str(path)]) == 0

    (request,) = recorded(tmp_path / "run", ReadRequest)
    assert request == ReadRequest(index=0, source="sky.md", content="the sky is blue")
    assert len(recorded(tmp_path / "run", Synthesis)) == 1


def test_without_a_file_the_three_short_texts_are_swept(tmp_path):
    main(["--root", str(tmp_path)])

    read = [request.source for request in recorded(tmp_path, ReadRequest)]
    assert read == [document.source for document in DOCUMENTS]
```

**`tests/examples/research_sweep/test_real_model.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests on a live model that each document is read, the gaps are named and an answer is given."""

import pytest

from examples.research_sweep import Finding, Gaps, Synthesis
from examples.research_sweep.command_line import main
from substrate.models.model_call import ModelUsage
from tests.support.ollama_models import require_models
from tests.support.recorded_events import recorded

MODEL = "qwen2.5:7b-instruct"


@pytest.mark.realmodel
@pytest.mark.timeout(300)
def test_a_model_reads_criticizes_and_answers(tmp_path):
    require_models(MODEL)

    main(["--model", MODEL, "--root", str(tmp_path / "run")])

    findings = [finding.note for finding in recorded(tmp_path / "run", Finding)]
    (gaps,) = recorded(tmp_path / "run", Gaps)
    (synthesis,) = recorded(tmp_path / "run", Synthesis)
    assert len(findings) == 3
    assert not any("failed:" in text for text in (*findings, gaps.note, synthesis.text))
    assert {usage.model for usage in recorded(tmp_path / "run", ModelUsage)} == {MODEL}
```

### Content assertions

- `grep -q "pytest.mark.realmodel" tests/examples/research_sweep/test_real_model.py`
- `sh -c 'test "$(grep -c "^def test_" tests/examples/research_sweep/test_command_line.py)" -eq 5'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/examples/research_sweep` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/examples/research_sweep` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/examples/research_sweep` returns 0

## observation contract

### Input fixtures

- A short file, one of 16,000 characters, one that does not exist, and the three texts of the CI configuration.

### Expected runtime signals

- A `ReadRequest` with the name and the text of the file, and one `Synthesis`.
- From the live model three `Finding`, one `Gaps` and one `Synthesis`, none of which names a failure, and its usage.

## rules

- 12: `require_models` skips where the model is absent.
- 21: the files are real ones in `tmp_path`, and the runs are read from their records.

## done criteria

The six tests pass; on a machine without the model the live one is skipped with its reason.

## notes

The live test does not ask that the answer be right. Its claim is that every step was the model's.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two files, one concept.
