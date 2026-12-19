---
id: 257
status: pending
phase: 4
pass_kind: observation
---

# Sprint 257 — the research sweep is tested by its record

## scope

`tests/examples/research_sweep/test_research_sweep.py` is created. It checks the order of the sweep, what each model is shown, and what is recorded when a model says nothing or fails. It keeps the behavior that substrate-ui's tests of the old module check.

## prerequisites

- 101 (creates `recorded`)
- 221 (creates `Echoes`)
- 255 (creates `ResearchSweep`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `examples/research_sweep/topology.py`, as card 255 creates it
- `tests/support/model_call_stubs.py` and `tests/support/trigger_firings.py`
- `../substrate-ui/tests/orchestration/applications/test_research_sweep.py`, and `test_research_sweep_failure.py`, `test_research_sweep_join.py` and `test_research_sweep_declared.py` beside it

## signal contract

### Emits

- no tag of the vocabulary; the events are those of `ResearchSweep`

### Consumes

- the files under `context_files`

### Invariants

- No file of substrate-ui changes.

## artifact contract

### Files created

- `tests/examples/research_sweep/test_research_sweep.py`

### Files modified

- none

### Edits

**`tests/examples/research_sweep/test_research_sweep.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the order of a research sweep, what each model is shown, and what a failure leaves."""

import msgspec
import pytest

from examples.prompts import prompt_environment
from examples.research_sweep import Document, Finding, Gaps, ResearchSweep, Synthesis
from substrate import read_record
from substrate.models.model_call import ModelUsage
from tests.support.echoing_model import Echoes
from tests.support.model_call_stubs import Raises, Says
from tests.support.recorded_events import recorded
from tests.support.trigger_firings import firings

QUESTION = "which colors are named?"
DOCUMENTS = (Document("sky.md", "the sky is azure"), Document("grass.md", "grass is green"))


def _sweep(documents=DOCUMENTS, **models):
    stand_ins = {"reader": Says("read"), "critic": Says("gap"), "synthesizer": Says("answer")}
    prompts = prompt_environment("examples.research_sweep")
    return ResearchSweep(QUESTION, documents, **{**stand_ins, **models}, prompts=prompts)


async def test_every_document_is_read_then_criticized_then_answered(tmp_path):
    result = await _sweep().run(tmp_path)

    kinds = [event["kind"] for event in read_record(tmp_path)]
    own = [kind for kind in kinds if kind in ("Finding", "Gaps", "Synthesis")]
    assert own == ["Finding", "Finding", "Gaps", "Synthesis"]
    sources = {finding.source for finding in recorded(tmp_path, Finding)}
    assert sources == {"sky.md", "grass.md"}
    assert len(recorded(tmp_path, ModelUsage)) == 4
    assert result.status == "finalised"


async def test_the_critic_starts_once_with_every_finding(tmp_path):
    await _sweep().run(tmp_path)

    (fired,) = firings(list(read_record(tmp_path)), "criticize-ready-on-finding")
    shown = msgspec.convert(fired["payload"]["resolved_input"]["findings"], list[Finding])
    assert shown == recorded(tmp_path, Finding)


async def test_a_reader_is_shown_the_question_and_its_document(tmp_path):
    await _sweep(DOCUMENTS[:1], reader=Echoes()).run(tmp_path)

    (finding,) = recorded(tmp_path, Finding)
    assert finding.note.startswith(f"Research question: {QUESTION}\n")
    assert finding.note.endswith("SOURCE sky.md:\nthe sky is azure")


async def test_the_critic_is_shown_the_findings(tmp_path):
    await _sweep(reader=Says("a color"), critic=Echoes()).run(tmp_path)

    (gaps,) = recorded(tmp_path, Gaps)
    assert "- sky.md: a color\n" in gaps.note
    assert "- grass.md: a color\n" in gaps.note


async def test_the_synthesizer_is_shown_the_findings_and_the_gaps(tmp_path):
    await _sweep(reader=Says("a color"), synthesizer=Echoes()).run(tmp_path)

    (synthesis,) = recorded(tmp_path, Synthesis)
    assert "- sky.md: a color\n" in synthesis.text
    assert "Known gaps: gap\n" in synthesis.text


async def test_an_empty_answer_is_recorded_as_one(tmp_path):
    blank = Says("   ")

    await _sweep(DOCUMENTS[:1], reader=blank, critic=blank, synthesizer=blank).run(tmp_path)

    assert recorded(tmp_path, Finding)[0].note == "(no contribution)"
    assert recorded(tmp_path, Gaps) == [Gaps(note="(no gaps named)")]
    assert recorded(tmp_path, Synthesis) == [Synthesis(text="(empty synthesis)")]


async def test_a_model_that_fails_leaves_what_failed_and_the_sweep_goes_on(tmp_path):
    failing = Raises()

    result = await _sweep(reader=failing, critic=failing, synthesizer=failing).run(tmp_path)

    notes = [finding.note for finding in recorded(tmp_path, Finding)]
    assert notes == ["(read failed: RuntimeError)"] * 2
    assert recorded(tmp_path, Gaps) == [Gaps(note="(critic failed: RuntimeError)")]
    assert recorded(tmp_path, Synthesis) == [Synthesis(text="(synthesis failed: RuntimeError)")]
    assert recorded(tmp_path, ModelUsage) == []
    assert result.status == "finalised"


def test_a_sweep_over_no_documents_is_refused():
    with pytest.raises(ValueError, match="`documents` is empty"):
        _sweep(())
```

### Content assertions

- `sh -c 'test "$(grep -cE "^(async )?def test_" tests/examples/research_sweep/test_research_sweep.py)" -eq 8'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/examples/research_sweep/test_research_sweep.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/examples/research_sweep/test_research_sweep.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/examples/research_sweep/test_research_sweep.py` returns 0

## observation contract

### Input fixtures

- Two documents of one sentence, and stand-ins that answer one text, nothing, their prompt, or raise.

### Expected runtime signals

- `Finding` twice, then `Gaps`, then `Synthesis`; one firing of the critic, whose input holds both findings.
- Where every model raises, the same four events, each naming the error, and no `ModelUsage`.

## rules

- 12: `Raises`, `Says` and `firings` exist.
- 21: with `Echoes` the record shows what each model was asked, so no test looks inside the Topology.

## done criteria

The eight tests pass.

## notes

The tests of `gather`, which reads the files, are in card 259, with the command line that holds it.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One file, one concept.
